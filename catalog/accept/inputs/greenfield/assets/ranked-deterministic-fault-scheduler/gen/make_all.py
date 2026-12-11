#!/usr/bin/env python3
"""powercut asset generator (seeded, stdlib only). Run from the assets folder: python3 -I gen/make_all.py
Writes Ana's bench/ folder (flash notes, fixtures, the logger's record store as shipped in firmware 1.4, cut
schedules, a Logic 2 capture of a bench power cut, the 200-record field workload, the GC timing schedule, a field
unit's long failing trace, old v1 fixtures, the CI job note) and truth/ from a Python model of the same flash rules
and of the store (as shipped and with the write-position fix)."""
import json, os, random, shutil, struct, zlib, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "bench")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 20251003
FLASH = 65536
PAGE, SECTOR = 256, 4096
LOG_END = 0x8000
MAXP = 64
T_ERASE = 45000


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def wj(path, obj):
    w(path, json.dumps(obj, indent=1) + "\n")


def t_prog(n):
    return 100 + 2 * n


class Cut(Exception):
    pass


class Flash:
    def __init__(self):
        self.m = bytearray(b"\xff" * FLASH)
        self.ops = []          # (addr, data) per program op
        self.cut = None        # (op index, bytes) -> raise Cut
        self.t = 0

    def program(self, addr, data):
        k = len(self.ops)
        n = len(data)
        if self.cut is not None and self.cut[0] == k:
            n = self.cut[1]
        page = addr & ~0xFF
        for i in range(n):
            a = page | ((addr + i) & 0xFF)
            self.m[a] &= data[i]
        self.ops.append((addr, bytes(data)))
        self.t += t_prog(len(data))
        if self.cut is not None and self.cut[0] == k:
            raise Cut()

    def erase(self, addr):
        b = addr & ~(SECTOR - 1)
        self.m[b:b + SECTOR] = b"\xff" * SECTOR

    def read(self, addr, n):
        return bytes(self.m[addr:addr + n])


def rec_size(n):
    return (12 + n + 3) & ~3


def rec_crc(hdr, payload):
    return zlib.crc32(bytes(hdr[0:1]) + bytes(hdr[2:8]) + payload) & 0xFFFFFFFF


class Store:
    def __init__(self, fl, fixed):
        self.f, self.fixed, self.wp, self.seq = fl, fixed, 0, 0

    def mount(self):
        out = []
        p, m = 0, self.f.m
        self.seq = 0
        if not self.fixed:
            while p + 12 <= LOG_END:
                h = m[p:p + 8]
                if h[0] != 0xA5:
                    break
                n = h[2] | (h[3] << 8)
                if n > MAXP or p + rec_size(n) > LOG_END or h[1] != 0x5A:
                    break
                body = bytes(m[p + 8:p + 12 + n])
                if struct.unpack("<I", body[n:])[0] != rec_crc(h, body[:n]):
                    break
                sq = struct.unpack("<I", bytes(h[4:8]))[0]
                out.append((sq, body[:n]))
                self.seq = sq + 1
                p += rec_size(n)
        else:
            while p + 4 <= LOG_END:
                h = m[p:p + 8]
                if h[0:4] == b"\xff\xff\xff\xff":
                    break
                n = h[2] | (h[3] << 8)
                if h[0] == 0xA5 and h[3] == 0 and n <= MAXP and p + rec_size(n) <= LOG_END:
                    body = bytes(m[p + 8:p + 12 + n])
                    if h[1] == 0x5A and struct.unpack("<I", body[n:])[0] == rec_crc(h, body[:n]):
                        sq = struct.unpack("<I", bytes(h[4:8]))[0]
                        out.append((sq, body[:n]))
                        self.seq = sq + 1
                    p += rec_size(n)
                else:
                    p = (p | 0xFF) + 1
        self.wp = p
        return out

    def _split(self, addr, data):
        while data:
            room = PAGE - (addr % PAGE)
            n = min(len(data), room)
            self.f.program(addr, data[:n])
            addr += n
            data = data[n:]

    def append(self, payload):
        n = len(payload)
        if self.wp + rec_size(n) > LOG_END:
            return False
        hdr = bytes([0xA5, 0xFF, n & 0xFF, n >> 8]) + struct.pack("<I", self.seq)
        crc = rec_crc(hdr, payload)
        self._split(self.wp, hdr)
        self._split(self.wp + 8, payload + struct.pack("<I", crc))
        self.f.program(self.wp + 1, b"\x5a")
        self.wp += rec_size(n)
        self.seq += 1
        return True


def sha(b):
    return hashlib.sha256(bytes(b)).hexdigest()


def run_records(recs, fixed, cut=None):
    """fresh flash, mount, append recs; returns (flash, store, acked index list, cut record index or None)"""
    fl = Flash()
    fl.cut = cut
    st = Store(fl, fixed)
    st.mount()
    acked, inflight = [], None
    for i, r in enumerate(recs):
        try:
            st.append(r)
            acked.append(i)
        except Cut:
            inflight = i
            break
    return fl, st, acked, inflight


def op_records(recs):
    """op list of an uninterrupted run with the record index of each op"""
    fl = Flash()
    st = Store(fl, True)
    st.mount()
    owner = []
    for i, r in enumerate(recs):
        k0 = len(fl.ops)
        st.append(r)
        owner += [i] * (len(fl.ops) - k0)
    return fl.ops, owner


def sweep(recs, fixed):
    ops, owner = op_records(recs)
    base = bytearray(b"\xff" * FLASH)
    fails, total = [], 0
    for k, (addr, data) in enumerate(ops):
        r = owner[k]
        for s in range(len(data)):
            total += 1
            fl = Flash()
            fl.m[:] = base
            page = addr & ~0xFF
            for i in range(s):
                fl.m[page | ((addr + i) & 0xFF)] &= data[i]
            st = Store(fl, fixed)
            st.mount()
            acked = list(range(r))
            for j in range(r + 1, len(recs)):
                if st.append(recs[j]):
                    acked.append(j)
            got = [p for _, p in Store(fl, fixed).mount()]
            if got != [recs[j] for j in acked]:
                lost = [j for j in acked if recs[j] not in got]
                fails.append((k, s, r, len(got)))
        for i in range(len(data)):
            base[(addr & ~0xFF) | ((addr + i) & 0xFF)] &= data[i]
    return ops, total, fails


def run_schedule(events, fixed):
    """events: append/cut/reboot. Returns (ok, acked payloads, recovered payloads)"""
    fl = Flash()
    st = Store(fl, fixed)
    st.mount()
    acked, pend = [], None
    for ev in events:
        if ev["ev"] == "cut":
            pend = ev["bytes"]
        elif ev["ev"] == "reboot":
            st = Store(fl, fixed); st.mount()
        else:
            p = bytes.fromhex(ev["payload"])
            if pend is None:
                if st.append(p):
                    acked.append(p)
            else:
                # power lost after `pend` bytes of this append
                k0 = len(fl.ops)
                trial = Flash(); trial.m[:] = fl.m
                ts = Store(trial, fixed); ts.wp, ts.seq = st.wp, st.seq
                ts.append(p)
                left = pend
                for (a, d) in trial.ops:
                    if left <= 0:
                        break
                    n = min(left, len(d))
                    for i in range(n):
                        fl.m[(a & ~0xFF) | ((a + i) & 0xFF)] &= d[i]
                    left -= n
                pend = None
                st = Store(fl, fixed); st.mount()
    got = [p for _, p in Store(fl, fixed).mount()]
    return got == acked, acked, got


def ddmin(events, fails):
    n = 2
    cur = list(events)
    while len(cur) >= 2:
        size = len(cur) // n
        chunks = [cur[i:i + size] for i in range(0, len(cur), size)]
        reduced = False
        for i in range(len(chunks)):
            comp = [e for j, c in enumerate(chunks) if j != i for e in c]
            if fails(comp):
                cur, n, reduced = comp, max(n - 1, 2), True
                break
        if not reduced:
            if n >= len(cur):
                break
            n = min(len(cur), 2 * n)
    return cur


def append_bytes(payload):
    """bytes programmed by one append (header + payload + crc + commit)"""
    return 8 + len(payload) + 4 + 1


def gc_sim(sched, background):
    dur, per, cap, plen, sus = sched["duration_us"], sched["sensor_period_us"], sched["fifo_slots"], sched["payload_len"], sched["suspend_us"]
    erases = sorted((e["at_us"], e["sector"]) for e in sched["erases"])
    fl = Flash()
    st = Store(fl, True)
    st.mount()
    fifo, drops, lat, done, suspends = [], 0, [], {}, 0
    busy_until = 0
    pending = []          # erase requests not started
    er = None             # [sector, remaining]
    t = 0
    n_samp = 0
    ei = 0
    while True:
        if t % per == 0 and t < dur:
            if len(fifo) >= cap:
                drops += 1
            else:
                fifo.append(t)
            n_samp += 1
        while ei < len(erases) and erases[ei][0] == t:
            pending.append(erases[ei][1]); ei += 1
        if er is not None and background and fifo and busy_until <= t and not er[2]:
            # suspend the running erase
            busy_until = t + sus
            suspends += 1
            er[2] = True
        if busy_until <= t:
            if er is not None and not background:
                done[er[0]] = t; er = None
            if er is not None and background and er[1] == 0:
                done[er[0]] = t; er = None
            if fifo and (er is None or background):
                ts = fifo.pop(0)
                t0 = fl.t
                st.append(struct.pack("<IIII", ts, n_samp, 0x5EA50000 | (ts // per & 0xFFFF), plen))
                busy_until = t + (fl.t - t0)
                lat.append((busy_until - ts, ts))
            elif er is None and pending:
                sec = pending.pop(0)
                fl.erase(sec * SECTOR)
                if background:
                    er = [sec, T_ERASE, False]
                else:
                    er = [sec, None, False]; busy_until = t + T_ERASE
            elif er is not None and background:
                er[2] = False
        if er is not None and background and busy_until <= t and not er[2]:
            er[1] -= 1
            if er[1] == 0:
                done[er[0]] = t + 1; er = None
        t += 1
        if t >= dur and not fifo and er is None and not pending and busy_until <= t:
            break
    return {"drops": drops, "max_latency_us": max(l for l, _ in lat), "records": len(lat), "suspends": suspends,
            "erase_done_us": {str(k): v for k, v in sorted(done.items())}}


def main():
    rng = random.Random(SEED)
    truth = {}
    # firmware sources as shipped
    for f in ("bsp_flash.h", "logstore.h", "logstore.c", "FORMAT.md"):
        os.makedirs(os.path.join(S, "store"), exist_ok=True)
        shutil.copyfile(os.path.join(HERE, "fw14", f), os.path.join(S, "store", f))
        os.makedirs(os.path.join(S, "field", "fw-1.4"), exist_ok=True)
        shutil.copyfile(os.path.join(HERE, "fw14", f), os.path.join(S, "field", "fw-1.4", f))
    w(os.path.join(S, "docs", "flash_notes.md"), """\
# W25Q128JV behaviour the simulator needs (my summary, Ana, Oct 2025)

Not the datasheet: what our logger relies on, plus the timing numbers we agreed to use on the bench.

- 16 MB chip, but the simulator only needs the first 64 KB: 16 sectors of 4 KB, pages of 256 bytes.
- Erased state is 0xFF. Program can only turn 1 bits into 0: programming a byte stores (old AND new).
- Page program writes 1..256 bytes inside one page. If the data runs past the end of the page the address wraps
  to the start of the same page (it does not continue into the next page).
- Sector erase (4 KB, command 0x20) sets the whole sector to 0xFF.
- Timing we use (one virtual clock in microseconds, integer): page program of n bytes takes 100 + 2n us; sector
  erase takes 45000 us; reads take no time. An operation that is issued while the chip is busy waits until the chip
  is idle, then starts. (Datasheet: page program 0.4 ms typical / 3 ms max, sector erase 45 ms typical / 400 ms max.)
- Power loss during a page program: the bytes are programmed in order at a constant rate over the program time;
  a loss x us after CS goes high leaves floor(n * x / (100 + 2n)) bytes programmed. Erase is not interrupted in our
  tests.
- A cut point is (operation, bytes already programmed), bytes from 0 to n-1. Losing power right after an operation
  finished is the next operation's 0. Operations are counted from 0 over the program operations of a run (reads
  and the initial chip erase do not count).
- After a cut: power comes back, the firmware mounts the log (logstore_mount), the record that was being written is
  not acknowledged and the logger carries on with the next sample.
""")
    # s1 fixture
    fx1 = {"name": "fixture1", "seed": 1, "ops": [
        {"op": "program", "at_us": 0, "addr": 4096, "data": "deadbeef"},
        {"op": "program", "at_us": 0, "addr": 256, "data": "5a5a5a5a"},
        {"op": "program", "at_us": 150, "addr": 257, "data": "3c"},
        {"op": "program", "at_us": 1000, "addr": 508, "data": "0102030405060708"},
        {"op": "erase", "at_us": 1200, "addr": 4096}]}
    wj(os.path.join(S, "fixtures", "fixture1.json"), fx1)

    def run_fixture(fx):
        fl = Flash()
        busy = 0
        log = []
        for o in fx["ops"]:
            start = max(o["at_us"], busy)
            if o["op"] == "program":
                d = bytes.fromhex(o["data"])
                fl.program(o["addr"], d)
                busy = start + t_prog(len(d))
            elif o["op"] == "erase":
                fl.erase(o["addr"]); busy = start + T_ERASE
            log.append((start, busy))
        return fl, log
    fl, log = run_fixture(fx1)
    truth["s1"] = {"end_us": log[-1][1], "starts": [s for s, _ in log], "bytes_0100": fl.read(256, 4).hex(),
                   "bytes_01fc": fl.read(508, 4).hex(), "sector1_erased": fl.read(4096, 4).hex(), "image_sha256": sha(fl.m)}
    # s2 demo workload
    def payloads(n, lo, hi, r):
        return [bytes(r.randrange(256) for _ in range(r.randint(lo, hi))) for _ in range(n)]
    demo = payloads(10, 6, 40, rng)
    demo[4] = bytes(rng.randrange(256) for _ in range(60))
    wj(os.path.join(S, "fixtures", "store_demo.json"), {"name": "store_demo", "seed": 7, "records": [p.hex() for p in demo]})
    fl, st, acked, _ = run_records(demo, False)
    rec = Store(fl, False).mount()
    truth["s2"] = {"records": len(rec), "program_ops": len(fl.ops), "write_pos": st.wp, "image_sha256": sha(fl.m),
                   "last_seq": rec[-1][0], "first_payload": demo[0].hex()}
    # s3 one cut in record 6 (0-based) payload program
    ops, owner = op_records(demo)
    k3 = [k for k, o in enumerate(owner) if o == 6][1]
    wj(os.path.join(S, "schedules", "cut_once.json"), {"workload": "../fixtures/store_demo.json", "cut": {"op": k3, "bytes": 10}})
    fl, st, acked, inf = run_records(demo, False, (k3, 10))
    rec = Store(fl, False).mount()
    truth["s3"] = {"op": k3, "recovered": len(rec), "last_seq": rec[-1][0], "inflight_record": inf, "image_sha256": sha(fl.m)}
    # s4 Logic 2 capture of a bench cut: the 9th record's payload program crossing a page? pick op that is a payload chunk
    k4 = [k for k, o in enumerate(owner) if o == 8][1]
    a4, d4 = ops[k4]
    n4 = len(d4)
    x_us = 61
    s4 = (n4 * x_us) // t_prog(n4)
    t0 = 0.183402100
    rows = ['name,type,start_time,duration,"mosi","miso"']
    tt = t0
    def fr(kind, mosi=None):
        nonlocal tt
        if kind == "result":
            rows.append('"SPI","result",%.9f,8e-07,0x%02X,0xFF' % (tt, mosi)); tt += 8.4e-07
        else:
            rows.append('"SPI","%s",%.9f,4e-08,,' % (kind, tt)); tt += 2.0e-07
    # previous op fully, then the op that was cut
    for (a, d) in (ops[k4 - 1], ops[k4]):
        fr("enable"); fr("result", 0x06); fr("disable")
        fr("enable"); fr("result", 0x02)
        for b in (a >> 16 & 0xFF, a >> 8 & 0xFF, a & 0xFF):
            fr("result", b)
        for b in d:
            fr("result", b)
        fr("disable")
        cs_high = tt
        if (a, d) == ops[k4]:
            break
        # status polling while busy
        end = cs_high + t_prog(len(d)) * 1e-6
        while tt < end:
            fr("enable"); fr("result", 0x05); rows.append('"SPI","result",%.9f,8e-07,0xFF,0x03' % tt); tt += 8.4e-07; fr("disable"); tt += 4.0e-05
        fr("enable"); fr("result", 0x05); rows.append('"SPI","result",%.9f,8e-07,0xFF,0x00' % tt); tt += 8.4e-07; fr("disable")
    w(os.path.join(S, "captures", "bench_cut_2025-10-03_spi.csv"), "\n".join(rows) + "\n")
    w(os.path.join(S, "captures", "bench_cut_2025-10-03_digital.csv"),
      "Time [s],VDD_OK\n0.000000000,1\n%.9f,0\n" % (cs_high + x_us * 1e-6))
    w(os.path.join(S, "captures", "README.txt"), """\
Bench run 2025-10-03: store_demo.json appended record by record on the eval board, relay cutting 3V3 at a random
moment. Logic 2 exports: SPI analyser frames (CS enable/disable and bytes) and the VDD_OK digital channel (goes low
when the supply drops below 2.7 V, which is when the flash stops programming). Only the last two programs before the
cut are in the export.
""")
    fl, st, acked, inf = run_records(demo, False, (k4, s4))
    rec = Store(fl, False).mount()
    truth["s4"] = {"op": k4, "addr": a4, "op_bytes": n4, "bytes": s4, "recovered": len(rec), "image_sha256": sha(fl.m)}
    # s4 extra: cut in a header program at bytes 3 (torn length)
    k4b = [k for k, o in enumerate(owner) if o == 3][0]
    wj(os.path.join(S, "schedules", "torn_header.json"), {"workload": "../fixtures/store_demo.json", "cut": {"op": k4b, "bytes": 3}})
    fl, st, acked, inf = run_records(demo, False, (k4b, 3))
    truth["s4"]["torn_header_recovered"] = len(Store(fl, False).mount())
    truth["s4"]["torn_header_image_sha256"] = sha(fl.m)
    # s5 sweep: 200-record field workload
    field = payloads(200, 4, 60, rng)
    wj(os.path.join(S, "workloads", "field_day_200.json"), {"name": "field_day_200", "seed": SEED, "after_cut": "drop_in_flight_and_continue",
                                                          "records": [p.hex() for p in field]})
    ops, total, fails = sweep(field, False)
    truth["s5"] = {"ops": len(ops), "cut_points": total, "failures": len(fails), "first_fail_op": fails[0][0], "first_fail_bytes": fails[0][1],
                   "first_fail_record": fails[0][2], "records_affected": len(set(f[2] for f in fails))}
    w(os.path.join(S, "tickets", "LOG-212_records_lost_after_battery_swap.md"), """\
# LOG-212 Records lost after battery swap (field units, fw 1.4)

Reported by: field service. Units that had their battery swapped mid-write come back with the log ending early:
everything after some point is gone, although the unit kept logging for days after the swap.

Bench: reproduced once in three weeks with the relay rig (see captures/). Sweep on 200 records: see the powercut
report attached by Ana.

Fix constraints: on-flash format must not change (units in the field keep their logs; the office reader parses
FORMAT.md as is). Records written by fw 1.4 must still be read.
""")
    _, total_f, fails_f = sweep(field, True)
    fl, st, acked, _ = run_records(field, True)
    fl2, _, _, _ = run_records(field, False)
    truth["s6"] = {"failures": len(fails_f), "cut_points": total_f, "image_sha256": sha(fl.m), "same_image_as_fw14": sha(fl.m) == sha(fl2.m)}
    # s7 GC timing
    gc = {"duration_us": 2000000, "sensor_period_us": 10000, "fifo_slots": 3, "payload_len": 16, "suspend_us": 20,
          "erases": [{"at_us": 300000, "sector": 12}, {"at_us": 900000, "sector": 13}, {"at_us": 1500000, "sector": 14}]}
    wj(os.path.join(S, "schedules", "gc_erase.json"), gc)
    w(os.path.join(S, "schedules", "gc_rules.md"), """\
# Background erase on the bench clock (rules for gc_erase.json)

- One virtual clock in microseconds. The sensor task takes a sample at t = 0, 10000, 20000, ... (< duration) and puts
  it in a RAM FIFO of `fifo_slots`; if the FIFO is full the sample is dropped.
- The logger task appends one record per sample (16-byte payload: sample time, sample number, tag, length as four
  little-endian uint32) with the fixed store, oldest sample first, whenever the flash is idle. The record is
  acknowledged when its last program finishes (program times from flash_notes.md). Latency = acknowledge time -
  sample time.
- GC asks to erase a sector at `at_us`. It starts when the flash is idle and no sample is waiting (the logger goes
  first when both are ready in the same microsecond).
- Blocking mode (today's firmware): the erase holds the flash for 45000 us.
- Background mode (what we want): erase suspend. When a sample is waiting while the erase runs, the erase is
  suspended (takes `suspend_us`), the logger appends until the FIFO is empty, then the erase resumes where it was.
  The erase is done after 45000 us of erasing in total.
- Within one microsecond: sensor sample first, then GC requests, then the flash.
""")
    truth["s7"] = {"blocking": gc_sim(gc, False), "background": gc_sim(gc, True)}
    # s8 long failing trace (field unit), against fw-1.4
    ev = []
    trng = random.Random(SEED + 417)
    while len(ev) < 300:
        x = trng.random()
        if x < 0.06:
            ev.append({"ev": "reboot"})
        elif x < 0.12:
            ev.append({"ev": "cut", "bytes": trng.choice([0, 0, 1, 2])})
        else:
            ev.append({"ev": "append", "payload": bytes(trng.randrange(256) for _ in range(trng.randint(8, 40))).hex()})
    # the real one: a cut 23 bytes into an append at event 211, followed by appends
    ev[211] = {"ev": "cut", "bytes": 23}
    for j in (212, 213, 214):
        ev[j] = {"ev": "append", "payload": bytes(trng.randrange(256) for _ in range(30)).hex()}
    ok14, acked, got = run_schedule(ev, False)
    okfix, _, _ = run_schedule(ev, True)
    assert not ok14 and okfix
    wj(os.path.join(S, "field", "unit_0417_trace.json"), {"unit": "0417", "firmware": "1.4", "events": ev})
    w(os.path.join(S, "field", "README.txt"), """\
Unit 0417 came back from the Douro site with a short log. Its event recorder gave us this trace: appends, clean
reboots and battery pulls ("cut": power lost after that many bytes of the next append were programmed). Replayed on
the firmware 1.4 store (fw-1.4/, the code as shipped) the log ends early. Events in order; after a cut the unit
powers up again and mounts the log.
""")
    sh = ddmin(ev, lambda e: not run_schedule(e, False)[0])
    truth["s8"] = {"events": len(ev), "acked": len(acked), "recovered_fw14": len(got), "shrunk_events": len(sh),
                   "shrunk": sh, "fixed_passes": okfix}
    # s9 v1 fixtures
    v1 = {
        "bench_a.json": [("write", 0.0, 0x0000, "a5ff0800"), ("write", 0.05, 0x0004, "00000000"), ("write", 2.0, 0x0001, "5a")],
        "bench_b_s7.json": [("write", 0.0, 0x0200, "ffff00ff"), ("sector_erase", 0.1, 0x0000, None), ("write", 50.0, 0x0200, "12345678")],
        "wrap_check.json": [("write", 0.0, 0x02FE, "aabbccdd"), ("write", 1.0, 0x0300, "0f")],
        "erase_twice_s42.json": [("write", 0.0, 0x3000, "00"), ("sector_erase", 0.0, 0x3000, None), ("sector_erase", 10.0, 0x3000, None), ("write", 10.5, 0x3001, "11")],
    }
    truth["s9"] = {}
    for fn, ops_ in v1.items():
        o1 = []
        for typ, tms, addr, data in ops_:
            d = {"type": typ, "t_ms": tms, "addr": "0x%04X" % addr}
            if data:
                d["hex"] = data.upper()
            o1.append(d)
        wj(os.path.join(S, "fixtures_v1", fn), {"ops": o1})
        fx = {"ops": [dict({"op": "program" if typ == "write" else "erase", "at_us": int(round(tms * 1000)), "addr": addr}, **({"data": data} if data else {}))
                      for typ, tms, addr, data in ops_]}
        fl, log = run_fixture(fx)
        seed = int(fn.rsplit("_s", 1)[1].split(".")[0]) if "_s" in fn and fn.rsplit("_s", 1)[1].split(".")[0].isdigit() else 1
        truth["s9"][fn.replace(".json", "")] = {"end_us": log[-1][1], "image_sha256": sha(fl.m), "seed": seed}
    w(os.path.join(S, "fixtures_v1", "README_v1.txt"), """\
Fixtures from the old bench script (2023-2024, Python, retired).
- "type": "write" is a page program, "sector_erase" a 4 KB erase.
- "t_ms" is when the op was issued, in milliseconds from the start (float).
- "addr" is a hex string, "hex" the data.
- No seed field: the script used seed 1 unless the file name ends in _s<N>, then seed N.
""")
    # s10 CI note
    w(os.path.join(S, "ci", "ci_job.md"), """\
# CI job for powercut (team runner)

- GitLab CI, Docker executor, debian:12 image with gcc 12, cmake 3.25, python3; no network in the job.
- Job `powercut-regression`: configure + build with CMake, run ctest, then replay every case in `regression/`
  against the current store. Fails the pipeline if any case's recovered records differ from the expected ones.
- Each case: the schedule, the store it originally failed on, the expected recovered records (sequence numbers and
  payload CRCs), and a digest of the replay trace. The job replays each case 20 times and fails if a digest differs.
- Output is read by people: one line per case, then a summary line.
""")
    os.makedirs(T, exist_ok=True)
    flat = json.loads(json.dumps(truth))
    flat["s8"].pop("shrunk")
    json.dump(truth, open(os.path.join(T, "truth.json"), "w"), indent=1, sort_keys=True)
    json.dump(flat, open(os.path.join(T, "checks.json"), "w"), indent=1, sort_keys=True)
    # check inputs: fixture programming across... a v1 fixture with an unknown op type
    wj(os.path.join(CI, "fixtures_v1_bad", "bad_op.json"), {"ops": [{"type": "chip_erase", "t_ms": 0.0, "addr": "0x0000"}]})
    wj(os.path.join(CI, "short_trace.json"), {"unit": "test", "firmware": "1.4", "events": sh})


if __name__ == "__main__":
    main()
