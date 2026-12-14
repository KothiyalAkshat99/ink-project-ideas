"""Reference model for the flipboot card: Youssef's image formats (docs/IMAGE-V1.md, IMAGE-V2.md), error codes
(docs/ERRORS.md), the boot policy (docs/BOOTPOLICY.md) at the level of what boots, irrigation windows with a fixed offset
(docs/SCHEDULE.md) or a legal-time table (s9), the boot-log record format (docs/BOOTLOG.md) and the rollout rules
(docs/ROLLOUT.md). Stdlib only; never staged. Write ordering is NOT modelled: power-cut checks are judged on outcomes."""
from __future__ import annotations

import hashlib
import math
import struct
import zlib
from datetime import datetime, timedelta, timezone

# ------------------------------------------------------------------------------------------------ Ed25519 (RFC 8032 s.6)
P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
I = pow(2, (P - 1) // 4, P)


def _xrecover(y):
    xx = (y * y - 1) * pow(D * y * y + 1, P - 2, P)
    x = pow(xx, (P + 3) // 8, P)
    if (x * x - xx) % P:
        x = x * I % P
    if x % 2:
        x = P - x
    return x


BY = 4 * pow(5, P - 2, P) % P
B = (_xrecover(BY), BY, 1, _xrecover(BY) * BY % P)


def _add(p, q):
    x1, y1, z1, t1 = p
    x2, y2, z2, t2 = q
    a = (y1 - x1) * (y2 - x2) % P
    b = (y1 + x1) * (y2 + x2) % P
    c = 2 * t1 * t2 * D % P
    d = 2 * z1 * z2 % P
    e, f, g, h = b - a, d - c, d + c, b + a
    return (e * f % P, g * h % P, f * g % P, e * h % P)


def _mul(s, p):
    q = (0, 1, 1, 0)
    while s:
        if s & 1:
            q = _add(q, p)
        p = _add(p, p)
        s >>= 1
    return q


def _enc(p):
    x, y, z, _ = p
    zi = pow(z, P - 2, P)
    x, y = x * zi % P, y * zi % P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _h(m):
    return int.from_bytes(hashlib.sha512(m).digest(), "little")


def keypair(seed: bytes):
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return (a, h[32:]), _enc(_mul(a, B))


def sign(sk, pk, msg):
    a, prefix = sk
    r = _h(prefix + msg) % L
    R = _enc(_mul(r, B))
    k = _h(R + pk + msg) % L
    s = (r + k * a) % L
    return R + s.to_bytes(32, "little")


# ------------------------------------------------------------------------------------------------ images
SLOT_BYTES = 384 * 1024
CODES = ["OK", "E_TRUNC", "E_MAGIC", "E_VERSION", "E_HDR_SIZE", "E_TOO_BIG", "E_SIZE", "E_HWID", "E_KEY", "E_SIG",
         "E_HASH", "E_TLV", "E_LOADER", "E_ROLLBACK"]
CODE_NUM = {c: i for i, c in enumerate(CODES)}
BOARDS = {"B2": 0x0000B002, "C3": 0x0000C003, "C1": 0x0000C001}


def vstr(v):
    return f"{v[0]}.{v[1]}.{v[2]}"


def build_v1(payload, version, counter, board, build_time, keys, key="fleet-2025", load=0x08020000):
    h = bytearray(256)
    struct.pack_into("<4sHHI", h, 0, b"FBIM", 1, 256, len(payload))
    struct.pack_into("<BBH", h, 12, *version)
    struct.pack_into("<IIII", h, 16, counter, BOARDS[board] if isinstance(board, str) else board, build_time, load)
    h[64:128] = hashlib.sha512(payload).digest()
    sk, pk = keys[key]
    h[128:192] = sign(sk, pk, bytes(h[:128]))
    return bytes(h) + payload


def build_v2(payload, version, counter, boards, build_time, keys, key="fleet-2026", key_id=2, tlvs=(), header_size=None,
             load=0x08020000):
    tl = b""
    for t, v in tlvs:
        tl += struct.pack("<HH", t, len(v)) + v
    hs = header_size or max(256, ((128 + len(tl) + 64 + 15) // 16) * 16)
    h = bytearray(hs)
    struct.pack_into("<4sHHI", h, 0, b"FBIM", 2, hs, len(payload))
    struct.pack_into("<BBH", h, 12, *version)
    struct.pack_into("<IBBH", h, 16, counter, key_id, len(boards), 0)
    struct.pack_into("<II", h, 24, build_time, load)
    for i, b in enumerate(boards):
        struct.pack_into("<I", h, 32 + 4 * i, BOARDS[b] if isinstance(b, str) else b)
    h[64:128] = hashlib.sha512(payload).digest()
    h[128:128 + len(tl)] = tl
    sk, pk = keys[key]
    h[hs - 64:hs] = sign(sk, pk, bytes(h[:hs - 64]))
    return bytes(h) + payload


def verify(blob, board, counter, pubkeys, loader=(1, 0), v2=False, sig=True):
    """Return (code, version tuple or None). Order as in docs/ERRORS.md. pubkeys: {key_id: pk}; v1 uses key id 1."""
    if len(blob) < 256:
        return "E_TRUNC", None
    magic, hv, hs, size = struct.unpack_from("<4sHHI", blob, 0)
    if magic != b"FBIM":
        return "E_MAGIC", None
    if hv not in ((1, 2) if v2 else (1,)):
        return "E_VERSION", None
    if hv == 1 and hs != 256 or hv == 2 and (hs < 256 or hs > 1024 or hs % 16):
        return "E_HDR_SIZE", None
    if len(blob) < hs:
        return "E_TRUNC", None
    if size > SLOT_BYTES - hs:
        return "E_TOO_BIG", None
    if len(blob) < hs + size:
        return "E_TRUNC", None
    if len(blob) > hs + size:
        return "E_SIZE", None
    version = struct.unpack_from("<BBH", blob, 12)
    sec = struct.unpack_from("<I", blob, 16)[0]
    if hv == 1:
        hw = [struct.unpack_from("<I", blob, 20)[0]]
        key_id = 1
        signed, sigb = blob[:128], blob[128:192]
    else:
        key_id, n = blob[20], blob[21]
        hw = [struct.unpack_from("<I", blob, 32 + 4 * i)[0] for i in range(min(n, 4))]
        signed, sigb = blob[:hs - 64], blob[hs - 64:hs]
    if BOARDS[board] not in hw:
        return "E_HWID", version
    if sig:
        if key_id not in pubkeys:
            return "E_KEY", version
        if not ed_check(sigb, pubkeys[key_id], signed):
            return "E_SIG", version
    if hashlib.sha512(blob[hs:hs + size]).digest() != blob[64:128]:
        return "E_HASH", version
    if hv == 2:
        off, end = 128, hs - 64
        while off < end:
            if end - off < 4:
                break
            t, ln = struct.unpack_from("<HH", blob, off)
            if t == 0 and ln == 0:
                break
            if off + 4 + ln > end:
                return "E_TLV", version
            val = blob[off + 4:off + 4 + ln]
            if t == 0x8002:
                if ln != 2:
                    return "E_TLV", version
                if (val[0], val[1]) > loader:
                    return "E_LOADER", version
            elif t == 0x0001:
                pass
            elif t & 0x8000:
                return "E_TLV", version
            off += 4 + ln
    if sig and sec < counter:
        return "E_ROLLBACK", version
    return "OK", version


def ed_check(sig, pk, msg):
    """Verify by recomputation (our signer is deterministic and we only need to judge our own corpus): decode R, s and
    check s*B == R + k*A."""
    if len(sig) != 64:
        return False
    s = int.from_bytes(sig[32:], "little")
    if s >= L:
        return False
    try:
        A = _dec(pk)
        R = _dec(sig[:32])
    except ValueError:
        return False
    k = _h(sig[:32] + pk + msg) % L
    return _enc(_mul(s, B)) == _enc(_add(R, _mul(k, A)))


def _dec(b):
    y = int.from_bytes(b, "little") & ((1 << 255) - 1)
    if y >= P:
        raise ValueError
    x = _xrecover(y)
    if (x & 1) != (b[31] >> 7):
        x = P - x
    if (-x * x + y * y - 1 - D * x * x * y * y) % P:
        raise ValueError
    return (x, y, 1, x * y % P)


# ------------------------------------------------------------------------------------------------ time: offsets and windows
def parse_utc(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)


class TimeRule:
    def __init__(self, fixed=None, table=None):
        self.fixed = fixed            # minutes
        self.table = table or []      # [(utc datetime, offset minutes)] sorted

    def offset(self, u):
        if self.fixed is not None:
            return self.fixed
        off = self.table[0][1]
        for t, o in self.table:
            if u >= t:
                off = o
        return off

    def local(self, u):
        return (u + timedelta(minutes=self.offset(u))).replace(tzinfo=None)

    def start_of(self, local_naive):
        """First UTC instant whose local reading is local_naive; for a skipped reading, the end of the gap."""
        offs = sorted({self.fixed} if self.fixed is not None else {o for _, o in self.table})
        cands = []
        for o in offs:
            u = (local_naive - timedelta(minutes=o)).replace(tzinfo=timezone.utc)
            if self.offset(u) == o:
                cands.append(u)
        if cands:
            return min(cands)
        # gap: the transition inside [local - max, local - min]
        lo = (local_naive - timedelta(minutes=max(offs))).replace(tzinfo=timezone.utc)
        hi = (local_naive - timedelta(minutes=min(offs))).replace(tzinfo=timezone.utc)
        for t, _ in self.table:
            if lo <= t <= hi:
                return t
        raise ValueError("no start")


DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
GUARD = timedelta(minutes=15)


def parse_schedule(text):
    wins, fixed, changes = [], None, []
    for raw in text.splitlines():
        ln = raw.split("#", 1)[0].strip()
        if not ln:
            continue
        p = ln.split()
        if p[0] == "offset":
            sgn = -1 if p[1][0] == "-" else 1
            hh, mm = p[1][1:].split(":")
            fixed = sgn * (int(hh) * 60 + int(mm))
        elif p[0] == "window":
            name, days, start, dur = p[1], p[2], p[3], int(p[4])
            ds = set(range(7)) if days == "daily" else {DAYS.index(d) for d in days.split(",")}
            hh, mm = start.split(":")
            wins.append(dict(name=name, days=ds, h=int(hh), m=int(mm), dur=dur))
        elif p[0] == "change":
            sgn = -1 if p[2][0] == "-" else 1
            hh, mm = p[2][1:].split(":")
            changes.append((parse_utc(p[1]), sgn * (int(hh) * 60 + int(mm))))
    return wins, fixed, sorted(changes)


def window_index(wins, rule, u):
    """1-based index (schedule order) of the window blocking a swap at UTC instant u (inside [start - 15 min,
    start + duration)); the one that started first if several; 0 for none."""
    loc = rule.local(u)
    hits = []
    for day in range(-2, 2):
        d = (loc + timedelta(days=day)).date()
        for i, w in enumerate(wins):
            if d.weekday() not in w["days"]:
                continue
            st = rule.start_of(datetime(d.year, d.month, d.day, w["h"], w["m"]))
            if st - GUARD <= u < st + timedelta(minutes=w["dur"]):
                hits.append((st, i + 1))
    return min(hits)[1] if hits else 0


# ------------------------------------------------------------------------------------------------ the boot policy
CODES_ALL = CODES + ["E_BUSY"]


class Unit:
    """What boots (docs/BOOTPOLICY.md) and what the boot log records (docs/BOOTLOG.md). Write ordering is not modelled.
    stage: 1 = s1-s4 (no signatures, v1 only), 5 = signatures + rollback counter, 7 = header v2 too."""

    def __init__(self, stage, pubkeys):
        self.stage = stage
        self.sig = stage >= 5
        self.v2 = stage >= 7
        self.loader = (1, 1) if self.v2 else (1, 0)
        self.pub = pubkeys
        self.board = "B2"
        self.slots = {"A": None, "B": None}
        self.active, self.state, self.trial, self.pending = "A", "confirmed", 0, None
        self.counter = 0
        self.now = 0
        self.wins, self.rule = [], TimeRule(fixed=60)
        self.events = []     # (event, slot or None, version tuple, arg)
        self.sms_number = None
        self.sms = []
        self.out = []

    def other(self, s=None):
        return "B" if (s or self.active) == "A" else "A"

    def _ver(self, slot):
        return self.slots[slot]["ver"]

    def provision(self, blob, board="B2"):
        self.board = board
        code, ver = verify(blob, board, 0, self.pub, self.loader, self.v2, self.sig)
        assert code == "OK", code
        self.slots = {"A": dict(ver=ver, counter=struct.unpack_from("<I", blob, 16)[0]), "B": None}
        self.active, self.state, self.trial, self.pending = "A", "confirmed", 0, None
        self.counter = self.slots["A"]["counter"] if self.sig else 0
        self.events = []
        self.wins, self.rule = [], TimeRule(fixed=60)
        self.sms_number = None

    def install(self, blob):
        if self.state == "trial":
            code = "E_BUSY"
        else:
            code, ver = verify(blob, self.board, self.counter, self.pub, self.loader, self.v2, self.sig)
        if code != "OK":
            self.events.append(("REFUSED", None, (0, 0, 0), CODES_ALL.index(code)))
            self.out.append(f"install: {code}")
            return code
        tgt = self.other()
        self.slots[tgt] = dict(ver=ver, counter=struct.unpack_from("<I", blob, 16)[0])
        self.pending = tgt
        self.events.append(("INSTALL", tgt, ver, 0))
        self.out.append("install: OK")
        return "OK"

    def boot(self):
        if self.state == "trial":
            if self.trial >= 3:
                bad = self.active
                self.events.append(("ROLLBACK", bad, self._ver(bad), 0))
                if self.sms_number and self.stage < 8:
                    self.sms.append(f"SMS {self.sms_number} ROLLBACK {vstr(self._ver(bad))}")
                self.slots[bad] = None
                self.active, self.state, self.trial = self.other(), "confirmed", 0
            else:
                self.trial += 1
        elif self.pending:
            u = datetime.fromtimestamp(self.now, timezone.utc)
            idx = window_index(self.wins, self.rule, u)
            if idx:
                self.events.append(("DEFER", self.pending, self._ver(self.pending), idx))
            else:
                self.events.append(("SWAP", self.pending, self._ver(self.pending), 0))
                self.active, self.pending, self.state, self.trial = self.pending, None, "trial", 1
        self.events.append(("BOOT", self.active, self._ver(self.active), self.trial if self.state == "trial" else 0))

    def confirm(self):
        if self.state == "trial":
            self.state, self.trial = "confirmed", 0
            if self.sig:
                self.counter = max(self.counter, self.slots[self.active]["counter"])
            self.events.append(("CONFIRM", self.active, self._ver(self.active), 0))

    def status(self):
        pend = f"{self.pending}:{vstr(self._ver(self.pending))}" if self.pending else "-"
        return f"slot={self.active} version={vstr(self._ver(self.active))} state={self.state} pending={pend}"

    def run(self, text, folder):
        """Run a script (docs/SIM.md); returns the checked output lines (install:, slot=, window=)."""
        self.out = []
        for raw in text.splitlines():
            ln = raw.split("#", 1)[0].strip()
            if not ln:
                continue
            p = ln.split()
            c = p[0]
            if c == "provision":
                board = p[2].split("=")[1] if len(p) > 2 else "B2"
                self.provision(open(f"{folder}/{p[1]}", "rb").read(), board)
            elif c == "time":
                self.now = int(parse_utc(p[1]).timestamp())
            elif c == "install":
                self.install(open(f"{folder}/{p[1]}", "rb").read())
            elif c in ("reboot", "crash"):
                self.boot()
            elif c == "confirm":
                self.confirm()
            elif c == "status":
                self.out.append(self.status())
            elif c == "schedule":
                self.wins, fixed, changes = parse_schedule(open(f"{folder}/{p[1]}").read())
                self.rule = TimeRule(fixed=fixed) if not changes else TimeRule(table=[(datetime(1970, 1, 1, tzinfo=timezone.utc), fixed)] + changes)
            elif c == "window":
                u = datetime.fromtimestamp(self.now, timezone.utc)
                idx = window_index(self.wins, self.rule, u)
                self.out.append(f"window={self.wins[idx - 1]['name'] if idx else '-'}")
            elif c == "sms":
                self.sms_number = p[1]
            else:
                raise ValueError(ln)
        return self.out


# ------------------------------------------------------------------------------------------------ boot log records
EVENTS = {1: "BOOT", 2: "INSTALL", 3: "REFUSED", 4: "SWAP", 5: "DEFER", 6: "CONFIRM", 7: "ROLLBACK"}
EV_NUM = {v: k for k, v in EVENTS.items()}
LOG_SECTORS, SECTOR, REC = 8, 4096, 32
PER_SECTOR = SECTOR // REC


def record(seq, utc, event, slot, version, arg):
    r = bytearray(32)
    struct.pack_into("<BBII", r, 0, 0xB1, EV_NUM[event], seq, utc)
    struct.pack_into("<BBHBB", r, 10, version[0], version[1], version[2], {"A": 0, "B": 1, None: 0xFF}[slot], arg)
    struct.pack_into("<I", r, 28, zlib.crc32(bytes(r[:28])) & 0xFFFFFFFF)
    return bytes(r)


def detail(event, arg):
    if event == "BOOT":
        return f"trial={arg}" if arg else ""
    if event == "REFUSED":
        return f"code={CODES_ALL[arg]}" if arg < len(CODES_ALL) else f"code={arg}"
    if event == "DEFER":
        return f"window={arg}"
    return ""


class Ring:
    """The boot log ring as docs/BOOTLOG.md describes it (32 KiB, records in order, a sector erased before its first
    record)."""

    def __init__(self):
        self.buf = bytearray(b"\xff" * LOG_SECTORS * SECTOR)
        self.pos = 0
        self.seq = 1

    def append(self, utc, event, slot, version, arg, torn=False):
        if self.pos % PER_SECTOR == 0:
            s = self.pos // PER_SECTOR
            self.buf[s * SECTOR:(s + 1) * SECTOR] = b"\xff" * SECTOR
        r = record(self.seq, utc, event, slot, version, arg)
        off = self.pos * REC
        self.buf[off:off + (16 if torn else 32)] = r[:16] if torn else r
        self.seq += 1
        self.pos = (self.pos + 1) % (LOG_SECTORS * PER_SECTOR)

    def torn_erase(self):
        """Power lost while erasing the sector the next record goes to: the first half is erased, the rest is old."""
        s = self.pos // PER_SECTOR
        self.buf[s * SECTOR:s * SECTOR + SECTOR // 2] = b"\xff" * (SECTOR // 2)


def decode(dump):
    """-> (rows, torn count). rows: (seq, utc, event, slot, version, detail) sorted by seq."""
    if len(dump) == 1024 * 1024:
        dump = dump[0x13000:0x1B000]
    rows, torn = [], 0
    for off in range(0, len(dump), REC):
        r = dump[off:off + REC]
        if r[0] != 0xB1:
            continue
        if zlib.crc32(r[:28]) & 0xFFFFFFFF != struct.unpack_from("<I", r, 28)[0]:
            torn += 1
            continue
        ev, seq, utc = struct.unpack_from("<BII", r, 1)
        ma, mi, pa, slot, arg = struct.unpack_from("<BBHBB", r, 10)
        e = EVENTS.get(ev, f"EVENT{ev}")
        t = datetime.fromtimestamp(utc, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        rows.append((seq, t, e, {0: "A", 1: "B"}.get(slot, "-"), f"{ma}.{mi}.{pa}", detail(e, arg)))
    rows.sort()
    return rows, torn


def log_csv(rows):
    return "seq,utc,event,slot,version,detail\n" + "".join(",".join(map(str, r)) + "\n" for r in rows)


def log_summary(rows, torn):
    if not rows:
        return f"records=0 torn={torn} first_seq=- last_seq=-"
    return f"records={len(rows)} torn={torn} first_seq={rows[0][0]} last_seq={rows[-1][0]}"


# ------------------------------------------------------------------------------------------------ rollout
def parse_rollout(text):
    """-> conf dict, or raises ValueError('line N: why')."""
    conf = dict(release=None, salt=None, canary=[], exclude=[], rings=[])
    total = 0
    for n, raw in enumerate(text.splitlines(), 1):
        ln = raw.split("#", 1)[0].strip()
        if not ln:
            continue
        p = ln.split()
        if p[0] == "release":
            conf["release"] = p[1]
        elif p[0] == "salt":
            conf["salt"] = p[1]
        elif p[0] == "canary":
            conf["canary"] += p[1:]
        elif p[0] == "exclude":
            until = None
            if len(p) == 5 and p[3] == "until":
                until = p[4]
            elif len(p) != 3:
                raise ValueError(f"line {n}: exclude needs FIELD VALUE [until DATE]")
            if p[1] not in ("board", "region"):
                raise ValueError(f"line {n}: unknown field {p[1]}")
            conf["exclude"].append(dict(field=p[1], value=p[2], until=until))
        elif p[0] == "ring":
            if conf["rings"] and conf["rings"][-1][1] is None:
                raise ValueError(f"line {n}: ring after the rest ring")
            if p[2] == "rest":
                conf["rings"].append((p[1], None))
            else:
                pct = int(p[2].rstrip("%"))
                total += pct
                if total > 100:
                    raise ValueError(f"line {n}: rings add up to {total}%")
                conf["rings"].append((p[1], pct))
        else:
            raise ValueError(f"line {n}: unknown keyword {p[0]}")
    return conf


def assign(units, conf, today):
    """units: list of dicts (unit_id, farm, region, board, version). Returns {unit_id: canary | ring | excluded}."""
    out, eligible = {}, []
    for u in units:
        reason = None
        for ex in conf["exclude"]:
            if u[ex["field"]] == ex["value"] and (ex["until"] is None or today < ex["until"]):
                reason = ex["field"]
        if reason:
            out[u["unit_id"]] = "excluded"
        elif u["unit_id"] in conf["canary"]:
            out[u["unit_id"]] = "canary"
        else:
            eligible.append(u["unit_id"])
    eligible.sort(key=lambda x: hashlib.sha512(f"{conf['salt']}:{x}".encode()).hexdigest())
    n, i = len(eligible), 0
    for ring, pct in conf["rings"]:
        k = n - i if pct is None else min(n - i, math.ceil(n * pct / 100))
        for x in eligible[i:i + k]:
            out[x] = ring
        i += k
    for x in eligible[i:]:
        out[x] = "held"
    return out
