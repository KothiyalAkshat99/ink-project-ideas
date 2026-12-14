#!/usr/bin/env python3
"""Generate every flamediff asset (stdlib only, deterministic). Hand-written 2026-12-14 (next50 carding pass, w3).

Five firmware builds of a robot vacuum's main MCU as ELF32 ARM files with DWARF 4 (gen/fwmodel.py), sample dumps
in the firmware's v1 and v2 formats, a phase log, field-return ring snapshots, Chen Yu's notes, and
truth/flamediff.json computed from the sampler's own frames (never by symbolizing). The truth was cross-checked
against GNU addr2line during carding.
--big also writes the factory soak dump (10 M samples, v1, about 270 MB) and the weekend soak (v2, about 2 GB),
both built from repeated chunks so their truth is exact.
Usage: python3 -I gen/build_all.py [--big]
"""
import collections, json, random, struct, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fwmodel as M  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
EPOCH0 = 1763402400000          # 2025-11-17T18:00:00Z = 02:00 on 18 Nov in Shenzhen


def put(rel, data, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    (p.write_bytes if isinstance(data, bytes) else lambda d: p.write_text(d, encoding="utf-8"))(data)


# ------------------------------------------------------------------------------------------- dump encoders
def v1_header(bid, n_tasks_names, board="A", ring=None, hz=1000, epoch=EPOCH0):
    names = b"".join(n.encode().ljust(8, b"\0") for n in n_tasks_names)
    hl = 52 + len(names)
    flags = 1 if ring else 0
    oldest, nxt = ring if ring else (0, 0)
    return struct.pack("<4sHH20sIQBBBBII", b"VPRF", 1, hl, bid, hz, epoch, ord(board), flags, len(n_tasks_names), 0,
                       oldest, nxt) + names


def v1_record(tick, task, pc, rets, alias=False):
    off = M.FLASH if alias else 0
    return struct.pack("<IBBI", tick, task, len(rets), pc - off) + b"".join(struct.pack("<I", r - off) for r in rets)


def uleb(v):
    return M.uleb(v)


def v2_header(bid, names, board="A", hz=1000, epoch=EPOCH0):
    tn = b"".join(bytes([len(n)]) + n.encode() for n in names)
    hl = 48 + len(tn)
    return struct.pack("<4sHH20sIQBBBBI", b"VPRF", 2, hl, bid, hz, epoch, ord(board), 0, len(names), 0, M.FLASH) + tn


class V2Enc:
    def __init__(self):
        self.prev = {}
        self.last_tick = 0

    def sample(self, tick, task, pc, rets):
        rets = [r & ~1 for r in rets]
        p = self.prev.get(task, [])
        reuse = 0
        while reuse < min(len(p), len(rets)) and p[len(p) - 1 - reuse] == rets[len(rets) - 1 - reuse]:
            reuse += 1
        new = rets[:len(rets) - reuse]
        self.prev[task] = rets
        d = tick - self.last_tick
        self.last_tick = tick
        return (b"\x01" + uleb(d) + bytes([task]) + uleb((pc - M.FLASH) >> 1) + bytes([reuse, len(new)]) +
                b"".join(uleb((r - M.FLASH) >> 1) for r in new))

    def marker(self, tick, name):
        d = tick - self.last_tick
        self.last_tick = tick
        return b"\x02" + uleb(d) + bytes([len(name)]) + name.encode()

    def overflow(self, tick, lost):
        d = tick - self.last_tick
        self.last_tick = tick
        return b"\x03" + uleb(d) + uleb(lost)


# ------------------------------------------------------------------------------------------- truth helpers
def stack_str(task, frames, inline=True):
    return ";".join([task] + [n + ("[inlined]" if i else "") for n, i, _ in frames if inline or not i])


class Agg:
    def __init__(self):
        self.n = 0
        self.fold = collections.Counter()
        self.fold_isr = collections.Counter()
        self.fold_noinl = collections.Counter()
        self.self_ = collections.Counter()
        self.total = collections.Counter()
        self.line_self = collections.Counter()
        self.fn_lines = collections.defaultdict(collections.Counter)
        self.addrs = set()

    def add(self, task, pc, rets, frames, leaf, mult=1):
        self.n += mult
        st = stack_str(task, frames)
        self.fold[st] += mult
        self.fold_isr["isr;[ISR]" if task == "isr" else st] += mult
        self.fold_noinl[stack_str(task, frames, False)] += mult
        self.self_[frames[-1][0]] += mult
        for f in {n for n, _, _ in frames}:
            self.total[f] += mult
        self.line_self["%s:%d" % leaf] += mult
        seen = set()
        for n, _, ln in frames:
            if n not in seen:
                self.fn_lines[n][ln] += mult
                seen.add(n)
        self.addrs.add(pc)
        for r in rets:
            self.addrs.add((r & ~1) - 1)

    def merge(self, o, mult):
        self.n += o.n * mult
        for a, b in ((self.fold, o.fold), (self.fold_isr, o.fold_isr), (self.fold_noinl, o.fold_noinl), (self.self_, o.self_),
                     (self.total, o.total), (self.line_self, o.line_self)):
            for k, v in b.items():
                a[k] += v * mult
        for f, c in o.fn_lines.items():
            for k, v in c.items():
                self.fn_lines[f][k] += v * mult
        self.addrs |= o.addrs


def pct(x, n):
    return round(100.0 * x / n, 2)


def top_rows(ag, n=None):
    rows = sorted(ag.self_.items(), key=lambda kv: (-kv[1], kv[0]))
    return [{"function": f, "self": c, "self_pct": pct(c, ag.n), "total": ag.total[f], "total_pct": pct(ag.total[f], ag.n)}
            for f, c in rows[:n]]


def line_rows(ag, n):
    return [{"line": k, "self": c, "self_pct": pct(c, ag.n)} for k, c in sorted(ag.line_self.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]


def diff_rows(a, b):
    fs = set(a.self_) | set(b.self_)
    rows = [{"function": f, "base_self_pct": pct(a.self_[f], a.n), "new_self_pct": pct(b.self_[f], b.n)} for f in fs]
    for r in rows:
        r["delta"] = round(r["new_self_pct"] - r["base_self_pct"], 2)
    return sorted(rows, key=lambda r: (-r["delta"], r["function"]))


def fold_list(c):
    return ["%s %d" % (k, v) for k, v in sorted(c.items())]


# ------------------------------------------------------------------------------------------- dump makers
def make_v1(b, bid, seed, n, task_w=None, emerg=1.0, phases=None, board="A", tick0=1000, keep=False):
    """phases: list of (start_tick, name, task_w)."""
    s = M.Sampler(b, seed, task_w=task_w, emerg=emerg)
    ag = Agg()
    per_phase = collections.defaultdict(Agg)
    recs, smp = [], []
    tick = tick0
    for i in range(n):
        tick += 1 if s.r.random() > 0.002 else s.r.randint(2, 40)
        tw = None
        ph = "boot"
        if phases:
            for st, nm, w in phases:
                if tick >= st:
                    ph, tw = nm, w
        task, pc, rets, frames, leaf = s.sample(tw)
        tid = 255 if task == "isr" else M.TASKS.index(task)
        recs.append(v1_record(tick, tid, pc, rets, alias=(board == "C")))
        ag.add(task, pc, rets, frames, leaf)
        per_phase[ph].add(task, pc, rets, frames, leaf)
        if keep:
            smp.append((task, pc, rets, frames, leaf))
    if keep:
        return None, ag, per_phase, recs, smp
    return v1_header(bid, M.TASKS, board) + b"".join(recs), ag, per_phase, recs


def main(big):
    truth = {}
    B, BID = {}, {}
    for v in ("1.4.2", "1.5.0", "1.6.0", "2.0.0", "2.0.1"):
        B[v] = M.Build(v)
        (S / "elf").mkdir(parents=True, exist_ok=True)
        BID[v] = M.write_elf(B[v], S / "elf" / f"vac_main_{v}.elf")
    truth["build_ids"] = {v: x.hex() for v, x in BID.items()}

    # s1: the stall test on 1.4.2
    data, ag, _, _ = make_v1(B["1.4.2"], BID["1.4.2"], "s1", 40000, emerg=12.0)
    put("dumps/stall_test_1.4.2.vprf", data)
    truth["s1"] = {"samples": ag.n, "folded": fold_list(ag.fold), "top": top_rows(ag, 12),
                   "emergency_stop_stacks": [k for k in fold_list(ag.fold) if "motor_emergency_stop" in k]}
    A1 = ag
    # s2: nav soak 1.4.2 vs 1.5.0, lines, ISR folding
    nav_w = {"motor": 18, "lidar": 18, "nav": 30, "slam": 18, "ui": 4, "idle": 12}
    d1, a142, _, _ = make_v1(B["1.4.2"], BID["1.4.2"], "s2a", 50000, task_w=nav_w)
    d2, a150, _, _ = make_v1(B["1.5.0"], BID["1.5.0"], "s2b", 50000, task_w=nav_w)
    put("dumps/nav_soak_1.4.2.vprf", d1)
    put("dumps/nav_soak_1.5.0.vprf", d2)
    truth["s2"] = {"diff": diff_rows(a142, a150), "lines_1.5.0": line_rows(a150, 15), "fold_isr_1.5.0": fold_list(a150.fold_isr),
                   "folded_1.5.0": fold_list(a150.fold), "samples": [a142.n, a150.n]}
    # s4: phases on 1.5.0, phase log in Shenzhen local time
    plan = [(0, "undock", {"motor": 40, "lidar": 15, "nav": 20, "slam": 10, "ui": 10, "idle": 5}),
            (9000, "edge_clean", {"motor": 25, "lidar": 25, "nav": 25, "slam": 15, "ui": 2, "idle": 8}),
            (24000, "carpet_boost", {"motor": 55, "lidar": 12, "nav": 15, "slam": 10, "ui": 2, "idle": 6}),
            (38000, "zigzag", {"motor": 20, "lidar": 20, "nav": 30, "slam": 20, "ui": 2, "idle": 8}),
            (52000, "return_dock", {"motor": 30, "lidar": 20, "nav": 30, "slam": 8, "ui": 6, "idle": 6})]
    tick0 = 5000
    phases = [(tick0 + 700 + st, nm, w) for st, nm, w in plan]
    d4, a4, pp, _ = make_v1(B["1.5.0"], BID["1.5.0"], "s4", 60000, phases=phases, tick0=tick0)
    put("dumps/carpet_run_1.5.0.vprf", d4)
    import datetime as dt
    log = ["# phase log from the main board (Linux side), Shenzhen local time (UTC+8)"]
    for st, nm, _ in phases:
        t = dt.datetime.fromtimestamp((EPOCH0 + st) / 1000, dt.timezone(dt.timedelta(hours=8)))
        log.append(t.strftime("%Y-%m-%d %H:%M:%S.") + "%03d phase=%s" % (t.microsecond // 1000, nm))
    put("dumps/carpet_run_1.5.0.phases.log", "\n".join(log) + "\n")
    truth["s4"] = {ph: top_rows(pp[ph], 5) for ph in pp}
    truth["s4_samples"] = {ph: pp[ph].n for ph in pp}
    # s5: release 1.6.0 with inlining
    d5, a160, _, _ = make_v1(B["1.6.0"], BID["1.6.0"], "s5", 60000, task_w=nav_w)
    put("dumps/release_1.6.0.vprf", d5)
    truth["s5"] = {"folded": fold_list(a160.fold), "folded_noinline": fold_list(a160.fold_noinl),
                   "lines": {f: sorted(a160.fn_lines[f].items()) for f in ("lidar_scan_filter", "pid_step", "grid_astar",
                                                                            "lidar_parse_frame", "vec2_norm", "motor_control_step")},
                   "diff_1.5.0_1.6.0": diff_rows(a150, a160), "top": top_rows(a160, 15)}
    # s6: field returns (ring snapshots), rev C alias, a torn record, an unknown build
    truth["s6"] = {}
    for name, v, seed, n, board, torn, bid in (("unit_0412_revA.vprf", "1.6.0", "r1", 9000, "A", False, None),
                                               ("unit_0533_revC.vprf", "1.6.0", "r2", 9000, "C", False, None),
                                               ("unit_0610_revC.vprf", "1.6.0", "r3", 9000, "C", True, None),
                                               ("unit_0702_revB.vprf", "1.6.0", "r4", 3000, "B", False, bytes.fromhex("5eedc0de" * 5))):
        _, _, _, recs, smp = make_v1(B[v], BID[v], seed, n, board=board, keep=True)
        R = 65536
        stream = b"".join(recs)
        starts, o = [], 0
        for r in recs:
            starts.append(o)
            o += len(r)
        lim = len(stream) - (6 if torn else 0)       # torn: the snapshot caught the last record half-written
        ring = bytearray(R)
        for i in range(max(0, lim - R), lim):
            ring[i % R] = stream[i]
        first = next(i for i, s0 in enumerate(starts) if s0 >= lim - R)
        hdr = v1_header(bid or BID[v], M.TASKS, board, ring=(starts[first] % R, lim % R))
        put("rma/" + name, hdr + bytes(ring))
        if bid:
            truth["s6"][name] = {"refuse": True, "build_id": bid.hex()}
            continue
        agk = Agg()
        for x in smp[first:(n - 1 if torn else n)]:
            agk.add(*x)
        truth["s6"][name] = {"records": agk.n, "torn": 1 if torn else 0, "folded": fold_list(agk.fold), "board": board,
                             "wrapped": first > 0}
    # s7: v2 dump from 2.0.0 with phase markers and an overflow
    def make_v2(v, seed, n, markers=(), overflow_at=None, task_w=None):
        s = M.Sampler(B[v], seed, task_w=task_w)
        enc = V2Enc()
        out = [v2_header(BID[v], M.TASKS)]
        ag = Agg()
        per = collections.defaultdict(Agg)
        tick = 1000
        ph = "boot"
        mk = list(markers)
        lost = 0
        for i in range(n):
            tick += 1
            while mk and mk[0][0] <= i:
                out.append(enc.marker(tick, mk[0][1]))
                ph = mk[0][1]
                mk.pop(0)
            if overflow_at is not None and i == overflow_at:
                out.append(enc.overflow(tick, 417))
                lost += 417
                tick += 417
            task, pc, rets, frames, leaf = s.sample(task_w)
            tid = 255 if task == "isr" else M.TASKS.index(task)
            out.append(enc.sample(tick, tid, pc, rets))
            ag.add(task, pc, rets, frames, leaf)
            per[ph].add(task, pc, rets, frames, leaf)
        return b"".join(out), ag, per, lost
    d7, a200, per7, lost7 = make_v2("2.0.0", "s7", 60000, markers=[(500, "undock"), (12000, "edge_clean"), (30000, "zigzag"),
                                                                    (51000, "return_dock")], overflow_at=33333)
    put("dumps/release_2.0.0.vprf", d7)
    truth["s7"] = {"folded": fold_list(a200.fold), "lost": lost7, "samples": a200.n,
                   "phases": {ph: top_rows(per7[ph], 5) for ph in per7}, "phase_samples": {ph: per7[ph].n for ph in per7}}
    # s10: symbol store and field dumps from several builds
    store = {"1.4.2": "old/vac_main_rc3.elf", "1.5.0": "vac_main_1.5.0_final.elf", "1.6.0": "release/vac_main.elf",
             "2.0.0": "release/2.0/vac_main.elf", "2.0.1": "hotfix_2.0.1/vac_main.elf"}
    for v, rel in store.items():
        put("store/" + rel, (S / "elf" / f"vac_main_{v}.elf").read_bytes())
    truth["s10"] = {}
    for name, v, fmt, seed in (("dock_17_v1.vprf", "1.6.0", 1, "f1"), ("dock_22_v2.vprf", "2.0.1", 2, "f2"),
                               ("dock_31_v2.vprf", "2.0.0", 2, "f3"), ("dock_40_v1.vprf", "1.5.0", 1, "f4")):
        if fmt == 1:
            d, ag, _, _ = make_v1(B[v], BID[v], seed, 12000)
        else:
            d, ag, _, _ = make_v2(v, seed, 12000)
        put("field/" + name, d)
        truth["s10"][name] = {"build": v, "folded": fold_list(ag.fold)}
    # s3 / s9 big dumps: truth always, files with --big
    truth["s3"] = big_v1(B["1.5.0"], BID["1.5.0"], big)
    truth["s9"] = big_v2(B["2.0.0"], BID["2.0.0"], big)
    # hostile inputs (never staged)
    put("garbage.vprf", b"VPRF" + struct.pack("<HH", 1, 9999) + bytes(40), base=C)
    put("depth_overflow.vprf", v1_header(BID["1.4.2"], M.TASKS) + struct.pack("<IBBI", 5, 0, 200, M.TEXT0) + bytes(12), base=C)
    put("future_v3.vprf", b"VPRF" + struct.pack("<HH", 3, 48) + bytes(40), base=C)
    write_notes()
    T.mkdir(parents=True, exist_ok=True)
    (T / "flamediff.json").write_text(json.dumps(truth, indent=1) + "\n")
    print("s1", A1.n, len(truth["s1"]["folded"]), "s2 diff top", truth["s2"]["diff"][:3], "s5 stacks", len(truth["s5"]["folded"]),
          "s3", {k: v for k, v in truth["s3"].items() if k != "folded"}, "s9", {k: v for k, v in truth["s9"].items() if k != "folded"})


def chunks_v1(b, bid, k, n):
    out = []
    for c in range(k):
        s = M.Sampler(b, "soak-%d" % c, task_w={"motor": 22, "lidar": 20, "nav": 26, "slam": 18, "ui": 4, "idle": 10})
        ag = Agg()
        recs = []
        for i in range(n):
            task, pc, rets, frames, leaf = s.sample()
            tid = 255 if task == "isr" else M.TASKS.index(task)
            recs.append(v1_record(0, tid, pc, rets)[4:])
            ag.add(task, pc, rets, frames, leaf)
        out.append((recs, ag))
    return out


def big_v1(b, bid, big, K=5, N=200000, REPS=50):
    ch = chunks_v1(b, bid, K, N)
    order = [random.Random(31).randrange(K) for _ in range(REPS)]
    ag = Agg()
    for c in range(K):
        ag.merge(ch[c][1], order.count(c))
    if big:
        p = S / "soak" / "factory_soak_1.5.0.vprf"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "wb") as f:
            f.write(v1_header(bid, M.TASKS))
            tick = 1000
            for c in order:
                buf = []
                for r in ch[c][0]:
                    tick += 1
                    buf.append(struct.pack("<I", tick) + r)
                f.write(b"".join(buf))
    return {"samples": ag.n, "distinct_addresses": len(ag.addrs), "folded": fold_list(ag.fold),
            "top": top_rows(ag, 15), "file": "soak/factory_soak_1.5.0.vprf"}


def big_v2(b, bid, big, K=6, N=150000, TARGET=2 * 1024 ** 3):
    chunks = []
    for c in range(K):
        s = M.Sampler(b, "weekend-%d" % c)
        enc = V2Enc()
        enc.last_tick = 0
        ag = Agg()
        out = []
        for i in range(N):
            task, pc, rets, frames, leaf = s.sample()
            tid = 255 if task == "isr" else M.TASKS.index(task)
            out.append(enc.sample(enc.last_tick + 1, tid, pc, rets))     # one sample per ms
            ag.add(task, pc, rets, frames, leaf)
        chunks.append((b"".join(out), ag))
    hdr = v2_header(bid, M.TASKS)
    r = random.Random(77)
    order, size = [], len(hdr)
    while True:
        c = r.randrange(K)
        if size + len(chunks[c][0]) > TARGET:
            break
        order.append(c)
        size += len(chunks[c][0])
    ag = Agg()
    for c in range(K):
        ag.merge(chunks[c][1], order.count(c))
    if big:
        p = S / "soak" / "weekend_soak_2.0.0.vprf"
        with open(p, "wb") as f:
            f.write(hdr)
            for c in order:
                f.write(chunks[c][0])
    return {"samples": ag.n, "bytes": size, "chunks": len(order), "folded": fold_list(ag.fold), "top": top_rows(ag, 15),
            "file": "soak/weekend_soak_2.0.0.vprf"}


def write_notes():
    from notes import NOTES
    for k, v in NOTES.items():
        put("notes/" + k, v)


if __name__ == "__main__":
    main("--big" in sys.argv)
