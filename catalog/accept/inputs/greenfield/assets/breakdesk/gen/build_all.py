#!/usr/bin/env python3
"""Build every breakdesk fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Stdlib only, deterministic:   python3 -I gen/build_all.py
Seeds are per trading day (yyyymmdd as int). Everything is fictional: the broker, the venues (LIT1 lit exchange,
ATS2 dark pool, OPT3 options exchange; LastMkt codes XLTA/XATB/XOPC are made up), the accounts and the symbols.

FIX: tag=value with SOH (0x01), correct BodyLength(9) and CheckSum(10), QuickFIX/J-style message log lines
("yyyyMMdd-HH:mm:ss.SSS: <message>"). LIT1 and OPT3 speak FIX.4.4; ATS2 speaks FIXT.1.1 / FIX 5.0SP2 (1128=9) with
microsecond TransactTime and a custom tag 20017 (venue trade reference).
OMS: the order-management system's fills export, one CSV per booking date, ET local times.
"""
import sys
sys.dont_write_bytecode = True
import json, random
from datetime import datetime, timedelta, date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
SOH = "\x01"
ET_OFFSET = timedelta(hours=4)          # every fixture day is after the 9 March 2025 US DST change (EDT = UTC-4)

SYMBOLS = {"KVRN": 41.20, "TLQX": 18.75, "BRMZ": 112.40, "OCTQ": 7.32, "HXRV": 64.10, "NVLQ": 23.05,
           "QDRX": 155.60, "PLMZ": 9.84, "SYNQ": 77.15, "DRVZ": 33.48, "MLKQ": 51.90, "FNXV": 12.66}
ACCOUNTS = ["HALC-01", "HALC-02", "BRWD-PEN", "MERID-LS", "ORCH-AM", "TRVN-EQ"]
VENUES = {"LIT1": ("XLTA", "FIX.4.4", "LIT1DC", "BRKDC1"), "ATS2": ("XATB", "FIXT.1.1", "ATS2DROP", "BRKDC2"),
          "OPT3": ("XOPC", "FIX.4.4", "OPT3DC", "BRKDC3")}
TRUTH = {}


def w(rel, text, crlf=False, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if crlf:
        text = text.replace("\n", "\r\n")
    p.write_bytes(text.encode("utf-8"))


def fixmsg(begin, fields):
    body = "".join(f"{t}={v}{SOH}" for t, v in fields)
    head = f"8={begin}{SOH}9={len(body.encode())}{SOH}"
    cks = sum((head + body).encode()) % 256
    return f"{head}{body}10={cks:03d}{SOH}"


def fts(dt, micro=False):
    return dt.strftime("%Y%m%d-%H:%M:%S.") + (f"{dt.microsecond:06d}" if micro else f"{dt.microsecond // 1000:03d}")


def bday_after(d, holidays):
    d += timedelta(days=1)
    while d.weekday() >= 5 or d in holidays:
        d += timedelta(days=1)
    return d


class Session:
    """One drop-copy session log for one venue and day."""

    def __init__(self, venue, day):
        self.venue, self.day = venue, day
        self.mic, self.begin, self.sender, self.target = VENUES[venue]
        self.seq, self.lines = 1, []
        self.micro = venue == "ATS2"
        self.sent = []          # (seq, fields) of app messages, for resends

    def _hdr(self, mtype, t, extra=()):
        h = [(35, mtype)]
        if self.begin == "FIXT.1.1" and mtype not in ("A", "0", "1", "2", "4", "5"):
            h.append((1128, 9))
        h += [(49, self.sender), (56, self.target), (34, self.seq), (52, fts(t, self.micro))] + list(extra)
        return h

    def log(self, t, mtype, body, extra_hdr=(), seq=None, out=False):
        if seq is None:
            seq = self.seq
            self.seq += 1
        saved = self.seq
        self.seq = seq
        fields = self._hdr(mtype, t, extra_hdr) + body
        self.seq = saved
        if out:
            fields = [(49, self.target) if k == 49 else (56, self.sender) if k == 56 else (k, v) for k, v in fields]
        m = fixmsg(self.begin, fields)
        self.lines.append((t, f"{fts(t)}: {m}"))
        return seq, body

    def logon(self, t, reset=False):
        body = [(98, 0), (108, 30)] + ([(141, "Y")] if reset else [])
        if self.begin == "FIXT.1.1":
            body.append((1137, 9))
        self.log(t, "A", body)

    def text(self):
        """Lines in time order with MsgSeqNum renumbered the way the session really counts: per direction, reset by
        a Logon with ResetSeqNumFlag, PossDup retransmissions keep the original number. Damaged lines stay as they
        are."""
        seq = {self.sender: 0, self.target: 0}
        by_exec, out = {}, []
        for t, line in sorted(self.lines, key=lambda x: x[0]):
            lost = line.startswith("LOST")
            stamp, msg = line[4 if lost else 0:].split(": ", 1)
            cut = msg.rfind(SOH + "10=") + 1
            if msg[cut + 3:cut + 6] != f"{sum(msg[:cut].encode()) % 256:03d}":
                out.append(line)
                continue
            parts = [p.split("=", 1) for p in msg.split(SOH) if p]
            tags = dict(parts)
            who = tags["49"]
            if tags["35"] == "A" and tags.get("141") == "Y":
                seq[who] = 0
            if tags.get("43") == "Y" and tags.get("17") in by_exec:
                n = by_exec[tags["17"]]
            else:
                seq[who] += 1
                n = seq[who]
                if tags["35"] == "8":
                    by_exec.setdefault(tags["17"], n)
            if lost:
                continue        # sent by the venue, never reached us: it used its sequence number
            body = [(k, str(n) if k == "34" else str(by_exec[v[5:]]) if v.startswith("EXEC:") else v)
                    for k, v in parts if k not in ("8", "9", "10")]
            out.append(f"{stamp}: {fixmsg(tags['8'], body)}")
        return "\n".join(out) + "\n"


def exec_body(s, fill, exec_type, ord_status, exec_id, ref=None, t=None):
    """ExecutionReport body for one fill (or a non-trade report)."""
    utc = (t or fill["time"]) + ET_OFFSET
    b = [(37, fill["order_id"]), (11, fill["clordid"]), (17, exec_id)]
    if ref:
        b.append((19, ref))
    b += [(150, exec_type), (39, ord_status), (1, fill["account"]), (55, fill["root"] if fill.get("opt") else fill["symbol"]),
          (54, fill["side_code"])]
    if fill.get("opt"):
        b += [(167, "OPT"), (541, fill["expiry"]), (201, fill["pc"]), (202, fill["strike"]), (231, 100)]
    else:
        b.append((167, "CS"))
    b += [(38, fill["order_qty"]), (32, fill["qty"] if exec_type in ("F", "G") else 0),
          (31, fill["px_venue"] if exec_type in ("F", "G") else 0), (151, fill["leaves"]), (14, fill["cum"]),
          (6, fill["avg"]), (60, fts(utc, s.micro)), (75, s.day.strftime("%Y%m%d"))]
    if s.venue != "ATS2":
        b.append((30, s.mic))
    if s.venue == "ATS2":
        b.append((20017, fill["ats_ref"]))
    return b


def make_orders(rng, day, venue, n_orders, t0=(9, 30), t1=(15, 59), opt=False):
    fills = []
    start = datetime.combine(day, datetime.min.time()).replace(hour=t0[0], minute=t0[1])
    span = (t1[0] * 60 + t1[1] - t0[0] * 60 - t0[1]) * 60
    for k in range(n_orders):
        sym = rng.choice(list(SYMBOLS))
        base = SYMBOLS[sym] * (1 + rng.uniform(-0.02, 0.02))
        side = rng.choice(["1", "1", "2", "2", "5"]) if not opt else rng.choice(["1", "2"])
        order_id = f"{venue}-{day:%m%d}{rng.randrange(16**6):06X}"
        account = rng.choice(ACCOUNTS)
        clordid = f"BD{day:%y%m%d}-{venue[-1]}{k + 1:05d}"
        if opt:
            strike = round(SYMBOLS[sym] / 5) * 5 + rng.choice([-5, 0, 5])
            pc = rng.choice(["0", "1"])
            expiry = rng.choice(["20250321", "20250417", "20250516"])
            oq = rng.randrange(1, 41)
            px0 = round(max(0.15, abs(SYMBOLS[sym] - strike) * 0.4 + rng.uniform(0.3, 3.5)), 2)
        else:
            oq = rng.randrange(1, 51) * 100
        parts = rng.choice([1, 1, 2, 2, 3, 4]) if oq >= 400 or opt else 1
        if opt:
            parts = min(parts, oq)
        cuts = sorted(rng.sample(range(1, oq if not opt else oq), parts - 1)) if parts > 1 else []
        if not opt:
            cuts = sorted({c // 100 * 100 for c in cuts if c // 100 * 100 > 0})
        qs = [b - a for a, b in zip([0] + cuts, cuts + [oq])]
        t = start + timedelta(seconds=rng.uniform(0, span - 400))
        cum, notional = 0, 0.0
        for q in qs:
            t += timedelta(seconds=rng.uniform(0.2, 90), microseconds=rng.randrange(1000000))
            if opt:
                px = round(px0 + rng.choice([-0.05, 0, 0.05]), 2)
                pxv = px
            elif venue == "ATS2":
                pxv = round(base + rng.uniform(-0.05, 0.05), 2) + 0.005      # midpoint prints, half a cent
                px = round(pxv, 4)
            else:
                px = round(base + rng.uniform(-0.05, 0.05), 2)
                pxv = px
            cum += q
            notional += q * pxv
            fills.append({
                "venue": venue, "symbol": sym, "side_code": side, "order_id": order_id, "clordid": clordid,
                "order_qty": oq, "qty": q, "px": px, "px_venue": f"{pxv:.6f}".rstrip("0").rstrip(".") if venue == "ATS2" else f"{pxv:.2f}",
                "leaves": oq - cum, "cum": cum, "avg": f"{notional / cum:.6f}".rstrip("0").rstrip("."),
                "time": t, "account": account, "opt": opt,
                "root": sym, "pc": pc if opt else None, "strike": strike if opt else None,
                "expiry": expiry if opt else None,
            })
    fills.sort(key=lambda f: f["time"])
    return fills


def osi(f):
    e = f["expiry"]
    return f"{f['root']:<6}{e[2:]}{'C' if f['pc'] == '1' else 'P'}{int(round(f['strike'] * 1000)):08d}"


SIDE_OMS = {"1": "BUY", "2": "SELL", "5": "SELL SHORT"}
OMS_HDR = "FillID,ClOrdID,VenueExecID,VenueOrderID,Account,Symbol,Side,Qty,Price,Venue,ExecTimeET,TradeDate,BookDate"


def oms_row(fid, f, exec_id, qty=None, px=None, t=None, trade=None, book=None, symbol=None, venue_exec=True):
    t = t or f["time"]
    return [f"F{fid:07d}", f["clordid"], exec_id if venue_exec else "", f["order_id"], f["account"],
            symbol or (osi(f) if f.get("opt") else f["symbol"]), SIDE_OMS[f["side_code"]],
            str(qty if qty is not None else f["qty"]), f"{px if px is not None else f['px']:.4f}", f["venue"],
            t.strftime("%Y-%m-%d %H:%M:%S.") + f"{t.microsecond // 1000:03d}", trade or f["time"].strftime("%Y-%m-%d"),
            book or f["time"].strftime("%Y-%m-%d")]


def write_oms(rel, rows):
    rows = sorted(rows, key=lambda r: (r[10], r[0]))
    w(rel, OMS_HDR + "\n" + "\n".join(",".join(r) for r in rows) + "\n", crlf=True)


class Day:
    """A day's venue fills, the drop copy sessions and the OMS rows, with planted breaks recorded."""

    def __init__(self, day, seed):
        self.day = day
        self.rng = random.Random(seed)
        self.sessions, self.oms, self.fid = {}, [], int(day.strftime("%m%d")) * 1000
        self.breaks, self.clean, self.nontrade = [], [], []
        self.exec_seq = {}

    def next_exec(self, venue):
        n = self.exec_seq.get(venue, 0) + 1
        self.exec_seq[venue] = n
        if venue == "ATS2":
            return f"{n:06d}"                      # restarts every day: unique only within the day
        if venue == "OPT3":
            return f"O3{self.day:%m%d}{n:05d}"
        return f"E1{self.day:%y%m%d}{n:06d}"

    def session(self, venue):
        if venue not in self.sessions:
            s = Session(venue, self.day)
            t0 = datetime.combine(self.day, datetime.min.time()).replace(hour=3, minute=58)
            s.log(t0 - timedelta(milliseconds=120), "A", [(98, 0), (108, 30)] + ([(1137, 9)] if s.begin == "FIXT.1.1" else []),
                  out=True)
            s.logon(t0)
            self.sessions[venue] = s
        return self.sessions[venue]

    def oms_add(self, *a, **k):
        self.fid += 1
        self.oms.append(oms_row(self.fid, *a, **k))
        return f"F{self.fid:07d}"

    def run(self, venue, n_orders, plan, opt=False, oms_exec_key=True):
        """plan: dict of planted break kinds -> count; everything else matches."""
        rng, s = self.rng, self.session(venue)
        fills = make_orders(rng, self.day, venue, n_orders, opt=opt)
        idx = list(range(len(fills)))
        rng.shuffle(idx)
        marks = {}
        for kind, n in plan.items():
            for _ in range(n):
                marks[idx.pop()] = kind
        for f in fills:
            f["ats_ref"] = f"T{self.day:%y%m%d}{rng.randrange(10**7):07d}" if venue == "ATS2" else None
        # order acks (ExecType 0) and a few order cancels (ExecType 4) that are not trades
        seen_orders = set()
        for i, f in enumerate(fills):
            if f["order_id"] not in seen_orders:
                seen_orders.add(f["order_id"])
                ack = dict(f, leaves=f["order_qty"], cum=0, avg=0)
                aid = self.next_exec(venue)
                self.nontrade.append(aid)
                s.log(f["time"] - timedelta(milliseconds=rng.randrange(40, 900)) + ET_OFFSET, "8",
                      exec_body(s, ack, "0", "0", aid, t=f["time"] - timedelta(milliseconds=300)))
        for i, f in enumerate(fills):
            eid = self.next_exec(venue)
            f["exec_id"] = eid
            kind = marks.get(i)
            st = "2" if f["leaves"] == 0 else "1"
            s.log(f["time"] + ET_OFFSET + timedelta(milliseconds=rng.randrange(3, 60)), "8", exec_body(s, f, "F", st, eid))
            key = eid if oms_exec_key else ""
            if kind is None:
                self.oms_add(f, eid, venue_exec=oms_exec_key)
                self.clean.append(eid)
            elif kind == "missing_in_oms":
                self.breaks.append({"type": "MISSING_IN_OMS", "exec_id": eid, "venue": venue, "symbol": f["symbol"]})
            elif kind == "missing_on_venue":
                # the venue never sent it: drop the fill from the log, keep it in the OMS
                s.lines.pop()
                fid = self.oms_add(f, eid, venue_exec=oms_exec_key)
                self.breaks.append({"type": "MISSING_ON_VENUE", "fill_id": fid, "exec_id": eid, "venue": venue})
            elif kind == "qty":
                wrong = f["qty"] + (100 if not opt else 1)
                fid = self.oms_add(f, eid, qty=wrong, venue_exec=oms_exec_key)
                self.breaks.append({"type": "QTY", "exec_id": eid, "fill_id": fid, "venue_qty": f["qty"], "oms_qty": wrong})
            elif kind == "price":
                wrong = round(f["px"] + rng.choice([-0.05, 0.03, 0.10]), 4)
                fid = self.oms_add(f, eid, px=wrong, venue_exec=oms_exec_key)
                self.breaks.append({"type": "PRICE", "exec_id": eid, "fill_id": fid, "venue_px": f["px"], "oms_px": wrong})
            elif kind == "side":
                fid = self.oms_add(dict(f, side_code="2" if f["side_code"] == "1" else "1"), eid, venue_exec=oms_exec_key)
                self.breaks.append({"type": "SIDE", "exec_id": eid, "fill_id": fid})
        # a few order cancels for the remainder of partially filled orders
        last = {}
        for f in fills:
            last[f["order_id"]] = f
        for f in list(last.values())[: max(2, len(last) // 15)]:
            if f["leaves"] > 0:
                c = dict(f, leaves=0)
                s.log(f["time"] + ET_OFFSET + timedelta(seconds=30), "8",
                      exec_body(s, c, "4", "4", self.next_exec(venue), t=f["time"] + timedelta(seconds=30)))
        return fills

    def heartbeats(self, venue, every=30 * 60):
        s = self.session(venue)
        t = datetime.combine(self.day, datetime.min.time()).replace(hour=4, minute=0)
        end = t.replace(hour=21, minute=30)
        while t < end:
            s.log(t, "0", [])
            t += timedelta(seconds=every)

    def write(self, oms_rows=None, oms_name=None):
        for v, s in self.sessions.items():
            w(f"dropcopy/{self.day:%Y-%m-%d}/{v}.messages.log", s.text())
        if oms_rows is not False:
            write_oms(oms_name or f"oms/FILLS_{self.day:%Y%m%d}.csv", oms_rows if oms_rows is not None else self.oms)


def ids(lst, key="exec_id"):
    return sorted(b[key] for b in lst if key in b)


# ---------------------------------------------------------------- s1: one venue, plain matching, a garbled line
def s1():
    d = Day(date(2025, 3, 10), 20250310)
    d.run("LIT1", 150, {"missing_in_oms": 3, "missing_on_venue": 2, "qty": 2, "price": 2})
    d.heartbeats("LIT1")
    s = d.sessions["LIT1"]
    # one heartbeat line damaged in transit (bad checksum, cut short)
    t = datetime(2025, 3, 10, 14, 0, 0, 7000)
    good = fixmsg("FIX.4.4", [(35, 0), (49, "LIT1DC"), (56, "BRKDC1"), (34, 9999), (52, fts(t))])
    s.lines.append((t, f"{fts(t)}: {good[:-12]}10=000{SOH}"))
    d.write()
    text = s.text().split("\n")
    garbled_line = next(i + 1 for i, l in enumerate(text) if "10=000" in l)
    fills = len([1 for l in text if "\x0135=8\x01" in l and "\x01150=F\x01" in l])
    TRUTH["s1"] = {"breaks": d.breaks, "break_exec_ids": ids(d.breaks), "n_breaks": len(d.breaks),
                   "missing_in_oms": ids([b for b in d.breaks if b["type"] == "MISSING_IN_OMS"]),
                   "missing_on_venue_fill_ids": ids([b for b in d.breaks if b["type"] == "MISSING_ON_VENUE"], "fill_id"),
                   "qty_exec_ids": ids([b for b in d.breaks if b["type"] == "QTY"]),
                   "price_exec_ids": ids([b for b in d.breaks if b["type"] == "PRICE"]),
                   "clean_sample": d.clean[::25][:10], "nontrade_sample": d.nontrade[::20][:6], "garbled_line": garbled_line, "venue_fills": fills,
                   "oms_rows": len(d.oms)}


# ---------------------------------------------------------------- s2: partials, busts (H) and corrections (G)
def s2():
    d = Day(date(2025, 3, 11), 20250311)
    fills = d.run("LIT1", 160, {"missing_in_oms": 1, "missing_on_venue": 1})
    d.heartbeats("LIT1")
    s, rng = d.sessions["LIT1"], d.rng
    clean = [f for f in fills if f["exec_id"] in d.clean]
    rng.shuffle(clean)
    busted_ok, busted_still, corr_ok, corr_stale = clean[:4], clean[4:5], clean[5:8], clean[8:9]
    oms_by_exec = {r[2]: r for r in d.oms}
    out = {"bust_ok": [], "bust_still_in_oms": [], "correct_ok": [], "correct_stale": []}
    for f in busted_ok + busted_still:
        t = f["time"] + timedelta(minutes=rng.randrange(20, 70))
        bf = dict(f, leaves=f["leaves"] + f["qty"], cum=f["cum"] - f["qty"])
        s.log(t + ET_OFFSET, "8", exec_body(s, bf, "H", "1" if bf["cum"] else "0", d.next_exec("LIT1"), ref=f["exec_id"], t=t))
        if f in busted_ok:
            d.oms.remove(oms_by_exec[f["exec_id"]])
            out["bust_ok"].append(f["exec_id"])
        else:
            out["bust_still_in_oms"].append(f["exec_id"])
            d.breaks.append({"type": "BUSTED_ON_VENUE", "exec_id": f["exec_id"],
                             "fill_id": oms_by_exec[f["exec_id"]][0]})
    for f in corr_ok + corr_stale:
        t = f["time"] + timedelta(minutes=rng.randrange(10, 50))
        newq = max(100, f["qty"] - 100) if f["qty"] > 100 else f["qty"]
        newpx = round(f["px"] + (0.02 if f["qty"] <= 100 else 0), 2)
        cf = dict(f, qty=newq, px=newpx, px_venue=f"{newpx:.2f}")
        cid = d.next_exec("LIT1")
        s.log(t + ET_OFFSET, "8", exec_body(s, cf, "G", "1" if f["leaves"] else "2", cid, ref=f["exec_id"], t=t))
        row = oms_by_exec[f["exec_id"]]
        if f in corr_ok:
            row[7], row[8] = str(newq), f"{newpx:.4f}"
            out["correct_ok"].append(f["exec_id"])
        else:
            out["correct_stale"].append(f["exec_id"])
            d.breaks.append({"type": "QTY" if newq != f["qty"] else "PRICE", "exec_id": f["exec_id"], "correction_exec_id": cid,
                             "fill_id": row[0], "venue_qty": newq, "oms_qty": f["qty"], "venue_px": newpx, "oms_px": f["px"]})
    d.write()
    multi = {}
    for f in fills:
        multi.setdefault(f["order_id"], []).append(f)
    partial_orders = [k for k, v in multi.items() if len(v) > 1]
    TRUTH["s2"] = {"breaks": d.breaks, "break_exec_ids": ids(d.breaks), "n_breaks": len(d.breaks), **out,
                   "partial_orders": len(partial_orders),
                   "partial_example": {"clordid": multi[partial_orders[0]][0]["clordid"],
                                       "fills": len(multi[partial_orders[0]]),
                                       "qty": multi[partial_orders[0]][0]["order_qty"]}}


# ---------------------------------------------------------------- s3: retransmissions and a failover replay
def s3():
    d = Day(date(2025, 3, 12), 20250312)
    d.run("LIT1", 170, {"missing_in_oms": 2, "missing_on_venue": 1, "qty": 1})
    d.heartbeats("LIT1")
    s, rng = d.sessions["LIT1"], d.rng

    def apps():
        return sorted((t, l) for t, l in s.lines if "\x0135=8\x01" in l and "\x01150=F\x01" in l)

    def parse(l):
        msg = l.split(": ", 1)[1]
        return [tuple(p.split("=", 1)) for p in msg.split(SOH) if p]

    # incident 1, 11:02 ET: our engine restarted without its sequence store; after logon it asks for a resend and
    # the venue retransmits the last 40 minutes with PossDupFlag=Y, OrigSendingTime and the ORIGINAL MsgSeqNum.
    # Three of those reports had never reached us (lost while the engine was down).
    drop1 = datetime(2025, 3, 12, 15, 2, 0)
    win1 = [x for x in apps() if drop1 - timedelta(minutes=40) <= x[0] < drop1]
    lost = win1[2::11][:3]
    for x in lost:
        s.lines[s.lines.index(x)] = (x[0], "LOST" + x[1])
    s.log(drop1 + timedelta(minutes=3), "A", [(98, 0), (108, 30)], out=True, seq=1)
    s.log(drop1 + timedelta(minutes=3, milliseconds=40), "A", [(98, 0), (108, 30)])
    first = dict(parse(win1[0][1]))["17"]
    s.log(drop1 + timedelta(minutes=3, milliseconds=90), "2", [(7, "EXEC:" + first), (16, 0)], out=True, seq=2)
    tr = drop1 + timedelta(minutes=3, milliseconds=200)
    dup_ids, lost_ids = [], []
    for t, l in win1:
        f = dict(parse(l))
        body = [(int(k), v) for k, v in parse(l) if int(k) not in (8, 9, 10, 35, 49, 56, 34, 52, 1128)]
        tr += timedelta(milliseconds=rng.randrange(5, 40))
        s.log(tr, "8", body, extra_hdr=[(43, "Y"), (122, f["52"])])
        (lost_ids if (t, l) in lost else dup_ids).append(f["17"])
    # incident 2, 14:31 ET: the venue fails over to its backup gateway, resets sequence numbers and replays the
    # last 15 minutes as possible resends (PossResend=Y, new MsgSeqNum). All of them had already arrived.
    drop2 = datetime(2025, 3, 12, 18, 31, 0)
    win2 = [x for x in apps() if drop2 - timedelta(minutes=15) <= x[0] < drop2 and "\x0143=Y\x01" not in x[1]]
    s.seq = 1
    s.logon(drop2 + timedelta(seconds=20), reset=True)
    tr = drop2 + timedelta(seconds=21)
    replay_ids = []
    for t, l in win2:
        f = dict(parse(l))
        body = [(int(k), v) for k, v in parse(l) if int(k) not in (8, 9, 10, 35, 49, 56, 34, 52, 1128)]
        tr += timedelta(milliseconds=rng.randrange(5, 40))
        s.log(tr, "8", body, extra_hdr=[(97, "Y")])
        replay_ids.append(f["17"])
    d.write()
    TRUTH["s3"] = {"breaks": d.breaks, "break_exec_ids": ids(d.breaks), "n_breaks": len(d.breaks),
                   "possdup_duplicates": len(dup_ids), "possresend_duplicates": len(replay_ids),
                   "dup_sample": dup_ids[:4] + replay_ids[:4], "first_seen_in_resend": lost_ids}


# ---------------------------------------------------------------- s4: tolerances, manual tickets, probable match
PROB_W = (0.4, 0.3, 0.3)


def prob_score(vq, oq, vpx, opx, dt_s):
    return round(PROB_W[0] * (1.0 if vq == oq else 0.0) + PROB_W[1] * max(0.0, 1 - abs(vpx - opx) / 0.05)
                 + PROB_W[2] * max(0.0, 1 - abs(dt_s) / 120.0), 4)


def s4():
    d = Day(date(2025, 3, 13), 20250313)
    lit = d.run("LIT1", 120, {"missing_in_oms": 1, "missing_on_venue": 1, "price": 1})
    d.heartbeats("LIT1")
    rng = d.rng
    # 6-decimal venue prices that the OMS rounds to 4 (within tolerance): rewrite some clean LIT1 fills
    s = d.sessions["LIT1"]
    by_exec = {r[2]: r for r in d.oms}
    tol_ok = []
    pool = [f for f in lit if f["exec_id"] in d.clean]
    rng.shuffle(pool)
    for f in pool[:14]:
        extra = rng.choice([0.000012, 0.000031, 0.000044, 0.000049])
        pxv = f["px"] + extra
        for k, (t, l) in enumerate(s.lines):
            if f"\x0117={f['exec_id']}\x01" in l:
                msg = l.split(": ", 1)[1]
                fields = [tuple(p.split("=", 1)) for p in msg.split(SOH) if p]
                body = [(int(a), (f"{pxv:.6f}" if a == "31" else b)) for a, b in fields if a not in ("8", "9", "10")]
                s.lines[k] = (t, f"{fts(t)}: {fixmsg('FIX.4.4', body)}")
        by_exec[f["exec_id"]][8] = f"{round(pxv, 4):.4f}"
        tol_ok.append(f["exec_id"])
    # manual tickets: the desk keyed these by hand, no venue exec id; times within 3 s of the venue
    clean = [f for f in pool if f["exec_id"] not in tol_ok]
    manual = clean[:10]
    for f in manual:
        r = by_exec[f["exec_id"]]
        r[2] = ""
        tt = f["time"] + timedelta(seconds=rng.choice([-2, -1, 1, 2]))
        r[10] = tt.strftime("%Y-%m-%d %H:%M:%S.000")
    # probable pairs: a venue fill with no OMS twin and a hand ticket outside the window
    prob = []
    for (dt, dpx, genuine) in [(5, 0.0, True), (8, 0.0, True), (40, 0.01, False), (55, 0.0, False)]:
        f = clean[10 + len(prob)]
        r = by_exec[f["exec_id"]]
        r[2] = ""
        r[10] = (f["time"] + timedelta(seconds=dt)).strftime("%Y-%m-%d %H:%M:%S.000")
        r[8] = f"{f['px'] + dpx:.4f}"
        if not genuine:
            # a different trade in the same name: the desk keyed a fill for another order (other account)
            r[1] = f"BD250313-M{len(prob):05d}"
            r[3] = ""
            r[4] = "TRVN-EQ" if f["account"] != "TRVN-EQ" else "ORCH-AM"
        sc = prob_score(f["qty"], f["qty"], f["px"], f["px"] + dpx, dt)
        prob.append({"exec_id": f["exec_id"], "fill_id": r[0], "dt_s": dt, "dpx": dpx, "score": sc, "genuine": genuine,
                     "symbol": f["symbol"]})
    # a pair that scores below the threshold: qty typo 500 vs 5000 on a hand ticket
    f = clean[14]
    r = by_exec[f["exec_id"]]
    r[2], r[7] = "", str(f["qty"] * 10)
    r[10] = (f["time"] + timedelta(seconds=10)).strftime("%Y-%m-%d %H:%M:%S.000")
    low = {"exec_id": f["exec_id"], "fill_id": r[0], "score": prob_score(f["qty"], f["qty"] * 10, f["px"], f["px"], 10)}
    d.write()
    assert all(p["score"] >= 0.8 for p in prob) and low["score"] < 0.8
    # the typo ticket has no exec id, so it stays two one-sided breaks (venue fill and hand ticket)
    breaks_with_prob = d.breaks + [{"type": "MISSING_IN_OMS", "exec_id": low["exec_id"], "venue": "LIT1"},
                                   {"type": "MISSING_ON_VENUE", "fill_id": low["fill_id"], "venue": "LIT1"}]
    TRUTH["s4"] = {"breaks": breaks_with_prob, "break_exec_ids": ids(breaks_with_prob),
                   "break_ids": sorted(ids(breaks_with_prob) + [low["fill_id"]]), "tolerance_matched": tol_ok,
                   "manual_matched_exec_ids": [m["exec_id"] for m in manual],
                   "manual_fill_ids": [by_exec[m["exec_id"]][0] for m in manual],
                   "probable": prob, "below_threshold": low,
                   "breaks_without_probable_exec_ids": sorted(ids(breaks_with_prob) + [p["exec_id"] for p in prob]),
                   "probable_fill_ids": [p["fill_id"] for p in prob]}
    TRUTH["s8"] = {"audit_false_pairs": [p for p in prob if not p["genuine"]],
                   "rerun_0313_must_show": sorted([p["exec_id"] for p in prob] + [p["fill_id"] for p in prob])}
    w("audit/probable_match_audit_2025-03-13.csv",
      "Date,ExecID,FillID,Score,AuditFinding\n" +
      "".join(f"2025-03-13,{p['exec_id']},{p['fill_id']},{p['score']:.2f},"
              f"{'confirmed same trade (hand ticket keyed late)' if p['genuine'] else 'NOT the same trade: hand ticket belongs to another client order; venue fill was never booked'}\n"
              for p in prob), crlf=True)


# ---------------------------------------------------------------- s5: a day for the queue
def s5():
    d = Day(date(2025, 3, 14), 20250314)
    d.run("LIT1", 130, {"missing_in_oms": 3, "missing_on_venue": 2, "qty": 1, "side": 1})
    d.heartbeats("LIT1")
    d.write()
    TRUTH["s5"] = {"breaks": d.breaks, "break_exec_ids": ids(d.breaks), "n_breaks": len(d.breaks),
                   "fill_ids": sorted(b["fill_id"] for b in d.breaks if "fill_id" in b)}


# ---------------------------------------------------------------- s6: second venue, FIX 5.0SP2 dialect
def s6():
    out = {}
    for day, seed in [(date(2025, 3, 17), 20250317), (date(2025, 3, 18), 20250318)]:
        d = Day(day, seed)
        d.run("LIT1", 90, {"missing_in_oms": 1, "price": 1})
        d.heartbeats("LIT1")
        d.run("ATS2", 80, {"missing_in_oms": 2, "missing_on_venue": 1, "qty": 1})
        d.heartbeats("ATS2", every=20 * 60)
        d.write()
        ats = [b for b in d.breaks if b.get("venue") == "ATS2" or b["exec_id"].isdigit()]
        out[day.isoformat()] = {"ats2_clean_sample": [x for x in d.clean if x.isdigit()][::30][:6], "breaks": d.breaks, "break_exec_ids": ids(d.breaks), "n_breaks": len(d.breaks),
                                "ats2_break_exec_ids": ids(ats), "ats2_fills": d.exec_seq["ATS2"]}
    TRUTH["s6"] = {"days": out, "note": "ATS2 ExecIDs restart at 000001 every day; the same id exists on both days"}


# ---------------------------------------------------------------- s7: options venue, keyed by OrderID
def s7():
    d = Day(date(2025, 3, 19), 20250319)
    d.run("LIT1", 80, {"missing_in_oms": 1})
    d.heartbeats("LIT1")
    d.run("OPT3", 60, {"missing_in_oms": 2, "missing_on_venue": 1, "qty": 1, "price": 1}, opt=True, oms_exec_key=False)
    d.heartbeats("OPT3")
    d.write()
    opt_breaks = [b for b in d.breaks if b["exec_id"].startswith("O3")]
    oms_opt = [r for r in d.oms if r[9] == "OPT3"]
    TRUTH["s7"] = {"breaks": d.breaks, "n_breaks": len(d.breaks),
                   "opt_breaks": opt_breaks,
                   "opt_break_fill_ids": sorted(b["fill_id"] for b in opt_breaks if "fill_id" in b),
                   "opt_missing_in_oms_exec_ids": sorted(b["exec_id"] for b in opt_breaks if b["type"] == "MISSING_IN_OMS"),
                   "lit_break_exec_ids": sorted(b["exec_id"] for b in d.breaks if b["exec_id"].startswith("E1")),
                   "osi_example": oms_opt[0][5], "opt_fills_oms": len(oms_opt),
                   "opt_clean_fill_ids": [r[0] for r in oms_opt if r[0] not in {b.get("fill_id") for b in opt_breaks}][::20][:6],
                   "lit_clean_sample": [x for x in d.clean if x.startswith("E1")][::30][:5]}


# ---------------------------------------------------------------- s9: late fills booked after a holiday weekend
HOLIDAYS_2025 = [date(2025, 1, 1), date(2025, 1, 9), date(2025, 1, 20), date(2025, 2, 17), date(2025, 4, 18),
                 date(2025, 5, 26), date(2025, 6, 19), date(2025, 7, 4), date(2025, 9, 1), date(2025, 11, 27),
                 date(2025, 12, 25)]


def s9():
    hol = set(HOLIDAYS_2025)
    w("calendar/us_equity_holidays_2025.txt",
      "# exchange holidays 2025 (full closures), one ISO date per line; early closes not listed\n" +
      "".join(f"{h.isoformat()}\n" for h in HOLIDAYS_2025))
    d1 = Day(date(2025, 4, 17), 20250417)
    f1 = d1.run("LIT1", 110, {"missing_in_oms": 1, "missing_on_venue": 1})
    d1.heartbeats("LIT1")
    # late prints: closing-cross allocations after 16:00 ET are booked the next business day (Mon 21 April)
    rng = d1.rng
    s = d1.sessions["LIT1"]
    late = []
    book = bday_after(date(2025, 4, 17), hol)
    for k in range(6):
        f = make_orders(rng, d1.day, "LIT1", 1, t0=(16, 1), t1=(16, 25))[0]
        f["clordid"] = f"BD250417-L{k + 1:05d}"
        eid = d1.next_exec("LIT1")
        f["exec_id"] = eid
        s.log(f["time"] + ET_OFFSET, "8", exec_body(s, f, "F", "2" if f["leaves"] == 0 else "1", eid))
        late.append((f, eid))
    d1.write()
    d2 = Day(date(2025, 4, 21), 20250421)
    d2.run("LIT1", 100, {"missing_in_oms": 1})
    d2.heartbeats("LIT1")
    rows21 = list(d2.oms)
    late_fids = []
    for f, eid in late:
        d2.fid += 1
        rows21.append(oms_row(d2.fid, f, eid, trade="2025-04-17", book=book.isoformat()))
        late_fids.append(f"F{d2.fid:07d}")
    d2.write(oms_rows=rows21)
    TRUTH["s9"] = {"d0417_break_exec_ids": ids(d1.breaks), "d0421_break_exec_ids": ids(d2.breaks),
                   "late_exec_ids": [e for _, e in late], "late_fill_ids": late_fids, "booked_on": book.isoformat(),
                   "d0417_breaks": d1.breaks, "d0421_breaks": d2.breaks}


# ---------------------------------------------------------------- notes, configs, venue references
def notes():
    w("notes/break_types.txt", """Break types the desk uses (my words, from the old workbook's legend)

MISSING_IN_OMS     the venue says we traded, the OMS has no fill for it
MISSING_ON_VENUE   the OMS has a fill the venue never reported
QTY                same execution, different quantity
PRICE              same execution, different price (beyond tolerance once tolerances exist)
SIDE               same execution, buy vs sell differ (SELL SHORT counts as a sell for matching, keep it visible)
BUSTED_ON_VENUE    the venue cancelled the trade (ExecType H) but the OMS still has the fill

Non-trade ExecutionReports (ExecType 0 New, 4 Canceled = order cancel, not a trade cancel) are not fills.
""")
    w("notes/probable_match.txt", """Probable match (what I want for the hand-keyed tickets)

When an unmatched venue fill and an unmatched OMS fill have the same symbol and side, score the pair:

  score = 0.4 * (1 if quantities equal else 0)
        + 0.3 * max(0, 1 - |price difference| / 0.05)
        + 0.3 * max(0, 1 - |time difference in seconds| / 120)

Pairs scoring 0.80 or more are shown as PROBABLE with the score and taken off the break list
(each fill in at most one pair, best score first). Everything else stays a break.
""")
    w("config/tolerances.properties", """# matching tolerances (desk agreed 2025-03-12)
price.abs=0.0001
qty.abs=0
# hand tickets with no venue exec id: same symbol, side, qty, price within price.abs and time within this window
time.window.seconds=3
""")
    w("desk/analysts.txt", "# trade support rota, initials then name\nAK  Ana Kowalczyk\nDM  Devon Marsh\nRT  Ruth Tanaka\nJB  Jules Brennan\n")
    w("venues/ATS2_rules_of_engagement.txt", """ATS2 drop copy, rules of engagement (excerpt, v3.2)

Transport FIXT.1.1, application FIX 5.0 SP2 (ApplVerID 1128=9 on application messages).
ExecID (17) is unique within a trading day only; it restarts at 000001 every session day.
TransactTime (60) carries microseconds: YYYYMMDD-HH:MM:SS.ffffff (UTC).
Midpoint executions may print at half a cent (e.g. 41.235).
LastMkt (30) is not sent. Our own trade reference is sent in user-defined tag 20017 (VenueTradeRef, String).
Side 5 = sell short, 6 = sell short exempt.
""")
    w("venues/OPT3_drop_copy_spec.txt", """OPT3 options drop copy (excerpt)

FIX 4.4. Instrument block: Symbol(55) = underlying root, SecurityType(167)=OPT, MaturityDate(541) YYYYMMDD,
PutOrCall(201) 0=put 1=call, StrikePrice(202), ContractMultiplier(231)=100.
LastQty(32) in contracts, LastPx(31) per share.
The OMS does not store OPT3 ExecIDs (the option booking screen has no field for them): it keeps the venue
OrderID (37). Fills of one order arrive in time order.
OMS symbol is the 21-character OSI key: root padded to 6, YYMMDD, C/P, strike x 1000 in 8 digits.
""")


def check_inputs():
    # a pre-built state file in the "v1" sense is the product's own; checks use only her day folders, plus this
    # tiny log with every malformed-line kind for hunt turns (never staged)
    t = datetime(2025, 3, 10, 15, 0, 0)
    good = fixmsg("FIX.4.4", [(35, 0), (49, "LIT1DC"), (56, "BRKDC1"), (34, 5), (52, fts(t))])
    lines = [f"{fts(t)}: {good}", f"{fts(t)}: 8=FIX.4.4{SOH}9=12{SOH}35=0{SOH}", "garbage line from a copy-paste",
             f"{fts(t)}: {good.replace('9=', '9=9')}", ""]
    w("malformed_mix.messages.log", "\n".join(lines), base=C)


def main():
    for f in (s1, s2, s3, s4, s5, s6, s7, s9, notes, check_inputs):
        f()
    T.mkdir(parents=True, exist_ok=True)
    (T / "breakdesk.json").write_text(json.dumps(TRUTH, indent=1, sort_keys=True, default=str) + "\n")


if __name__ == "__main__":
    main()
