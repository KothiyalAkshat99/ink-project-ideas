"""gpreflight QA reference interpreter (stdlib only, Python >= 3.11 for tomllib).

QA-side truth for the hidden checks: parses the shop's programs in the three controller families the card
uses (haas-ngc / fanuc-0i mill, haas-lathe / fanuc-0i-t lathe in G-code system A, sinumerik-828d), walks every
move (arcs by IJK or signed R, helical arcs, G18/G19 planes, canned drilling cycles with G98/G99 and L/K
repeats, lathe G90 turning cycle, Sinumerik CYCLE81/82 with MCALL) and accumulates:
  extents (program coordinates, rapids and cutting moves apart), lint errors with file line numbers,
  machine envelope violations (gauge line = tip + measured tool length under G43 / D), cycle time per tool,
  tool / spindle / feed / coolant / tap checks, shop rules, clamp clearance hits, deepest point per tool,
  stock-bottom breakthrough, and a heightmap stock model for the (later removed) preview.
Conventions are the ones Joel wrote down in samples/shop/machines/README.txt and the notes files; the
product is free to differ in wording, never in these numbers. Internally everything is millimetres.
"""
import csv
import math
import re
import tomllib

IN = 25.4
TAU = 2.0 * math.pi


def load_toml(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


# ----------------------------------------------------------------------------------------------- inputs
class Machine:
    def __init__(self, d):
        self.d = d
        self.id = d.get("id", "")
        self.kind = d.get("kind", "mill")
        self.dialect = d["dialect"]
        self.units = d.get("units", "inch")
        self.u = IN if self.units == "inch" else 1.0
        tr = d.get("travel", {})
        self.travel = {a: (tr[a][0] * self.u, tr[a][1] * self.u) for a in tr}
        self.home = {a: v * self.u for a, v in d.get("home", {}).items()}
        for a, (lo, hi) in self.travel.items():
            self.home.setdefault(a, hi)
        sp = d.get("spindle", {})
        self.max_rpm = sp.get("max_rpm")
        self.chuck_max_rpm = sp.get("chuck_max_rpm")
        fd = d.get("feed", {})
        self.max_cut = fd.get("max_cut") * self.u if fd.get("max_cut") else None
        rp = d.get("rapid", {})
        self.rapid = {a: rp[a] * self.u for a in ("x", "y", "z") if a in rp}
        tc = d.get("toolchanger", {})
        self.change_s = tc.get("change_s", 0.0)
        self.index_s = tc.get("index_s", 0.0)
        self.tsc = d.get("coolant", {}).get("through_spindle", False)
        cy = d.get("cycles", {})
        self.g73_retract = cy.get("g73_retract", 0.0) * self.u
        self.g83_clearance = cy.get("g83_clearance", 0.0) * self.u
        self.dwell_p = cy.get("dwell_p", "seconds")
        self.repeat_word = cy.get("repeat_word", "L")
        nm = d.get("numbers", {})
        self.integer_input = nm.get("integer_input", "units")
        self.least_increment = nm.get("least_increment", 0.001)
        self.arc_tol = d.get("tolerance", {}).get("arc_radius", 0.0005 if self.units == "inch" else 0.01) * self.u


class Setup:
    def __init__(self, d):
        self.d = d
        self.units = d.get("units", "inch")
        self.u = IN if self.units == "inch" else 1.0
        self.offsets = {k.upper(): [v * self.u for v in vals] for k, vals in d.get("offsets", {}).items()}
        self.tools = {}       # tool key (int T or str name) -> dict(h, length mm, t)
        for k, v in d.get("tools", {}).items():
            key = int(k[1:]) if re.fullmatch(r"T\d+", k) else k
            self.tools[key] = {"h": v.get("h", key if isinstance(key, int) else None),
                               "length": v["length"] * self.u, "t": v.get("t", key)}
        st = d.get("stock")
        self.stock = None
        if st:
            self.stock = {"min": [v * self.u for v in st["min"]], "max": [v * self.u for v in st["max"]]}
        self.through_ok = d.get("stock", {}).get("through_ok", False) if st else False
        cl = d.get("clamps", {})
        self.clearance = cl.get("clearance", 0.0) * self.u
        self.clamps = [{"name": c["name"], "min": [v * self.u for v in c["min"]],
                        "max": [v * self.u for v in c["max"]]} for c in d.get("clamp", [])]

    def length_for_h(self, h):
        for t in self.tools.values():
            if t["h"] == h:
                return t["length"]
        return None


class ToolLib:
    def __init__(self, path):
        self.by_t = {}
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                t = int(row["tool"])
                u = IN if row["dia_unit"].strip() == "in" else 1.0
                pitch = None
                if row.get("pitch", "").strip():
                    pu = IN if row["pitch_unit"].strip() == "in" else 1.0
                    pitch = float(row["pitch"]) * pu
                self.by_t[t] = {"type": row["type"].strip(), "dia": float(row["dia"]) * u,
                                "max_rpm": int(row["max_rpm"]) if row["max_rpm"].strip() else None,
                                "tsc": row["tsc_required"].strip().lower() == "yes", "pitch": pitch,
                                "desc": row["description"]}


# ----------------------------------------------------------------------------------------------- tokens
NUM = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)$")
MILL_LETTERS = set("NOGMXYZIJKRFSTHDPQL")
LATHE_LETTERS = set("NOGMXZUWIKRFSTPQ")
SIN_LETTERS = set("NGMXYZIJKFSTD")
AXISLIKE = set("XYZIJKRQUW")
GROUPS_MILL = {
    "motion": {0, 1, 2, 3, 73, 81, 82, 83, 84, 85, 86, 89}, "cancel": {80},
    "plane": {17, 18, 19}, "dist": {90, 91}, "units": {20, 21}, "wcs": {54, 55, 56, 57, 58, 59},
    "tlo": {43, 49}, "ret": {98, 99}, "feedmode": {94, 95}, "comp": {40, 41, 42},
}
NONMODAL_MILL = {4, 28, 53, 10}
GROUPS_LATHE = {
    "motion": {0, 1, 2, 3, 90}, "cancel": {80}, "plane": {17, 18, 19}, "units": {20, 21}, "wcs": {54, 55, 56, 57, 58, 59},
    "feedmode": {98, 99}, "css": {96, 97}, "comp": {40, 41, 42},
}
NONMODAL_LATHE = {4, 28, 50, 53}
UNSUPPORTED_LATHE = {70, 71, 72, 73, 74, 75, 76, 92, 94, 32}
GROUPS_SIN = {
    "motion": {0, 1, 2, 3}, "plane": {17, 18, 19}, "dist": {90, 91}, "units": {70, 71, 700, 710},
    "wcs": {54, 55, 56, 57, 500}, "feedmode": {94, 95}, "comp": {40, 41, 42},
}
NONMODAL_SIN = {4, 53}


def family(dialect):
    if dialect.startswith("sinumerik"):
        return "sin"
    if dialect in ("haas-lathe", "fanuc-0i-t"):
        return "lathe"
    return "mill"


class Block:
    __slots__ = ("line", "words", "g", "m", "raw", "errors", "decimals", "cr", "tname", "mcall", "cycle", "supa")

    def __init__(self, line, raw):
        self.line, self.raw = line, raw
        self.words, self.g, self.m, self.errors, self.decimals = {}, [], [], [], {}
        self.cr = self.tname = self.cycle = None
        self.mcall = self.supa = False


def tokenize(line, raw, fam):
    b = Block(line, raw)
    s = raw.rstrip("\r\n")
    if fam == "sin":
        s = s.split(";", 1)[0]
    else:
        out, depth = [], 0
        for ch in s:
            if ch == "(":
                depth += 1
            elif ch == ")":
                if depth:
                    depth -= 1
            elif not depth:
                out.append(ch)
        if depth:
            b.errors.append(("UNCLOSED_COMMENT", "comment not closed"))
        s = "".join(out)
    s = s.strip()
    if not s or s == "%":
        return b
    if s.startswith("/"):
        s = s[1:]
    if fam == "sin":
        m = re.search(r"\bMCALL\b", s)
        if m:
            b.mcall = True
            s = s[:m.start()] + s[m.end():]
        m = re.search(r"\b(CYCLE8[12])\s*\(([^)]*)\)", s)
        if m:
            args = [a.strip() for a in m.group(2).split(",")]
            b.cycle = (m.group(1), [float(a) if a else None for a in args])
            s = s[:m.start()] + s[m.end():]
        m = re.search(r"CR\s*=\s*([+-]?[\d.]+)", s)
        if m:
            b.cr = float(m.group(1))
            s = s[:m.start()] + s[m.end():]
        m = re.search(r'T\s*=\s*"([^"]*)"', s)
        if m:
            b.tname = m.group(1)
            s = s[:m.start()] + s[m.end():]
        m = re.search(r"\bSUPA\b", s)
        if m:
            b.supa = True
            s = s[:m.start()] + s[m.end():]
    letters = {"mill": MILL_LETTERS, "lathe": LATHE_LETTERS, "sin": SIN_LETTERS}[fam]
    s = s.replace(" ", "").replace("\t", "").upper()
    if fam != "sin" and s.startswith("O") and re.fullmatch(r"O\d+", s):
        return b
    i = 0
    while i < len(s):
        ch = s[i]
        if not ch.isalpha():
            b.errors.append(("BAD_WORD", "unexpected '%s'" % ch))
            i += 1
            continue
        j = i + 1
        while j < len(s) and not s[j].isalpha():
            j += 1
        txt = s[i + 1:j]
        i = j
        if ch not in letters:
            b.errors.append(("UNKNOWN_WORD", "unknown word %s%s" % (ch, txt)))
            continue
        if not NUM.match(txt):
            b.errors.append(("BAD_NUMBER", "bad number in %s%s" % (ch, txt)))
            continue
        v = float(txt)
        if ch == "G":
            b.g.append(round(v, 1) if v != int(v) else int(v))
        elif ch == "M":
            b.m.append(int(v))
        else:
            if ch in b.words:
                b.errors.append(("DUP_WORD", "%s twice in one block" % ch))
                continue
            b.words[ch] = v
            b.decimals[ch] = "." in txt
    return b


# ----------------------------------------------------------------------------------------------- engine
class Engine:
    """One pass over a program. machine/setup/tools/rules optional (s1 extents need none)."""

    def __init__(self, machine=None, setup=None, tools=None, rules=None, dialect=None, night=False,
                 heightmap_cell=None, sample_step=0.1):
        self.M, self.SU, self.T, self.R = machine, setup, tools, rules
        self.dialect = dialect or (machine.dialect if machine else "haas-ngc")
        self.fam = family(self.dialect)
        self.lathe = self.fam == "lathe"
        self.night = night
        self.errors = []      # (line, code, msg)
        self.warnings = []
        # modal state
        self.units = IN if not machine or machine.units == "inch" else 1.0
        if machine is None:
            self.units = None   # programs always say G20/G21 (posts do)
        self.plane = 18 if self.lathe else 17
        self.absolute = True
        self.motion = None
        self.ret = 98
        self.feed_per_rev = False
        self.css = False
        self.css_v = 0.0
        self.css_clamp = None
        self.F = 0.0
        self.rpm = 0.0
        self.spindle_on = False
        self.coolant = None
        self.wcs = "G500" if self.fam == "sin" else "G54"
        self.tlo = 0.0
        self.tlo_on = False
        self.tool = 0
        self.next_tool = None
        self.tname = None
        self.cycle = None     # dict for active canned cycle (mill)
        self.initial_z = None
        self.mcall = None     # sinumerik modal cycle
        self.lathe_cycle = None
        # position: machine coords (mm) when a machine is given, else work coords with None for unknown
        self.has_machine = machine is not None
        if self.has_machine:
            self.mpos = [machine.home.get("x", 0.0), machine.home.get("y", 0.0), machine.home.get("z", 0.0)]
        else:
            self.wpos = [None, None, None]
        # accumulators
        self.ext = {"rapid": [[math.inf, -math.inf] for _ in range(3)], "feed": [[math.inf, -math.inf] for _ in range(3)]}
        self.env = {}         # (axis, 'lo'|'hi') -> {first_line, worst}
        self.time = {}        # tool -> seconds
        self.holes = {}
        self.deepest = {}     # tool -> (z, line, x, y)
        self.clamp_hits = {}  # (line, clamp) -> depth mm
        self.breakthrough = {}  # tool -> (depth below bottom, line)
        self.sample_step = sample_step
        self.hm = None
        if heightmap_cell and setup and setup.stock:
            st = setup.stock
            self.hm_cell = heightmap_cell
            self.hm_nx = int(round((st["max"][0] - st["min"][0]) / heightmap_cell))
            self.hm_ny = int(round((st["max"][1] - st["min"][1]) / heightmap_cell))
            self.hm = [[st["max"][2]] * self.hm_nx for _ in range(self.hm_ny)]
        self.first_motion_line = None
        self.safe_start_seen = set()
        self.last_z_home = True
        self.first_cut_checked = set()
        self.ended = False
        self.m0_lines = []
        self.lines = 0
        self.feed_err_lines = set()

    # ---------------------------------------------------------------- helpers
    def err(self, line, code, msg):
        self.errors.append((line, code, msg))

    def warn(self, line, code, msg):
        self.warnings.append((line, code, msg))

    def offsets(self):
        if not self.has_machine:
            return [0.0, 0.0, 0.0]
        off = [0.0, 0.0, 0.0]
        if self.SU and self.wcs in self.SU.offsets:
            off = list(self.SU.offsets[self.wcs])
        elif self.wcs not in ("G500",) and self.SU is not None:
            off = [0.0, 0.0, 0.0]
        off[2] += self.tlo if self.tlo_on else 0.0
        return off

    def work_pos(self):
        if not self.has_machine:
            return list(self.wpos)
        off = self.offsets()
        return [self.mpos[i] - off[i] for i in range(3)]

    def conv(self, b, letter):
        v = b.words[letter]
        if (self.M and self.M.integer_input == "least-increment" and letter in AXISLIKE
                and not b.decimals.get(letter, True)):
            v = v * self.M.least_increment
        return v * (self.units or 1.0)

    # ---------------------------------------------------------------- moves
    def add_ext(self, kind, p):
        e = self.ext[kind]
        for i in range(3):
            if p[i] is not None:
                if p[i] < e[i][0]:
                    e[i][0] = p[i]
                if p[i] > e[i][1]:
                    e[i][1] = p[i]

    def do_move(self, kind, line, p0w, p1w, arc=None, machine_move=False, ext_axes=None):
        """p0w/p1w: work coords mm (may contain None without machine). arc: (plane axes, centre(a,b), r, a0, sweep).
        Extents count programmed values only: the endpoint axes the block set (ext_axes; None = all), arc extremes,
        never machine-coordinate moves (G53/SUPA/G28)."""
        pts = [p1w]
        if arc:
            pts += self.arc_extreme_points(p0w, p1w, arc)
        ekind = "rapid" if kind == "rapid" else "feed"
        if not machine_move:
            ep = p1w if ext_axes is None else [p1w[i] if i in ext_axes else None for i in range(3)]
            self.add_ext(ekind, ep)
            for p in pts[1:]:
                self.add_ext(ekind, p)
        if not self.has_machine:
            self.wpos = list(p1w)
            return
        off = self.offsets()
        m0 = list(self.mpos)
        m1 = [p1w[i] + off[i] for i in range(3)]
        for p in pts:
            self.check_env(line, [p[i] + off[i] for i in range(3)])
        # time
        t = self.move_time(kind, p0w, p1w, arc, m0, m1, line)
        self.time[self.tool] = self.time.get(self.tool, 0.0) + t
        # per-tool deepest, coolant rule, breakthrough, clamps, heightmap
        if kind != "rapid":
            self.cut_checks(line, p0w, p1w, arc)
        if self.SU is not None and self.SU.clamps:
            self.clamp_check(line, p0w, p1w, arc)
        self.mpos = m1

    def arc_extreme_points(self, p0, p1, arc):
        (ia, ib, ic), (ca, cb), r, a0, sweep = arc
        pts = []
        for k in range(4):
            th = k * math.pi / 2
            if sweep >= 0:
                d = (th - a0) % TAU
                inside = d <= sweep + 1e-12
            else:
                d = (a0 - th) % TAU
                inside = d <= -sweep + 1e-12
            if inside:
                p = [None, None, None]
                p[ia] = ca + r * math.cos(th)
                p[ib] = cb + r * math.sin(th)
                # helical axis: linear in angle
                frac = d / abs(sweep) if sweep else 0.0
                if p0[ic] is not None and p1[ic] is not None:
                    p[ic] = p0[ic] + (p1[ic] - p0[ic]) * frac
                else:
                    p[ic] = p1[ic]
                pts.append(p)
        return pts

    def sample(self, p0, p1, arc, step):
        if arc:
            (ia, ib, ic), (ca, cb), r, a0, sweep = arc
            n = max(1, int(math.ceil(abs(sweep) * r / step)))
            for k in range(n + 1):
                f = k / n
                th = a0 + sweep * f
                p = [0.0, 0.0, 0.0]
                p[ia] = ca + r * math.cos(th)
                p[ib] = cb + r * math.sin(th)
                p[ic] = p0[ic] + (p1[ic] - p0[ic]) * f
                yield p
        else:
            L = math.dist(p0, p1)
            n = max(1, int(math.ceil(L / step)))
            for k in range(n + 1):
                f = k / n
                yield [p0[i] + (p1[i] - p0[i]) * f for i in range(3)]

    def move_len(self, p0, p1, arc):
        if arc:
            (ia, ib, ic), _, r, _, sweep = arc
            return math.hypot(abs(sweep) * r, p1[ic] - p0[ic])
        return math.dist(p0, p1)

    def rpm_at(self, x_radius):
        if self.css:
            d = abs(2 * x_radius)
            clamp = self.css_clamp or 1e9
            if d < 1e-9:
                return clamp
            v = self.css_v  # mm/min surface speed
            return min(clamp, v / (math.pi * d))
        return self.rpm

    def move_time(self, kind, p0, p1, arc, m0, m1, line):
        M = self.M
        if kind == "rapid":
            t = 0.0
            for i, a in enumerate(("x", "y", "z")):
                if a in M.rapid:
                    t = max(t, abs(m1[i] - m0[i]) / M.rapid[a])
            return t * 60.0
        L = self.move_len(p0, p1, arc)
        if L < 1e-12:
            return 0.0
        if kind == "feedfixed":
            f = self.fixed_feed
            return L / f * 60.0
        if self.feed_per_rev:
            n = max(1, int(math.ceil(L / 0.05)))
            t = 0.0
            prev = None
            for p in self.sample(p0, p1, arc, L / n):
                if prev is not None:
                    xm = (p[0] + prev[0]) / 2
                    rpm = self.rpm_at(xm)
                    fr = self.F * rpm
                    if fr > 0:
                        t += math.dist(p, prev) / fr
                prev = p
            return t * 60.0
        f = self.F
        if M.max_cut and f > M.max_cut:
            f = M.max_cut
        if f <= 0:
            return 0.0
        return L / f * 60.0

    def check_env(self, line, mp):
        for i, a in enumerate(("x", "y", "z")):
            if a not in self.M.travel:
                continue
            lo, hi = self.M.travel[a]
            for side, over in (("lo", lo - mp[i]), ("hi", mp[i] - hi)):
                if over > 1e-6:
                    k = (a, side)
                    if k not in self.env:
                        self.env[k] = {"first_line": line, "worst": over}
                    else:
                        self.env[k]["worst"] = max(self.env[k]["worst"], over)

    def cut_checks(self, line, p0, p1, arc):
        pts = [p1] + (self.arc_extreme_points(p0, p1, arc) if arc else [])
        if not self.lathe:
            for p in pts:
                cur = self.deepest.get(self.tool)
                if cur is None or p[2] < cur[0] - 1e-9:
                    self.deepest[self.tool] = (p[2], line, p[0], p[1])
            if self.SU is not None and self.SU.stock:
                bot = self.SU.stock["min"][2]
                for p in pts:
                    if p[2] < bot - 1e-6:
                        d = bot - p[2]
                        cur = self.breakthrough.get(self.tool)
                        if cur is None or d > cur[0]:
                            self.breakthrough[self.tool] = (d, line if cur is None else cur[1])
            if self.hm is not None:
                self.cut_heightmap(p0, p1, arc)
        if self.tool not in self.first_cut_checked:
            self.first_cut_checked.add(self.tool)
            if self.R and not self.lathe:
                exempt = set(self.R.get("coolant_exempt_types", []))
                ttype = self.T.by_t.get(self.tool, {}).get("type") if self.T else None
                if self.coolant is None and ttype not in exempt:
                    self.warn(line, "COOLANT_OFF", "first cut of T%d without coolant" % self.tool)
            if self.T and self.tool in self.T.by_t and self.T.by_t[self.tool]["tsc"] and self.coolant == 8:
                self.warn(line, "TSC_REQUIRED", "T%d wants through-spindle coolant, runs on flood" % self.tool)

    def tool_radius(self):
        if self.T and self.tool in self.T.by_t:
            return self.T.by_t[self.tool]["dia"] / 2
        return 0.0

    def cut_heightmap(self, p0, p1, arc):
        st = self.SU.stock
        r = self.tool_radius()
        c = self.hm_cell
        x0, y0 = st["min"][0], st["min"][1]
        rr = r * r
        for p in self.sample(p0, p1, arc, c / 2):
            z = max(p[2], st["min"][2])
            if z >= st["max"][2]:
                continue
            i0 = max(0, int(math.floor((p[0] - r - x0) / c)))
            i1 = min(self.hm_nx - 1, int(math.floor((p[0] + r - x0) / c)))
            j0 = max(0, int(math.floor((p[1] - r - y0) / c)))
            j1 = min(self.hm_ny - 1, int(math.floor((p[1] + r - y0) / c)))
            for j in range(j0, j1 + 1):
                cy = y0 + (j + 0.5) * c
                dy = cy - p[1]
                row = self.hm[j]
                for i in range(i0, i1 + 1):
                    cx = x0 + (i + 0.5) * c
                    dx = cx - p[0]
                    if dx * dx + dy * dy <= rr and row[i] > z:
                        row[i] = z

    def clamp_check(self, line, p0, p1, arc):
        r = self.tool_radius()
        cl = self.SU.clearance
        for p in self.sample(p0, p1, arc, self.sample_step):
            for c in self.SU.clamps:
                (bx0, by0, bz0), (bx1, by1, bz1) = c["min"], c["max"]
                dx = max(bx0 - p[0], 0.0, p[0] - bx1)
                dy = max(by0 - p[1], 0.0, p[1] - by1)
                hd = math.hypot(dx, dy)
                if hd < r + cl - 1e-9 and p[2] < bz1 + cl - 1e-9:
                    k = (line, c["name"])
                    d = bz1 + cl - p[2]
                    if d > self.clamp_hits.get(k, -1):
                        self.clamp_hits[k] = d

    # ---------------------------------------------------------------- block
    def target(self, b, axes_letters):
        """Work-coordinate target for a linear/arc move; letters map X->0, Y->1, Z->2 (lathe: X radius, U/W inc)."""
        cur = self.work_pos()
        tgt = list(cur)
        if self.lathe:
            if "X" in b.words:
                tgt[0] = self.conv(b, "X") / 2
            if "U" in b.words:
                tgt[0] = cur[0] + self.conv(b, "U") / 2
            if "Z" in b.words:
                tgt[2] = self.conv(b, "Z")
            if "W" in b.words:
                tgt[2] = cur[2] + self.conv(b, "W")
            tgt[1] = cur[1] if cur[1] is not None else 0.0
            return cur, tgt
        for i, a in enumerate("XYZ"):
            if a in b.words:
                v = self.conv(b, a)
                if self.absolute or cur[i] is None:
                    tgt[i] = v
                else:
                    tgt[i] = cur[i] + v
        return cur, tgt

    def run(self, lines):
        for n, raw in enumerate(lines, 1):
            self.lines = n
            b = tokenize(n, raw, self.fam)
            for code, msg in b.errors:
                self.err(n, code, msg)
            if b.errors:
                continue
            self.block(b)
        self.finish()
        return self

    def finish(self):
        if self.R and not self.lathe and self.fam != "sin":
            if not self.ended:
                self.err(self.lines, "NO_M30", "program does not end with M30")
            if self.night:
                tot = sum(self.time.values()) / 60.0
                if tot > self.R.get("night_max_min", 1e9):
                    self.err(self.lines, "NIGHT_TOO_LONG", "%.1f min > night limit" % tot)
                for ln in self.m0_lines:
                    self.err(ln, "NIGHT_M0", "M0 in a night-shift program")

    def group_check(self, b, groups):
        seen = {}
        for g in b.g:
            for name, codes in groups.items():
                if g in codes:
                    if name in seen:
                        self.err(b.line, "MODAL_CONFLICT", "G%s and G%s in one block" % (seen[name], g))
                        return False
                    seen[name] = g
        return True

    def block(self, b):
        fam = self.fam
        groups = {"mill": GROUPS_MILL, "lathe": GROUPS_LATHE, "sin": GROUPS_SIN}[fam]
        nonmodal = {"mill": NONMODAL_MILL, "lathe": NONMODAL_LATHE, "sin": NONMODAL_SIN}[fam]
        known = set().union(*groups.values()) | nonmodal
        for g in b.g:
            if self.lathe and g in UNSUPPORTED_LATHE:
                self.err(b.line, "UNSUPPORTED_CYCLE", "G%s cycle is not simulated" % g)
                return
            if g not in known:
                self.err(b.line, "UNSUPPORTED_G", "G%s not supported" % g)
                return
        if not self.group_check(b, groups):
            return
        w = b.words
        gs = set(b.g)
        # units first so numbers on this line use them
        if fam == "sin":
            if gs & {71, 710}:
                self.units = 1.0
            if gs & {70, 700}:
                self.units = IN
        else:
            if 20 in gs:
                self.units = IN
            if 21 in gs:
                self.units = 1.0
        if self.units is None:
            self.units = IN
        # safe start bookkeeping (codes seen before the first motion)
        if self.first_motion_line is None:
            self.safe_start_seen |= gs
        # plane / dist / wcs / feedmode / return
        for g in gs:
            if g in (17, 18, 19):
                self.plane = g
            if not self.lathe and g == 90:
                self.absolute = True
            if g == 91:
                self.absolute = False
            if g in (54, 55, 56, 57, 58, 59, 500):
                self.wcs = "G%d" % g
                if self.SU is not None and g != 500 and self.wcs not in self.SU.offsets:
                    self.err(b.line, "WCS_MISSING", "%s is not on the setup sheet" % self.wcs)
            if not self.lathe and g == 98:
                self.ret = 98
            if not self.lathe and g == 99:
                self.ret = 99
            if self.lathe and g == 98:
                self.feed_per_rev = False
            if self.lathe and g == 99:
                self.feed_per_rev = True
            if g == 95 and not self.lathe:
                self.feed_per_rev = True
            if g == 94:
                self.feed_per_rev = False
        # F S T
        if "F" in w:
            self.F = w["F"] * self.units
            if self.M and self.M.max_cut and not self.feed_per_rev and self.F > self.M.max_cut + 1e-9:
                self.err(b.line, "FEED_MAX", "F over the machine's max cutting feed")
        if self.lathe and 50 in gs and "S" in w:
            self.css_clamp = w["S"]
            if self.M and self.M.chuck_max_rpm and w["S"] > self.M.chuck_max_rpm:
                self.err(b.line, "RPM_CHUCK", "G50 S over the chuck rating")
        if 96 in gs:
            self.css = True
        if 97 in gs:
            self.css = False
        if "S" in w and not (self.lathe and 50 in gs):
            if self.lathe and self.css:
                self.css_v = w["S"] * (1000.0 if self.units == 1.0 else 12.0 * IN)
                if self.css_clamp is None:
                    self.err(b.line, "G96_NO_CLAMP", "G96 without a G50 spindle clamp")
            else:
                self.rpm = w["S"]
                if self.M and self.M.max_rpm and self.rpm > self.M.max_rpm:
                    self.err(b.line, "RPM_MACHINE", "S over the machine's max spindle speed")
                if self.lathe and self.M and self.M.chuck_max_rpm and self.rpm > self.M.chuck_max_rpm:
                    self.err(b.line, "RPM_CHUCK", "S over the chuck rating")
                self.rpm_tool_check(b.line)
        if fam == "sin" and b.tname is not None:
            self.next_tool = b.tname
        if "T" in w:
            t = int(w["T"])
            if self.lathe:
                tool = t // 100 if t >= 100 else t
                if tool != self.tool:
                    if self.has_machine:
                        self.time[tool] = self.time.get(tool, 0.0) + self.M.index_s
                    self.tool = tool
            else:
                self.next_tool = t
                if self.T is not None and t not in self.T.by_t:
                    self.err(b.line, "TOOL_UNKNOWN", "T%d is not in the tool library" % t)
        if 6 in b.m:
            if self.next_tool is not None:
                if fam == "sin" and isinstance(self.next_tool, str):
                    st = self.SU.tools.get(self.next_tool) if self.SU else None
                    self.tool = st["t"] if st else 0
                    self.tname = self.next_tool
                else:
                    self.tool = self.next_tool
            if self.R and not self.lathe and self.has_machine and fam != "sin":
                if self.mpos[2] < self.M.home["z"] - 1e-6:
                    self.err(b.line, "TOOL_CHANGE_NOT_HOME", "M6 with Z away from home")
            if self.has_machine:
                self.time[self.tool] = self.time.get(self.tool, 0.0) + self.M.change_s
        for m in b.m:
            if m in (3, 4):
                self.spindle_on = True
            elif m == 5:
                self.spindle_on = False
            elif m in (7, 8):
                self.coolant = 8
            elif m == 88:
                self.coolant = 88
                if self.M and not self.M.tsc:
                    self.err(b.line, "TSC_MISSING", "M88 on a machine without through-spindle coolant")
            elif m in (9, 89):
                self.coolant = None
            elif m in (30, 2):
                self.ended = True
            elif m == 0:
                self.m0_lines.append(b.line)
        # dwell
        if 4 in gs:
            if self.has_machine:
                p = w.get("P", 0.0)
                secs = p if (self.M.dwell_p == "seconds" or b.decimals.get("P")) else p / 1000.0
                if "X" in w:
                    secs = w["X"]
                self.time[self.tool] = self.time.get(self.tool, 0.0) + secs
            return
        # tool length
        if fam == "sin":
            if "D" in w:
                d = int(w["D"])
                if d == 0:
                    self.tlo_on, self.tlo = False, 0.0
                else:
                    st = self.SU.tools.get(self.tname) if (self.SU and self.tname) else None
                    self.tlo_on, self.tlo = True, (st["length"] if st else 0.0)
        elif not self.lathe:
            if 43 in gs:
                h = int(w.get("H", self.tool))
                if self.R is not None and h != self.tool:
                    self.err(b.line, "H_MISMATCH", "G43 H%d with T%d in the spindle" % (h, self.tool))
                ln = self.SU.length_for_h(h) if self.SU else None
                if self.SU is not None and ln is None:
                    self.err(b.line, "H_NOT_MEASURED", "H%d is not on the setup sheet" % h)
                    ln = 0.0
                self.tlo_on, self.tlo = True, (ln or 0.0)
            if 49 in gs:
                self.tlo_on, self.tlo = False, 0.0
        # motion mode
        if 80 in gs:     # G80 may share a block with G0 (the classic "G0 G17 G40 G49 G80 G90" safe line)
            self.motion = None
            self.cycle = None
            self.initial_z = None
        motion_codes = [g for g in b.g if g in groups["motion"]]
        if motion_codes:
            mc = motion_codes[0]
            if True:
                if not self.lathe and mc in (73, 81, 82, 83, 84, 85, 86, 89) and self.cycle is None:
                    self.initial_z = self.work_pos()[2]
                if not self.lathe and mc in (0, 1, 2, 3):
                    self.cycle = None
                self.motion = mc
        if fam == "sin" and b.mcall:
            self.mcall = b.cycle
        if self.lathe:
            has_axis = any(k in w for k in ("X", "Z", "U", "W"))
        else:
            has_axis = any(k in w for k in ("X", "Y", "Z"))
        if self.first_motion_line is None and (has_axis or b.cycle):
            self.first_motion_line = b.line
            if self.R and not self.lathe and fam != "sin":
                need = ["G%d" % g for g in self.R.get("safe_start", [])]
                missing = [g for g in need if int(g[1:]) not in self.safe_start_seen]
                if missing:
                    self.err(b.line, "SAFE_START", "missing before the first move: " + " ".join(missing))
        if self.lathe and self.motion != 90:
            self.lathe_cycle = None
        # non-modal machine moves
        if 53 in gs or b.supa:
            self.machine_move(b)
            return
        if 28 in gs:
            self.g28(b)
            return
        if fam == "sin" and b.cycle and not b.mcall:
            self.sin_cycle(b.line, b.cycle)
            return
        if not has_axis:
            if not self.lathe and self.motion in (73, 81, 82, 83, 84, 85, 86, 89):
                self.update_cycle_params(b)
            return
        mo = self.motion
        if self.lathe and mo == 90:
            self.lathe_g90(b)
        elif mo in (0, 1):
            cur, tgt = self.target(b, "XYZ")
            self.do_move("rapid" if mo == 0 else "feed", b.line, cur, tgt, ext_axes=self.spec_axes(b))
        elif mo in (2, 3):
            self.arc(b, mo)
        elif mo in (73, 81, 82, 83, 84, 85, 86, 89):
            self.update_cycle_params(b)
            self.canned(b)
        elif mo is None:
            self.err(b.line, "NO_MOTION_MODE", "axis words with no motion mode")
        if fam == "sin" and self.mcall and mo in (0, 1):
            self.sin_cycle(b.line, self.mcall)

    def spec_axes(self, b):
        if self.lathe:
            return {i for i, ls in ((0, "XU"), (2, "ZW")) if any(c in b.words for c in ls)}
        return {i for i, c in enumerate("XYZ") if c in b.words}

    def rpm_tool_check(self, line):
        if self.T and not self.lathe and self.tool in self.T.by_t and self.rpm:
            mx = self.T.by_t[self.tool]["max_rpm"]
            if mx and self.rpm > mx and self.tool:
                key = (self.tool, self.rpm)
                if key not in getattr(self, "_rpmseen", set()):
                    self._rpmseen = getattr(self, "_rpmseen", set()) | {key}
                    self.err(line, "RPM_TOOL", "S%d over T%d's max %d" % (self.rpm, self.tool, mx))

    # ---------------------------------------------------------------- arcs
    def plane_axes(self):
        return {17: (0, 1, 2), 18: (2, 0, 1), 19: (1, 2, 0)}[self.plane]

    def arc(self, b, mo):
        cur, tgt = self.target(b, "XYZ")
        ia, ib, ic = self.plane_axes()
        if cur[ia] is None or cur[ib] is None:
            self.err(b.line, "ARC_NO_START", "arc from an unknown position")
            return
        tol = self.M.arc_tol if self.M else (0.0005 * IN if self.units == IN else 0.01)
        cw = mo == 2
        w = b.words
        cletter = {0: "I", 1: "J", 2: "K"}
        R = None
        if "R" in w:
            R = self.conv(b, "R")
        elif b.cr is not None:
            R = b.cr * self.units
        sa, sb = cur[ia], cur[ib]
        ea, eb = tgt[ia], tgt[ib]
        if R is not None:
            dx, dy = ea - sa, eb - sb
            d = math.hypot(dx, dy)
            if d < tol:
                self.err(b.line, "R_FULL_CIRCLE", "R arc with the same start and end")
                self.do_move("feed", b.line, cur, tgt)
                return
            if d > 2 * abs(R) + tol:
                self.err(b.line, "R_TOO_SMALL", "R smaller than half the chord")
                self.do_move("feed", b.line, cur, tgt)
                return
            h2 = R * R - (d / 2) ** 2
            h = math.sqrt(h2) if h2 > 0 else 0.0
            rx, ry = dy / d, -dx / d          # right of the chord direction
            side = 1.0 if (cw == (R > 0)) else -1.0
            ca = (sa + ea) / 2 + side * h * rx
            cb = (sb + eb) / 2 + side * h * ry
            r = abs(R)
        else:
            off = []
            for ax in (ia, ib):
                L = cletter[ax]
                if self.lathe and L == "I":
                    off.append(self.conv(b, "I") if "I" in w else 0.0)
                else:
                    off.append(self.conv(b, L) if L in w else 0.0)
            if not any(cletter[ax] in w for ax in (ia, ib)):
                self.err(b.line, "ARC_NO_CENTRE", "arc with no centre or radius")
                return
            ca, cb = sa + off[0], sb + off[1]
            r = math.hypot(sa - ca, sb - cb)
            r1 = math.hypot(ea - ca, eb - cb)
            if abs(r - r1) > tol:
                self.err(b.line, "ARC_RADIUS_MISMATCH", "radius %.4f at start, %.4f at end" % (r, r1))
        a0 = math.atan2(sb - cb, sa - ca)
        a1 = math.atan2(eb - cb, ea - ca)
        if cw:
            sweep = -((a0 - a1) % TAU)
            if abs(sweep) < 1e-9:
                sweep = -TAU
        else:
            sweep = (a1 - a0) % TAU
            if abs(sweep) < 1e-9:
                sweep = TAU
        if R is not None:
            # R>0 means the short way (<=180), R<0 the long way; numerical guard
            if R > 0 and abs(sweep) > math.pi + 1e-6 and h > 1e-9:
                pass
        self.do_move("feed", b.line, cur, tgt, arc=((ia, ib, ic), (ca, cb), r, a0, sweep))

    # ---------------------------------------------------------------- machine moves
    def machine_move(self, b):
        if not self.has_machine:
            return
        w = b.words
        off = self.offsets()
        cur = self.work_pos()
        tgt = list(cur)
        for i, a in enumerate("XYZ"):
            if a in w:
                v = self.conv(b, a)
                if self.lathe and a == "X":
                    v = v / 2
                tgt[i] = v - off[i]
        kind = "rapid" if (self.motion in (0, None) or self.fam == "sin" and self.motion == 0) else "rapid"
        self.do_move(kind, b.line, cur, tgt, machine_move=True)
        if "Z" in w and abs(self.mpos[2] - self.M.home["z"]) < 1e-6:
            pass

    def g28(self, b):
        if self.R and not self.lathe and self.absolute and self.fam != "sin":
            self.err(b.line, "G28_ABSOLUTE", "G28 in G90 goes through the work point first")
        if not self.has_machine:
            return
        w = b.words
        cur = self.work_pos()
        mid = list(cur)
        letters = ("X", "Y", "Z") if not self.lathe else ("U", "Y", "W")
        moved = []
        for i, a in enumerate("XYZ"):
            L = a
            if self.lathe:
                L = {"X": "U", "Y": "Y", "Z": "W"}[a]
                if a in w:
                    L = a
            if L in w:
                v = self.conv(b, L)
                if self.lathe and a == "X":
                    v = v / 2
                if self.lathe:
                    mid[i] = cur[i] + v if L in ("U", "W") else v
                else:
                    mid[i] = v if self.absolute else cur[i] + v
                moved.append(i)
        self.do_move("rapid", b.line, cur, mid, machine_move=True)
        off = self.offsets()
        cur = self.work_pos()
        home = list(cur)
        for i in moved:
            home[i] = self.M.home["xyz"[i]] - off[i]
        self.do_move("rapid", b.line, cur, home, machine_move=True)

    # ---------------------------------------------------------------- canned cycles (Haas / Fanuc)
    def update_cycle_params(self, b):
        w = b.words
        c = self.cycle or {}
        cur = self.work_pos()
        if "R" in w:
            v = self.conv(b, "R")
            c["R"] = v if self.absolute else self.initial_z + v
        if "Z" in w:
            v = self.conv(b, "Z")
            c["Z"] = v if self.absolute else c.get("R", cur[2]) + v
        if "Q" in w:
            c["Q"] = self.conv(b, "Q")
        if "P" in w:
            p = w["P"]
            c["P"] = p if (self.M is None or self.M.dwell_p == "seconds" or b.decimals.get("P")) else p / 1000.0
        if "F" in w:
            c["F"] = self.F
        self.cycle = c

    def canned(self, b):
        w = b.words
        rep = w.get(self.M.repeat_word if self.M else "L", 1)
        rep = int(rep)
        c = self.cycle
        mo = self.motion
        if self.T is not None and mo == 84 and self.tool in self.T.by_t and (84 in b.g or "F" in w or "S" in w):
            pitch = self.T.by_t[self.tool]["pitch"]
            if pitch:
                want = self.rpm * pitch
                if abs(self.F - want) > 0.005 * want:
                    self.err(b.line, "TAP_FEED", "G84 F does not match S x pitch")
        for k in range(rep):
            cur = self.work_pos()
            tgt = list(cur)
            for i, a in enumerate("XY"):
                if a in w:
                    v = self.conv(b, a)
                    tgt[i] = v if self.absolute else cur[i] + v
            tgt[2] = cur[2]
            self.do_move("rapid", b.line, cur, tgt, ext_axes={0, 1})
            self.drill_one(b.line, mo, c)
            self.holes[self.tool] = self.holes.get(self.tool, 0) + 1

    def drill_one(self, line, mo, c):
        Rz, Zb = c["R"], c["Z"]
        cur = self.work_pos()
        top = list(cur)
        p = list(cur)
        p[2] = Rz
        self.do_move("rapid", line, cur, p)
        if mo in (83, 73) and c.get("Q"):
            Q = c["Q"]
            depth = Rz
            first = True
            while depth > Zb + 1e-9:
                nd = max(Zb, depth - Q)
                cur = self.work_pos()
                if mo == 83 and not first:
                    s = list(cur)
                    s[2] = depth + self.M.g83_clearance
                    self.do_move("rapid", line, cur, s)
                    cur = self.work_pos()
                e = list(cur)
                e[2] = nd
                self.do_move("feed", line, cur, e)
                depth = nd
                first = False
                if depth > Zb + 1e-9:
                    cur = self.work_pos()
                    u = list(cur)
                    if mo == 83:
                        u[2] = Rz
                        self.do_move("rapid", line, cur, u)
                    else:
                        u[2] = depth + self.M.g73_retract
                        self.do_move("rapid", line, cur, u)
                        # next feed starts from the retracted point: feed covers retract + Q
        else:
            cur = self.work_pos()
            e = list(cur)
            e[2] = Zb
            self.do_move("feed", line, cur, e)
            if mo == 82 and c.get("P"):
                self.time[self.tool] = self.time.get(self.tool, 0.0) + c["P"]
        cur = self.work_pos()
        out = list(cur)
        ret = self.initial_z if self.ret == 98 else Rz
        if mo in (84, 85, 86, 89):
            r_pt = list(cur)
            r_pt[2] = Rz
            self.do_move("feed", line, cur, r_pt)
            cur = self.work_pos()
            out = list(cur)
            if ret != Rz:
                out[2] = ret
                self.do_move("rapid", line, cur, out)
        else:
            out[2] = ret
            self.do_move("rapid", line, cur, out)

    # ---------------------------------------------------------------- Sinumerik cycles
    def sin_cycle(self, line, cyc):
        name, a = cyc
        a = a + [None] * (6 - len(a))
        rtp, rfp, sdis, dp, dpr = a[0], a[1], a[2] or 0.0, a[3], a[4]
        u = self.units
        rtp, rfp, sdis = rtp * u, rfp * u, sdis * u
        depth = dp * u if dp is not None else rfp - dpr * u
        cur = self.work_pos()
        p = list(cur)
        p[2] = rfp + sdis
        self.do_move("rapid", line, cur, p)
        cur = self.work_pos()
        e = list(cur)
        e[2] = depth
        self.do_move("feed", line, cur, e)
        if name == "CYCLE82" and a[5]:
            self.time[self.tool] = self.time.get(self.tool, 0.0) + a[5]
        cur = self.work_pos()
        o = list(cur)
        o[2] = rtp
        self.do_move("rapid", line, cur, o)
        self.holes[self.tool] = self.holes.get(self.tool, 0) + 1

    # ---------------------------------------------------------------- lathe G90 turning cycle
    def lathe_g90(self, b):
        """Fanuc/Haas lathe G90 OD turning cycle: rapid X, feed Z, feed X back to the start, rapid Z back."""
        s0 = self.work_pos()
        _, tgt = self.target(b, "XZ")
        if "Z" not in b.words and "W" not in b.words and self.lathe_cycle is not None:
            tgt[2] = self.lathe_cycle
        self.lathe_cycle = tgt[2]
        self.do_move("rapid", b.line, self.work_pos(), [tgt[0], s0[1], s0[2]])
        self.do_move("feed", b.line, self.work_pos(), [tgt[0], s0[1], tgt[2]])
        self.do_move("feed", b.line, self.work_pos(), [s0[0], s0[1], tgt[2]])
        self.do_move("rapid", b.line, self.work_pos(), list(s0))


# ----------------------------------------------------------------------------------------------- façade
def read_lines(path):
    with open(path, encoding="latin-1", newline="") as f:
        return f.read().splitlines()


def simulate(prog, machine=None, setup=None, tools=None, rules=None, dialect=None, night=False, cell=None, step=0.1):
    M = Machine(load_toml(machine)) if isinstance(machine, str) else machine
    S = Setup(load_toml(setup)) if isinstance(setup, str) else setup
    T = ToolLib(tools) if isinstance(tools, str) else tools
    R = load_toml(rules)["mill"] if isinstance(rules, str) else rules
    e = Engine(M, S, T, R, dialect=dialect, night=night, heightmap_cell=cell, sample_step=step)
    lines = read_lines(prog) if isinstance(prog, str) else prog
    return e.run(lines)


def extents_report(e, unit, lathe=False):
    u = IN if unit == "inch" else 1.0
    out = {}
    for kind in ("rapid", "feed"):
        out[kind] = {}
        for i, a in enumerate("xyz"):
            lo, hi = e.ext[kind][i]
            if lo == math.inf:
                continue
            k = 2.0 if (lathe and a == "x") else 1.0
            out[kind][a] = [round(lo * k / u, 5) + 0.0, round(hi * k / u, 5) + 0.0]
    return out
