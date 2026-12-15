#!/usr/bin/env python3
"""Build every switchsheet fixture (samples/ except samples/opendss/), check-only input (check_inputs/) and truth.

Stdlib only, deterministic: python3 -I gen/build_all.py

samples/opendss/ holds real IEEE PES distribution test feeders as redistributed in the OpenDSS test repository
(dss-extensions/electricdss-tst, BSD-3-Clause style licence in samples/opendss/License.txt); they are committed as
fetched, never generated, and only read here to compute truth for the import session.

The 11 kV networks, schedules, outage register and exercises are synthetic: the Coldharbour / Eastfield / Southmoor
substations, feeders, devices, customer counts and planners are fictional. Truth comes from the small network model
below (graph traversal + the rules as Hamza's notes state them), the same rules the product must implement.
"""
import sys
sys.dont_write_bytecode = True
import json, random, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"


def w(rel, text, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


# ---------------------------------------------------------------- network model
class Net:
    def __init__(self):
        self.sources = {}     # name -> busbar
        self.busbars = {}     # name -> group
        self.devices = {}     # name -> dict(kind, a, b, type, normal)
        self.earths = {}      # name -> node
        self.loads = {}       # name -> (node, customers)

    def text(self, title):
        out = [f"# network {title}", "# kind  name  ends...  attributes"]
        for b, g in self.busbars.items():
            out.append(f"busbar  {b}  group={g}")
        for s, b in self.sources.items():
            out.append(f"source  {s}  busbar={b}")
        for d, v in self.devices.items():
            extra = f" type={v['type']}" if v["kind"] == "switch" else ""
            out.append(f"{v['kind']:7} {d}  {v['a']} {v['b']}  normal={v['normal']}{extra}")
        for e, n in self.earths.items():
            out.append(f"earth   {e}  {n}")
        for l, (n, c) in self.loads.items():
            out.append(f"load    {l}  {n}  customers={c}")
        return "\n".join(out) + "\n"


class State:
    def __init__(self, net):
        self.net = net
        self.closed = {d for d, v in net.devices.items() if v["normal"] == "closed"}
        self.earthed = set()     # earth switch names applied
        self.proved = set()

    def comps(self):
        parent = {}

        def f(x):
            parent.setdefault(x, x)
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def u(a, b):
            parent[f(a)] = f(b)
        for d in self.closed:
            v = self.net.devices[d]
            u(v["a"], v["b"])
        return f

    def analyse(self, group_rule="group"):
        f = self.comps()
        live = {}
        for s, b in self.net.sources.items():
            key = self.net.busbars[b] if group_rule == "group" else s
            live.setdefault(f(b), set()).add(key)
        earthed = {f(self.net.earths[e]) for e in self.earthed}
        return f, live, earthed

    def customers_off(self):
        f, live, _ = self.analyse()
        return sum(c for n, c in self.net.loads.values() if f(n) not in live)

    def step(self, op, ref, group_rule="group"):
        """apply one step; returns list of rule ids hit by this step (checked before applying)."""
        hits = []
        f, live, earthed = self.analyse(group_rule)
        net = self.net
        if op == "close":
            v = net.devices[ref]
            ca, cb = f(v["a"]), f(v["b"])
            if ca != cb:
                if (ca in live and cb in earthed) or (cb in live and ca in earthed):
                    hits.append("CLOSE_ONTO_EARTH")
                if ca in live and cb in live and live[ca] != live[cb]:
                    hits.append("PARALLEL_SOURCES")
            self.closed.add(ref)
        elif op == "open":
            v = net.devices[ref]
            before = self.customers_off()
            self.closed.discard(ref)
            after = self.customers_off()
            if v["kind"] == "switch" and v["type"] == "disconnector" and after > before:
                hits.append("BREAK_LOAD_DISCONNECTOR")
        elif op == "apply_earth":
            n = net.earths[ref]
            if f(n) in live:
                hits.append("EARTH_LIVE")
            self.earthed.add(ref)
        elif op == "remove_earth":
            self.earthed.discard(ref)
        elif op == "prove_dead":
            self.proved.add(ref)
        return hits


def build_coldharbour(extra_sub3=False, scale=None):
    net = Net()
    net.busbars.update({"BB1A": "SUB1-COLDHARBOUR", "BB1B": "SUB1-COLDHARBOUR", "BB2A": "SUB2-EASTFIELD"})
    net.sources.update({"T1": "BB1A", "T2": "BB1B", "T3": "BB2A"})
    net.devices["CB-BS1"] = dict(kind="breaker", a="BB1A", b="BB1B", normal="closed", type="")
    rng = random.Random(22)
    feeders = {1: "BB1A", 2: "BB1B", 3: "BB1A", 4: "BB1B", 5: "BB1A", 6: "BB1B", 7: "BB2A", 8: "BB2A"}
    nseg = 6
    if extra_sub3:
        net.busbars.update({"BB3A": "SUB3-SOUTHMOOR", "BB3B": "SUB3-SOUTHMOOR"})
        net.sources.update({"T4": "BB3A", "T5": "BB3B"})
        net.devices["CB-BS3"] = dict(kind="breaker", a="BB3A", b="BB3B", normal="open", type="")
        feeders.update({9: "BB3A", 10: "BB3B"})
    for k, bb in feeders.items():
        net.devices[f"CB-F{k}"] = dict(kind="breaker", a=bb, b=f"N-F{k}-0", normal="closed", type="")
        for i in range(1, nseg + 1):
            typ = "disconnector" if i == 2 else "load_break"
            name = ("DS" if typ == "disconnector" else "RMU") + f"-F{k}-{i}"
            net.devices[name] = dict(kind="switch", a=f"N-F{k}-{i - 1}", b=f"N-F{k}-{i}", normal="closed", type=typ)
            net.earths[f"ES-F{k}-{i}"] = f"N-F{k}-{i}"
            net.loads[f"L-F{k}-{i}"] = (f"N-F{k}-{i}", rng.randint(40, 320))
    for a, b in ((1, 2), (3, 4), (5, 6), (6, 7), (7, 8)) + (((9, 10),) if extra_sub3 else ()):
        net.devices[f"NOP-{a}{b}" if b < 10 else f"NOP-{a}-{b}"] = dict(kind="switch", a=f"N-F{a}-{nseg}", b=f"N-F{b}-{nseg}",
                                                                       normal="open", type="load_break")
    return net


SCHED_HDR = "# schedule {id}  date={date}  author={author}  purpose={purpose}\n# step  time  action  device  role\n"


def sched_text(sid, date, author, purpose, steps):
    s = SCHED_HDR.format(id=sid, date=date, author=author, purpose=purpose)
    for i, (tm, op, ref, role) in enumerate(steps, 1):
        s += f"{i:<4} {tm}  {op:12} {ref:12} role={role}\n"
    return s


def replay(net, steps, start=None, group_rule="group"):
    st = start or State(net)
    out = []
    for i, (tm, op, ref, role) in enumerate(steps, 1):
        hits = st.step(op, ref, group_rule)
        out.append({"step": i, "time": tm, "op": op, "ref": ref, "hits": hits, "customers_off": st.customers_off()})
    return out, st


def cust_minutes(rep, restore_time):
    def m(t):
        h, mm = t.split(":")
        return int(h) * 60 + int(mm)
    tot = 0
    for a, b in zip(rep, rep[1:] + [{"time": restore_time}]):
        tot += a["customers_off"] * (m(b["time"]) - m(a["time"]))
    return tot


# ---------------------------------------------------------------- OpenDSS minimal reader (truth for s4)
def dss_read(paths):
    elems = []   # (class, name, props)
    cur = None
    for p in paths:
        for raw in Path(p).read_text(errors="replace").splitlines():
            line = raw.split("!")[0].strip()
            if not line:
                continue
            low = line.lower()
            if low.startswith("new "):
                m = re.match(r"(?i)new\s+(?:object=)?(\w+)\.(\S+)\s*(.*)", line)
                cur = [m.group(1).lower(), m.group(2), m.group(3)]
                elems.append(cur)
            elif line.startswith("~") and cur is not None:
                cur[2] += " " + line[1:]
    return elems


def dss_graph(elems):
    def bus(x):
        return x.split(".")[0].lower()
    edges, loads, switches, source = [], [], {}, None
    unmapped = {}
    for cls, name, props in elems:
        pl = props.lower()
        if cls == "circuit":
            m = re.search(r"bus1=(\S+)", pl)
            source = bus(m.group(1)) if m else "sourcebus"
        elif cls == "line":
            b1 = bus(re.search(r"bus1=(\S+)", pl).group(1))
            b2 = bus(re.search(r"bus2=(\S+)", pl).group(1))
            edges.append((name.lower(), b1, b2))
            if re.search(r"switch=(y|yes|true)", pl):
                switches[name.lower()] = (b1, b2)
        elif cls == "transformer":
            bs = re.findall(r"\bbus=(\S+)", pl)
            m = re.search(r"buses=\[([^\]]*)\]", pl)
            if m:
                bs = m.group(1).split()
            bs = [bus(b) for b in bs]
            for b in bs[1:]:
                edges.append((name.lower(), bs[0], b))
            unmapped.setdefault("transformer", 0)
            unmapped["transformer"] += 1
        elif cls == "load":
            loads.append((name.lower(), bus(re.search(r"bus1=(\S+)", pl).group(1))))
        elif cls in ("linecode",):
            pass
        else:
            unmapped[cls] = unmapped.get(cls, 0) + 1
    return source, edges, loads, switches, unmapped


def dss_off(source, edges, loads, open_names):
    adj = {}
    for n, a, b in edges:
        if n in open_names:
            continue
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    seen, stack = {source}, [source]
    while stack:
        x = stack.pop()
        for y in adj.get(x, []):
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return sorted(l for l, b in loads if b not in seen), seen


# ---------------------------------------------------------------- build
def main():
    t = {}
    net = build_coldharbour()
    w("networks/coldharbour_11kv.net", net.text("COLDHARBOUR + EASTFIELD 11 kV (GIS export, tidied by H. Siddiqui)"))
    w("notes/network_format.txt", NET_NOTE)
    w("notes/schedule_format.txt", SCHED_NOTE)
    t["s1"] = {"customers_total": sum(c for n, c in net.loads.values()), "devices": len(net.devices),
               "open_points": sorted(d for d, v in net.devices.items() if v["normal"] == "open"),
               "energised_all": State(net).customers_off() == 0}
    st = State(net)
    st.step("open", "CB-F3")
    t["s1"]["cb_f3_open_off"] = st.customers_off()
    t["s1"]["cb_f3_open_dead_nodes"] = [f"N-F3-{i}" for i in range(0, 7)]
    # ---- s2: clean schedule SCH-A (cable joint on F2 between nodes 3 and 4)
    A = [("08:30", "close", "NOP-12", "control"), ("08:41", "open", "RMU-F2-3", "field"),
         ("08:55", "open", "RMU-F2-5", "field"), ("09:05", "prove_dead", "N-F2-3", "field"),
         ("09:07", "apply_earth", "ES-F2-3", "field"), ("09:12", "prove_dead", "N-F2-4", "field"),
         ("09:14", "apply_earth", "ES-F2-4", "field")]
    w("schedules/2025-06/SS-0611-01_F2_cable_joint.sch", sched_text("SS-0611-01", "2025-06-11", "field planner D. Achterberg", "cable joint F2 N-F2-3/N-F2-4", A))
    ra, _ = replay(net, A)
    t["s2"] = {"schedule": "SS-0611-01", "steps": ra, "final_off": ra[-1]["customers_off"],
               "off_after_step3": ra[2]["customers_off"], "dead_nodes": ["N-F2-3", "N-F2-4"],
               "f2_3_4_customers": net.loads["L-F2-3"][1] + net.loads["L-F2-4"][1]}
    assert ra[-1]["customers_off"] == t["s2"]["f2_3_4_customers"]
    assert all(not s["hits"] for s in ra)
    # ---- s3: schedules with rule breaches
    B = [("10:00", "open", "RMU-F4-3", "field"), ("10:08", "prove_dead", "N-F4-3", "field"), ("10:10", "apply_earth", "ES-F4-2", "field")]
    Cc = [("13:00", "open", "RMU-F1-3", "field"), ("13:06", "open", "RMU-F1-4", "field"), ("13:10", "prove_dead", "N-F1-3", "field"),
          ("13:12", "apply_earth", "ES-F1-3", "field"), ("15:40", "close", "RMU-F1-3", "field"), ("15:45", "remove_earth", "ES-F1-3", "field"),
          ("15:50", "close", "RMU-F1-4", "field")]
    D = [("09:00", "open", "DS-F5-2", "field"), ("09:20", "open", "RMU-F5-6", "field")]
    E = [("11:00", "close", "NOP-67", "control"), ("11:05", "open", "RMU-F6-6", "field")]
    files3 = {"SS-0612-02": ("SS-0612-02_F4_pole_change.sch", B, "pole change F4"),
              "SS-0612-04": ("SS-0612-04_F1_cable_repair.sch", Cc, "cable repair F1"),
              "SS-0613-01": ("SS-0613-01_F5_disconnector.sch", D, "transfer F5 tail"),
              "SS-0613-03": ("SS-0613-03_F6_F7_transfer.sch", E, "load transfer F6 to Eastfield")}
    t["s3"] = {}
    for sid, (fn, steps, purpose) in files3.items():
        w(f"schedules/2025-06/{fn}", sched_text(sid, "2025-06-1" + sid[6], "field planner M. Szabo", purpose, steps))
        rep, _ = replay(net, steps)
        t["s3"][sid] = {"hits": [(s["step"], h) for s in rep for h in s["hits"]], "file": fn}
    w("notes/safety_rules.txt", RULES_NOTE)
    # first group rule (by source transformer) - what a literal reading of "different sources" does on SUB3 (s7)
    # ---- s4: OpenDSS feeders
    od = S / "opendss"
    e13 = dss_read([od / "IEEE13Nodeckt.dss"])
    src, edges, loads, sw, unm = dss_graph(e13)
    off, seen = dss_off(src, edges, loads, {"671692"})
    e123 = dss_read([od / "IEEE123Master.dss", od / "IEEE123Loads.DSS", od / "IEEE123Regulators.DSS"])
    src2, edges2, loads2, sw2, unm2 = dss_graph(e123)
    off2, _ = dss_off(src2, edges2, loads2, {"sw3"})
    e34 = dss_read([od / "ieee34Mod1.dss"])
    src3, edges3, loads3, sw3, unm3 = dss_graph(e34)
    t["s4"] = {"ieee13": {"loads": len(loads), "switches": sorted(sw), "open_671692_off": off, "unmapped": unm,
                          "buses_energised": len(seen)},
               "ieee123": {"loads": len(loads2), "switches": sorted(sw2), "open_sw3_off_count": len(off2), "open_sw3_off": off2, "unmapped": unm2},
               "ieee34": {"loads": len(loads3), "unmapped": unm3}}
    w("notes/opendss_mapping.txt", DSS_NOTE)
    # ---- s6: outage register + two schedules on one day + suggest
    reg = ("date,outage,device,state\n2025-06-14,PO-118,RMU-F5-3,open\n2025-06-14,PO-118,RMU-F5-4,open\n"
           "2025-06-14,PO-118,ES-F5-3,applied\n2025-06-14,PO-118,NOP-56,closed\n")
    w("register/planned_outages_2025-06.csv", reg)
    F_ = [("09:30", "close", "RMU-F5-4", "field"), ("09:40", "open", "RMU-F6-5", "field")]
    w("schedules/2025-06/SS-0614-02_F5_F6_tail.sch", sched_text("SS-0614-02", "2025-06-14", "field planner D. Achterberg", "move F6 tail onto F5", F_))
    st0 = State(net)
    for d, sv in (("RMU-F5-3", "open"), ("RMU-F5-4", "open"), ("NOP-56", "closed")):
        (st0.closed.discard if sv == "open" else st0.closed.add)(d)
    st0.earthed.add("ES-F5-3")
    rf, _ = replay(net, F_, start=st0)
    rf_plain, _ = replay(net, F_)
    G = [("09:00", "open", "RMU-F3-4", "field"), ("09:10", "open", "RMU-F3-5", "field"), ("09:20", "prove_dead", "N-F3-4", "field"),
         ("09:22", "apply_earth", "ES-F3-4", "field")]
    H = [("10:40", "close", "NOP-34", "control"), ("10:45", "close", "RMU-F3-5", "field")]
    w("schedules/2025-06/SS-0621-01_F3_overhead.sch", sched_text("SS-0621-01", "2025-06-21", "field planner M. Szabo", "overhead line work F3", G))
    w("schedules/2025-06/SS-0621-02_F4_F3_backfeed.sch", sched_text("SS-0621-02", "2025-06-21", "field planner D. Achterberg", "backfeed F3 tail from F4", H))
    merged = sorted([(s[0], "G", s) for s in G] + [(s[0], "H", s) for s in H])
    rm, _ = replay(net, [m[2] for m in merged])
    rh_alone, _ = replay(net, H)
    cross = [(merged[s["step"] - 1][1], merged[s["step"] - 1][2][2], h) for s in rm for h in s["hits"]]
    t["s6"] = {"register_hits": [(s["step"], h) for s in rf for h in s["hits"]], "plain_hits": [(s["step"], h) for s in rf_plain for h in s["hits"]],
               "cross_hits": cross, "h_alone_hits": [(s["step"], h) for s in rh_alone for h in s["hits"]],
               "suggest_section": "N-F4-2", "suggest_must": ["RMU-F4-2", "DS-F4-2", "RMU-F4-3", "ES-F4-2", "NOP-34"]}
    # suggest: N-F4-2 is between DS-F4-2 (N-F4-1/N-F4-2) and RMU-F4-3 (N-F4-2/N-F4-3)
    t["s6"]["suggest_section"] = "N-F4-3"
    t["s6"]["suggest_must"] = ["RMU-F4-3", "RMU-F4-4", "ES-F4-3"]
    # ---- s7: SUB3 network (bus section normally open; two transformers, one switchboard)
    net3 = build_coldharbour(extra_sub3=True)
    w("networks/coldharbour_11kv_2025-07.net", net3.text("COLDHARBOUR + EASTFIELD + SOUTHMOOR 11 kV (GIS export 2025-07)"))
    J = [("07:30", "close", "CB-BS3", "control"), ("07:45", "close", "NOP-9-10", "control"), ("07:52", "open", "RMU-F9-6", "field")]
    K = [("08:00", "close", "NOP-67", "control")]
    w("schedules/2025-07/SS-0703-01_SUB3_ring.sch", sched_text("SS-0703-01", "2025-07-03", "field planner M. Szabo", "close Southmoor ring for F9 work", J))
    w("schedules/2025-07/SS-0703-02_interconnector.sch", sched_text("SS-0703-02", "2025-07-03", "field planner D. Achterberg", "interconnect F6/F7", K))
    rj, _ = replay(net3, J)
    rj_src, _ = replay(net3, J, group_rule="source")
    rk, _ = replay(net3, K)
    w("notes/source_identity.txt", SOURCE_NOTE)
    t["s7"] = {"J_hits_group": [(s["step"], h) for s in rj for h in s["hits"]], "J_hits_by_transformer": [(s["step"], h) for s in rj_src for h in s["hits"]],
               "K_hits": [(s["step"], h) for s in rk for h in s["hits"]]}
    assert not t["s7"]["J_hits_group"] and t["s7"]["J_hits_by_transformer"] and t["s7"]["K_hits"]
    # ---- s8: superseded note
    w("notes/adms_generator.txt", ADMS_NOTE)
    # ---- s9: training exercise from SS-0611-01 with a fault; trainee answers
    w("training/EX-01_F2_fault.txt", EXERCISE)
    model = [("14:00", "open", "RMU-F2-3", "control"), ("14:05", "open", "RMU-F2-5", "field"), ("14:08", "close", "CB-F2", "control"),
             ("14:12", "close", "NOP-12", "control"), ("14:20", "prove_dead", "N-F2-3", "field"), ("14:22", "apply_earth", "ES-F2-3", "field")]
    tr1 = [("14:00", "open", "RMU-F2-3", "control"), ("14:30", "open", "RMU-F2-5", "field"), ("14:40", "close", "CB-F2", "control"),
           ("14:50", "close", "NOP-12", "control"), ("15:00", "prove_dead", "N-F2-3", "field"), ("15:02", "apply_earth", "ES-F2-3", "field")]
    tr2 = [("14:00", "open", "RMU-F2-3", "control"), ("14:05", "close", "NOP-12", "control"), ("14:10", "apply_earth", "ES-F2-4", "field")]
    w("training/EX-01_model_answer.sch", sched_text("EX-01-MODEL", "2025-06-11", "senior engineer", "exercise EX-01 model answer", model))
    w("training/answers/EX-01_trainee_A.sch", sched_text("EX-01-A", "2025-06-11", "trainee A", "exercise EX-01", tr1))
    w("training/answers/EX-01_trainee_B.sch", sched_text("EX-01-B", "2025-06-11", "trainee B", "exercise EX-01", tr2))
    # fault: cable fault between N-F2-3 and N-F2-4 trips CB-F2 at 13:52; everyone on F2 off until restored
    def fault_start():
        s = State(net)
        s.closed.discard("CB-F2")
        return s
    out = {}
    for nm, steps in (("model", model), ("A", tr1), ("B", tr2)):
        st = fault_start()
        rep, st = replay(net, [("13:52", "prove_dead", "N-F2-0", "control")] + steps, start=st)
        # restoration of the healthy part: close CB-F2 at the end of the answer (exercise rule) is not part of the answer;
        out[nm] = {"hits": [(s["step"] - 1, h) for s in rep for h in s["hits"]], "cust_min": cust_minutes(rep, "16:00")}
    t["s9"] = out
    # ---- s10: 20k-node network and 30 schedules
    big, scheds, bt = build_big()
    w("networks/region_20k.net", big.text("REGION 11 kV full model (GIS export, 2025-08)"))
    for sid, txt in scheds:
        w(f"schedules/2025-08-week33/{sid}.sch", txt)
    t["s10"] = bt
    # check-only
    w("bad_schedule.sch", "# schedule BAD-1 date=2025-13-40\n1 08:00 close NO-SUCH-DEVICE role=field\n2 xx:yy open\n3 08:10 fly CB-F1 role=?\n\n4\n", base=C)
    w("bad_network.net", "busbar BB1A group=\nsource T9 busbar=NOWHERE\nswitch S1 A A normal=maybe type=?\nload L1 N-X customers=-4\nbreaker\n", base=C)
    w("switchsheet.json", json.dumps(t, indent=1, sort_keys=True) + "\n", base=T)


def build_big():
    rng = random.Random(2008)
    net = Net()
    nsub, fps, nseg = 25, 20, 40
    for s in range(nsub):
        g = f"SUB-{s:02d}"
        net.busbars[f"BB{s:02d}A"] = g
        net.busbars[f"BB{s:02d}B"] = g
        net.sources[f"T{s:02d}A"] = f"BB{s:02d}A"
        net.sources[f"T{s:02d}B"] = f"BB{s:02d}B"
        net.devices[f"CB-BS{s:02d}"] = dict(kind="breaker", a=f"BB{s:02d}A", b=f"BB{s:02d}B", normal="closed", type="")
        for k in range(fps):
            fid = f"{s:02d}{k:02d}"
            bb = f"BB{s:02d}{'A' if k % 2 == 0 else 'B'}"
            net.devices[f"CB-F{fid}"] = dict(kind="breaker", a=bb, b=f"N-{fid}-0", normal="closed", type="")
            for i in range(1, nseg + 1):
                typ = "disconnector" if i % 7 == 3 else "load_break"
                nm = ("DS" if typ == "disconnector" else "RMU") + f"-{fid}-{i}"
                net.devices[nm] = dict(kind="switch", a=f"N-{fid}-{i - 1}", b=f"N-{fid}-{i}", normal="closed", type=typ)
                if i % 4 == 0:
                    net.earths[f"ES-{fid}-{i}"] = f"N-{fid}-{i}"
                net.loads[f"L-{fid}-{i}"] = (f"N-{fid}-{i}", rng.randint(5, 120))
            if k % 2 == 1:
                net.devices[f"NOP-{s:02d}{k - 1:02d}-{fid}"] = dict(kind="switch", a=f"N-{s:02d}{k - 1:02d}-{nseg}", b=f"N-{fid}-{nseg}",
                                                                  normal="open", type="load_break")
        if s > 0:
            net.devices[f"NOP-IC-{s - 1:02d}-{s:02d}"] = dict(kind="switch", a=f"N-{s - 1:02d}19-20", b=f"N-{s:02d}00-20", normal="open", type="load_break")
    scheds, truth = [], {"schedules": {}, "nodes": None}
    nodes = set()
    for d in net.devices.values():
        nodes.update((d["a"], d["b"]))
    truth["nodes"] = len(nodes)
    for j in range(30):
        s = rng.randrange(1, nsub)
        k = rng.randrange(0, fps, 2)
        fid = f"{s:02d}{k:02d}"
        nb = f"{s:02d}{k + 1:02d}"
        i = rng.choice([8, 12, 16, 20, 24, 28, 32])
        kind = j % 6
        steps = [("08:00", "close", f"NOP-{fid}-{nb}", "control"),
                 ("08:10", "open", f"RMU-{fid}-{i}" if i % 7 != 3 else f"DS-{fid}-{i}", "field"),
                 ("08:20", "open", f"RMU-{fid}-{i + 1}" if (i + 1) % 7 != 3 else f"DS-{fid}-{i + 1}", "field"),
                 ("08:30", "prove_dead", f"N-{fid}-{i}", "field"), ("08:32", "apply_earth", f"ES-{fid}-{i}", "field")]
        if kind == 1:      # forgot the second isolation point: earth on a live node
            steps = [steps[0], steps[1], steps[3], steps[4]]
        if kind == 3:      # restoration closes before the earth is off
            steps = steps + [("12:00", "close", steps[1][2], "field"), ("12:05", "remove_earth", f"ES-{fid}-{i}", "field")]
        if kind == 5:      # interconnector between substations
            steps = [("08:00", "close", f"NOP-IC-{s - 1:02d}-{s:02d}", "control")]
        sid = f"SS-W33-{j + 1:02d}"
        scheds.append((sid, sched_text(sid, "2025-08-1" + str(1 + j % 5), "field planner", "week 33", steps)))
        rep, _ = replay(net, steps)
        truth["schedules"][sid] = [(x["step"], h) for x in rep for h in x["hits"]]
    truth["with_hits"] = sorted(k for k, v in truth["schedules"].items() if v)
    truth["clean"] = sorted(k for k, v in truth["schedules"].items() if not v)
    return net, scheds, truth


NET_NOTE = """Network file format (what the GIS export gives us after my tidy-up script) - H. Siddiqui
One element per line, # starts a comment.
  busbar  <name>  group=<switchboard>        busbars in one substation switchboard share a group
  source  <name>  busbar=<busbar>            a primary transformer feeding a busbar
  breaker <name>  <end> <end>  normal=open|closed
  switch  <name>  <end> <end>  normal=open|closed  type=load_break|disconnector
  earth   <name>  <node>                     an earth switch at a node
  load    <name>  <node>  customers=<n>
Nodes are named by the ends; busbars are nodes too. Open points (normal=open) are where feeders meet.
"""
SCHED_NOTE = """Schedule format (field planners write these; one step per line)
  # schedule <id>  date=<yyyy-mm-dd>  author=...  purpose=...
  <n>  <hh:mm>  <action>  <device or node>  role=<control|field>
Actions: open, close (breakers and switches), apply_earth, remove_earth (earth switches), prove_dead (a node).
"""
RULES_NOTE = """Safety rules the desk check must catch (control room standing orders, my wording)
EARTH_LIVE               applying an earth to a node that is still energised
CLOSE_ONTO_EARTH         closing a breaker or switch that would connect a live part to an earthed part
BREAK_LOAD_DISCONNECTOR  opening a disconnector (type=disconnector) that interrupts supply to customers
PARALLEL_SOURCES         closing a device that joins two live parts fed from different sources
Report every hit with the step number and the rule; a schedule with no hits is clean.
"""
DSS_NOTE = """OpenDSS feeders as test networks (H. Siddiqui)
The IEEE test feeders from the OpenDSS test repository (samples/opendss/, licence in License.txt). For our checker:
- the circuit's bus1 is the source; lines (switch=yes or not) connect buses; a Line with switch=yes is a switch
  (load_break), closed unless an Open command says otherwise;
- transformers and regulators connect their windings' buses (we only care about connectivity) - report them;
- loads: one customer per Load element (OpenDSS has no customer counts);
- capacitors, regcontrols, linecodes and anything else are reported as not mapped, with counts;
- strip phase suffixes from bus names (632.1.2.3 -> 632).
"""
SOURCE_NOTE = """What "different sources" means (H. Siddiqui, after SS-0703-01 was flagged)
Southmoor has two primary transformers (T4 on BB3A, T5 on BB3B) on one switchboard; the bus section CB-BS3 is normally
open. Closing it parallels T4 and T5 on their own switchboard, which is routine. Paralleling different sources means
joining live parts fed from different busbar GROUPS (switchboards / substations); transformers on one switchboard are
one source.
"""
ADMS_NOTE = """From the control room manager, 1 August
The new ADMS goes live on Monday with its own switching schedule generator, which works from the live network model and
the local operating notes. From then on all generated schedules come from the ADMS, so planners do not use anything
else to draft them. Desk checks continue as now.
H. Siddiqui: so the suggest feature goes; the checker stays.
"""
EXERCISE = """Exercise EX-01 (from desk-checked schedule SS-0611-01)
Scenario: at 13:52 CB-F2 trips on a cable fault between N-F2-3 and N-F2-4. All F2 customers are off.
Task: write the switching schedule that isolates and earths the faulted section and restores everyone else as fast as
possible. Scoring: every safety rule hit is a fault; customer minutes lost count from 13:52 to each step's time, using
the customers off after each step, until 16:00.
"""


if __name__ == "__main__":
    main()
