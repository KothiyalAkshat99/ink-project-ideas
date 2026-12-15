"""Reference model for fixturegen (next50 card #39). Hand-written 2026-12-14; stdlib only.

Everything Graham's docs fix exactly lives here: reading a season folder, the circle-method draw, the check rules and
cost, the constraint language (lexer, parser, positions, evaluation, `show`), washout rescheduling (automatic in s4,
candidates only from s8), the editor's script semantics with undo/redo, the 3-way merge, the travel report and the
club printout. The solver here is only a reference that proves the seasons are feasible under the s5 bound; the
product's search is its own.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import random
import re
import unicodedata
from pathlib import Path

# ------------------------------------------------------------------ reading


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s).strip()


def read_rows(path) -> list[dict]:
    raw = Path(path).read_bytes().decode("utf-8")
    if raw.startswith("﻿"):
        raw = raw[1:]
    rows = [r for r in csv.reader(io.StringIO(raw, newline="")) if any(c.strip() for c in r)]
    if not rows:
        return []
    head = [nfc(h).lower() for h in rows[0]]
    return [{head[i]: (nfc(r[i]) if i < len(r) else "") for i in range(len(head))} for r in rows[1:]]


def hm(s: str) -> int:
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", s)
    if not m:
        raise ValueError(s)
    h, mi = int(m.group(1)), int(m.group(2))
    if h > 23 or mi > 59:
        raise ValueError(s)
    return h * 60 + mi


def fmt_hm(m: int) -> str:
    sign = "-" if m < 0 else ""
    m = abs(m)
    return f"{sign}{m // 60:02d}:{m % 60:02d}"


def d(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


class Season:
    def __init__(self, folder):
        f = Path(folder)
        self.folder = f
        self.grades = read_rows(f / "grades.csv")
        for g in self.grades:
            g["legs"] = int(g["legs"])
            g["max_travel"] = int(g.get("max_travel") or 0)
            g["minutes"] = int(g.get("minutes") or 60)
            g["day"] = (g.get("day") or "sat").lower()
            g["school"] = g.get("school", "N").upper() == "Y"
        self.grade = {g["code"]: g for g in self.grades}
        self.teams = read_rows(f / "teams.csv")
        self.team = {t["id"]: t for t in self.teams}
        self.venues = read_rows(f / "venues.csv")
        for v in self.venues:
            v["courts"] = int(v["courts"])
            v["sat"] = [hm(x) for x in v["starts"].split()]
            v["wed"] = [hm(x) for x in (v.get("wed_starts") or "").split()]
            v["glist"] = None if v["grades"].strip() == "*" else v["grades"].split()
        self.venue = {v["id"]: v for v in self.venues}
        self.vorder = {v["id"]: i for i, v in enumerate(self.venues)}
        self.calendar = sorted(r["date"] for r in read_rows(f / "calendar.csv"))
        self.holidays = read_rows(f / "holidays.csv")
        self.terms = read_rows(f / "terms.csv")
        self.travel = None
        if (f / "travel.csv").exists():
            self.travel = {(r["base"], r["venue"]): (int(r["minutes"]), r["bridge"].upper() == "Y")
                           for r in read_rows(f / "travel.csv")}
        self.linked = []
        if (f / "linked.csv").exists():
            self.linked = [(r["team_a"], r["team_b"]) for r in read_rows(f / "linked.csv")]

    # ---- calendar
    def rest_saturdays(self) -> set[str]:
        out = set()
        for h in self.holidays:
            if h.get("rest", "N").upper() != "Y":
                continue
            x = d(h["date"])
            wd = x.weekday()
            if wd == 4:
                out.add((x + dt.timedelta(1)).isoformat())
            elif wd == 0:
                out.add((x - dt.timedelta(2)).isoformat())
            elif wd == 5:
                out.add(x.isoformat())
        return out

    def in_term(self, s: str) -> bool:
        return any(t["start"] <= s <= t["end"] for t in self.terms)

    def day_of(self, s: str) -> str:
        return {5: "sat", 2: "wed"}.get(d(s).weekday(), "other")

    def playable(self, code: str) -> list[str]:
        g = self.grade[code]
        hol = {h["date"] for h in self.holidays}
        rest = self.rest_saturdays()
        out = []
        for s in self.calendar:
            if self.day_of(s) != g["day"] or s in hol:
                continue
            if g["day"] == "sat" and s in rest:
                continue
            if g["school"] and not self.in_term(s):
                continue
            out.append(s)
        return out

    def starts(self, v: dict, date: str) -> list[int]:
        return v["wed"] if self.day_of(date) == "wed" else v["sat"]

    def grade_ok(self, v: dict, code: str) -> bool:
        return v["glist"] is None or code in v["glist"]

    def tr(self, team: str, venue: str):
        if self.travel is None:
            return None
        return self.travel.get((self.team[team]["base"], venue))


# ------------------------------------------------------------------ draw


class DrawError(Exception):
    pass


def draw(se: Season) -> list[dict]:
    out = []
    for g in se.grades:
        code = g["code"]
        teams = [t["id"] for t in se.teams if t["grade"] == code]
        if len(teams) < 2:
            raise DrawError(f"grade {code} has {len(teams)} teams")
        arr = teams + (["BYE"] if len(teams) % 2 else [])
        m = len(arr)
        leg = []
        for r in range(1, m):
            pairs = []
            for i in range(m // 2):
                a, b = arr[i], arr[m - 1 - i]
                home, away = (a, b) if (r + i) % 2 == 1 else (b, a)
                pairs.append((home, away))
            leg.append(pairs)
            arr = [arr[0], arr[m - 1]] + arr[1:m - 1]
        rounds = list(leg)
        if g["legs"] == 2:
            rounds += [[(b, a) for a, b in p] for p in leg]
        dates = se.playable(code)
        if len(rounds) > len(dates):
            raise DrawError(f"grade {code} needs {len(rounds)} rounds, has {len(dates)} dates")
        for r, pairs in enumerate(rounds, 1):
            k = 0
            bye = None
            for home, away in pairs:
                if "BYE" in (home, away):
                    bye = home if away == "BYE" else away
                    continue
                k += 1
                out.append({"id": f"{code}-{r:02d}-{k}", "grade": code, "round": r, "date": dates[r - 1],
                            "home": home, "away": away})
            if bye:
                out.append({"id": f"{code}-{r:02d}-BYE", "grade": code, "round": r, "date": dates[r - 1],
                            "home": bye, "away": "BYE"})
    return out


def draw_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["id", "grade", "round", "date", "home", "away"])
    for r in rows:
        w.writerow([r["id"], r["grade"], r["round"], r["date"], r["home"], r["away"]])
    return buf.getvalue()


# ------------------------------------------------------------------ schedules

SCHED_COLS = ["id", "grade", "round", "date", "start", "venue", "court", "home", "away", "status"]


def read_schedule(path) -> list[dict]:
    rows = read_rows(path)
    for r in rows:
        r.setdefault("status", "")
        r["status"] = r["status"].upper()
    return rows


def sort_key(se: Season | None, r: dict):
    try:
        st = hm(r["start"])
    except Exception:
        st = -1
    try:
        c = int(r["court"])
    except Exception:
        c = -1
    return (r["date"], st, r["venue"], c, r["id"])


def sched_csv(rows: list[dict], status=True) -> str:
    cols = SCHED_COLS if status else SCHED_COLS[:-1]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(cols)
    for r in sorted(rows, key=lambda r: sort_key(None, r)):
        w.writerow([str(r.get(c, "")) for c in cols])
    return buf.getvalue()


def write_sched(path, rows, status=True):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(sched_csv(rows, status), encoding="utf-8")


# ------------------------------------------------------------------ check

HARD_RULE_CODES = ["MISSING", "UNKNOWN", "DUPLICATE", "DATE", "SLOT", "GRADE_VENUE", "COURT", "TEAM_DAY",
                   "TRAVEL", "EARLY", "LINK"]


def _usable(se: Season, rows: list[dict], dr: dict, report: list):
    """Rows that pass UNKNOWN/DUPLICATE/SLOT, as dicts with parsed s (start min), c (court), e (end)."""
    seen = set()
    ok = []
    for r in rows:
        rid = r["id"]
        if rid in seen:
            report.append((rid, "DUPLICATE", "", "second row for this fixture"))
            continue
        seen.add(rid)
        f = dr.get(rid)
        if f is None or f["away"] == "BYE" or f["grade"] != r["grade"] or _int(r["round"]) != f["round"] \
                or f["home"] != r["home"] or f["away"] != r["away"]:
            report.append((rid, "UNKNOWN", "", "not in the draw"))
            continue
        if r["status"] == "POSTPONED":
            continue
        v = se.venue.get(r["venue"])
        try:
            d(r["date"])
            s = hm(r["start"])
            c = int(r["court"])
        except Exception:
            report.append((rid, "SLOT", "", "unreadable date, start or court"))
            continue
        if v is None or not (1 <= c <= v["courts"]) or s not in se.starts(v, r["date"]):
            report.append((rid, "SLOT", "", "no such slot"))
            continue
        g = se.grade[r["grade"]]
        ok.append(dict(r, s=s, c=c, e=s + g["minutes"]))
    return ok, seen


def _int(x):
    try:
        return int(str(x))
    except Exception:
        return None


def check(se: Season, rows: list[dict], cons=None) -> tuple[list[tuple], int, int, int]:
    """Returns (report rows (fixture, code, team, detail) sorted, hard, soft, cost)."""
    dr = {f["id"]: f for f in draw(se)}
    rep: list[tuple] = []
    ok, seen = _usable(se, rows, dr, rep)
    for fid, f in dr.items():
        if f["away"] != "BYE" and fid not in seen:
            rep.append((fid, "MISSING", "", "in the draw, not in the schedule"))
    for r in ok:
        g = se.grade[r["grade"]]
        if r["status"] == "MOVED":
            if r["date"] not in se.playable(r["grade"]):
                rep.append((r["id"], "DATE", "", "not a playable date of the grade"))
        elif r["date"] != dr[r["id"]]["date"]:
            rep.append((r["id"], "DATE", "", "not the round's date"))
        v = se.venue[r["venue"]]
        if not se.grade_ok(v, r["grade"]):
            rep.append((r["id"], "GRADE_VENUE", "", "grade not played at this venue"))
    # COURT
    by = {}
    for r in ok:
        by.setdefault((r["date"], r["venue"], r["c"]), []).append(r)
    for k, lst in by.items():
        lst.sort(key=lambda r: (r["s"], r["id"]))
        for i, r in enumerate(lst):
            for o in lst[:i]:
                if r["s"] < o["e"] and o["s"] < r["e"]:
                    rep.append((r["id"], "COURT", "", f"overlaps {o['id']}"))
                    break
    # TEAM_DAY
    tb = {}
    for r in ok:
        for t in (r["home"], r["away"]):
            tb.setdefault((t, r["date"]), []).append(r)
    for (t, date), lst in tb.items():
        lst.sort(key=lambda r: (r["s"], r["id"]))
        for r in lst[1:]:
            rep.append((r["id"], "TEAM_DAY", t, f"{t} already plays {lst[0]['id']}"))
    cost = 0
    if se.travel is not None:
        for r in ok:
            g = se.grade[r["grade"]]
            wed = se.day_of(r["date"]) == "wed"
            for t in (r["home"], r["away"]):
                x = se.tr(t, r["venue"])
                if x is None:
                    rep.append((r["id"], "TRAVEL", t, "no travel time"))
                    continue
                mins, bridge = x
                cost += mins + (20 if bridge and not wed and r["s"] < 660 else 0)
                if mins > g["max_travel"]:
                    rep.append((r["id"], "TRAVEL", t, f"{mins} > {g['max_travel']}"))
                if wed:
                    if r["s"] - mins < 915:
                        rep.append((r["id"], "EARLY", t, "leaves before school is out"))
                elif r["s"] - mins - 30 < 420:
                    rep.append((r["id"], "EARLY", t, f"leaves at {fmt_hm(r['s'] - mins - 30)}"))
    for a, b in se.linked:
        fa = [r for r in ok if a in (r["home"], r["away"])]
        fb = [r for r in ok if b in (r["home"], r["away"])]
        for x in fa:
            for y in fb:
                if x["id"] != y["id"] and x["date"] == y["date"] and abs(x["s"] - y["s"]) < 60:
                    rep.append((y["id"], "LINK", b, f"linked {a} starts {fmt_hm(x['s'])}"))
    if cons is not None:
        rep += cons.violations(se, ok)
        cost += sum(cons.weight_of(code) for (_, code, _, _) in rep if code.startswith("W"))
    rep = sorted(set(rep), key=lambda x: (x[0], x[1], x[2]))
    soft = sum(1 for x in rep if x[1].startswith("W"))
    return rep, len(rep) - soft, soft, cost


def report_csv(rep, cols=("code", "fixture", "team", "detail")) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(list(cols))
    for fx, code, team, det in rep:
        row = {"code": code, "fixture": fx, "team": team, "detail": det}
        w.writerow([row[c] for c in cols])
    return buf.getvalue()


def check_line(h, s, c):
    return f"check hard={h} soft={s} cost={c}"


# ------------------------------------------------------------------ constraint language

KEYWORDS = {"set", "hard", "soft", "teams", "team", "club", "grade", "region", "all", "not", "before", "after", "off",
            "only", "never", "at", "travel", "most", "min", "venue", "closed", "from", "until", "apart", "by", "on",
            "in", "school", "holidays", "term", "holiday", "weekend", "of", "indoor", "outdoor", "pin", "court"}


class CError(Exception):
    def __init__(self, line, col, code, msg):
        super().__init__(f"error line={line} col={col} code={code}: {msg}")
        self.line, self.col, self.code, self.msg = line, col, code, msg


class Tok:
    __slots__ = ("kind", "text", "col")

    def __init__(self, kind, text, col):
        self.kind, self.text, self.col = kind, text, col

    def __repr__(self):
        return f"{self.kind}:{self.text}@{self.col}"


def lex_line(s: str, ln: int) -> list[Tok]:
    toks = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        col = i + 1
        if ch in " \t":
            i += 1
            continue
        if ch == "#":
            break
        if ch == '"':
            j = s.find('"', i + 1)
            if j < 0:
                raise CError(ln, col, "E_STRING", "unterminated string")
            toks.append(Tok("STR", s[i + 1:j], col))
            i = j + 1
            continue
        m = re.match(r"\d{4}-\d{2}-\d{2}(?![0-9])", s[i:])
        if m:
            toks.append(Tok("DATE", m.group(0), col))
            i += len(m.group(0))
            continue
        m = re.match(r"\d{1,2}:\d{2}(?![0-9])", s[i:])
        if m:
            toks.append(Tok("TIME", m.group(0), col))
            i += len(m.group(0))
            continue
        m = re.match(r"[0-9]+", s[i:])
        if m:
            toks.append(Tok("NUM", m.group(0), col))
            i += len(m.group(0))
            continue
        m = re.match(r"[A-Za-z_][A-Za-z0-9_]*", s[i:])
        if m:
            toks.append(Tok("ID", m.group(0), col))
            i += len(m.group(0))
            continue
        if s.startswith("..", i):
            toks.append(Tok("P", "..", col))
            i += 2
            continue
        if ch in "=()+-&,":
            toks.append(Tok("P", ch, col))
            i += 1
            continue
        raise CError(ln, col, "E_CHAR", f"unexpected character {ch!r}")
    toks.append(Tok("END", "", n + 1))
    return toks


class Constraints:
    def __init__(self):
        self.sets: dict[str, list[str]] = {}
        self.rules: list[dict] = []

    def weight_of(self, code: str) -> int:
        ln = int(code[1:])
        for r in self.rules:
            if r["line"] == ln:
                return r["weight"]
        return 0

    # ---- evaluation on a usable schedule (from check._usable)
    def violations(self, se: Season, ok: list[dict]) -> list[tuple]:
        out = []
        for ru in self.rules:
            code = ("C" if ru["weight"] == 0 else "W") + str(ru["line"])
            k = ru["kind"]
            dates = ru.get("dates")
            ds = None if dates is None else set(dates)
            if k == "closed":
                for r in ok:
                    if r["venue"] == ru["venue"] and r["date"] in ds and ru["from"] <= r["s"] < ru["until"]:
                        out.append((r["id"], code, "", f"{ru['venue']} closed"))
                continue
            if k == "apart":
                a, b = ru["teams"]
                fa = [r for r in ok if a in (r["home"], r["away"])]
                fb = [r for r in ok if b in (r["home"], r["away"])]
                for x in fa:
                    for y in fb:
                        if x["id"] != y["id"] and x["date"] == y["date"] and abs(x["s"] - y["s"]) < ru["value"]:
                            out.append((y["id"], code, b, f"{a} at {fmt_hm(x['s'])}"))
                continue
            if k == "pin":
                hit = [r for r in ok if r["id"] == ru["fixture"]]
                if not hit or (hit[0]["date"], hit[0]["s"], hit[0]["venue"], hit[0]["c"]) != \
                        (ru["date"], ru["start"], ru["venue"], ru["court"]):
                    out.append((ru["fixture"], code, "", "not at its pinned slot"))
                continue
            tset = set(ru["teams"])
            for r in ok:
                if ds is not None and r["date"] not in ds:
                    continue
                for t in (r["home"], r["away"]):
                    if t not in tset:
                        continue
                    bad = False
                    if k == "not_before":
                        bad = r["s"] < ru["value"]
                    elif k == "not_after":
                        bad = r["s"] > ru["value"]
                    elif k == "off":
                        bad = True
                    elif k == "only_at":
                        bad = r["venue"] not in ru["venues"]
                    elif k == "never_at":
                        bad = r["venue"] in ru["venues"]
                    elif k == "travel_max":
                        x = se.tr(t, r["venue"])
                        bad = x is not None and x[0] > ru["value"]
                    if bad:
                        out.append((r["id"], code, t, k))
        return out

    def show(self) -> str:
        lines = []
        for ru in self.rules:
            w = "hard" if ru["weight"] == 0 else f"soft:{ru['weight']}"
            k = ru["kind"]
            parts = [f"line={ru['line']}", f"weight={w}", f"kind={k}"]
            if k in ("not_before", "not_after"):
                parts.append(f"value={fmt_hm(ru['value'])}")
            if k == "travel_max" or k == "apart":
                parts.append(f"value={ru['value']}")
            if k == "closed":
                parts.append(f"value={fmt_hm(ru['from'])}-{fmt_hm(ru['until'])}")
                parts.append(f"venue={ru['venue']}")
            if k == "pin":
                parts += [f"fixture={ru['fixture']}", f"venue={ru['venue']}", f"court={ru['court']}",
                          f"date={ru['date']}", f"start={fmt_hm(ru['start'])}"]
            if "teams" in ru:
                tl = ru["teams"] if k == "apart" else sorted(ru["teams"])
                parts.append("teams=" + ",".join(tl))
            if "venues" in ru:
                parts.append("venues=" + ",".join(sorted(ru["venues"])))
            if k not in ("apart", "pin"):
                parts.append("dates=" + ("*" if ru.get("dates") is None else ",".join(sorted(ru["dates"]))))
            lines.append(" ".join(parts))
        return "".join(x + "\n" for x in lines)


class _P:
    def __init__(self, se: Season, cs: Constraints, toks, ln):
        self.se, self.cs, self.t, self.i, self.ln = se, cs, toks, 0, ln

    def peek(self, k=0):
        return self.t[min(self.i + k, len(self.t) - 1)]

    def err(self, tok, code, msg):
        raise CError(self.ln, tok.col, code, msg)

    def kw(self, *words):
        t = self.peek()
        if t.kind == "ID" and t.text in words:
            self.i += 1
            return t.text
        self.err(t, "E_SYNTAX", f"expected {' or '.join(words)}")

    def is_kw(self, *words, k=0):
        t = self.peek(k)
        return t.kind == "ID" and t.text in words

    def take(self, kind, what):
        t = self.peek()
        if t.kind != kind:
            self.err(t, "E_SYNTAX", f"expected {what}")
        self.i += 1
        return t

    def punct(self, p):
        t = self.peek()
        if t.kind == "P" and t.text == p:
            self.i += 1
            return t
        self.err(t, "E_SYNTAX", f"expected {p!r}")

    def is_p(self, p):
        t = self.peek()
        return t.kind == "P" and t.text == p

    def end(self):
        t = self.peek()
        if t.kind != "END":
            self.err(t, "E_SYNTAX", "expected end of line")

    # ---- values
    def time(self):
        t = self.take("TIME", "a time HH:MM")
        try:
            return hm(t.text)
        except ValueError:
            self.err(t, "E_TIME", "no such time")

    def number(self, lo=1, hi=None):
        t = self.take("NUM", "a number")
        v = int(t.text)
        if v < lo or (hi is not None and v > hi):
            self.err(t, "E_RANGE", "number out of range")
        return v

    def date(self):
        t = self.take("DATE", "a date YYYY-MM-DD")
        try:
            dt.date.fromisoformat(t.text)
        except ValueError:
            self.err(t, "E_DATE", "no such date")
        return t.text

    # ---- sets of teams
    def setexpr(self):
        acc = self.setterm()
        while self.is_p("+") or self.is_p("-"):
            op = self.peek().text
            self.i += 1
            rhs = self.setterm()
            acc = (acc | rhs) if op == "+" else (acc - rhs)
        return acc

    def setterm(self):
        acc = self.setatom()
        while self.is_p("&"):
            self.i += 1
            acc = acc & self.setatom()
        return acc

    def setatom(self):
        se = self.se
        t = self.peek()
        if self.is_p("("):
            self.i += 1
            v = self.setexpr()
            self.punct(")")
            return v
        if t.kind == "ID" and t.text == "all":
            self.i += 1
            return {x["id"] for x in se.teams}
        if t.kind == "ID" and t.text in ("team", "club", "grade", "region"):
            self.i += 1
            s = self.take("STR", "a quoted name")
            name = nfc(s.text)
            if t.text == "team":
                hit = {x["id"] for x in se.teams if x["id"] == name or x["name"] == name}
            elif t.text == "club":
                hit = {x["id"] for x in se.teams if x["club"] == name}
            elif t.text == "grade":
                hit = {x["id"] for x in se.teams if x["grade"] == name}
            else:
                hit = {x["id"] for x in se.teams if x["region"] == name}
            if not hit:
                self.err(s, "E_UNKNOWN", f"no {t.text} {name}")
            return hit
        if t.kind == "ID" and t.text not in KEYWORDS:
            if t.text not in self.cs.sets:
                self.err(t, "E_UNKNOWN", f"no set {t.text}")
            self.i += 1
            return set(self.cs.sets[t.text])
        self.err(t, "E_SYNTAX", "expected a set of teams")

    def one_team(self):
        self.kw("team")
        s = self.take("STR", "a quoted team")
        name = nfc(s.text)
        hit = [x["id"] for x in self.se.teams if x["id"] == name or x["name"] == name]
        if not hit:
            self.err(s, "E_UNKNOWN", f"no team {name}")
        return hit[0]

    def venue_name(self):
        s = self.take("STR", "a quoted venue")
        name = nfc(s.text)
        hit = [v["id"] for v in self.se.venues if v["id"] == name or v["name"] == name]
        if not hit:
            self.err(s, "E_UNKNOWN", f"no venue {name}")
        return hit[0]

    def venues(self):
        out = set()
        while True:
            t = self.peek()
            if t.kind == "STR":
                out.add(self.venue_name())
            elif self.is_kw("region"):
                self.i += 1
                s = self.take("STR", "a quoted region")
                hit = {v["id"] for v in self.se.venues if v["region"] == nfc(s.text)}
                if not hit:
                    self.err(s, "E_UNKNOWN", f"no venues in {nfc(s.text)}")
                out |= hit
            elif self.is_kw("indoor", "outdoor"):
                self.i += 1
                out |= {v["id"] for v in self.se.venues if v["surface"] == t.text}
            else:
                self.err(t, "E_SYNTAX", "expected a venue")
            if not self.is_p(","):
                return out
            self.i += 1

    # ---- dates
    def holiday(self):
        s = self.take("STR", "a quoted holiday")
        name = nfc(s.text)
        hit = [h["date"] for h in self.se.holidays if h["name"] == name]
        if not hit:
            self.err(s, "E_UNKNOWN", f"no holiday {name}")
        return hit[0]

    def dates(self):
        out = set()
        while True:
            if self.is_kw("holiday"):
                self.i += 1
                out.add(self.holiday())
            elif self.is_kw("weekend"):
                self.i += 1
                self.kw("of")
                self.kw("holiday")
                h = d(self.holiday())
                out.add(h.isoformat())
                wd = h.weekday()
                if wd == 4:
                    out |= {(h + dt.timedelta(1)).isoformat(), (h + dt.timedelta(2)).isoformat()}
                elif wd == 0:
                    out |= {(h - dt.timedelta(2)).isoformat(), (h - dt.timedelta(1)).isoformat()}
                elif wd == 5:
                    out.add((h + dt.timedelta(1)).isoformat())
                elif wd == 6:
                    out.add((h - dt.timedelta(1)).isoformat())
            else:
                st = self.peek()
                a = self.date()
                if self.is_p(".."):
                    self.i += 1
                    b = self.date()
                    if b < a:
                        self.err(st, "E_RANGE", "range ends before it starts")
                    x = d(a)
                    while x <= d(b):
                        out.add(x.isoformat())
                        x += dt.timedelta(1)
                else:
                    out.add(a)
            if not self.is_p(","):
                return out
            self.i += 1

    def when(self):
        if self.is_kw("on"):
            self.i += 1
            return self.dates()
        if self.is_kw("in"):
            self.i += 1
            if self.is_kw("school"):
                self.i += 1
                self.kw("holidays")
                return {s for s in self.se.calendar if not self.se.in_term(s)}
            self.kw("term")
            n = self.number(1, 4)
            t = [x for x in self.se.terms if int(x["term"]) == n]
            return {s for s in self.se.calendar if t and t[0]["start"] <= s <= t[0]["end"]}
        return None

    def season_dates(self, ds):
        if ds is None:
            return None
        cal = set(self.se.calendar)
        return sorted(x for x in ds if x in cal)

    # ---- statements
    def stmt(self):
        if self.peek().kind == "END":
            return
        if self.is_kw("set"):
            self.i += 1
            nm = self.take("ID", "a set name")
            if nm.text in KEYWORDS:
                self.err(nm, "E_SYNTAX", "a keyword cannot name a set")
            if nm.text in self.cs.sets:
                self.err(nm, "E_DUPLICATE", f"set {nm.text} already defined")
            self.punct("=")
            v = self.setexpr()
            self.end()
            self.cs.sets[nm.text] = sorted(v)
            return
        wt = self.kw("hard", "soft")
        weight = 0
        if wt == "soft":
            weight = self.number(1, 1000)
        ru = {"line": self.ln, "weight": weight}
        if self.is_kw("venue"):
            self.i += 1
            ru["kind"] = "closed"
            ru["venue"] = self.venue_name()
            self.kw("closed")
            ru["dates"] = self.season_dates(self.dates())
            ru["from"], ru["until"] = 0, 24 * 60
            if self.is_kw("from"):
                self.i += 1
                ru["from"] = self.time()
            if self.is_kw("until"):
                self.i += 1
                ut = self.peek()
                ru["until"] = self.time()
                if ru["until"] <= ru["from"]:
                    self.err(ut, "E_RANGE", "until is not after from")
        elif self.is_kw("apart"):
            self.i += 1
            a = self.one_team()
            self.punct(",")
            b = self.one_team()
            self.kw("by")
            ru["kind"] = "apart"
            ru["teams"] = [a, b]
            ru["value"] = self.number(1, 600)
            self.kw("min")
        elif self.is_kw("pin"):
            self.i += 1
            s = self.take("STR", "a quoted fixture id")
            dr = {f["id"] for f in draw(self.se) if f["away"] != "BYE"}
            if nfc(s.text) not in dr:
                self.err(s, "E_UNKNOWN", f"no fixture {s.text}")
            ru["kind"] = "pin"
            ru["fixture"] = nfc(s.text)
            self.kw("at")
            ru["venue"] = self.venue_name()
            self.kw("court")
            ru["court"] = self.number(1, 99)
            self.kw("on")
            ru["date"] = self.date()
            self.kw("at")
            ru["start"] = self.time()
        else:
            subj = self.peek()
            self.kw("teams")
            ts = self.setexpr()
            if not ts:
                self.err(subj, "E_EMPTY", "no teams")
            ru["teams"] = sorted(ts)
            if self.is_kw("not"):
                self.i += 1
                w = self.kw("before", "after")
                ru["kind"] = "not_" + w
                ru["value"] = self.time()
                ru["dates"] = self.season_dates(self.when())
            elif self.is_kw("off"):
                self.i += 1
                ru["kind"] = "off"
                ru["dates"] = self.season_dates(self.dates())
            elif self.is_kw("only", "never"):
                w = self.peek().text
                self.i += 1
                self.kw("at")
                ru["kind"] = w + "_at"
                ru["venues"] = sorted(self.venues())
                ru["dates"] = self.season_dates(self.when())
            elif self.is_kw("travel"):
                self.i += 1
                self.kw("at")
                self.kw("most")
                ru["kind"] = "travel_max"
                ru["value"] = self.number(1, 600)
                self.kw("min")
                ru["dates"] = self.season_dates(self.when())
            else:
                self.err(self.peek(), "E_SYNTAX", "expected not, off, only, never or travel")
        self.end()
        self.cs.rules.append(ru)


def parse_constraints(se: Season, text: str, pin_ok=True) -> Constraints:
    if text.startswith("﻿"):
        text = text[1:]
    cs = Constraints()
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    for ln, raw in enumerate(lines, 1):
        s = raw[:-1] if raw.endswith("\r") else raw
        toks = lex_line(s, ln)
        if not pin_ok and any(t.kind == "ID" and t.text == "pin" for t in toks[:3]):
            raise CError(ln, toks[1].col if len(toks) > 1 else 1, "E_SYNTAX", "pin before s4")
        _P(se, cs, toks, ln).stmt()
    return cs


def constraints_ok_line(cs: Constraints) -> str:
    return f"constraints ok rules={len(cs.rules)} sets={len(cs.sets)}"


# ------------------------------------------------------------------ placement helpers (washout, editor, solver)


def hard_rows(se, rows, cons):
    rep, h, s, c = check(se, rows, cons)
    return {(x[0], x[1], x[2]) for x in rep if not x[1].startswith("W")}, rep


class FastCheck:
    """Incremental hard-rule test for one fixture's placement against a placed set (same rules as check())."""

    def __init__(self, se: Season, cons):
        self.se = se
        self.cons = cons
        self.court = {}     # (date, venue, court) -> list of (s, e, id)
        self.team = {}      # (team, date) -> list of (s, id)
        self.link = {}
        for a, b in se.linked:
            self.link.setdefault(a, []).append((b, 60))
            self.link.setdefault(b, []).append((a, 60))
        self.rules = cons.rules if cons else []
        for ru in self.rules:
            if ru["weight"] == 0 and ru["kind"] == "apart":
                a, b = ru["teams"]
                self.link.setdefault(a, []).append((b, ru["value"]))
                self.link.setdefault(b, []).append((a, ru["value"]))
        self.pins = {ru["fixture"]: ru for ru in self.rules if ru["kind"] == "pin" and ru["weight"] == 0}

    def static_ok(self, f, date, s, venue):
        se = self.se
        v = se.venue[venue]
        g = se.grade[f["grade"]]
        if not se.grade_ok(v, f["grade"]) or s not in se.starts(v, date):
            return False
        pin = self.pins.get(f["id"])
        if pin and (pin["date"], pin["start"], pin["venue"]) != (date, s, venue):
            return False
        wed = se.day_of(date) == "wed"
        for t in (f["home"], f["away"]):
            if se.travel is not None:
                x = se.tr(t, venue)
                if x is None or x[0] > g["max_travel"]:
                    return False
                if wed and s - x[0] < 915:
                    return False
                if not wed and s - x[0] - 30 < 420:
                    return False
        for ru in self.rules:
            if ru["weight"] != 0:
                continue
            k = ru["kind"]
            if k == "closed":
                if venue == ru["venue"] and date in ru["dates"] and ru["from"] <= s < ru["until"]:
                    return False
                continue
            if k in ("apart", "pin"):
                continue
            if ru["dates"] is not None and date not in ru["dates"]:
                continue
            for t in (f["home"], f["away"]):
                if t not in ru["_set"]:
                    continue
                if k == "not_before" and s < ru["value"] or k == "not_after" and s > ru["value"] or k == "off" \
                        or k == "only_at" and venue not in ru["venues"] or k == "never_at" and venue in ru["venues"]:
                    return False
                if k == "travel_max":
                    x = se.tr(t, venue)
                    if x is not None and x[0] > ru["value"]:
                        return False
        return True

    def dyn_ok(self, f, date, s, venue, court):
        e = s + self.se.grade[f["grade"]]["minutes"]
        pin = self.pins.get(f["id"])
        if pin and pin["court"] != court:
            return False
        for (os_, oe, oid) in self.court.get((date, venue, court), ()):
            if s < oe and os_ < e:
                return False
        for t in (f["home"], f["away"]):
            if self.team.get((t, date)):
                return False
            for (o, gap) in self.link.get(t, ()):
                for (os_, oid) in self.team.get((o, date), ()):
                    if oid != f["id"] and abs(os_ - s) < gap:
                        return False
        return True

    def place(self, f, date, s, venue, court):
        e = s + self.se.grade[f["grade"]]["minutes"]
        self.court.setdefault((date, venue, court), []).append((s, e, f["id"]))
        for t in (f["home"], f["away"]):
            self.team.setdefault((t, date), []).append((s, f["id"]))

    def unplace(self, f, date, s, venue, court):
        self.court[(date, venue, court)] = [x for x in self.court[(date, venue, court)] if x[2] != f["id"]]
        for t in (f["home"], f["away"]):
            self.team[(t, date)] = [x for x in self.team[(t, date)] if x[1] != f["id"]]


def prep_rules(cons, se):
    if cons:
        for ru in cons.rules:
            if "teams" in ru:
                ru["_set"] = set(ru["teams"])
            if ru.get("dates") is not None:
                ru["dates"] = set(ru["dates"]) if not isinstance(ru["dates"], set) else ru["dates"]


def costs(se: Season, f, date, s, venue):
    if se.travel is None:
        return 0
    wed = se.day_of(date) == "wed"
    c = 0
    for t in (f["home"], f["away"]):
        mins, br = se.tr(t, venue)
        c += mins + (20 if br and not wed and s < 660 else 0)
    return c


def all_slots(se: Season, date: str):
    """Slots of a date in washout/candidate order: start, venue order, court."""
    out = []
    for v in se.venues:
        for s in se.starts(v, date):
            for c in range(1, v["courts"] + 1):
                out.append((s, se.vorder[v["id"]], c, v["id"]))
    out.sort()
    return [(s, vid, c) for s, _, c, vid in out]


# ------------------------------------------------------------------ washout


def read_washed(path) -> list[tuple]:
    out = []
    for r in read_rows(path):
        out.append((r["date"], r["venue"], hm(r["from"]) if r.get("from") else 0))
    return out


def washout(se: Season, rows: list[dict], washed: list[tuple], cons=None, auto=True):
    """auto=True: s4 behaviour (move to the first free catch-up slot, else POSTPONED).
    auto=False: s8 behaviour (every washed fixture POSTPONED; candidates = up to 3 slots each)."""
    dr = {f["id"]: f for f in draw(se)}
    wset = {}
    for date, venue, fr in washed:
        wset[(date, venue)] = min(fr, wset.get((date, venue), 24 * 60))
    rows = [dict(r) for r in rows]
    hit = []
    for r in rows:
        if r["status"] == "POSTPONED":
            continue
        k = (r["date"], r["venue"])
        if k in wset and hm(r["start"]) >= wset[k]:
            hit.append(r)
    hit.sort(key=lambda r: sort_key(se, r))
    prep_rules(cons, se)
    for r in hit:
        r["status"] = "POSTPONED"
    fc = FastCheck(se, cons)
    for r in rows:
        if r["status"] != "POSTPONED":
            fc.place(r, r["date"], hm(r["start"]), r["venue"], int(r["court"]))
    cands = []
    moved = 0
    for r in hit:
        f = dict(r)
        rd = dr[r["id"]]["date"]
        rounds_dates = {x["date"] for x in dr.values() if x["grade"] == r["grade"]}
        dates = [x for x in se.playable(r["grade"]) if x > r["date"] and x not in rounds_dates]
        found = []
        for date in dates:
            for (s, vid, c) in all_slots(se, date):
                if (date, vid) in wset and s >= wset[(date, vid)]:
                    continue
                if any(x[:3] == (date, s, vid) for x in found):
                    continue
                if fc.static_ok(f, date, s, vid) and fc.dyn_ok(f, date, s, vid, c):
                    found.append((date, s, vid, c))
                    if auto or len(found) == 3:
                        break
            if found and (auto or len(found) == 3):
                break
        if auto:
            if found:
                date, s, vid, c = found[0]
                r.update(date=date, start=fmt_hm(s), venue=vid, court=str(c),
                         status="" if date == rd else "MOVED")
                fc.place(r, date, s, vid, c)
                moved += 1
        else:
            for i, (date, s, vid, c) in enumerate(found, 1):
                cands.append({"id": r["id"], "rank": i, "date": date, "start": fmt_hm(s), "venue": vid,
                              "court": c})
    line = f"washout washed={len(hit)} moved={moved} postponed={len(hit) - moved}"
    return rows, line, cands


def cands_csv(cands) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["id", "rank", "date", "start", "venue", "court"])
    for c in sorted(cands, key=lambda c: (c["id"], c["rank"])):
        w.writerow([c["id"], c["rank"], c["date"], c["start"], c["venue"], c["court"]])
    return buf.getvalue()


# ------------------------------------------------------------------ reports (s4)


def travel_report(se: Season, rows: list[dict]) -> str:
    acc = {t["id"]: [0, 0, 0, 0, None] for t in se.teams}
    for r in rows:
        if r["status"] == "POSTPONED":
            continue
        s = hm(r["start"])
        wed = se.day_of(r["date"]) == "wed"
        for t in (r["home"], r["away"]):
            mins, br = se.tr(t, r["venue"])
            a = acc[t]
            a[0] += 1
            a[1] += mins
            a[2] = max(a[2], mins)
            a[3] += 1 if br else 0
            if not wed:
                lv = s - mins - 30
                a[4] = lv if a[4] is None else min(a[4], lv)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["team", "games", "minutes", "longest", "bridge", "earliest_leave"])
    for t in sorted(acc):
        a = acc[t]
        w.writerow([t, a[0], a[1], a[2], a[3], "" if a[4] is None else fmt_hm(a[4])])
    return buf.getvalue()


def club_report(se: Season, rows: list[dict], club: str) -> str | None:
    club = nfc(club)
    mine = [t["id"] for t in se.teams if t["club"] == club]
    if not mine:
        return None
    out = []
    for r in rows:
        if r["status"] == "POSTPONED":
            continue
        for t in (r["home"], r["away"]):
            if t in mine:
                opp = r["away"] if t == r["home"] else r["home"]
                out.append([r["date"], r["start"], r["venue"], r["court"], r["grade"], t, opp,
                            "H" if t == r["home"] else "A", r["status"]])
    for f in draw(se):
        if f["away"] == "BYE" and f["home"] in mine:
            out.append([f["date"], "", "BYE", "", f["grade"], f["home"], "", "", ""])
    out.sort(key=lambda x: (x[0], x[1], x[5]))
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["date", "start", "venue", "court", "grade", "team", "opponent", "ha", "status"])
    w.writerows(out)
    return buf.getvalue()


# ------------------------------------------------------------------ editor (s7)


def run_editor(se: Season, rows: list[dict], script: str, cons=None) -> tuple[list[dict], list[str]]:
    dr = {f["id"]: f for f in draw(se)}
    cur = {r["id"]: dict(r) for r in rows}
    undo, redo = [], []
    out = []

    def snapshot(ids):
        return {i: dict(cur[i]) for i in ids}

    def hard():
        h, rep = hard_rows(se, list(cur.values()), cons)
        return h

    for raw in script.split("\n"):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        p = line.split()
        cmd = p[0]
        if cmd in ("undo", "redo"):
            n = int(p[1]) if len(p) > 1 else 1
            src, dst = (undo, redo) if cmd == "undo" else (redo, undo)
            k = 0
            while k < n and src:
                before, after = src.pop()
                if cmd == "undo":
                    for i, r in before.items():
                        cur[i] = dict(r)
                else:
                    for i, r in after.items():
                        cur[i] = dict(r)
                dst.append((before, after))
                k += 1
            out.append(f"{'undone' if cmd == 'undo' else 'redone'} {k}")
            continue
        ids = p[1:3] if cmd == "swap" else p[1:2]
        miss = [i for i in ids if i not in cur]
        if miss:
            out.append(f"error unknown fixture {miss[0]}")
            continue
        before = snapshot(ids)
        h0 = hard()

        def st(i, date):
            return "" if date == dr[i]["date"] else "MOVED"
        if cmd == "move":
            i, date, start, venue, court = p[1], p[2], p[3], p[4], p[5]
            cur[i].update(date=date, start=start, venue=venue, court=court, status=st(i, date))
        elif cmd == "swap":
            a, b = p[1], p[2]
            if "POSTPONED" in (cur[a]["status"], cur[b]["status"]):
                out.append(f"refused swap {a} {b} code=POSTPONED")
                continue
            pa = {k: cur[a][k] for k in ("date", "start", "venue", "court")}
            pb = {k: cur[b][k] for k in ("date", "start", "venue", "court")}
            cur[a].update(pb, status=st(a, pb["date"]))
            cur[b].update(pa, status=st(b, pa["date"]))
        elif cmd == "postpone":
            cur[p[1]]["status"] = "POSTPONED"
        else:
            out.append(f"error unknown command {cmd}")
            continue
        new = sorted(hard() - h0)
        if new and cmd != "postpone":
            for i, r in before.items():
                cur[i] = r
            out.append(f"refused {' '.join(p[:2] if cmd != 'swap' else p[:3])} code={new[0][1]}")
            continue
        undo.append((before, snapshot(ids)))
        redo.clear()
        out.append(f"ok {' '.join(p[:2] if cmd != 'swap' else p[:3])}")
    return list(cur.values()), out


# ------------------------------------------------------------------ merge (s9)

PL = ("date", "start", "venue", "court", "status")


def merge(se: Season, base: list[dict], ours: list[dict], theirs: list[dict]):
    B = {r["id"]: r for r in base}
    O = {r["id"]: r for r in ours}
    T = {r["id"]: r for r in theirs}
    pl = lambda r: tuple(r[k] for k in PL)
    cur = {}
    conf = set()
    for i in sorted(B):
        b, o, t = pl(B[i]), pl(O[i]), pl(T[i])
        if o == b:
            cur[i] = t
        elif t == b:
            cur[i] = o
        elif o == t:
            cur[i] = o
        else:
            cur[i] = b
            conf.add((i, "EDIT", ""))
    gm = {i: se.grade[B[i]["grade"]]["minutes"] for i in B}
    while True:
        rev = set()
        live = [i for i in cur if cur[i][4] != "POSTPONED"]
        bycourt = {}
        byteam = {}
        for i in live:
            date, start, venue, court, _ = cur[i]
            bycourt.setdefault((date, venue, court), []).append(i)
            for tm in (B[i]["home"], B[i]["away"]):
                byteam.setdefault((tm, date), []).append(i)
        groups = []
        for k, lst in bycourt.items():
            iv = sorted(lst, key=lambda i: (hm(cur[i][1]), i))
            # overlap components
            comp = []
            end = -1
            for i in iv:
                s = hm(cur[i][1])
                if comp and s < end:
                    comp.append(i)
                    end = max(end, s + gm[i])
                else:
                    if len(comp) > 1:
                        groups.append(("COURT", comp))
                    comp = [i]
                    end = s + gm[i]
            if len(comp) > 1:
                groups.append(("COURT", comp))
        for k, lst in byteam.items():
            if len(lst) > 1:
                groups.append(("TEAM", sorted(set(lst))))
        for kind, g in groups:
            changed = [i for i in g if cur[i] != pl(B[i])]
            for i in changed:
                rev.add(i)
                conf.add((i, kind, " ".join(sorted(x for x in g if x != i))))
        if not rev:
            break
        for i in rev:
            cur[i] = pl(B[i])
    rows = []
    for i in B:
        r = dict(B[i])
        r.update(dict(zip(PL, cur[i])))
        rows.append(r)
    changed = sum(1 for i in B if cur[i] != pl(B[i]))
    line = f"merge fixtures={len(B)} changed={changed} conflicts={len(conf)}"
    return rows, sorted(conf), line


def conflicts_csv(conf) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["id", "kind", "with"])
    w.writerows(conf)
    return buf.getvalue()


# ------------------------------------------------------------------ reference solver


def solve(se: Season, cons=None, seed=1, improve=2000, stats=None):
    """Greedy most-constrained-first per date, one-level ejection repair, then seeded improving moves.
    Counts nodes = attempts to put a fixture into a slot (static rejects included)."""
    prep_rules(cons, se)
    rng = random.Random(seed)
    fx = [f for f in draw(se) if f["away"] != "BYE"]
    fc = FastCheck(se, cons)
    nodes = 0
    place = {}
    bydate = {}
    for f in fx:
        bydate.setdefault(f["date"], []).append(f)
    slots_of = {}
    for date in sorted(bydate):
        sl = all_slots(se, date)
        dom = {}
        for f in bydate[date]:
            vs = []
            for (s, vid, c) in sl:
                if c == 1 and fc.static_ok(f, date, s, vid):
                    vs.append((s, vid))
            dom[f["id"]] = vs
        order = sorted(bydate[date], key=lambda f: (len(dom[f["id"]]), f["id"]))
        for f in order:
            opts = sorted(dom[f["id"]], key=lambda x: (costs(se, f, date, x[0], x[1]), x[0], se.vorder[x[1]]))
            done = False
            for (s, vid) in opts:
                for c in range(1, se.venue[vid]["courts"] + 1):
                    nodes += 1
                    if fc.dyn_ok(f, date, s, vid, c):
                        fc.place(f, date, s, vid, c)
                        place[f["id"]] = (date, s, vid, c)
                        done = True
                        break
                if done:
                    break
            if not done:
                place[f["id"]] = None
        fmap_d = {f["id"]: f for f in bydate[date]}
        for f in order:
            if place[f["id"]] is not None:
                continue
            nodes += _repair(se, fc, f, date, dom, place, fmap_d)
        slots_of[date] = dom
    # improving moves
    fmap = {f["id"]: f for f in fx}
    ids = [i for i in place if place[i]]
    for _ in range(improve):
        i = ids[rng.randrange(len(ids))]
        f = fmap[i]
        date, s0, v0, c0 = place[i]
        dom = slots_of[date][i]
        s, vid = dom[rng.randrange(len(dom))]
        c = rng.randrange(1, se.venue[vid]["courts"] + 1)
        nodes += 1
        if costs(se, f, date, s, vid) >= costs(se, f, date, s0, v0):
            continue
        fc.unplace(f, date, s0, v0, c0)
        if fc.dyn_ok(f, date, s, vid, c):
            fc.place(f, date, s, vid, c)
            place[i] = (date, s, vid, c)
        else:
            fc.place(f, date, s0, v0, c0)
    rows = []
    for f in fx:
        p = place[f["id"]]
        if p is None:
            continue
        date, s, vid, c = p
        rows.append({"id": f["id"], "grade": f["grade"], "round": f["round"], "date": date, "start": fmt_hm(s),
                     "venue": vid, "court": str(c), "home": f["home"], "away": f["away"], "status": ""})
    if stats is not None:
        stats["nodes"] = nodes
        stats["unplaced"] = sum(1 for v in place.values() if v is None)
    return rows


def _repair(se, fc, f, date, dom, place, fmap):
    """Eject one or two fixtures of the same date that block f, re-place them elsewhere. Returns nodes used."""
    nodes = 0
    for (s, vid) in sorted(dom[f["id"]], key=lambda x: (costs(se, f, date, x[0], x[1]), x[0], se.vorder[x[1]])):
        for c in range(1, se.venue[vid]["courts"] + 1):
            nodes += 1
            e = s + se.grade[f["grade"]]["minutes"]
            block = {oid for (os_, oe, oid) in fc.court.get((date, vid, c), ()) if s < oe and os_ < e}
            bad = False
            for t in (f["home"], f["away"]):
                if fc.team.get((t, date)):
                    bad = True
                for (o, gap) in fc.link.get(t, ()):
                    block |= {oid for (os_, oid) in fc.team.get((o, date), ()) if abs(os_ - s) < gap}
            if bad or not block or len(block) > 2 or any(b not in fmap or b in fc.pins for b in block):
                continue
            saved = {b: place[b] for b in block}
            for b in block:
                fc.unplace(fmap[b], *place[b])
            if not fc.dyn_ok(f, date, s, vid, c):
                for b in block:
                    fc.place(fmap[b], *saved[b])
                continue
            fc.place(f, date, s, vid, c)
            moved = {}
            ok = True
            for b in sorted(block):
                fb = fmap[b]
                got = None
                for (s2, v2) in sorted(dom[b], key=lambda x: (costs(se, fb, date, x[0], x[1]), x[0], se.vorder[x[1]])):
                    for c2 in range(1, se.venue[v2]["courts"] + 1):
                        nodes += 1
                        if (s2, v2, c2) != saved[b][1:] and fc.dyn_ok(fb, date, s2, v2, c2):
                            got = (date, s2, v2, c2)
                            break
                    if got:
                        break
                if not got:
                    ok = False
                    break
                fc.place(fb, *got)
                moved[b] = got
            if ok:
                place[f["id"]] = (date, s, vid, c)
                for b, g in moved.items():
                    place[b] = g
                return nodes
            for b, g in moved.items():
                fc.unplace(fmap[b], *g)
            fc.unplace(f, date, s, vid, c)
            for b in block:
                fc.place(fmap[b], *saved[b])
    return nodes


def random_feasible(se: Season, cons=None, seed=7):
    """A 'hand-made' draft: feasible, but slots picked at random among feasible ones (the cost target in s5)."""
    prep_rules(cons, se)
    rng = random.Random(seed)
    fx = [f for f in draw(se) if f["away"] != "BYE"]
    fc = FastCheck(se, cons)
    rows = []
    bydate = {}
    for f in fx:
        bydate.setdefault(f["date"], []).append(f)
    for date in sorted(bydate):
        sl = all_slots(se, date)
        dom = {f["id"]: [(s, v, c) for (s, v, c) in sl if fc.static_ok(f, date, s, v)] for f in bydate[date]}
        for f in sorted(bydate[date], key=lambda f: (len(dom[f["id"]]), f["id"])):
            opts = list(dom[f["id"]])
            rng.shuffle(opts)
            for (s, v, c) in opts:
                if fc.dyn_ok(f, date, s, v, c):
                    fc.place(f, date, s, v, c)
                    rows.append({"id": f["id"], "grade": f["grade"], "round": f["round"], "date": date,
                                 "start": fmt_hm(s), "venue": v, "court": str(c), "home": f["home"],
                                 "away": f["away"], "status": ""})
                    break
            else:
                raise RuntimeError(f"no slot for {f['id']}")
    return rows
