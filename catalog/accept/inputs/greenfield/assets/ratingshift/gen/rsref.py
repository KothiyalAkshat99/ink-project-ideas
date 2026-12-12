"""QA reference for ratingshift: the rules the idea file states, written once in plain Python (stdlib only).

Used by rsgen.py to write truth/. Not shipped to the persona. Rules:
- Base rating (USGS RDB layout): logarithmic expansion log Q linear in log(h - e) between table points, e = the
  offset of the segment (OFFSET1 below BREAKPOINT1, OFFSET2 from BREAKPOINT1 up, ...), chosen by the segment's lower
  point; a segment whose lower point is at or below its offset, or EXPANSION="linear", is linear. A stage outside the
  table is out of rating (no value).
- Shifts: per station and rating; points stage:shift (1-3), linear between points in stage, constant beyond; a shift
  holds from its effective time; "prorate" shifts move linearly in time to the next shift of the same rating, "hold"
  shifts stay until the next one; no shift before the first; proration never crosses a rating change.
- Q = base(h + shift(h, t)) with the rating in effect at t (latest BEGIN <= t).
- Published rounding: 3 significant figures, never more than 2 decimals, half away from zero; stage 2 decimals.
"""
import math
import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP

UTC = timezone.utc


def parse_dt(s):
    s = s.strip().replace(" ", "T")
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    if re.fullmatch(r"\d{14}", s):
        return datetime.strptime(s, "%Y%m%d%H%M%S")
    d = datetime.fromisoformat(s)
    return d


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


class Rating:
    def __init__(self, path=None, text=None):
        text = text if text is not None else open(path, encoding="utf-8").read()
        self.text = text
        g = lambda pat: re.findall(pat, text)
        self.offsets = [float(x) for x in g(r"OFFSET\d+=([-\d.E+]+)")]
        self.breaks = [float(x) for x in g(r"BREAKPOINT\d+=([-\d.E+]+)")]
        exp = g(r'RATING EXPANSION="(\w+)"')
        self.expansion = exp[0] if exp else "logarithmic"
        rid = g(r'RATING ID="\s*([^"]*?)\s*"')
        self.id = rid[0] if rid else "?"
        b = re.search(r"RATING_DATETIME BEGIN=(\d{14}) BZONE=([-+]\d\d:\d\d)", text)
        if b:
            naive = datetime.strptime(b.group(1), "%Y%m%d%H%M%S")
            sign = 1 if b.group(2)[0] == "+" else -1
            hh, mm = int(b.group(2)[1:3]), int(b.group(2)[4:6])
            self.begin = naive.replace(tzinfo=timezone(sign * timedelta(hours=hh, minutes=mm)))
        else:
            self.begin = None
        st = re.search(r'STATION AGENCY="(\w+)\s*" NUMBER="(\S+)\s*"', text)
        self.station = f"{st.group(1)}-{st.group(2)}" if st else None
        self.pts = []
        for ln in text.splitlines():
            if not ln or ln[0] in "#" or ln.startswith("INDEP") or re.match(r"\d+[NS]\t", ln):
                continue
            a = ln.split("\t")
            self.pts.append((float(a[0]), float(a[1])))
        for (h0, q0), (h1, q1) in zip(self.pts, self.pts[1:]):
            if not (h1 > h0 and q1 > q0):
                raise ValueError("rating not increasing")

    def offset(self, h0):
        i = 0
        while i < len(self.breaks) and h0 >= self.breaks[i] - 1e-9:
            i += 1
        return self.offsets[min(i, len(self.offsets) - 1)] if self.offsets else 0.0

    def _seg(self, h):
        p = self.pts
        if h < p[0][0] - 1e-9 or h > p[-1][0] + 1e-9:
            return None
        for k in range(len(p) - 1):
            if p[k][0] - 1e-9 <= h <= p[k + 1][0] + 1e-9:
                return k
        return len(p) - 2

    def q(self, h):
        k = self._seg(h)
        if k is None:
            return None
        (h0, q0), (h1, q1) = self.pts[k], self.pts[k + 1]
        if abs(h - h0) < 1e-12:
            return q0
        if abs(h - h1) < 1e-12:
            return q1
        e = self.offset(h0)
        if self.expansion != "logarithmic" or h0 - e <= 0 or q0 <= 0:
            return q0 + (q1 - q0) * (h - h0) / (h1 - h0)
        f = (math.log(h - e) - math.log(h0 - e)) / (math.log(h1 - e) - math.log(h0 - e))
        return math.exp(math.log(q0) + f * (math.log(q1) - math.log(q0)))

    def h_for(self, Q):
        p = self.pts
        if Q < p[0][1] or Q > p[-1][1]:
            return None
        for k in range(len(p) - 1):
            (h0, q0), (h1, q1) = p[k], p[k + 1]
            if q0 <= Q <= q1:
                e = self.offset(h0)
                if self.expansion != "logarithmic" or h0 - e <= 0 or q0 <= 0:
                    return h0 + (h1 - h0) * (Q - q0) / (q1 - q0)
                f = (math.log(Q) - math.log(q0)) / (math.log(q1) - math.log(q0))
                return e + math.exp(math.log(h0 - e) + f * (math.log(h1 - e) - math.log(h0 - e)))
        return None


def pub_q(x):
    """3 significant figures, never more than 2 decimals, half away from zero."""
    if x is None:
        return ""
    if x == 0:
        return "0"
    d = min(2, 3 - int(math.floor(math.log10(abs(x)))) - 1)
    q = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return format(q, "f")


class Shift:
    def __init__(self, station, rating, eff, kind, pts, note="", status="signed"):
        self.station, self.rating, self.eff, self.kind, self.pts, self.note = station, rating, eff, kind, pts, note
        self.status = status

    def at(self, h):
        p = self.pts
        if len(p) == 1 or h <= p[0][0]:
            return p[0][1]
        if h >= p[-1][0]:
            return p[-1][1]
        for (a, sa), (b, sb) in zip(p, p[1:]):
            if a <= h <= b:
                return sa + (sb - sa) * (h - a) / (b - a)
        return p[-1][1]


def read_shifts(path):
    out = []
    for ln in open(path, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        tok = ln.split()
        st, rid, eff, kind = tok[0], tok[1], parse_dt(tok[2]), tok[3]
        pts, i = [], 4
        while i < len(tok) and re.fullmatch(r"[-\d.]+:[-+\d.]+", tok[i]):
            a, b = tok[i].split(":")
            pts.append((float(a), float(b)))
            i += 1
        note = " ".join(tok[i:])
        status = "auto" if kind == "auto" else "signed"
        if kind == "auto":
            kind = "prorate"
        out.append(Shift(st, rid, eff, kind, pts, note, status))
    return out


class Station:
    def __init__(self, ratings, shifts=(), include_auto=True):
        self.ratings = sorted(ratings, key=lambda r: r.begin)
        self.shifts = sorted([s for s in shifts if include_auto or s.status != "auto"], key=lambda s: s.eff)

    def rating_at(self, t):
        cur = None
        for r in self.ratings:
            if r.begin <= t:
                cur = r
        return cur

    def shift_at(self, h, t, r):
        ss = [s for s in self.shifts if s.rating == r.id]
        prev = nxt = None
        for s in ss:
            if s.eff <= t:
                prev = s
            elif nxt is None:
                nxt = s
        if prev is None:
            return 0.0
        if prev.kind == "hold" or nxt is None:
            return prev.at(h)
        w = (t - prev.eff).total_seconds() / (nxt.eff - prev.eff).total_seconds()
        return prev.at(h) * (1 - w) + nxt.at(h) * w

    def q(self, h, t):
        r = self.rating_at(t)
        if r is None or h is None:
            return None, "no rating" if r is None else "missing"
        s = self.shift_at(h, t, r)
        v = r.q(h + s)
        return v, ("" if v is not None else "out of rating")


def read_usgs_csv(paths):
    """OGC API continuous CSV downloads; later files win on repeated times."""
    vals = {}
    for p in paths:
        import csv
        for row in csv.DictReader(open(p, encoding="utf-8")):
            t = parse_dt(row["time"])
            vals[t] = float(row["value"]) if row["value"] not in ("", None) else None
    return vals
