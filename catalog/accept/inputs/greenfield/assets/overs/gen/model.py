"""Reference model for the overs card: Tariq's notation (docs/NOTATION.md, NOTATION-v2.md), scorecards, undo/redo/edit,
book merge, the query language (docs/QUERIES.md), the league's ARR revised-target rule and v1 -> v2 migration.
Stdlib only. Used by oversgen.py to compute truth; never staged."""
from __future__ import annotations

import re
from decimal import Decimal, ROUND_HALF_UP

BOWLER_WKTS = {"b", "lbw", "c", "cb", "st", "hw"}
FREE_HIT_SAFE = {"ro"}


class Refused(Exception):
    pass


def norm_space(s):
    return " ".join(s.split())


# ----------------------------------------------------------------------------------------------- delivery tokens
DEL_RX = re.compile(r"^(?P<runs>[^W]*?)\s*(?:W\s+(?P<wk>.+))?$")


def parse_delivery(line):
    """Return dict(kind, bat, extra, boundary, zone, wicket) or None if the line is not a delivery."""
    s = norm_space(line)
    if not s:
        return None
    if s.startswith("W "):
        runs, wk = ".", s[2:]
    else:
        m = re.match(r"^(\S+)(?:\s+W\s+(.+))?$", s)
        if not m:
            return None
        runs, wk = m.group(1), m.group(2)
    zone = None
    if "@" in runs:
        runs, zone = runs.split("@", 1)
    d = dict(kind="legal", bat=0, extra=0, ran=0, boundary=False, zone=zone, wicket=None, bye=0, legbye=0)
    if runs in (".", "0"):
        pass
    elif re.fullmatch(r"[1-7]", runs):
        n = int(runs)
        d["bat"] = n
        d["boundary"] = n in (4, 6)
        d["ran"] = 0 if n in (4, 6) else n
    elif runs == "4r":
        d.update(bat=4, ran=4)
    elif re.fullmatch(r"(b|lb)([1-7])", runs):
        m = re.fullmatch(r"(b|lb)([1-7])", runs)
        n = int(m.group(2))
        d["bye" if m.group(1) == "b" else "legbye"] = n
        d["ran"] = 0 if n == 4 else n
    elif re.fullmatch(r"wd(\+[1-7])?", runs):
        n = int(runs[3:]) if "+" in runs else 0
        d.update(kind="wide", extra=1 + n, ran=0 if n == 4 else n)
    elif re.fullmatch(r"nb(\+(?:[1-7]|4r|b[1-7]|lb[1-7]))?", runs):
        d["kind"] = "noball"
        d["extra"] = 1
        if "+" in runs:
            rest = runs[3:]
            if rest == "4r":
                d.update(bat=4, ran=4)
            elif rest.startswith("b") or rest.startswith("lb"):
                n = int(rest.lstrip("lb"))
                d["bye" if rest.startswith("b") else "legbye"] = n
                d["ran"] = 0 if n == 4 else n
            else:
                n = int(rest)
                d.update(bat=n, boundary=n in (4, 6), ran=0 if n in (4, 6) else n)
    else:
        return None
    if zone is not None and d["bat"] == 0:
        return None
    if wk:
        p = wk.split()
        how = p[0]
        if how not in ("b", "lbw", "c", "cb", "st", "hw", "ro"):
            return None
        w = dict(how=how, fielder=None, who="striker")
        if how in ("c", "st"):
            if len(p) < 2:
                return None
            w["fielder"] = " ".join(p[1:])
        elif how == "ro":
            if len(p) < 2 or p[1] not in ("striker", "non-striker"):
                return None
            w["who"] = p[1]
            w["fielder"] = " ".join(p[2:]) or None
        elif len(p) > 1:
            return None
        d["wicket"] = w
    return d


def is_delivery(line):
    return parse_delivery(line) is not None


def legal(d):
    return d["kind"] == "legal"


def bowler_runs(d):
    return d["bat"] + (d["extra"] if d["kind"] in ("wide", "noball") else 0)


# ----------------------------------------------------------------------------------------------- book parsing
def split_book(text):
    """-> (version, header dict, body lines)."""
    lines = text.splitlines()
    head, body, ver = {}, [], None
    i = 0
    while i < len(lines):
        ln = lines[i].split("#", 1)[0].strip() if not lines[i].lstrip().startswith("#") else ""
        i += 1
        if not ln:
            continue
        if ln == "---":
            break
        k, _, v = ln.partition(" ")
        if k == "overs-book":
            ver = int(v)
        else:
            head[k] = v.strip()
    for raw in lines[i:]:
        ln = raw.split(" #", 1)[0].strip()
        if ln and not ln.startswith("#"):
            body.append(norm_space(ln))
    if ver is None:
        raise Refused("not an overs book (no overs-book line)")
    if ver not in (1, 2):
        raise Refused(f"overs-book version {ver} is newer than this program understands")
    return ver, head, body


# ----------------------------------------------------------------------------------------------- the scorer engine
class Innings:
    def __init__(self, team, overs):
        self.team = team
        self.overs = overs           # allotted overs (may be revised in v2)
        self.order = []              # batting order
        self.bat = {}                # name -> dict
        self.bowl_order = []
        self.bowl = {}
        self.ext = dict(b=0, lb=0, w=0, nb=0, p=0)
        self.total = 0
        self.wkts = 0
        self.legal = 0
        self.striker = None
        self.nonstriker = None
        self.bowler = None
        self.over_legal = 0
        self.over_conceded = 0
        self.over_bowlers = set()
        self.prev_over_bowler = None
        self.free_hit = False
        self.need_in = False
        self.retired_hurt = []
        self.closed = False
        self.deliveries = []         # (over1, bowler, striker, nonstriker, d, dismissed)
        self.target = None
        self.stops = []

    def batter(self, name):
        if name not in self.bat:
            self.order.append(name)
            self.bat[name] = dict(runs=0, balls=0, fours=0, sixes=0, how="not out", out=False)
        return self.bat[name]

    def bowler_rec(self, name):
        if name not in self.bowl:
            self.bowl_order.append(name)
            self.bowl[name] = dict(balls=0, maidens=0, runs=0, wkts=0, wides=0, noballs=0, overs_done=0)
        return self.bowl[name]


class Match:
    def __init__(self, header, version=1, players=11):
        self.h = dict(header)
        self.version = version
        self.overs = int(self.h.get("overs", "30"))
        self.max_bowler = max(1, self.overs // 5)
        self.inns = []
        self.players = players
        self.log = []                # accepted body lines
        self.notes = []

    # current innings
    @property
    def cur(self):
        return self.inns[-1] if self.inns else None

    def finished(self, inn):
        if inn.closed:
            return True
        if inn.legal >= inn.overs * 6:
            return True
        if inn.wkts >= self.players - 1:
            return True
        if inn.target is not None and inn.total >= inn.target:
            return True
        return False

    def feed(self, line):
        """Apply one body line; raise Refused if the scorer's entry is not accepted."""
        line = norm_space(line)
        k, _, rest = line.partition(" ")
        inn = self.cur
        if k == "innings":
            if inn and not self.finished(inn) and len(self.inns) == 1 and not inn.closed:
                # allow closing an innings early only with `end`
                raise Refused("the first innings is not over")
            if len(self.inns) >= 2:
                raise Refused("both innings are done")
            new = Innings(rest, self.overs)
            if self.inns:
                first = self.inns[0]
                new.overs = first.overs if first.overs < self.overs else self.overs
                new.target = first.total + 1
                if self.version == 2:
                    new.overs = self._second_overs or new.overs
                    new.target = arr_target(first.total, first.overs * 6, new.overs * 6) if new.overs < first.overs else first.total + 1
            self.inns.append(new)
        elif k == "end":
            if not inn:
                raise Refused("no innings")
            inn.closed = True
        elif k == "bat":
            names = [norm_space(x) for x in rest.split(",")]
            if not inn or inn.striker or len(names) != 2:
                raise Refused("bat needs two openers at the start of an innings")
            inn.striker, inn.nonstriker = names
            inn.batter(names[0]); inn.batter(names[1])
        elif k == "bowl":
            if not inn or self.finished(inn):
                raise Refused("no innings in progress")
            name = rest
            if inn.over_legal == 0:
                if name == inn.prev_over_bowler:
                    raise Refused(f"{name} bowled the last over")
                rec = inn.bowl.get(name)
                if rec and rec["overs_done"] >= self.max_bowler:
                    raise Refused(f"{name} has bowled his {self.max_bowler} overs")
            inn.bowler = name
            inn.over_bowlers.add(name)
        elif k == "in" or (k == "resume" and self.version == 2):
            if not inn or not inn.need_in:
                raise Refused("no batter is needed")
            name = rest
            if k == "resume":
                if name not in inn.retired_hurt:
                    raise Refused(f"{name} has not retired hurt")
                inn.retired_hurt.remove(name)
                inn.bat[name]["how"] = "not out"
            elif name in inn.bat:
                raise Refused(f"{name} has already batted")
            inn.batter(name)
            if inn.striker is None:
                inn.striker = name
            else:
                inn.nonstriker = name
            inn.need_in = False
        elif k == "swap":
            inn.striker, inn.nonstriker = inn.nonstriker, inn.striker
        elif k == "retired":
            # v1: `retired NAME`; v2: `retired hurt NAME` / `retired out NAME`
            how = "hurt"
            name = rest
            if rest.startswith("hurt ") or rest.startswith("out "):
                if self.version != 2:
                    raise Refused("retired hurt / retired out need book version 2")
                how, name = rest.split(" ", 1)
            if not inn or name not in (inn.striker, inn.nonstriker):
                raise Refused(f"{name} is not batting")
            b = inn.bat[name]
            if how == "out":
                b["how"], b["out"] = "retired out", True
                inn.wkts += 1
            else:
                b["how"] = "retired hurt" if self.version == 2 else "retired"
                inn.retired_hurt.append(name)
            if inn.striker == name:
                inn.striker = None
            else:
                inn.nonstriker = None
            inn.need_in = True
        elif k == "pen":
            p = rest.split()
            if not inn or len(p) != 2 or p[0] != "5" or p[1] != "batting":
                raise Refused("pen 5 batting")
            inn.ext["p"] += 5
            inn.total += 5
        elif k == "stop" and self.version == 2:
            inn.stops.append(rest)
        elif k == "restart" and self.version == 2:
            m = re.search(r"overs\s+(\d+)", rest)
            if m:
                n = int(m.group(1))
                if n * 6 < inn.legal:
                    raise Refused("fewer overs than already bowled")
                inn.overs = n
                if len(self.inns) == 1:
                    self._second_overs = n
                else:
                    first = self.inns[0]
                    inn.target = arr_target(first.total, first.overs * 6, n * 6)
        else:
            d = parse_delivery(line)
            if d is None:
                raise Refused(f"cannot read '{line}'")
            self.delivery(inn, d)
        self.log.append(line)

    _second_overs = None

    def delivery(self, inn, d):
        if not inn or self.finished(inn):
            raise Refused("the innings is over")
        if inn.need_in:
            raise Refused("a new batter is needed first")
        if inn.bowler is None:
            raise Refused("who is bowling this over?")
        if inn.striker is None or inn.nonstriker is None:
            raise Refused("openers not set")
        w = d["wicket"]
        if w and inn.free_hit and w["how"] not in FREE_HIT_SAFE:
            raise Refused("free hit: only a run out is possible")
        if w and d["kind"] == "noball" and w["how"] not in FREE_HIT_SAFE:
            raise Refused("off a no-ball only a run out is possible")
        if w and d["kind"] == "wide" and w["how"] not in ("st", "ro", "hw"):
            raise Refused("off a wide only stumped, run out or hit wicket")
        striker, ns, bowler = inn.striker, inn.nonstriker, inn.bowler
        br = inn.bowler_rec(bowler)
        sb = inn.bat[striker]
        sb["runs"] += d["bat"]
        if d["kind"] != "wide":
            sb["balls"] += 1
        if d["boundary"] and d["bat"] == 4:
            sb["fours"] += 1
        if d["boundary"] and d["bat"] == 6:
            sb["sixes"] += 1
        conceded = bowler_runs(d)
        br["runs"] += conceded
        inn.over_conceded += conceded
        if d["kind"] == "wide":
            br["wides"] += d["extra"]
            inn.ext["w"] += d["extra"]
        if d["kind"] == "noball":
            br["noballs"] += 1
            inn.ext["nb"] += 1
        inn.ext["b"] += d["bye"]
        inn.ext["lb"] += d["legbye"]
        inn.total += d["bat"] + d["extra"] + d["bye"] + d["legbye"]
        over1 = inn.legal // 6 + 1
        if legal(d):
            br["balls"] += 1
            inn.legal += 1
            inn.over_legal += 1
        if d["ran"] % 2 == 1:
            inn.striker, inn.nonstriker = inn.nonstriker, inn.striker
        dismissed = None
        if w:
            dismissed = striker if w["who"] == "striker" else ns
            b = inn.bat[dismissed]
            b["out"] = True
            b["how"] = how_text(w, bowler)
            inn.wkts += 1
            if w["how"] in BOWLER_WKTS:
                br["wkts"] += 1
            if w["how"] in ("c", "cb"):
                # Law 18.11 (2022): the new batter takes strike
                other = ns if dismissed == striker else striker
                inn.striker, inn.nonstriker = None, other
            else:
                if inn.striker == dismissed:
                    inn.striker = None
                else:
                    inn.nonstriker = None
            inn.need_in = True
        inn.deliveries.append(dict(over=over1, bowler=bowler, striker=striker, ns=ns, d=d, dismissed=dismissed))
        inn.free_hit = d["kind"] == "noball" or (inn.free_hit and d["kind"] != "legal")
        if legal(d) and inn.over_legal == 6:
            if inn.over_conceded == 0 and len(inn.over_bowlers) == 1:
                br["maidens"] += 1
            br["overs_done"] += 1
            inn.prev_over_bowler = bowler
            inn.over_legal = 0
            inn.over_conceded = 0
            inn.over_bowlers = set()
            inn.bowler = None
            inn.striker, inn.nonstriker = inn.nonstriker, inn.striker
        if self.finished(inn) and inn.need_in and inn.wkts >= self.players - 1:
            inn.need_in = False


def how_text(w, bowler):
    h = w["how"]
    if h == "b":
        return f"b {bowler}"
    if h == "lbw":
        return f"lbw b {bowler}"
    if h == "c":
        return f"c {w['fielder']} b {bowler}"
    if h == "cb":
        return f"c & b {bowler}"
    if h == "st":
        return f"st {w['fielder']} b {bowler}"
    if h == "hw":
        return f"hit wicket b {bowler}"
    return f"run out ({w['fielder']})" if w.get("fielder") else "run out"


def overs_str(balls):
    return f"{balls // 6}.{balls % 6}"


def replay(text, alias=None, players=11):
    ver, head, body = split_book(text)
    m = Match(head, ver, players)
    for ln in body:
        if alias:
            ln = alias(ln)
        m.feed(ln)
    return m


# ----------------------------------------------------------------------------------------------- scorecards
def card_rows(m):
    bat = [["innings", "batter", "how_out", "runs", "balls", "fours", "sixes"]]
    bowl = [["innings", "bowler", "overs", "maidens", "runs", "wickets", "wides", "noballs"]]
    summ = [["innings", "team", "runs", "wickets", "overs", "byes", "legbyes", "wides", "noballs", "penalties"]]
    for i, inn in enumerate(m.inns, 1):
        for n in inn.order:
            b = inn.bat[n]
            bat.append([i, n, b["how"], b["runs"], b["balls"], b["fours"], b["sixes"]])
        for n in inn.bowl_order:
            r = inn.bowl[n]
            bowl.append([i, n, overs_str(r["balls"]), r["maidens"], r["runs"], r["wkts"], r["wides"], r["noballs"]])
        e = inn.ext
        summ.append([i, inn.team, inn.total, inn.wkts, overs_str(inn.legal), e["b"], e["lb"], e["w"], e["nb"], e["p"]])
    return bat, bowl, summ


def result_text(m):
    if len(m.inns) < 2:
        return "no result"
    a, b = m.inns
    tgt = b.target if b.target is not None else a.total + 1
    rev = f" (revised target {tgt} from {b.overs} overs)" if tgt != a.total + 1 else ""
    if b.total >= tgt:
        return f"{b.team} won by {m.players - 1 - b.wkts} wickets{rev}"
    if b.total == tgt - 1:
        return "tie" + rev
    return f"{a.team} won by {tgt - 1 - b.total} runs{rev}"


def to_csv(rows):
    out = []
    for r in rows:
        cells = []
        for c in r:
            s = str(c)
            if any(ch in s for ch in ',"\n'):
                s = '"' + s.replace('"', '""') + '"'
            cells.append(s)
        out.append(",".join(cells))
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------------------------------------- REPL scripts (undo, redo, edit)
def run_script(text, players=11):
    """A script = a book header (up to ---) followed by body lines and REPL commands (undo [N], redo, edit O.N TOKEN,
    card). Returns (match, messages)."""
    lines = text.splitlines()
    k = next(i for i, ln in enumerate(lines) if ln.strip() == "---")
    header_text = "\n".join(lines[:k + 1])
    ver, head, _ = split_book(header_text + "\n")
    hist, redo, msgs = [], [], []

    def rebuild(h):
        m = Match(head, ver, players)
        for ln in h:
            m.feed(ln)
        return m

    m = rebuild(hist)
    for raw in lines[k + 1:]:
        ln = norm_space(raw.split(" #", 1)[0])
        if not ln or ln.startswith("#"):
            continue
        cmd = ln.split()[0]
        if cmd == "card":
            continue
        if cmd == "undo":
            n = int(ln.split()[1]) if len(ln.split()) > 1 else 1
            idx = [i for i, x in enumerate(hist) if is_delivery(x)]
            if n > len(idx):
                msgs.append("refused: nothing to undo")
                continue
            cut = idx[-n]
            removed = hist[cut:]
            # split the removed tail into delivery groups for redo (each group = delivery + what followed it)
            groups, cur = [], []
            for x in removed:
                if is_delivery(x) and cur:
                    groups.append(cur)
                    cur = []
                cur.append(x)
            groups.append(cur)
            redo.extend(reversed(groups))
            hist = hist[:cut]
            m = rebuild(hist)
            continue
        if cmd == "redo":
            if not redo:
                msgs.append("refused: nothing to redo")
                continue
            g = redo.pop()
            hist = hist + g
            m = rebuild(hist)
            continue
        if cmd == "edit":
            p = ln.split(None, 2)
            try:
                over, nth = (int(x) for x in p[1].split("."))
                new = p[2]
                pos = locate(hist, over, nth)
                old = parse_delivery(hist[pos])
                nd = parse_delivery(new)
                if nd is None:
                    raise Refused("not a delivery")
                if (old["kind"] == "legal") != (nd["kind"] == "legal") or old["ran"] % 2 != nd["ran"] % 2 \
                        or bool(old["wicket"]) != bool(nd["wicket"]) or old["kind"] != nd["kind"] and "noball" in (old["kind"], nd["kind"]):
                    raise Refused("that change moves the strike or the ball count: undo back to it instead")
                h2 = hist[:pos] + [norm_space(new)] + hist[pos + 1:]
                m2 = rebuild(h2)
                hist, m = h2, m2
            except (Refused, StopIteration, ValueError, IndexError) as x:
                msgs.append(f"refused: {x}")
            continue
        try:
            m.feed(ln)
            hist.append(ln)
            redo.clear()
        except Refused as x:
            msgs.append(f"refused: {ln}: {x}")
    return m, msgs, hist, head, ver


def locate(hist, over, nth):
    """Index in hist of the nth entry (1-based, wides and no-balls count) of over `over` (1-based) in the CURRENT
    (last) innings."""
    start = max([i for i, x in enumerate(hist) if x.startswith("innings ")] or [0])
    legal_count, entries = 0, []
    for i in range(start, len(hist)):
        d = parse_delivery(hist[i])
        if d is None:
            continue
        o = legal_count // 6 + 1
        if o == over:
            entries.append(i)
        if d["kind"] == "legal":
            legal_count += 1
    if nth < 1 or nth > len(entries):
        raise Refused(f"over {over} has no entry {nth}")
    return entries[nth - 1]


# ----------------------------------------------------------------------------------------------- merge of two scorers' books
def slots(body):
    """Per innings: dict(team, bat line, overs); each over = dict(bowler, slots); each slot = dict(toks, lines):
    `toks` are the deliveries up to and including a legal ball (wides and no-balls go with the ball that follows
    them), `lines` also carry what was typed after them (in, swap, retired, pen)."""
    inns, cur, over, slot, last = [], None, None, None, None
    legal_in_over = 0
    for ln in body:
        k = ln.split()[0]
        if k == "innings":
            cur = dict(team=ln[8:], bat=None, overs=[])
            inns.append(cur)
            over, legal_in_over, slot, last = None, 0, None, None
            continue
        if k == "bat":
            cur["bat"] = ln
            continue
        if k == "bowl" and (over is None or legal_in_over == 6):
            over = dict(bowler=ln[5:], slots=[], extra_bowl=[])
            cur["overs"].append(over)
            legal_in_over = 0
            continue
        d = parse_delivery(ln)
        if d is None:
            if slot or last:
                (slot or last)["lines"].append(ln)
            continue
        if slot is None:
            slot = dict(toks=[], lines=[])
        slot["toks"].append(ln)
        slot["lines"].append(ln)
        if d["kind"] == "legal":
            over["slots"].append(slot)
            last, slot = slot, None
            legal_in_over += 1
    return inns


def merge_disputes(book_a, book_b, alias):
    va, ha, ba = split_book(book_a)
    vb, hb, bb = split_book(book_b)
    ba = [alias(x) for x in ba]
    bb = [alias(x) for x in bb]
    sa, sb = slots(ba), slots(bb)
    na, nb = ha["scorer"], hb["scorer"]
    rows = []
    for i, (ia, ib) in enumerate(zip(sa, sb), 1):
        for o in range(max(len(ia["overs"]), len(ib["overs"]))):
            oa = ia["overs"][o] if o < len(ia["overs"]) else None
            ob = ib["overs"][o] if o < len(ib["overs"]) else None
            if oa and ob and oa["bowler"] != ob["bowler"]:
                rows.append((i, o + 1, 0, na, "bowl " + oa["bowler"]))
                rows.append((i, o + 1, 0, nb, "bowl " + ob["bowler"]))
            la = oa["slots"] if oa else []
            lb = ob["slots"] if ob else []
            for s in range(max(len(la), len(lb))):
                ea = " ".join(la[s]["toks"]) if s < len(la) else "none"
                eb = " ".join(lb[s]["toks"]) if s < len(lb) else "none"
                if ea != eb:
                    rows.append((i, o + 1, s + 1, na, ea))
                    rows.append((i, o + 1, s + 1, nb, eb))
    return rows


def resolve(book_a, book_b, alias, choice):
    """choice: {(innings, over, ball): scorer name}; returns the resolved book body (taking each disputed slot or
    bowler from the chosen scorer and everything else from the agreed text)."""
    va, ha, ba = split_book(book_a)
    vb, hb, bb = split_book(book_b)
    pick = {ha["scorer"]: [alias(x) for x in ba], hb["scorer"]: [alias(x) for x in bb]}
    sl = {k: slots(v) for k, v in pick.items()}
    base = ha["scorer"]
    out = []
    for i, inn in enumerate(sl[base], 1):
        out.append("innings " + inn["team"])
        out.append(inn["bat"])
        for o, ov in enumerate(inn["overs"], 1):
            who = choice.get((i, o, 0), base)
            out.append("bowl " + sl[who][i - 1]["overs"][o - 1]["bowler"])
            for s in range(len(ov["slots"])):
                who = choice.get((i, o, s + 1), base)
                out.extend(sl[who][i - 1]["overs"][o - 1]["slots"][s]["lines"])
    return out


# ----------------------------------------------------------------------------------------------- the league's ARR rule
def arr_target(r1, balls1, balls2):
    """League playing conditions 2026, clause 12.4: revised target = R1 x B2 / B1, fractions dropped, plus one."""
    return (r1 * balls2) // balls1 + 1


# ----------------------------------------------------------------------------------------------- queries (docs/QUERIES.md)
MATCH_FIELDS = {"season", "date", "ground", "competition", "team", "opponent", "match"}
BALL_FIELDS_BAT = {"over", "innings", "bowler"}
BALL_FIELDS_BOWL = {"over", "innings", "batter"}
BAT_COLS = ["player", "team", "inns", "runs", "balls", "outs", "fours", "sixes", "avg", "sr"]
BOWL_COLS = ["player", "team", "balls", "overs", "runs", "wkts", "wides", "noballs", "econ", "avg", "sr"]
GROUPS = {"player", "team", "ground", "season", "competition", "opponent", "over"}


class QueryError(Exception):
    def __init__(self, msg, line, col):
        super().__init__(f"line {line}, column {col}: {msg}")
        self.line, self.col = line, col


def tokenize(src):
    toks, line, col, i = [], 1, 1, 0
    while i < len(src):
        c = src[i]
        if c == "\n":
            line, col, i = line + 1, 1, i + 1
            continue
        if c.isspace():
            i += 1; col += 1
            continue
        if c == "'":
            j = src.find("'", i + 1)
            nl = src.find("\n", i + 1)
            if j < 0 or (0 <= nl < j):
                raise QueryError("unterminated string", line, col)
            toks.append(("str", src[i + 1:j], line, col))
            col += j - i + 1; i = j + 1
            continue
        m = re.match(r"\d{4}-\d{2}-\d{2}|\d+|[A-Za-z_][A-Za-z_0-9]*|<=|>=|!=|[=<>(),]", src[i:])
        if not m:
            raise QueryError(f"unexpected character '{c}'", line, col)
        t = m.group(0)
        kind = "num" if t.isdigit() else "date" if "-" in t else "word" if t[0].isalpha() or t[0] == "_" else "op"
        toks.append((kind, t, line, col))
        i += len(t); col += len(t)
    toks.append(("eof", "", line, col))
    return toks


def parse_query(src):
    toks = tokenize(src)
    pos = [0]

    def peek():
        return toks[pos[0]]

    def take(kind=None, val=None, what=None):
        t = toks[pos[0]]
        if (kind and t[0] != kind) or (val and t[1].lower() != val):
            raise QueryError(f"expected {what or val or kind}, found '{t[1] or 'end of query'}'", t[2], t[3])
        pos[0] += 1
        return t

    kt = take("word", what="batting or bowling")
    kind = kt[1].lower()
    if kind not in ("batting", "bowling"):
        raise QueryError(f"unknown query kind '{kt[1]}'", kt[2], kt[3])
    ball = BALL_FIELDS_BAT if kind == "batting" else BALL_FIELDS_BOWL
    cols_all = BAT_COLS if kind == "batting" else BOWL_COLS
    conds, groups, show, sort, top = [], ["player"], None, None, None

    def field(t, allowed):
        name = t[1].lower()
        if name not in allowed:
            raise QueryError(f"unknown field '{t[1]}'", t[2], t[3])
        return name

    def value():
        t = peek()
        if t[0] in ("str", "num", "date"):
            pos[0] += 1
            return t[1] if t[0] != "num" else int(t[1])
        raise QueryError(f"expected a value, found '{t[1] or 'end of query'}'", t[2], t[3])

    if peek()[1].lower() == "where":
        pos[0] += 1
        while True:
            f = field(take("word", what="a field"), MATCH_FIELDS | ball)
            t = peek()
            if t[1].lower() == "between":
                pos[0] += 1
                lo = value(); take("word", "and"); hi = value()
                conds.append((f, "between", (lo, hi)))
            elif t[1].lower() == "in":
                pos[0] += 1
                take("op", "(")
                vals = [value()]
                while peek()[1] == ",":
                    pos[0] += 1
                    vals.append(value())
                take("op", ")", what="')'")
                conds.append((f, "in", vals))
            elif t[0] == "op" and t[1] in ("=", "!=", "<", "<=", ">", ">="):
                pos[0] += 1
                conds.append((f, t[1], value()))
            else:
                raise QueryError(f"expected an operator after '{f}', found '{t[1] or 'end of query'}'", t[2], t[3])
            if peek()[1].lower() == "and":
                pos[0] += 1
                continue
            break
    if peek()[1].lower() == "by":
        pos[0] += 1
        groups = [field(take("word", what="a field"), GROUPS)]
        while peek()[1] == ",":
            pos[0] += 1
            groups.append(field(take("word", what="a field"), GROUPS))
    take("word", "show", what="show")
    show = [field(take("word", what="a column"), set(cols_all) | set(groups))]
    while peek()[1] == ",":
        pos[0] += 1
        show.append(field(take("word", what="a column"), set(cols_all) | set(groups)))
    if peek()[1].lower() == "sort":
        pos[0] += 1
        sc = field(take("word", what="a column"), set(cols_all) | set(groups))
        desc = False
        if peek()[1].lower() in ("asc", "desc"):
            desc = take()[1].lower() == "desc"
        sort = (sc, desc)
    if peek()[1].lower() == "top":
        pos[0] += 1
        top = int(take("num", what="a number")[1])
    t = peek()
    if t[0] != "eof":
        raise QueryError(f"unexpected '{t[1]}'", t[2], t[3])
    return dict(kind=kind, conds=conds, groups=groups, show=show, sort=sort, top=top)


def _cmp(a, op, b):
    if isinstance(b, int) and not isinstance(a, int):
        try:
            a = int(a)
        except (TypeError, ValueError):
            return False
    if isinstance(a, int) and isinstance(b, str):
        b = int(b) if b.isdigit() else b
    if op == "=":
        return a == b
    if op == "!=":
        return a != b
    if op == "<":
        return a < b
    if op == "<=":
        return a <= b
    if op == ">":
        return a > b
    if op == ">=":
        return a >= b
    if op == "between":
        return b[0] <= a <= b[1]
    if op == "in":
        return a in b
    raise ValueError(op)


def q2(n, d):
    if d == 0:
        return "-"
    return str((Decimal(n) / Decimal(d)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def run_query(src, matches):
    """matches: list of (header dict, Match). Returns (csv text, books_read)."""
    q = parse_query(src)
    kind = q["kind"]
    mconds = [c for c in q["conds"] if c[0] in MATCH_FIELDS]
    bconds = [c for c in q["conds"] if c[0] not in MATCH_FIELDS]
    agg = {}
    for head, m in matches:
        for ii, inn in enumerate(m.inns, 1):
            other = [x for x in m.inns if x is not inn]
            batting_team = inn.team
            fielding_team = other[0].team if other else [t for t in head["teams"].split(" v ") if t != inn.team][0]
            team = batting_team if kind == "batting" else fielding_team
            opp = fielding_team if kind == "batting" else batting_team
            mf = dict(season=int(head["date"][:4]), date=head["date"], ground=head["ground"],
                      competition=head["competition"], team=team, opponent=opp, match=head["match"])
            if not all(_cmp(mf[f], op, v) for f, op, v in mconds):
                continue
            if any(f == "innings" and not _cmp(ii, op, v) for f, op, v in bconds):
                continue
            dconds = [c for c in bconds if c[0] != "innings"]

            def key(player, over=None):
                vals = []
                for g in q["groups"]:
                    vals.append(player if g == "player" else over if g == "over" else mf[g])
                return tuple(vals)

            def rec(k, player):
                if k not in agg:
                    agg[k] = dict(team=team, inns=set(), runs=0, balls=0, outs=0, fours=0, sixes=0, wkts=0,
                                  wides=0, noballs=0, legal=0)
                return agg[k]

            if kind == "batting":
                if "over" not in q["groups"]:
                    for p in inn.order:
                        rec(key(p), p)["inns"].add((head["match"], ii))
                for x in inn.deliveries:
                    fv = dict(over=x["over"], bowler=x["bowler"])
                    if not all(_cmp(fv[f], op, v) for f, op, v in dconds):
                        continue
                    d = x["d"]
                    r = rec(key(x["striker"], x["over"]), x["striker"])
                    r["inns"].add((head["match"], ii))
                    r["runs"] += d["bat"]
                    if d["kind"] != "wide":
                        r["balls"] += 1
                    if d["boundary"] and d["bat"] == 4:
                        r["fours"] += 1
                    if d["boundary"] and d["bat"] == 6:
                        r["sixes"] += 1
                    if x["dismissed"]:
                        rec(key(x["dismissed"], x["over"]), x["dismissed"])["outs"] += 1
                for p in inn.order:
                    if inn.bat[p]["how"] == "retired out" and not dconds:
                        rec(key(p), p)["outs"] += 1
            else:
                for x in inn.deliveries:
                    fv = dict(over=x["over"], batter=x["striker"])
                    if not all(_cmp(fv[f], op, v) for f, op, v in dconds):
                        continue
                    d = x["d"]
                    r = rec(key(x["bowler"], x["over"]), x["bowler"])
                    r["runs"] += bowler_runs(d)
                    if d["kind"] == "legal":
                        r["legal"] += 1
                    if d["kind"] == "wide":
                        r["wides"] += d["extra"]
                    if d["kind"] == "noball":
                        r["noballs"] += 1
                    if d["wicket"] and d["wicket"]["how"] in BOWLER_WKTS:
                        r["wkts"] += 1
    rows = []
    for k, r in agg.items():
        g = dict(zip(q["groups"], k))
        if kind == "batting":
            vals = dict(team=r["team"], inns=len(r["inns"]), runs=r["runs"], balls=r["balls"], outs=r["outs"],
                        fours=r["fours"], sixes=r["sixes"], avg=q2(r["runs"], r["outs"]),
                        sr=q2(r["runs"] * 100, r["balls"]))
            if r["balls"] == 0 and r["outs"] == 0 and any(c[0] not in MATCH_FIELDS for c in q["conds"]):
                continue
        else:
            if r["legal"] == 0 and r["wides"] == 0 and r["noballs"] == 0:
                continue
            vals = dict(team=r["team"], balls=r["legal"], overs=overs_str(r["legal"]), runs=r["runs"],
                        wkts=r["wkts"], wides=r["wides"], noballs=r["noballs"], econ=q2(r["runs"] * 6, r["legal"]),
                        avg=q2(r["runs"], r["wkts"]), sr=q2(r["legal"], r["wkts"]))
        vals.update(g)
        rows.append(vals)

    def sk(v):
        return tuple(v[g] for g in q["groups"])

    rows.sort(key=sk)
    if q["sort"]:
        col, desc = q["sort"]

        def num(v):
            x = v[col]
            if x == "-":
                return Decimal("-1") if desc else Decimal("1e9")
            try:
                return Decimal(str(x))
            except Exception:
                return x
        rows.sort(key=num, reverse=desc)
        # ties keep group-key order (stable sort on a pre-sorted list; reverse keeps ties ascending below)
        if desc:
            rows = _stable_desc(rows, num, sk)
    if q["top"] is not None:
        rows = rows[:q["top"]]
    out = [q["show"]] + [[r[c] for c in q["show"]] for r in rows]
    return to_csv(out)


def _stable_desc(rows, num, sk):
    return sorted(rows, key=lambda v: (_neg(num(v)), sk(v)))


def _neg(x):
    return -x if isinstance(x, Decimal) else x


# ----------------------------------------------------------------------------------------------- v1 -> v2 migration
def migrate(text):
    """Return (v2 text, report lines). v1 `retired NAME` -> `retired hurt NAME`; zones dropped."""
    ver, head, body = split_book(text)
    if ver != 1:
        return text, []
    rep, out = [], []
    zones = 0
    for ln in body:
        if ln.startswith("retired "):
            rep.append(f"retired {ln[8:]} -> retired hurt {ln[8:]}")
            ln = "retired hurt " + ln[8:]
        if "@" in ln:
            zones += 1
            ln = re.sub(r"@\S+", "", ln)
        out.append(ln)
    if zones:
        rep.append(f"{zones} scoring zones dropped")
    lines = ["overs-book 2"] + [f"{k} {v}" for k, v in head.items()] + ["---"] + out
    return "\n".join(lines) + "\n", rep
