"""cuelite reference model (hand-written for the card, 2026-12-14).

Final semantics of all ten sessions, as Jonas's docs describe them: show files v1 and v2 (SHOW.md, SHOW2.md), the
cue stack with fades (PLAYBACK.md), effects run by gen/luaref (EFFECTS.md, SANDBOX.md), Art-Net ArtDmx packets
(ARTNET.md), the schedule with the Berlin calendar and the district permit cap (SCHEDULE.md), the edit console with
undo (EDITING.md), stacks (STACKS.md). Fixtures for early sessions never use what later sessions add, so the final
model gives the early answers too. Effect script runs go through the compiled helper (LUAREF, set by cuegen.py).
"""
import datetime as dt
import hashlib
import math
import os
import re
import subprocess

FPS = 44
LUAREF = None          # path of the compiled gen/luaref.c (set by cuegen.py)
PRINT_REMOVED = False  # s8: print() in effects is a no-op (cuegen sets it for the after-s8 truths)


class ShowError(Exception):
    def __init__(self, line, msg):
        super().__init__(f"line {line}: {msg}")
        self.line, self.msg = line, msg


NAME = re.compile(r"^[A-Za-z0-9_-]+$")


def fmt_num(tenths):
    """canonical decimal with at most one fractional digit, from tenths"""
    if tenths % 10 == 0:
        return str(tenths // 10)
    return f"{tenths // 10}.{tenths % 10}"


def parse_tenths(s, line, what):
    m = re.fullmatch(r"(\d+)(?:\.(\d))?", s)
    if not m:
        raise ShowError(line, f"bad {what} {s}")
    return int(m.group(1)) * 10 + int(m.group(2) or 0)


def rhaz(num, den):
    """num/den rounded half away from zero (den > 0)"""
    q = (abs(num) * 2 + den) // (2 * den)
    return q if num >= 0 else -q


class Show:
    def __init__(self):
        self.version = 1
        self.title = ""
        self.universes = []     # (name, net, subnet, uni)
        self.types = {}         # name -> [(channel, width)]
        self.type_order = []
        self.fixtures = {}      # name -> (type, universe, address)
        self.fixture_order = []
        self.groups = {}        # name -> [fixtures]
        self.group_order = []
        self.palettes = {}      # v2: name -> [(ch, level)]
        self.palette_order = []
        self.stacks = []        # v2 (s10): stack names in order; [] = one unnamed stack
        self.cues = []          # dicts: stack, num (tenths), label, fade (tenths), entries, effects
        self.schedule = []      # ("go", days, hh, mm, stack, cuenum) / ("cap", target, ch, value, (h1,m1), (h2,m2))
        self.base_dir = "."

    # ---- lookups
    def members(self, target):
        if target.startswith("@"):
            return self.groups[target[1:]]
        return [target]

    def chwidth(self, fixture, ch):
        for c, w in self.types[self.fixtures[fixture][0]]:
            if c == ch:
                return w
        return None

    def ch_order(self, target):
        f = self.members(target)[0]
        return [c for c, _w in self.types[self.fixtures[f][0]]]

    def stack_cues(self, stack):
        return sorted([c for c in self.cues if c["stack"] == stack], key=lambda c: c["num"])

    def stack_names(self):
        return self.stacks or ["main"]


LEVEL1 = re.compile(r"^\d+$")


def parse_level(tok, width, version, line):
    mx = 255 if width == 8 else 65535
    if version == 1:
        if not LEVEL1.match(tok) or int(tok) > 255:
            raise ShowError(line, f"bad level {tok}")
        return int(tok)
    m = re.fullmatch(r"#(\d+)", tok)
    if m:
        v = int(m.group(1))
        if v > mx:
            raise ShowError(line, f"level {tok} out of range")
        return v
    m = re.fullmatch(r"(\d+)(?:\.(\d))?%", tok)
    if m:
        pt = int(m.group(1)) * 10 + int(m.group(2) or 0)
        if pt > 1000:
            raise ShowError(line, f"level {tok} out of range")
        return (pt * mx * 2 + 1000) // 2000
    raise ShowError(line, f"bad level {tok}")


def fmt_level(v, version):
    return str(v) if version == 1 else f"#{v}"


def tokenize(line, ln):
    toks, i = [], 0
    while i < len(line):
        c = line[i]
        if c.isspace():
            i += 1
        elif c == '"':
            j = line.find('"', i + 1)
            if j < 0:
                raise ShowError(ln, "unterminated string")
            toks.append(('"', line[i + 1:j]))
            i = j + 1
        else:
            j = i
            while j < len(line) and not line[j].isspace() and line[j] != '"':
                j += 1
            toks.append(("w", line[i:j]))
            i = j
    return toks


DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def parse_days(s, ln):
    if s in ("daily", "holidays"):
        return s
    out = set()
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-", 1)
            if a not in DAYS or b not in DAYS:
                raise ShowError(ln, f"bad days {s}")
            i, j = DAYS.index(a), DAYS.index(b)
            k = i
            while True:
                out.add(k)
                if k == j:
                    break
                k = (k + 1) % 7
        else:
            if part not in DAYS:
                raise ShowError(ln, f"bad days {s}")
            out.add(DAYS.index(part))
    return frozenset(out)


def fmt_days(d):
    if isinstance(d, str):
        return d
    return ",".join(DAYS[i] for i in sorted(d))


def parse_hhmm(s, ln):
    m = re.fullmatch(r"(\d\d):(\d\d)", s)
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        raise ShowError(ln, f"bad time {s}")
    return int(m.group(1)), int(m.group(2))


def parse_show(path, text=None):
    if text is None:
        with open(path, "rb") as f:
            text = f.read().decode("utf-8")
    sh = Show()
    sh.base_dir = os.path.dirname(os.path.abspath(path))
    lines = text.split("\n")
    cue = None
    section = None
    stack = None
    seen_header = False
    for ln, raw in enumerate(lines, 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        line = raw.rstrip("\r")
        indented = line[0] in " \t"
        toks = tokenize(line, ln)
        words = [t[1] for t in toks]
        if not seen_header:
            if len(words) == 3 and words[0] == "cuelite" and words[1] == "show":
                if words[2] not in ("1", "2"):
                    raise ShowError(ln, f"unsupported show version {words[2]}")
                sh.version = int(words[2])
                seen_header = True
                continue
            raise ShowError(ln, "first line must be: cuelite show 1")
        k = words[0]
        if indented:
            if section == "schedule":
                _sched_line(sh, words, ln)
                continue
            if cue is None:
                raise ShowError(ln, "indented line outside a cue")
            if k == "effect":
                if len(words) < 5:
                    raise ShowError(ln, "effect NAME SCRIPT TARGET CHANNEL [k=v ...]")
                name, script, target, ch = words[1:5]
                _check_target(sh, target, ch, ln)
                params = []
                for w in words[5:]:
                    if "=" not in w:
                        raise ShowError(ln, f"bad parameter {w}")
                    params.append(tuple(w.split("=", 1)))
                cue["effects"].append({"name": name, "script": script, "target": target, "ch": ch, "params": params})
                continue
            target = k
            _check_target(sh, target, None, ln)
            pairs = []
            rest = words[1:]
            i = 0
            while i < len(rest):
                w = rest[i]
                if sh.version == 2 and w in sh.palettes:
                    for c, v in sh.palettes[w]:
                        _check_target(sh, target, c, ln)
                        pairs.append((c, parse_level(v, sh.chwidth(sh.members(target)[0], c), 2, ln)))
                    i += 1
                    continue
                if i + 1 >= len(rest):
                    raise ShowError(ln, f"channel {w} without a level")
                _check_target(sh, target, w, ln)
                width = sh.chwidth(sh.members(target)[0], w)
                pairs.append((w, parse_level(rest[i + 1], width, sh.version, ln)))
                i += 2
            d = {}
            for c, v in pairs:
                d[c] = v
            order = sh.ch_order(target)
            cue["entries"].append((target, [(c, d[c]) for c in order if c in d]))
            continue
        cue = None
        section = None
        if k == "title":
            sh.title = toks[1][1] if len(toks) > 1 else ""
        elif k == "universe":
            if len(words) != 8 or words[2] != "net" or words[4] != "subnet" or words[6] != "uni":
                raise ShowError(ln, "universe NAME net N subnet S uni U")
            net, sub, uni = int(words[3]), int(words[5]), int(words[7])
            if not (0 <= net <= 127 and 0 <= sub <= 15 and 0 <= uni <= 15):
                raise ShowError(ln, "net 0-127, subnet 0-15, uni 0-15")
            sh.universes.append((words[1], net, sub, uni))
        elif k == "type":
            chans = []
            for w in words[2:]:
                if ":" in w:
                    c, wd = w.split(":", 1)
                    if sh.version == 1 or wd != "16":
                        raise ShowError(ln, f"bad channel {w}")
                    chans.append((c, 16))
                else:
                    chans.append((w, 8))
            sh.types[words[1]] = chans
            sh.type_order.append(words[1])
        elif k == "fixture":
            name, typ, uni, addr = words[1], words[2], words[3], int(words[4])
            if typ not in sh.types:
                raise ShowError(ln, f"unknown type {typ}")
            if uni not in [u[0] for u in sh.universes]:
                raise ShowError(ln, f"unknown universe {uni}")
            slots = sum(w // 8 for _c, w in sh.types[typ])
            if addr < 1 or addr + slots - 1 > 512:
                raise ShowError(ln, f"address {addr} out of range")
            sh.fixtures[name] = (typ, uni, addr)
            sh.fixture_order.append(name)
        elif k == "group":
            for f in words[2:]:
                if f not in sh.fixtures:
                    raise ShowError(ln, f"unknown fixture {f}")
            sh.groups[words[1]] = words[2:]
            sh.group_order.append(words[1])
        elif k == "palette" and sh.version == 2:
            pairs = []
            for i in range(2, len(words), 2):
                pairs.append((words[i], words[i + 1]))
            sh.palettes[words[1]] = pairs  # levels resolved per target width below
            sh.palette_order.append(words[1])
        elif k == "stack" and sh.version == 2:
            stack = words[1]
            sh.stacks.append(stack)
        elif k == "cue":
            if len(toks) < 5 or toks[2][0] != '"' or words[3] != "fade":
                raise ShowError(ln, 'cue N "label" fade SECONDS')
            num = parse_tenths(words[1], ln, "cue number")
            st = stack or "main"
            if any(c["num"] == num and c["stack"] == st for c in sh.cues):
                raise ShowError(ln, f"cue {words[1]} twice")
            cue = {"stack": st, "num": num, "label": toks[2][1], "fade": parse_tenths(words[4], ln, "fade"),
                   "entries": [], "effects": []}
            sh.cues.append(cue)
        elif k == "schedule":
            section = "schedule"
        else:
            raise ShowError(ln, f"unknown line {k}")
    return sh


def _check_target(sh, target, ch, ln):
    if target.startswith("@"):
        if target[1:] not in sh.groups:
            raise ShowError(ln, f"unknown group {target[1:]}")
    elif target not in sh.fixtures:
        raise ShowError(ln, f"unknown fixture {target}")
    if ch is not None:
        for f in sh.members(target):
            if sh.chwidth(f, ch) is None:
                raise ShowError(ln, f"fixture {f} has no channel {ch}")


def _sched_line(sh, words, ln):
    if words[0] == "at":
        # at HH:MM DAYS go [STACK] N
        hh, mm = parse_hhmm(words[1], ln)
        days = parse_days(words[2], ln)
        if words[3] != "go":
            raise ShowError(ln, "at HH:MM DAYS go N")
        if len(words) == 6:
            st, n = words[4], words[5]
        else:
            st, n = None, words[4]
        sh.schedule.append(("go", days, hh, mm, st, parse_tenths(n, ln, "cue number")))
    elif words[0] == "cap":
        # cap TARGET CHANNEL LEVEL from HH:MM to HH:MM
        target, ch, lv = words[1], words[2], words[3]
        _check_target(sh, target, ch, ln)
        width = sh.chwidth(sh.members(target)[0], ch)
        sh.schedule.append(("cap", target, ch, parse_level(lv, width, sh.version, ln),
                            parse_hhmm(words[5], ln), parse_hhmm(words[7], ln)))
    else:
        raise ShowError(ln, f"unknown schedule line {words[0]}")


# ---------------------------------------------------------------- canonical writer

def write_show(sh):
    v = sh.version
    o = [f"cuelite show {v}", f'title "{sh.title}"']
    for n, net, sub, uni in sh.universes:
        o.append(f"universe {n} net {net} subnet {sub} uni {uni}")
    for t in sh.type_order:
        o.append("type " + t + " " + " ".join(c if w == 8 else f"{c}:16" for c, w in sh.types[t]))
    for f in sh.fixture_order:
        typ, uni, addr = sh.fixtures[f]
        o.append(f"fixture {f} {typ} {uni} {addr}")
    for g in sh.group_order:
        o.append("group " + g + " " + " ".join(sh.groups[g]))
    for p in sh.palette_order:
        o.append("palette " + p + " " + " ".join(f"{c} {lv}" for c, lv in sh.palettes[p]))
    for st in sh.stack_names():
        if sh.stacks:
            o.append(f"stack {st}")
        for c in sh.stack_cues(st):
            o.append(f'cue {fmt_num(c["num"])} "{c["label"]}" fade {fmt_num(c["fade"])}')
            for target, pairs in c["entries"]:
                o.append("  " + target + " " + " ".join(f"{ch} {fmt_level(lv, v)}" for ch, lv in pairs))
            for e in c["effects"]:
                ps = "".join(f" {k}={val}" for k, val in e["params"])
                o.append(f'  effect {e["name"]} {e["script"]} {e["target"]} {e["ch"]}{ps}')
    if sh.schedule:
        o.append("schedule")
        for r in sh.schedule:
            if r[0] == "go":
                _k, days, hh, mm, st, n = r
                o.append(f"  at {hh:02d}:{mm:02d} {fmt_days(days)} go {st + ' ' if st else ''}{fmt_num(n)}")
            else:
                _k, target, ch, lv, (h1, m1), (h2, m2) = r
                o.append(f"  cap {target} {ch} {fmt_level(lv, v)} from {h1:02d}:{m1:02d} to {h2:02d}:{m2:02d}")
    return "\n".join(o) + "\n"


def upgrade(sh):
    """v1 -> v2: same show, raw levels; nothing else changes"""
    import copy
    s2 = copy.deepcopy(sh)
    s2.version = 2
    return s2


# ---------------------------------------------------------------- patch

def patch(sh):
    """list of channels: (fixture, ch, width, universe index, slot (1-based, coarse))"""
    uidx = {u[0]: i for i, u in enumerate(sh.universes)}
    out = []
    for f in sh.fixture_order:
        typ, uni, addr = sh.fixtures[f]
        s = addr
        for c, w in sh.types[typ]:
            out.append((f, c, w, uidx[uni], s))
            s += w // 8
    return out


def cue_levels(sh, cue):
    lv = {}
    if cue is None:
        return lv
    for target, pairs in cue["entries"]:
        for f in sh.members(target):
            for c, v in pairs:
                lv[(f, c)] = v
    return lv


# ---------------------------------------------------------------- effects

_cache = {}


def run_effect(sh, eff, base_levels, K):
    """-> (per k: list of (value-or-None) per member, prints {k: [text]}, stop (k, reason) or None)"""
    script = os.path.join(sh.base_dir, eff["script"])
    members = sh.members(eff["target"])
    widths = [sh.chwidth(f, eff["ch"]) for f in members]
    preset = [(base_levels.get((f, eff["ch"]), 0) >> 8) if w == 16 else base_levels.get((f, eff["ch"]), 0)
              for f, w in zip(members, widths)]
    params = " ".join(f"{k}={v}" for k, v in eff["params"])
    key = (script, len(members), K, params, tuple(preset))
    if key not in _cache:
        job = f"{script}\n{len(members)}\n{K}\n{params}\n{' '.join(map(str, preset))}\nefficient\n"
        r = subprocess.run([LUAREF], input=job.encode(), capture_output=True, check=True)
        _cache[key] = r.stdout.decode("utf-8", "replace")
    vals, prints, stop = [], {}, None
    for line in _cache[key].splitlines():
        if line.startswith("STATS"):
            continue
        k, rest = line.split(" ", 1)
        k = int(k)
        if rest.startswith("PRINT "):
            prints.setdefault(k, []).append(rest[6:])
        elif rest.startswith("STOP "):
            stop = (k, rest[5:])
        else:
            xs = []
            for tok, w in zip(rest.split(" "), widths):
                if tok == "b":
                    xs.append(None)
                else:
                    x = float.fromhex(tok)
                    xs.append(math.floor(x * 257 + 0.5) if w == 16 else math.floor(x + 0.5))
            vals.append(xs)
    return vals, prints, stop


def stop_reason_short(reason):
    return "error" if reason.startswith("error") else reason


# ---------------------------------------------------------------- Berlin time and calendar

def last_sunday(y, m):
    d = dt.date(y, m + 1, 1) - dt.timedelta(days=1) if m < 12 else dt.date(y, 12, 31)
    return d - dt.timedelta(days=(d.weekday() - 6) % 7)


def utc_offset_at(instant):
    """instant: aware UTC datetime -> offset hours (1 or 2) for Berlin (EU rule: 01:00 UTC on last Sundays)"""
    y = instant.year
    start = dt.datetime.combine(last_sunday(y, 3), dt.time(1, 0), dt.timezone.utc)
    end = dt.datetime.combine(last_sunday(y, 10), dt.time(1, 0), dt.timezone.utc)
    return 2 if start <= instant < end else 1


def local_to_utc(d, hh, mm):
    """local wall time on date d -> UTC instant; skipped times move to 03:00 +02:00, repeated take +02:00"""
    naive = dt.datetime.combine(d, dt.time(hh, mm))
    cands = []
    for off in (2, 1):
        u = (naive - dt.timedelta(hours=off)).replace(tzinfo=dt.timezone.utc)
        if utc_offset_at(u) == off:
            cands.append(u)
    if cands:
        return cands[0]  # +02:00 first = the first occurrence
    # in the gap (spring): fires at 03:00 local = 01:00 UTC
    return dt.datetime.combine(d, dt.time(1, 0), dt.timezone.utc)


def easter(y):
    a = y % 19
    b, c = divmod(y, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return dt.date(y, month, day)


def berlin_holidays(y):
    e = easter(y)
    days = {dt.date(y, 1, 1), dt.date(y, 3, 8), e - dt.timedelta(2), e + dt.timedelta(1), dt.date(y, 5, 1),
            e + dt.timedelta(39), e + dt.timedelta(50), dt.date(y, 10, 3), dt.date(y, 12, 25), dt.date(y, 12, 26)}
    return days


def is_holiday(d):
    return d in berlin_holidays(d.year)


def fmt_local(u):
    off = utc_offset_at(u)
    loc = u + dt.timedelta(hours=off)
    return f"{loc:%Y-%m-%d %H:%M} +0{off}:00"


def schedule_events(sh, d1, d2):
    """events with local date in [d1, d2]: (instant, order, text, kind, payload)"""
    ev = []
    d = d1 - dt.timedelta(days=1)
    while d <= d2 + dt.timedelta(days=1):
        hol = is_holiday(d)
        for i, r in enumerate(sh.schedule):
            if r[0] == "go":
                _k, days, hh, mm, st, n = r
                fire = (days == "daily") or (days == "holidays" and hol) or \
                       (not isinstance(days, str) and not hol and d.weekday() in days)
                if fire:
                    u = local_to_utc(d, hh, mm)
                    text = f"go {st + ' ' if st else ''}{fmt_num(n)}"
                    ev.append((u, i, text, "go", (st, n)))
            else:
                _k, target, ch, lv, (h1, m1), (h2, m2) = r
                u1 = local_to_utc(d, h1, m1)
                ev.append((u1, i, f"cap on {target} {ch} {fmt_level(lv, sh.version)}", "capon", i))
                d_off = d + dt.timedelta(days=1) if (h2, m2) <= (h1, m1) else d
                u2 = local_to_utc(d_off, h2, m2)
                ev.append((u2, i, f"cap off {target} {ch}", "capoff", i))
        d += dt.timedelta(days=1)
    out = []
    seen = set()
    for e in sorted(ev, key=lambda e: (e[0], e[1], e[3])):
        locd = (e[0] + dt.timedelta(hours=utc_offset_at(e[0]))).date()
        key = (e[0], e[1], e[3])
        if key in seen:
            continue
        seen.add(key)
        out.append((e, d1 <= locd <= d2))
    return out


def schedule_listing(sh, d1, d2):
    return "".join(f"{fmt_local(e[0])} {e[2]}\n" for e, inside in schedule_events(sh, d1, d2) if inside)


# ---------------------------------------------------------------- playback

class Stack:
    def __init__(self, name):
        self.name = name
        self.cue = None
        self.g = 0
        self.snap = {}
        self.acts = []   # per effect: (eff, vals, prints, stop)
        self.fade = 0


def parse_script(text):
    cmds = []
    for raw in text.split("\n"):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        m = re.fullmatch(r"@(\d+)\s+(.*)", line)
        if not m:
            raise ValueError(f"bad script line {line}")
        cmds.append((int(m.group(1)), m.group(2).split()))
    return cmds


def render(sh, frames, script_text=None, at=None, want_artnet=False):
    """-> (frames bytes, log text, artnet bytes)"""
    pt = patch(sh)
    nun = len(sh.universes)
    stacks = {n: Stack(n) for n in sh.stack_names()}
    first = sh.stack_names()[0]
    cmds = parse_script(script_text) if script_text is not None else ([] if at else [(0, ["GO"])])
    # schedule events by frame
    sched_frames = {}
    caps_on = set()
    if at is not None:
        t0 = at
        d0 = (t0 + dt.timedelta(hours=utc_offset_at(t0))).date()
        span_days = frames // (FPS * 86400) + 2
        evs = [e for e, _in in schedule_events(sh, d0 - dt.timedelta(days=8), d0 + dt.timedelta(days=span_days))]
        last_go = None
        for e in evs:
            u = e[0]
            if u <= t0:
                if e[3] == "go":
                    last_go = e
                elif e[3] == "capon":
                    caps_on.add(e[4])
                elif e[3] == "capoff":
                    caps_on.discard(e[4])
            else:
                secs = int((u - t0).total_seconds())
                f = secs * FPS  # integer seconds: frame where the instant is reached exactly
                if f < frames:
                    sched_frames.setdefault(f, []).append(e)
        init = []
        if last_go is not None and (t0 - last_go[0]).days < 8:
            st, n = last_go[4]
            init.append((0, ["RESTORE"] + ([st] if st else []) + [fmt_num(n)]))
        cmds = init + cmds
    bycmd = {}
    for f, c in cmds:
        bycmd.setdefault(f, []).append(c)
    log = []
    out_prev = {}
    fb = bytearray()
    an = bytearray()
    seq = [0] * nun

    def activate(stk, cue, f, fade_override=None):
        stk.snap = dict(cur_out(stk))
        stk.cue = cue
        stk.g = f
        stk.fade = cue["fade"] if fade_override is None else fade_override
        stk.acts = []
        base = cue_levels(sh, cue)
        log.append(f'frame {f} cue {fmt_num(cue["num"])} "{cue["label"]}"' if not sh.stacks else
                   f'frame {f} {stk.name} cue {fmt_num(cue["num"])} "{cue["label"]}"')
        for eff in cue["effects"]:
            vals, prints, stop = run_effect(sh, eff, base, max(1, frames - f))
            stk.acts.append((eff, vals, prints, stop))

    stack_out = {n: {} for n in stacks}

    def cur_out(stk):
        return stack_out[stk.name]

    def find(stk_name, num):
        for c in sh.stack_cues(stk_name):
            if c["num"] == num:
                return c
        return None

    for f in range(frames):
        for e in sched_frames.get(f, []):
            if e[3] == "go":
                st, n = e[4]
                c = find(st or first, n)
                if c is None:
                    log.append(f"frame {f} ignored: no cue {fmt_num(n)}")
                else:
                    activate(stacks[st or first], c, f)
            elif e[3] == "capon":
                caps_on.add(e[4])
            else:
                caps_on.discard(e[4])
        for c in bycmd.get(f, []):
            op, args = c[0].upper(), c[1:]
            stname = first
            if sh.stacks and args and args[0] in stacks:
                stname, args = args[0], args[1:]
            stk = stacks[stname]
            cues = sh.stack_cues(stname)
            if op == "GO":
                if stk.cue is None:
                    tgt = cues[0] if cues else None
                else:
                    i = cues.index(stk.cue)
                    tgt = cues[i + 1] if i + 1 < len(cues) else None
                if tgt is None:
                    log.append(f"frame {f} ignored: GO at the last cue")
                else:
                    activate(stk, tgt, f)
            elif op == "BACK":
                i = cues.index(stk.cue) if stk.cue is not None else -1
                if i <= 0:
                    log.append(f"frame {f} ignored: BACK at the first cue")
                else:
                    activate(stk, cues[i - 1], f)
            elif op in ("GOTO", "RESTORE"):
                n = int(round(float(args[0]) * 10))
                tgt = find(stname, n)
                if tgt is None:
                    log.append(f"frame {f} ignored: no cue {args[0]}")
                else:
                    activate(stk, tgt, f, 0 if op == "RESTORE" else None)
            else:
                raise ValueError(op)
        # compute each stack's output
        for name, stk in stacks.items():
            o = {}
            if stk.cue is not None:
                e = f - stk.g
                tgt = cue_levels(sh, stk.cue)
                for (eff, vals, prints, stop) in stk.acts:
                    if e in prints and not PRINT_REMOVED:
                        for p in prints[e]:
                            log.append(f"frame {f} effect {eff['name']}: {p}")
                    if stop is not None and e >= stop[0]:
                        if e == stop[0]:
                            log.append(f"frame {f} effect {eff['name']} stopped: {stop[1]}")
                        continue
                    if e < len(vals):
                        for fx, v in zip(sh.members(eff["target"]), vals[e]):
                            if v is not None:
                                tgt[(fx, eff["ch"])] = v
                F = stk.fade
                for (fx, ch, w, ui, slot) in pt:
                    b = tgt.get((fx, ch), 0)
                    a = stk.snap.get((fx, ch), 0)
                    if F == 0 or e * 10 >= F * FPS:
                        v = b
                    else:
                        v = a + rhaz((b - a) * e * 10, F * FPS)
                    o[(fx, ch)] = v
            stack_out[name] = o
        # merge (HTP) and caps
        merged = {}
        for name in stacks:
            for k, v in stack_out[name].items():
                merged[k] = max(merged.get(k, 0), v)
        for i in caps_on:
            _k, target, ch, lv, _a, _b = sh.schedule[i]
            for fx in sh.members(target):
                if (fx, ch) in merged:
                    merged[(fx, ch)] = min(merged[(fx, ch)], lv)
        bufs = [bytearray(512) for _ in range(nun)]
        for (fx, ch, w, ui, slot) in pt:
            v = merged.get((fx, ch), 0)
            if w == 8:
                bufs[ui][slot - 1] = v
            else:
                bufs[ui][slot - 1] = v >> 8
                bufs[ui][slot] = v & 255
        for ui, b in enumerate(bufs):
            fb += b
            if want_artnet:
                seq[ui] = seq[ui] % 255 + 1
                n_, net, sub, uni = sh.universes[ui]
                pa = (net << 8) | (sub << 4) | uni
                an += b"Art-Net\x00" + bytes([0x00, 0x50, 0, 14, seq[ui], 0, pa & 0xFF, (pa >> 8) & 0x7F, 0x02, 0x00]) + b
    return bytes(fb), "".join(x + "\n" for x in log), bytes(an)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sample_csv(sh, fb, chans, every=1):
    """chans: list of (fixture, channel) -> CSV frame,FIX.ch,... every `every` frames"""
    pt = {(f, c): (w, ui, s) for f, c, w, ui, s in patch(sh)}
    nun = len(sh.universes)
    nfr = len(fb) // (512 * nun)
    o = ["frame," + ",".join(f"{f}.{c}" for f, c in chans)]
    for fr in range(0, nfr, every):
        row = [str(fr)]
        for f, c in chans:
            w, ui, s = pt[(f, c)]
            off = fr * nun * 512 + ui * 512 + s - 1
            row.append(str(fb[off] if w == 8 else fb[off] * 256 + fb[off + 1]))
        o.append(",".join(row))
    return "\n".join(o) + "\n"


# ---------------------------------------------------------------- editing with undo (s6)

def edit_session(sh, script_text):
    """-> (responses text, list of saved show texts). SAVE writes the show in its own version."""
    import copy
    undo, redo = [], []
    resp, saves = [], []

    def cue_of(tok):
        try:
            n = parse_tenths(tok, 0, "cue")
        except ShowError:
            return None
        for c in sh.cues:
            if c["num"] == n:
                return c
        return None

    for raw in script_text.split("\n"):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        toks = tokenize(line, 0)
        w = [t[1] for t in toks]
        op = w[0].upper()
        before = copy.deepcopy(sh.cues)
        err = None
        if op == "UNDO":
            if not undo:
                err = "nothing to undo"
            else:
                redo.append(copy.deepcopy(sh.cues))
                sh.cues = undo.pop()
                resp.append("ok")
            if err:
                resp.append("error: " + err)
            continue
        if op == "REDO":
            if not redo:
                resp.append("error: nothing to redo")
            else:
                undo.append(copy.deepcopy(sh.cues))
                sh.cues = redo.pop()
                resp.append("ok")
            continue
        if op == "SAVE":
            saves.append(write_show(sh))
            resp.append("ok")
            continue
        try:
            if op == "SET":
                c = cue_of(w[1])
                if c is None:
                    raise ValueError(f"no cue {w[1]}")
                target, ch = w[2], w[3]
                _check_target(sh, target, ch, 0)
                width = sh.chwidth(sh.members(target)[0], ch)
                v = parse_level(w[4], width, sh.version, 0)
                for i, (t, pairs) in enumerate(c["entries"]):
                    if t == target:
                        d = dict(pairs)
                        d[ch] = v
                        c["entries"][i] = (t, [(x, d[x]) for x in sh.ch_order(t) if x in d])
                        break
                else:
                    c["entries"].append((target, [(ch, v)]))
            elif op == "CLEAR":
                c = cue_of(w[1])
                if c is None:
                    raise ValueError(f"no cue {w[1]}")
                target, ch = w[2], w[3]
                for i, (t, pairs) in enumerate(c["entries"]):
                    if t == target and any(x == ch for x, _ in pairs):
                        np_ = [(x, y) for x, y in pairs if x != ch]
                        if np_:
                            c["entries"][i] = (t, np_)
                        else:
                            del c["entries"][i]
                        break
                else:
                    raise ValueError(f"cue {w[1]} has no {target} {ch}")
            elif op == "FADE":
                c = cue_of(w[1])
                if c is None:
                    raise ValueError(f"no cue {w[1]}")
                c["fade"] = parse_tenths(w[2], 0, "fade")
            elif op == "LABEL":
                c = cue_of(w[1])
                if c is None:
                    raise ValueError(f"no cue {w[1]}")
                c["label"] = toks[2][1]
            elif op == "COPY":
                c = cue_of(w[1])
                if c is None:
                    raise ValueError(f"no cue {w[1]}")
                n = parse_tenths(w[2], 0, "cue")
                if cue_of(w[2]) is not None:
                    raise ValueError(f"cue {w[2]} exists")
                nc = copy.deepcopy(c)
                nc["num"] = n
                sh.cues.append(nc)
            elif op == "DELETE":
                c = cue_of(w[1])
                if c is None:
                    raise ValueError(f"no cue {w[1]}")
                sh.cues.remove(c)
            else:
                raise ValueError(f"unknown command {w[0]}")
        except (ValueError, ShowError, IndexError) as x:
            sh.cues = before
            resp.append("error: " + str(x))
            continue
        undo.append(before)
        redo.clear()
        resp.append("ok")
    return "".join(r + "\n" for r in resp), saves
