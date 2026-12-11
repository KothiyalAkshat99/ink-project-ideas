#!/usr/bin/env python3
"""QA-side truth for irqreplay: builds every firmware variant against gen/ref/refharness.c (gcc, -DHOST_HARNESS),
runs the persona's scenarios under the stated host-run rules, and writes truth/*.json plus the RTT log sample.

    python3 -I gen/run_ref.py --assets . --build /tmp/irqref       # needs gcc (C17); stdlib Python only

Nothing here is shipped to the persona. The runner semantics are notes/host-run-rules.md and
logger-fw/flash_commit_rules.md; the scenario format is scen/FORMAT.md.
"""
import argparse
import json
import os
import re
import subprocess
import sys

IRQN = {"EXTI0": 6, "DMA1_Channel1": 11, "TIM2": 28, "USART2": 38}
FLASH_VARIANTS = {"field", "field_v2"}


# ---------------------------------------------------------------- scenario parsing (the stated rules)
class ScenError(Exception):
    pass


def parse_time(v):
    """ms from: int (ms), HH:MM:SS[.mmm], <n>ms, <x>s (whole ms), <x>min, <x>h, <x>d"""
    if isinstance(v, bool):
        raise ScenError("not a time: %r" % v)
    if isinstance(v, int):
        if v < 0:
            raise ScenError("negative time %r" % v)
        return v
    if not isinstance(v, str):
        raise ScenError("not a time: %r" % v)
    m = re.fullmatch(r"(\d{2}):(\d{2}):(\d{2})(?:\.(\d{3}))?", v)
    if m:
        h, mi, s, ms = m.groups()
        if int(mi) > 59 or int(s) > 59:
            raise ScenError("bad clock time %r" % v)
        return ((int(h) * 60 + int(mi)) * 60 + int(s)) * 1000 + int(ms or 0)
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(ms|s|min|h|d)", v)
    if not m:
        raise ScenError("unknown time format %r" % v)
    num, unit = m.groups()
    from fractions import Fraction
    val = Fraction(num) * {"ms": 1, "s": 1000, "min": 60000, "h": 3600000, "d": 86400000}[unit]
    if val.denominator != 1:
        raise ScenError("time %r is not a whole millisecond" % v)
    return int(val)


def iso_to_unix(s):
    import datetime
    return int(datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp())


def parse_ioc(path):
    pr = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"NVIC\.(\w+)_IRQn=(true|false)\\:(\d+)\\:(\d+)", line.strip())
        if m and m.group(1) in IRQN:
            pr[m.group(1)] = (int(m.group(3)), int(m.group(4)))
    return pr


def load(path, root):
    d = json.load(open(path, encoding="utf-8"))
    out = {"events": [], "errors": []}
    if "format" not in d:  # v1: no priorities, plain ms, short keys; default = NVIC reset (all 0, IRQ number)
        out.update(fw=d["fw"], start=0, end=d["length_ms"], rtc=d["rtc"], temp=d.get("temp", 500),
                   mv=d.get("batt", 3000), prio={})
        tmap = {"temp": "temp", "button": "button", "adc": "dma_done", "uart": "uart_rx", "power": "power_cut"}
        for i, e in enumerate(d["events"], 1):
            ty = tmap[e["ev"]]
            ee = {"tick": e["t"], "type": ty, "k": 0, "i": i}
            if ty == "temp":
                ee["a"] = e["v"]
            elif ty == "dma_done":
                ee["a"] = e["v"]
            elif ty == "uart_rx":
                ee["data"] = e["v"]
            elif ty == "power_cut":
                ee["a"] = e.get("v", 500)
            out["events"].append(ee)
        out["events"].sort(key=lambda e: e["tick"])
        return out
    start = d.get("start_tick", 0)
    out.update(fw=d["firmware"], start=start, end=start + parse_time(d["duration"]), rtc=iso_to_unix(d["rtc_start"]),
               temp=round(d["initial"]["temp_c"] * 100), mv=d["initial"]["batt_mv"],
               prio=parse_ioc(os.path.join(root, d["priorities"])) if d.get("priorities") else {})
    for i, e in enumerate(d["events"], 1):
        try:
            at = parse_time(e.get("at"))
            ty = e.get("type")
            ee = {"tick": start + at, "type": ty, "k": int(e.get("at_yield", 0)), "i": i, "at": at}
            if ty == "temp":
                ee["a"] = round(e["temp_c"] * 100)
            elif ty == "dma_done":
                ee["a"] = int(e["mv"])
            elif ty == "button":
                pass
            elif ty == "uart_rx":
                if not isinstance(e.get("data"), str) or not e["data"]:
                    raise ScenError("uart_rx needs data")
                ee["data"] = e["data"]
                ee["gap"] = int(e.get("gap_ms", 1))
            elif ty == "power_cut":
                ee["a"] = int(e.get("off_ms", 500))
            else:
                raise ScenError("unknown event type %r" % ty)
            out["events"].append(ee)
        except (ScenError, KeyError, TypeError, ValueError) as x:
            out["errors"].append({"event": i, "value": e.get("at") if "time" in str(x) or "whole" in str(x) else e.get("type"),
                                  "reason": str(x)})
    out["events"].sort(key=lambda e: e["tick"])  # stable: same tick keeps file order
    return out


def flatten(sc, prio_override=None):
    lines = ["start %d" % sc["start"], "end %d" % sc["end"], "rtc %d" % sc["rtc"], "temp %d" % sc["temp"],
             "mv %d" % sc["mv"]]
    prio = sc["prio"] if prio_override is None else prio_override
    for name, (pre, sub) in prio.items():
        lines.append("prio %d %d %d" % (IRQN[name], pre, sub))
    flat = []
    for e in sc["events"]:
        if e["type"] == "uart_rx":
            for j, ch in enumerate(e["data"].encode("latin-1")):
                flat.append((e["tick"] + j * e.get("gap", 1), e["k"] if j == 0 else 0, "uartb", ch))
        else:
            ty = {"temp": "temp", "button": "button", "dma_done": "dma", "power_cut": "power"}[e["type"]]
            flat.append((e["tick"], e["k"], ty, e.get("a", 0)))
    flat.sort(key=lambda x: x[0])
    for t, k, ty, a in flat:
        lines.append("ev %d %d %s %d" % (t, k, ty, a))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- build + run
def build(assets, bdir):
    fw = os.path.join(assets, "samples", "logger-fw")
    os.makedirs(bdir, exist_ok=True)
    exes = {}
    for f in sorted(os.listdir(os.path.join(fw, "variants"))):
        name = f[:-5]
        srcs = [l for l in open(os.path.join(fw, "variants", f)) if l.strip() and not l.startswith("#")][0].split()
        exe = os.path.join(bdir, "ref_" + name)
        cmd = ["gcc", "-std=gnu17", "-O2", "-w", "-DHOST_HARNESS", "-I", fw,
               os.path.join(assets, "gen", "ref", "refharness.c")] + [os.path.join(fw, s) for s in srcs] + ["-o", exe]
        subprocess.run(cmd, check=True)
        exes[name] = exe
    return exes


def run(exes, sc, fw=None, prio=None, cut=None, off=None):
    fw = fw or sc["fw"]
    args = [exes[fw]]
    if cut:
        args += ["--cut-after", str(cut)]
    if off:
        args += ["--off-ms", str(off)]
    env = dict(os.environ)
    if fw in FLASH_VARIANTS:
        env["REF_FLASH"] = "1"
    p = subprocess.run(args, input=flatten(sc, prio), capture_output=True, text=True, env=env)
    if p.returncode != 0:
        raise RuntimeError("ref failed %s rc=%d %s" % (fw, p.returncode, p.stderr[-500:]))
    r = {"tx": [], "isr": [], "viol": [], "race": [], "cuts": [], "boots": []}
    for line in p.stdout.splitlines():
        kw, _, rest = line.partition(" ")
        if kw == "TX":
            t, _, txt = rest.partition(" ")
            r["tx"].append((int(t), txt.replace("\\r", "\r").replace("\\n", "\n").replace("\\\\", "\\")))
        elif kw == "ISR":
            t, name = rest.split()
            r["isr"].append((int(t), name))
        elif kw == "VIOL":
            rule, t, *det = rest.split()
            r["viol"].append({"rule": rule, "tick": int(t), "detail": " ".join(det)})
        elif kw == "RACE":
            v, loc, t = rest.split()
            r["race"].append({"var": v, "where": loc, "tick": int(t)})
        elif kw == "CUT":
            t, op = rest.split()
            r["cuts"].append((int(t), int(op)))
        elif kw == "BOOT_AT":
            r["boots"].append(int(rest))
        elif kw == "END":
            m = re.match(r"ops=(\d+) progerr=(\d+)", rest)
            r["ops"], r["progerr"] = int(m.group(1)), int(m.group(2))
        elif kw == "FLASH":
            r["flash"] = rest
    return r


def tx_text(r):
    return "".join(t for _, t in r["tx"])


def lines(r, prefix=""):
    out = []
    for _, t in r["tx"]:
        t = t.strip()
        if t.startswith(prefix) and t not in out:
            out.append(t)
    return out


def failed(r):
    return bool(r["viol"])


def subset(sc, keep):
    s = dict(sc)
    s["events"] = [e for j, e in enumerate(sc["events"]) if j in keep]
    return s


def ddmin(exes, sc):
    idx = list(range(len(sc["events"])))
    n = 2
    runs = 0
    while len(idx) >= 2:
        chunk = max(1, len(idx) // n)
        parts = [idx[i:i + chunk] for i in range(0, len(idx), chunk)]
        reduced = False
        for p in parts:
            runs += 1
            if failed(run(exes, subset(sc, set(p)))):
                idx, n, reduced = p, 2, True
                break
        if not reduced:
            for p in parts:
                comp = [x for x in idx if x not in p]
                runs += 1
                if comp and failed(run(exes, subset(sc, set(comp)))):
                    idx, n, reduced = comp, max(n - 1, 2), True
                    break
        if not reduced:
            if n >= len(idx):
                break
            n = min(len(idx), n * 2)
    return idx, runs


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default=".")
    ap.add_argument("--build", required=True)
    a = ap.parse_args()
    A = a.assets
    S = os.path.join(A, "samples")
    exes = build(A, a.build)

    def L(rel):
        return load(os.path.join(S, rel) if not rel.startswith("check_inputs") else os.path.join(A, rel), S)

    T = {}
    # s1: event lists and validation
    b = L("scen/basic.json")
    T["s1"] = {
        "basic_events": [{"tick": e["tick"], "type": e["type"], "file_index": e["i"]} for e in b["events"]],
        "basic_event_count": len(b["events"]),
        "broken_errors": L("scen/broken_times.json")["errors"],
        "time_formats_ticks": [{"tick": e["tick"], "type": e["type"]} for e in L("check_inputs/time_formats.json")["events"]],
    }
    # s2: virtual clock
    rb = run(exes, b)
    rd = run(exes, L("scen/cold_room2_door.json"))
    rec_d = [t for _, t in rd["tx"] if t.startswith("REC ")]
    T["s2"] = {
        "basic_tx": tx_text(rb),
        "basic_boot_line": lines(rb, "BOOT"),
        "basic_wake_lines": lines(rb, "WAKE"),
        "basic_rec_lines": [t.strip() for _, t in rb["tx"] if t.startswith("REC ")],
        "basic_tim2_first_ticks": [t for t, n in rb["isr"] if n == "TIM2"][:3],
        "door_rec_count": len(rec_d),
        "door_rec_spot_lines": [t.strip() for t in rec_d if " F=01" in t or " F=05" in t],
        "door_rec_max_temp_line": max((t.strip() for t in rec_d), key=lambda x: float(x.split("T=")[1].split()[0])),
        "door_last_rec": rec_d[-1].strip(),
    }
    # s3: priorities from the .ioc
    st = L("scen/same_tick.json")
    r_ioc = run(exes, st)
    r_def = run(exes, st, prio={})
    T["s3"] = {
        "order_60000_ioc": [n for t, n in r_ioc["isr"] if t == 60000],
        "order_60000_default": [n for t, n in r_def["isr"] if t == 60000],
        "wake_60000_ioc": [t.strip() for _, t in r_ioc["tx"] if t.startswith("WAKE 60000")],
        "wake_60000_default": [t.strip() for _, t in r_def["tx"] if t.startswith("WAKE 60000")],
        "tx_ioc": tx_text(r_ioc),
        "wake_60000_noprio_file": [t for t in lines(run(exes, L("check_inputs/same_tick_noprio.json"))) if t.startswith("WAKE 60000")],
        "ioc_priorities": {k: list(v) for k, v in parse_ioc(os.path.join(S, "cube/logger_l476.ioc")).items()},
    }
    # s4: races
    ub = L("scen/uart_burst.json")
    r_u = run(exes, ub)
    r_uf = run(exes, ub, fw="uart_fix")
    lb = L("check_inputs/uart_lost_byte.json")
    r_lb = run(exes, lb)
    r_lbf = run(exes, lb, fw="uart_fix")
    T["s4"] = {
        "races_uart": r_u["race"],
        "races_uart_fix": r_uf["race"],
        "burst_tx": tx_text(r_u),
        "burst_tx_lines": lines(r_u),
        "lost_byte_lines_uart": lines(r_lb),
        "lost_byte_lines_uart_fix": lines(r_lbf),
        "burst_tx_same_with_fix": tx_text(r_u) == tx_text(r_uf),
        "lost_byte_tx_uart": tx_text(r_lb),
        "lost_byte_tx_uart_fix": tx_text(r_lbf),
    }
    # s5: power cuts
    ps = L("scen/powercut_sweep.json")
    base_f = run(exes, ps)
    base_v2 = run(exes, ps, fw="field_v2")
    sweep = {}
    for fw, base in (("field", base_f), ("field_v2", base_v2)):
        bad = []
        for n in range(1, base["ops"] + 1):
            r = run(exes, ps, fw=fw, cut=n)
            rules = sorted({v["rule"] for v in r["viol"]})
            if rules:
                bad.append({"cut_after_op": n, "rules": rules})
        sweep[fw] = {"ops_without_cut": base["ops"], "violating": bad, "violating_count": len(bad),
                     "baseline_violations": base["viol"]}
    bo = L("scen/brownout_0311.json")
    r_bo, r_bo2 = run(exes, bo), run(exes, bo, fw="field_v2")
    T["s5"] = {
        "sweep": sweep,
        "brownout_field_tx": tx_text(r_bo), "brownout_field_viol": sorted({v["rule"] for v in r_bo["viol"]}),
        "brownout_field_boot_lines": [t.strip() for _, t in r_bo["tx"] if t.startswith("BOOT")],
        "brownout_v2_tx": tx_text(r_bo2), "brownout_v2_viol": sorted({v["rule"] for v in r_bo2["viol"]}),
        "brownout_v2_boot_lines": [t.strip() for _, t in r_bo2["tx"] if t.startswith("BOOT")],
    }
    # s6: priority rework
    dm = L("scen/day_mix.json")
    old_p = parse_ioc(os.path.join(S, "cube/logger_l476.ioc"))
    new_p = parse_ioc(os.path.join(S, "cube/logger_l476_rev2.ioc"))
    ro, rn = run(exes, dm, prio=old_p), run(exes, dm, prio=new_p)
    first = None
    for i, (x, y) in enumerate(zip(ro["isr"], rn["isr"])):
        if x != y:
            first = {"dispatch_index": i + 1, "tick": x[0], "old": x[1], "new": y[1]}
            break
    multi = sorted({t for t, _ in ro["isr"] if sum(1 for u, _ in ro["isr"] if u == t) > 1})
    T["s6"] = {"first_divergence": first, "multi_isr_ticks": multi,
               "wake_old": [t.strip() for _, t in ro["tx"] if t.startswith("WAKE")],
               "wake_new": [t.strip() for _, t in rn["tx"] if t.startswith("WAKE")],
               "tx_old": tx_text(ro), "tx_new": tx_text(rn)}
    # s7: field replay + shrink
    fr = L("scen/field_0172.json")
    r_fr = run(exes, fr)
    r_fr2 = run(exes, fr, fw="field_v2")
    singles = [j for j in range(len(fr["events"])) if failed(run(exes, subset(fr, {j})))]
    keep, nruns = ddmin(exes, fr)
    T["s7"] = {
        "events": len(fr["events"]),
        "field_fails": failed(r_fr), "field_rules": sorted({v["rule"] for v in r_fr["viol"]}),
        "field_first_violation": r_fr["viol"][0] if r_fr["viol"] else None,
        "field_v2_fails": failed(r_fr2),
        "single_event_failures": singles,
        "ddmin_kept": [{"file_index": fr["events"][j]["i"], "type": fr["events"][j]["type"],
                        "tick": fr["events"][j]["tick"], "data": fr["events"][j].get("data")} for j in keep],
        "ddmin_size": len(keep), "ddmin_runs": nruns,
        "garbage_record_line": [t.strip() for _, t in r_fr["tx"] if t.startswith("R 4294967295")][:1],
    }
    # RTT log of the field unit = what the firmware printed, RTT Viewer style
    os.makedirs(os.path.join(S, "rtt"), exist_ok=True)
    with open(os.path.join(S, "rtt", "tl40_sn0172_rtt.log"), "w", encoding="utf-8", newline="\n") as f:
        f.write("SEGGER J-Link RTT Viewer V7.94e Logfile\nLogging started @ 2025-05-28 07:00:02\n")
        f.write("------------------------------------------------------------\n")
        for _, t in r_fr["tx"]:
            f.write("00> " + t.rstrip("\r\n") + "\n")
        f.write("------------------------------------------------------------\nLogging stopped @ 2025-05-28 07:26:03\n")
    # s8: tick wrap
    w = L("scen/wrap_49d.json")
    r_w = run(exes, w)
    T["s8"] = {"start_tick": w["start"], "end_tick": w["end"], "tx": tx_text(r_w),
               "rec_lines": [t.strip() for _, t in r_w["tx"] if t.startswith("REC ")],
               "err_lines": [t.strip() for _, t in r_w["tx"] if t.startswith("ERR")],
               "tim2_ticks_around_wrap": [t for t, n in r_w["isr"] if n == "TIM2" and (t < 2**32 + 3000 and t >= 2**32 - 3000)][:8]}
    # s10: v1 files with the stated default (all priorities 0 -> IRQ number)
    T["s10"] = {}
    for fn in sorted(f for f in os.listdir(os.path.join(S, "scen", "v1")) if f.endswith(".json")):
        sc = L("scen/v1/" + fn)
        r = run(exes, sc)
        r_wrong = run(exes, sc, prio=old_p)
        T["s10"][fn[:-5]] = {"tx": tx_text(r), "lines": lines(r), "wake": [t.strip() for _, t in r["tx"] if t.startswith("WAKE")],
                        "differs_if_ioc_applied": tx_text(r) != tx_text(r_wrong)}
    os.makedirs(os.path.join(A, "truth"), exist_ok=True)
    with open(os.path.join(A, "truth", "reference.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(T, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
