"""Reference model of cdledger (next50 card #38): Fiona's controlled-drugs register as specified in samples/docs/.
Pure stdlib Python. Quantities are Fractions (never floats). Used by cdgen.py to build registers and the truth.

Final semantics (all ten sessions). Fixtures for early sessions never touch the parts later sessions add (clock-change
hours, offsets, PIN after the cut-off, sites), so the final model gives the early sessions' answers too; cdgen.py
asserts that where it matters.
"""
import base64
import csv
import datetime as dt
import hashlib
import io
import re
from fractions import Fraction

import p256

ZERO_HASH = "0" * 64
KINDS = ("RECEIVE", "ISSUE", "ADMIN", "WASTE", "RETURN", "DESTROY", "CHECK", "CORRECT", "TRANSFER")
EFFECT_KINDS = ("RECEIVE", "ISSUE", "ADMIN", "WASTE", "RETURN", "DESTROY", "TRANSFER")
WITNESS_REQUIRED = ("ISSUE", "ADMIN", "WASTE", "RETURN", "DESTROY", "CHECK", "CORRECT", "TRANSFER")
ROLES = {  # kind: (by roles, witness roles)
    "RECEIVE": ({"PHARM", "PTECH"}, {"PHARM", "PTECH"}),
    "ISSUE": ({"PHARM", "PTECH"}, {"RN", "RM", "ODP"}),
    "ADMIN": ({"RN", "RM", "ODP", "DR"}, {"RN", "RM", "ODP", "DR", "PHARM", "AGY"}),
    "WASTE": ({"RN", "RM", "ODP", "DR"}, {"RN", "RM", "ODP", "DR", "PHARM", "AGY"}),
    "RETURN": ({"RN", "RM", "ODP"}, {"PHARM", "PTECH"}),
    "DESTROY": ({"PHARM"}, {"AW"}),
    "CHECK": ({"RN", "RM", "ODP", "PHARM", "PTECH"}, {"RN", "RM", "ODP", "PHARM", "PTECH", "AGY"}),
    "CORRECT": ({"PHARM", "RN", "RM"}, {"PHARM", "PTECH", "RN", "RM", "ODP"}),
    "TRANSFER": ({"PHARM"}, {"PHARM", "PTECH"}),
}
COUNT_UNITS = ("tab", "cap", "amp", "patch")
PIN_CUTOFF = dt.date(2026, 9, 14)  # s8: PIN witnesses valid only on entries dated before this
BATCH_HEADER = "kind,location,product,qty,when,by,witness,patient,ref,note,sig_by,sig_wit"
VERIFY_ORDER = ("SYNTAX", "SEQ", "LINK", "HASH", "TIME", "KEY", "SIG_BY", "SIG_WIT", "RULE", "STOCK")


class Refused(Exception):
    def __init__(self, line, code):
        super().__init__(f"refused line={line} code={code}")
        self.line, self.code = line, code


# ---------------------------------------------------------------- numbers

def fmt(q: Fraction) -> str:
    """Plain decimal, no exponent, no trailing zeros, '0' for zero, '-' sign for negatives."""
    q = Fraction(q)
    neg = q < 0
    q = abs(q)
    k = 0
    # find smallest k with q * 10**k integral
    while (q * 10 ** k).denominator != 1:
        k += 1
        if k > 30:
            raise ValueError(f"not a terminating decimal: {q}")
    n = q * 10 ** k
    s = str(n.numerator)
    if k:
        s = s.rjust(k + 1, "0")
        s = s[:-k] + "." + s[-k:]
    return ("-" if neg and q else "") + s


def dec(s: str) -> Fraction:
    return Fraction(s)


def decimals(s: str) -> int:
    return len(s.split(".")[1]) if "." in s else 0


# ---------------------------------------------------------------- UK time (docs/REGISTER.md, docs/CLOCKS.md)

UTC = dt.timezone.utc


def _last_sunday(y, m):
    d = dt.date(y, m, 31)
    return d - dt.timedelta(days=(d.weekday() + 1) % 7)


def bst_bounds(y):
    a = _last_sunday(y, 3)
    b = _last_sunday(y, 10)
    return (dt.datetime(a.year, a.month, a.day, 1, 0, tzinfo=UTC), dt.datetime(b.year, b.month, b.day, 1, 0, tzinfo=UTC))


def uk_offset(u: dt.datetime) -> int:
    a, b = bst_bounds(u.year)
    return 1 if a <= u < b else 0


def local_candidates(naive: dt.datetime):
    """UTC instants a naive UK local time can mean, earlier first: [] (skipped), [one] or [BST, GMT] (repeated)."""
    out = []
    for off in (1, 0):
        u = (naive - dt.timedelta(hours=off)).replace(tzinfo=UTC)
        if uk_offset(u) == off:
            out.append(u)
    return out


def to_local(u: dt.datetime) -> str:
    off = uk_offset(u)
    t = (u + dt.timedelta(hours=off)).replace(tzinfo=None)
    return t.strftime("%Y-%m-%dT%H:%M") + ("+01:00" if off else "+00:00")


def local_date(u: dt.datetime) -> dt.date:
    return (u + dt.timedelta(hours=uk_offset(u))).date()


def parse_utc(s: str) -> dt.datetime:
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def utc_str(u: dt.datetime) -> str:
    return u.strftime("%Y-%m-%dT%H:%M:%SZ")


WHEN_RE = re.compile(r"^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d)(\+0[01]:00)?$")


def parse_when(s):
    """(naive datetime, offset hours or None) or None if malformed."""
    m = WHEN_RE.match(s)
    if not m:
        return None
    try:
        naive = dt.datetime(int(m[1]), int(m[2]), int(m[3]), int(m[4]), int(m[5]))
    except ValueError:
        return None
    off = None if m[6] is None else int(m[6][2])
    return naive, off


class WhenResolver:
    """docs/CLOCKS.md: resolves the `when` of one batch's entries in order. A naive time in the repeated hour
    (01:00-01:59 on the last Sunday of October) is the first (BST) one, unless the batch has already passed the change
    (an earlier entry of the batch is at or after 01:00Z that day) or it is earlier than the previous entry of the
    batch that fell in the repeated hour (the clocks went back between them). Skipped local times are E_TIME; an
    explicit offset must be the UK's offset at that instant (E_TIME otherwise)."""

    def __init__(self):
        self.passed = set()   # change instants the batch has reached
        self.last_rep = {}    # change instant -> naive time of the previous repeated-hour entry

    def resolve(self, s):
        p = parse_when(s)
        if p is None:
            return None, "SYNTAX"
        naive, off = p
        change = bst_bounds(naive.year)[1]
        cands = local_candidates(naive)
        repeated = len(cands) == 2
        if off is not None:
            u = (naive - dt.timedelta(hours=off)).replace(tzinfo=UTC)
            if uk_offset(u) != off:
                return None, "TIME"
        elif not cands:
            return None, "TIME"
        elif not repeated:
            u = cands[0]
        else:
            prev = self.last_rep.get(change)
            u = cands[1] if (change in self.passed or (prev is not None and naive < prev)) else cands[0]
        if repeated:
            self.last_rep[change] = naive
        if u >= bst_bounds(u.year)[1]:
            self.passed.add(bst_bounds(u.year)[1])
        return u, None


# ---------------------------------------------------------------- escaping, lines

def esc(s: str) -> str:
    return s.replace("%", "%25").replace("|", "%7C").replace("\n", "%0A").replace("\r", "%0D")


def unesc(s: str) -> str:
    return s.replace("%0D", "\r").replace("%0A", "\n").replace("%7C", "|").replace("%25", "%")


ENTRY_FIELDS = ("kind", "location", "product", "qty", "when", "by", "witness", "patient", "ref", "note")


def statement(e: dict) -> bytes:
    return "|".join(esc(e[f]) for f in ENTRY_FIELDS).encode("utf-8")


def chk_statement(seq: int, prev: str) -> bytes:
    return f"CHECKPOINT|{seq}|{prev}".encode()


def b64(sig: bytes) -> str:
    return base64.b64encode(sig).decode()


def unb64(s: str):
    try:
        b = base64.b64decode(s, validate=True)
    except Exception:
        return None
    return b if len(b) == 64 else None


# ---------------------------------------------------------------- config (a register folder)

def read_csv_text(text):
    rows = list(csv.reader(io.StringIO(text)))
    head = rows[0]
    return [dict(zip(head, r)) for r in rows[1:] if r]


def parse_strength(strength: str, unit: str):
    """mg content per unit (Fraction) or None (patches). For mL products: mg per mL."""
    s = strength.strip()
    m = re.fullmatch(r"([\d.]+) (mg|microgram)(?:/([\d.]*) ?mL)?", s)
    if not m:
        m2 = re.fullmatch(r"([\d.]+) microgram/h", s)
        if m2:
            return None
        raise ValueError(strength)
    amt = dec(m[1]) / (1000 if m[2] == "microgram" else 1)
    if unit == "mL":
        vol = dec(m[3]) if m[3] else Fraction(1)
        return amt / vol
    return amt  # per tab/cap/amp: amount in the strength (an ampoule's whole content)


class Config:
    def __init__(self, formulary_csv, locations_csv, staff_csv, pubkeys: dict, register_pub=None):
        self.products = {}
        for r in read_csv_text(formulary_csv):
            self.products[r["code"]] = dict(r, mg=parse_strength(r["strength"], r["unit"]))
        self.locations = {}
        for r in read_csv_text(locations_csv):
            self.locations[r["code"]] = dict(r, site=r.get("site") or "HOME")
        self.staff = {r["id"]: r for r in read_csv_text(staff_csv)}
        self.pubkeys = pubkeys          # staff id -> (x, y)
        self.register_pub = register_pub

    def pharmacy_of(self, loc):
        site = self.locations[loc]["site"]
        for c, r in self.locations.items():
            if r["kind"] == "pharmacy" and r["site"] == site:
                return c
        return None

    def staff_valid(self, sid, day: dt.date):
        r = self.staff.get(sid)
        if not r:
            return False
        if r["valid_from"] and day < dt.date.fromisoformat(r["valid_from"]):
            return False
        if r["valid_to"] and day > dt.date.fromisoformat(r["valid_to"]):
            return False
        return True


# ---------------------------------------------------------------- quantities

QTY_RE = re.compile(r"^(\d+(?:\.\d+)?) (tab|cap|amp|patch|mL|mg|microgram)$")


def qty_units(cfg: Config, e: dict):
    """Quantity in the product's unit (Fraction) or raises 'UNITS'."""
    m = QTY_RE.match(e["qty"])
    p = cfg.products[e["product"]]
    num, unit = m[1], m[2]
    v = dec(num)
    pu = p["unit"]
    if pu in COUNT_UNITS:
        if unit != pu or v.denominator != 1:
            raise ValueError("UNITS")
        q = v
    else:  # mL product
        if unit == "mL":
            if decimals(num) > 2:
                raise ValueError("UNITS")
            q = v
        elif unit in ("mg", "microgram"):
            mg = v / (1000 if unit == "microgram" else 1)
            q = mg / p["mg"]
            if (q * 100).denominator != 1:
                raise ValueError("UNITS")
        else:
            raise ValueError("UNITS")
    if e["kind"] == "WASTE" and pu != "mL":
        raise ValueError("UNITS")
    if q == 0 and e["kind"] not in ("CHECK", "CORRECT"):
        raise ValueError("UNITS")
    return q


# ---------------------------------------------------------------- the register

REC_FIELDS = ("seq", "at") + ENTRY_FIELDS + ("sig_by", "sig_wit", "batch", "prev", "hash")
assert len(REC_FIELDS) == 17


class Register:
    """A register in memory: records (dicts with REC_FIELDS) plus derived state."""

    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.recs = []
        self.bal = {}          # (loc, product) -> Fraction
        self.touched = set()
        self.eff_qty = {}      # seq -> effective qty (Fraction) of an effect entry (after corrections)
        self.by_seq = {}
        self.batches = set()
        self.instants = {}     # seq -> resolved UTC instant of `when`
        self.resolvers = {}    # batch id -> WhenResolver (for verify/reports)

    # ---- effects
    def effects(self, e, q):
        k, loc, p = e["kind"], e["location"], e["product"]
        if k == "RECEIVE":
            return [((loc, p), q)]
        if k == "ISSUE":
            return [((self.cfg.pharmacy_of(loc), p), -q), ((loc, p), q)]
        if k in ("ADMIN", "WASTE", "DESTROY"):
            return [((loc, p), -q)]
        if k == "RETURN":
            return [((loc, p), -q), ((self.cfg.pharmacy_of(loc), p), q)]
        if k == "TRANSFER":
            return [((e["ref"][5:], p), -q), ((loc, p), q)]
        return []

    def entry_effects(self, e, q, target=None):
        if e["kind"] == "CORRECT":
            t = target or self.by_seq[int(e["ref"][4:])]
            old = self.eff_qty[int(t["seq"])]
            new = self.effects(t, q)
            olde = dict()
            for key, v in self.effects(t, old):
                olde[key] = olde.get(key, 0) + v
            out = {}
            for key, v in new:
                out[key] = out.get(key, 0) + v
            for key, v in olde.items():
                out[key] = out.get(key, 0) - v
            return list(out.items())
        return self.effects(e, q)

    # ---- the per-entry rules (append codes); returns code or None. `state` carries in-batch balances.
    def check_entry(self, e, when_u, when_err, seq_next, *, for_verify=False, at=None, now=None, removed_pin=True):
        cfg = self.cfg
        k = e["kind"]
        # E_SYNTAX (field level)
        if k not in KINDS or not QTY_RE.match(e["qty"]) or parse_when(e["when"]) is None:
            return "E_SYNTAX"
        if k == "ADMIN":
            if not re.fullmatch(r"LG\d{6}", e["patient"]):
                return "E_SYNTAX"
        elif e["patient"]:
            return "E_SYNTAX"
        if k == "CORRECT" and (not re.fullmatch(r"seq:\d+", e["ref"]) or not e["note"].strip()):
            return "E_SYNTAX"
        if k == "TRANSFER" and not re.fullmatch(r"from:[A-Za-z0-9-]+", e["ref"]):
            return "E_SYNTAX"
        if when_err == "SYNTAX":
            return "E_SYNTAX"
        if when_err == "TIME":
            return "E_TIME"
        # E_PRODUCT
        loc = cfg.locations.get(e["location"])
        if loc is None or e["product"] not in cfg.products:
            return "E_PRODUCT"
        lk = loc["kind"]
        if k == "RECEIVE" and lk != "pharmacy":
            return "E_PRODUCT"
        if k in ("ISSUE", "ADMIN", "WASTE", "RETURN") and lk != "ward":
            return "E_PRODUCT"
        if k == "TRANSFER":
            src = cfg.locations.get(e["ref"][5:])
            if lk != "pharmacy" or src is None or src["kind"] != "pharmacy" or e["ref"][5:] == e["location"]:
                return "E_PRODUCT"
        # E_UNITS
        try:
            q = qty_units(cfg, e)
        except ValueError:
            return "E_UNITS"
        # E_WITNESS
        if k in WITNESS_REQUIRED and not e["witness"]:
            return "E_WITNESS"
        if e["witness"] and e["witness"] == e["by"]:
            return "E_WITNESS"
        day = parse_when(e["when"])[0].date()
        if not for_verify:
            # E_STAFF
            for sid in (e["by"], e["witness"]):
                if sid and not cfg.staff_valid(sid, day):
                    return "E_STAFF"
        # E_ROLE
        br, wr = ROLES[k]
        if e["by"] in cfg.staff and cfg.staff[e["by"]]["role"] not in br:
            return "E_ROLE"
        if e["witness"] and e["witness"] in cfg.staff and cfg.staff[e["witness"]]["role"] not in wr:
            return "E_ROLE"
        if not for_verify:
            # E_PIN (s8) then E_SIG
            if e["sig_wit"] == "PIN" and removed_pin:
                return "E_PIN"
            if not self.sig_ok_by(e) or not self.sig_ok_wit(e, pin_ok=not removed_pin):
                return "E_SIG"
        else:
            if e["sig_wit"] == "PIN" and day >= PIN_CUTOFF:
                return "E_PIN"
        # E_REF
        target = None
        if k == "CORRECT":
            n = int(e["ref"][4:])
            target = self.by_seq.get(n)
            if target is None or n >= seq_next or target["kind"] not in EFFECT_KINDS \
                    or target["location"] != e["location"] or target["product"] != e["product"]:
                return "E_REF"
        # E_LATE
        ref_u = at if for_verify else now
        if when_u > ref_u or day < local_date(ref_u) - dt.timedelta(days=1):
            return "E_LATE"
        # E_STOCK
        for key, d in self.entry_effects(e, q, target):
            if self.bal.get(key, 0) + d < 0:
                return "E_STOCK"
        return None

    def sig_ok_by(self, e):
        pub = self.cfg.pubkeys.get(e["by"])
        sig = unb64(e["sig_by"])
        return pub is not None and sig is not None and p256_verify(pub, statement(e), sig)

    def sig_ok_wit(self, e, pin_ok=True):
        w = e["witness"]
        if not w:
            return e["sig_wit"] == ""
        role = self.cfg.staff.get(w, {}).get("role")
        if e["sig_wit"] == "PIN":
            return pin_ok and role == "AGY"
        pub = self.cfg.pubkeys.get(w)
        sig = unb64(e["sig_wit"])
        return pub is not None and sig is not None and p256_verify(pub, statement(e), sig)

    def apply(self, rec):
        """Apply a stored, accepted entry/checkpoint record to the derived state."""
        seq = int(rec["seq"])
        self.recs.append(rec)
        self.by_seq[seq] = rec
        self.batches.add(rec["batch"])
        if rec["kind"] == "CHECKPOINT":
            return
        e = rec
        q = qty_units(self.cfg, e)
        effs = self.entry_effects(e, q)
        if e["kind"] == "CORRECT":
            self.eff_qty[int(e["ref"][4:])] = q
        elif e["kind"] in EFFECT_KINDS:
            self.eff_qty[seq] = q
        for key, d in effs:
            self.bal[key] = self.bal.get(key, 0) + d
            self.touched.add(key)
        self.touched.add((e["location"], e["product"]))
        r = self.resolvers.setdefault(e["batch"], WhenResolver())
        self.instants[seq] = r.resolve(e["when"])[0]

    def head(self):
        return self.recs[-1]["hash"] if self.recs else ZERO_HASH

    def last_at(self):
        return self.recs[-1]["at"] if self.recs else None


def p256_verify(pub, msg, sig, _cache={}):
    k = (pub, msg, sig)
    if k not in _cache:
        _cache[k] = p256.verify(pub, msg, sig)
    return _cache[k]


SIGN_CACHE = {}


def sign(d, msg):
    k = (d, msg)
    if k not in SIGN_CACHE:
        s = p256.sign(d, msg)
        SIGN_CACHE[k] = s
        p256_verify.__defaults__[0][(p256.pub_of_cached(d), msg, s)] = True
    return SIGN_CACHE[k]


_PUB = {}


def _pub_of_cached(d):
    if d not in _PUB:
        _PUB[d] = p256.pub_of(d)
    return _PUB[d]


p256.pub_of_cached = _pub_of_cached


def rec_line(rec) -> str:
    body = "|".join(esc(rec[f]) if f in ENTRY_FIELDS else rec[f] for f in REC_FIELDS[:-1])
    return body + "|" + rec["hash"]


def seal(rec):
    body = "|".join(esc(rec[f]) if f in ENTRY_FIELDS else rec[f] for f in REC_FIELDS[:-1])
    rec["hash"] = hashlib.sha256(body.encode("utf-8")).hexdigest()
    return rec


def serialize(reg: Register) -> bytes:
    return "".join(rec_line(r) + "\n" for r in reg.recs).encode("utf-8")


# ---------------------------------------------------------------- batches

def parse_batch(text: str):
    """-> (batch id, [(line number, entry dict)]) or raises Refused for line 1/2 syntax."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    m = re.fullmatch(r"batch,([A-Za-z0-9-]{1,40})", lines[0] if lines else "")
    if not m:
        raise Refused(1, "E_SYNTAX")
    if len(lines) < 2 or lines[1] != BATCH_HEADER:
        raise Refused(2, "E_SYNTAX")
    if len(lines) < 3:
        raise Refused(2, "E_SYNTAX")
    out = []
    for i, ln in enumerate(lines[2:], start=3):
        rows = list(csv.reader([ln]))
        r = rows[0] if rows else []
        if len(r) != 12:
            out.append((i, None))
            continue
        e = dict(zip(ENTRY_FIELDS + ("sig_by", "sig_wit"), r))
        out.append((i, e))
    return m[1], out


def append(reg: Register, text: str, now: str, reg_key=None, *, seal_batches=True, removed_pin=True):
    """Append a batch. Returns the stdout line. Raises Refused (nothing changed)."""
    bid, rows = parse_batch(text)
    if bid in reg.batches:
        raise Refused(1, "E_DUPBATCH")
    now_u = parse_utc(now)
    # dry run on a copy of the derived balances
    saved = (dict(reg.bal), dict(reg.eff_qty))
    resolver = WhenResolver()
    seq_next = len(reg.recs) + 1
    staged = []
    try:
        for ln, e in rows:
            if e is None:
                raise Refused(ln, "E_SYNTAX")
            u, err = resolver.resolve(e["when"]) if parse_when(e["when"]) else (None, "SYNTAX")
            code = reg.check_entry(e, u, err, seq_next + len(staged), now=now_u, removed_pin=removed_pin)
            if code:
                raise Refused(ln, code)
            q = qty_units(reg.cfg, e)
            for key, d in reg.entry_effects(e, q):
                reg.bal[key] = reg.bal.get(key, 0) + d
            if e["kind"] == "CORRECT":
                reg.eff_qty[int(e["ref"][4:])] = q
            staged.append(e)
    finally:
        reg.bal, reg.eff_qty = saved
    first = len(reg.recs) + 1
    for e in staged:
        rec = dict(e, seq=str(len(reg.recs) + 1), at=now, batch=bid, prev=reg.head())
        reg.apply(seal(rec))
    last = len(reg.recs)
    if seal_batches:
        seq = len(reg.recs) + 1
        prev = reg.head()
        rec = {f: "" for f in REC_FIELDS}
        rec.update(seq=str(seq), at=now, kind="CHECKPOINT", by="REGISTER", batch=bid, prev=prev,
                   sig_by=b64(sign(reg_key, chk_statement(seq, prev))))
        reg.apply(seal(rec))
    return f"appended {len(staged)} entries seq {first}-{last}"


# ---------------------------------------------------------------- verify (docs/VERIFY.md, docs/INSPECTOR.md)

HEX64 = re.compile(r"^[0-9a-f]{64}$")
AT_RE = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")


def verify(cfg: Config, data: bytes, anchor=None):
    """-> output line. anchor: (seq, hash) or None."""
    reg = Register(cfg)
    if data and not data.endswith(b"\n"):
        raw = data.split(b"\n")
    else:
        raw = data.split(b"\n")[:-1] if data else []
    prev_hash, prev_at = ZERO_HASH, None
    entries = chks = 0

    def fail(i, seq, reason):
        return f"FAIL line={i} seq={seq} reason={reason}"

    for i, b in enumerate(raw, start=1):
        try:
            line = b.decode("utf-8")
        except UnicodeDecodeError:
            return fail(i, "-", "SYNTAX")
        f = line.split("|")
        seqs = f[0] if f and re.fullmatch(r"\d+", f[0]) else "-"
        if len(f) != 17:
            return fail(i, seqs, "SYNTAX")
        rec = {k: (unesc(v) if k in ENTRY_FIELDS else v) for k, v in zip(REC_FIELDS, f)}
        if seqs == "-" or not AT_RE.match(rec["at"]) or rec["kind"] not in KINDS + ("CHECKPOINT",) \
                or not HEX64.match(rec["prev"]) or not HEX64.match(rec["hash"]):
            return fail(i, seqs, "SYNTAX")
        try:
            parse_utc(rec["at"])
        except ValueError:
            return fail(i, seqs, "SYNTAX")
        if int(rec["seq"]) != len(reg.recs) + 1:
            return fail(i, seqs, "SEQ")
        if rec["prev"] != prev_hash:
            return fail(i, seqs, "LINK")
        body = line.rsplit("|", 1)[0]
        if hashlib.sha256(body.encode("utf-8")).hexdigest() != rec["hash"]:
            return fail(i, seqs, "HASH")
        if prev_at is not None and rec["at"] < prev_at:
            return fail(i, seqs, "TIME")
        if rec["kind"] == "CHECKPOINT":
            if rec["by"] != "REGISTER":
                return fail(i, seqs, "KEY")
            sig = unb64(rec["sig_by"])
            if cfg.register_pub is None or sig is None or \
                    not p256_verify(cfg.register_pub, chk_statement(int(rec["seq"]), rec["prev"]), sig):
                return fail(i, seqs, "SIG_BY")
            if rec["sig_wit"]:
                return fail(i, seqs, "SIG_WIT")
            if any(rec[k] for k in ENTRY_FIELDS if k not in ("by", "kind")):
                return fail(i, seqs, "RULE")
            reg.apply(rec)
            chks += 1
        else:
            pw = parse_when(rec["when"])
            day = pw[0].date() if pw else None
            for sid in (rec["by"], rec["witness"]):
                if not sid:
                    continue
                if sid not in cfg.staff or (day and not cfg.staff_valid(sid, day)):
                    return fail(i, seqs, "KEY")
                if sid not in cfg.pubkeys and not (sid == rec["witness"] and rec["sig_wit"] == "PIN"):
                    return fail(i, seqs, "KEY")
            if not rec["by"]:
                return fail(i, seqs, "KEY")
            if not reg.sig_ok_by(rec):
                return fail(i, seqs, "SIG_BY")
            if not reg.sig_ok_wit(rec, pin_ok=True):
                return fail(i, seqs, "SIG_WIT")
            r = reg.resolvers.setdefault(rec["batch"], WhenResolver())
            u, err = r.resolve(rec["when"]) if pw else (None, "SYNTAX")
            code = reg.check_entry(rec, u, err, int(rec["seq"]), for_verify=True, at=parse_utc(rec["at"]))
            if code == "E_STOCK":
                return fail(i, seqs, "STOCK")
            if code:
                return fail(i, seqs, "RULE")
            _apply_no_resolve(reg, rec, u)
            entries += 1
        prev_hash, prev_at = rec["hash"], rec["at"]
        if anchor and int(rec["seq"]) == anchor[0] and rec["hash"] != anchor[1]:
            return fail(i, seqs, "ANCHOR")
    if anchor and anchor[0] > len(reg.recs):
        return f"FAIL line={len(raw) + 1} seq=- reason=ANCHOR"
    return f"OK entries={entries} checkpoints={chks} head={prev_hash}"


def _apply_no_resolve(reg, rec, u):
    seq = int(rec["seq"])
    reg.recs.append(rec)
    reg.by_seq[seq] = rec
    reg.batches.add(rec["batch"])
    q = qty_units(reg.cfg, rec)
    effs = reg.entry_effects(rec, q)
    if rec["kind"] == "CORRECT":
        reg.eff_qty[int(rec["ref"][4:])] = q
    elif rec["kind"] in EFFECT_KINDS:
        reg.eff_qty[seq] = q
    for key, d in effs:
        reg.bal[key] = reg.bal.get(key, 0) + d
        reg.touched.add(key)
    reg.touched.add((rec["location"], rec["product"]))
    reg.instants[seq] = u


def load(cfg: Config, data: bytes) -> Register:
    """Load a register known to be valid (as written by append)."""
    reg = Register(cfg)
    for b in data.split(b"\n")[:-1]:
        line = b.decode("utf-8")
        f = line.split("|")
        rec = {k: (unesc(v) if k in ENTRY_FIELDS else v) for k, v in zip(REC_FIELDS, f)}
        reg.apply(rec)
    return reg


# ---------------------------------------------------------------- reports

def _csv(rows):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    for r in rows:
        w.writerow(r)
    return s.getvalue()


def balance_csv(reg: Register, site=None):
    rows = [["location", "product", "unit", "balance"]]
    for (loc, p) in sorted(reg.touched):
        if site and reg.cfg.locations[loc]["site"] != site:
            continue
        rows.append([loc, p, reg.cfg.products[p]["unit"], fmt(reg.bal.get((loc, p), 0))])
    return _csv(rows)


def totals_csv(reg: Register, site=None):
    acc = {}
    for (loc, p) in reg.touched:
        if site and reg.cfg.locations[loc]["site"] != site:
            continue
        pr = reg.cfg.products[p]
        if pr["mg"] is None:
            continue
        key = (loc, pr["drug"])
        acc[key] = acc.get(key, 0) + reg.bal.get((loc, p), 0) * pr["mg"]
    rows = [["location", "drug", "mg"]] + [[l, d, fmt(v)] for (l, d), v in sorted(acc.items())]
    return _csv(rows)


def _replay_states(reg: Register):
    """Yield (rec, balances-after dict) in seq order (non-checkpoints)."""
    r2 = Register(reg.cfg)
    for rec in reg.recs:
        if rec["kind"] == "CHECKPOINT":
            r2.recs.append(rec)
            r2.by_seq[int(rec["seq"])] = rec
            continue
        before = None
        if rec["kind"] == "CHECK":
            before = r2.bal.get((rec["location"], rec["product"]), 0)
        _apply_no_resolve(r2, rec, reg.instants.get(int(rec["seq"])))
        yield rec, r2, before


def checks_csv(reg: Register):
    rows = [["seq", "location", "product", "balance", "counted", "difference"]]
    disc = 0
    for rec, r2, before in _replay_states(reg):
        if rec["kind"] != "CHECK":
            continue
        q = qty_units(reg.cfg, rec)
        d = q - before
        disc += d != 0
        rows.append([rec["seq"], rec["location"], rec["product"], fmt(before), fmt(q), fmt(d)])
    return _csv(rows), f"checks={len(rows) - 1} discrepancies={disc}"


def _rows_for(reg, loc, product, window=None):
    out = []
    r2 = Register(reg.cfg)
    for rec in reg.recs:
        if rec["kind"] == "CHECKPOINT":
            r2.recs.append(rec)
            r2.by_seq[int(rec["seq"])] = rec
            continue
        seq = int(rec["seq"])
        before = r2.bal.get((rec["location"], rec["product"]), 0)
        q = qty_units(reg.cfg, rec)
        effs = r2.entry_effects(rec, q)
        _apply_no_resolve(r2, rec, reg.instants.get(seq))
        if product and rec["product"] != product:
            continue
        mine = [d for (l, p), d in effs if l == loc]
        if rec["kind"] == "CHECK":
            if rec["location"] != loc:
                continue
            delta = None
        elif rec["kind"] == "CORRECT":
            if rec["location"] != loc and not mine:
                continue
            delta = sum(mine) if mine else Fraction(0)
        else:
            if not mine:
                continue
            delta = sum(mine)
        u = reg.instants[seq]
        if window and not (window[0] <= u < window[1]):
            continue
        out.append((rec, u, delta, r2.bal.get((loc, rec["product"]), 0), before))
    return out


def _inout(delta):
    if delta is None or delta == 0:
        return "", ""
    return (fmt(delta), "") if delta > 0 else ("", fmt(-delta))


def page_csv(reg: Register, loc, product):
    rows = [["seq", "when", "kind", "in", "out", "balance", "counted", "by", "witness", "patient", "ref", "note"]]
    for rec, u, delta, bal, before in _rows_for(reg, loc, product):
        i, o = _inout(delta)
        counted = fmt(qty_units(reg.cfg, rec)) if rec["kind"] == "CHECK" else ""
        rows.append([rec["seq"], to_local(u), rec["kind"], i, o, fmt(bal), counted, rec["by"], rec["witness"],
                     rec["patient"], rec["ref"], rec["note"]])
    return _csv(rows)


def shift_window(date: dt.date, shift: str):
    def inst(d, h):
        c = local_candidates(dt.datetime(d.year, d.month, d.day, h, 0))
        return c[0]
    if shift == "day":
        return inst(date, 8), inst(date, 20)
    return inst(date, 20), inst(date + dt.timedelta(days=1), 8)


def shift_csv(reg: Register, loc, date: dt.date, shift: str):
    a, b = shift_window(date, shift)
    rows = [["seq", "when", "kind", "product", "in", "out", "balance", "by", "witness"]]
    for rec, u, delta, bal, before in _rows_for(reg, loc, None, (a, b)):
        i, o = _inout(delta)
        rows.append([rec["seq"], to_local(u), rec["kind"], rec["product"], i, o, fmt(bal), rec["by"], rec["witness"]])
    hours = int((b - a).total_seconds() // 3600)
    return _csv(rows), f"shift {loc} {date.isoformat()} {shift} hours={hours} entries={len(rows) - 1}"
