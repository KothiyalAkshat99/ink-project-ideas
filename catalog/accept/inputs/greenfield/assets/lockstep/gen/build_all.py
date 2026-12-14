"""lockstep asset generator (stdlib only, deterministic): python3 -I gen/build_all.py

Writes the studio's scenarios, command files, replays (v1 text and v2 binary), QA hash logs and notes, and the truth
from the reference simulation below, which follows samples/notes/sim_rules.txt, state_hash.txt and the later notes
exactly (Q16.16 fixed point, integer square root, truncating division, xorshift32, FNV-1a 64).
"""
import json
import math
import os
import random
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SA, CI, TR = (os.path.join(ROOT, d) for d in ("samples", "check_inputs", "truth"))
FX = 65536
KINDS = {"worker": 0, "soldier": 1}
SPEED = {0: 5243, 1: 3932}
HP = {0: 40, 1: 100}
RANGE = 98304          # 1.5 tiles
SIGHT = 393216         # 6 tiles
COOLDOWN = 10
ORD = {"none": 0, "move": 1, "attack": 2, "amove": 3}
OPC = {"move": 1, "attack": 2, "stop": 3, "pause": 4, "resume": 5, "amove": 6}


def put(rel, text, base=SA):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def put_bytes(rel, data, base=SA):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(data)


def tdiv(a, b):
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


def to_fx(s):
    """decimal tiles string -> Q16.16, truncating toward zero (exact)"""
    neg = s.startswith("-")
    s = s.lstrip("+-")
    ip, _, fp = s.partition(".")
    num = int(ip or "0") * 10 ** len(fp) + int(fp or "0")
    v = num * FX // 10 ** len(fp)
    return -v if neg else v


def fnv64(data):
    h = 0xcbf29ce484222325
    for b in data:
        h ^= b
        h = (h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
    return h


# ------------------------------------------------------------------------------------------------ scenario
class Scenario:
    def __init__(self, text):
        self.text = text
        self.w = self.h = 0
        self.blocks = []
        self.seed = 1
        self.units = []
        self.delay = 3
        for ln in text.splitlines():
            p = ln.split("#")[0].split()
            if not p:
                continue
            if p[0] == "map":
                self.w, self.h = int(p[1]), int(p[2])
            elif p[0] == "block":
                self.blocks.append(tuple(int(x) for x in p[1:5]))
            elif p[0] == "seed":
                self.seed = int(p[1])
            elif p[0] == "unit":
                # unit <id> owner <o> kind <k> at <x> <y>
                self.units.append((int(p[1]), int(p[3]), KINDS[p[5]], to_fx(p[7]), to_fx(p[8])))
        self.blocked = set()
        for x0, y0, x1, y1 in self.blocks:
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    self.blocked.add((x, y))


def parse_cmd(text):
    p = text.split()
    op = p[0]
    if op in ("move", "amove"):
        return (op, sorted(int(u) for u in p[1].split(",")), to_fx(p[2]), to_fx(p[3]))
    if op == "attack":
        return (op, sorted(int(u) for u in p[1].split(",")), int(p[2]))
    if op == "stop":
        return (op, sorted(int(u) for u in p[1].split(",")))
    if op in ("pause", "resume"):
        return (op,)
    raise ValueError(text)


class Sim:
    def __init__(self, sc, count_grid=False):
        self.sc = sc
        self.tick = 0
        self.rng = sc.seed & 0xFFFFFFFF
        self.u = {}
        for uid, owner, kind, x, y in sc.units:
            self.u[uid] = dict(id=uid, owner=owner, kind=kind, x=x, y=y, hp=HP[kind], cd=0, o=0, a=0, b=0, c=0)
        self.paused = False
        self.pair_checks = 0
        self.max_checks = 0
        self.tick_checks = 0
        self.grid = {}
        for v in self.u.values():
            self.grid.setdefault(self.cell(v), set()).add(v["id"])

    @staticmethod
    def cell(v):
        return (v["x"] // SIGHT, v["y"] // SIGHT)

    def rand(self):
        x = self.rng
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        self.rng = x
        return x

    def hash(self):
        b = bytearray(struct.pack("<III", self.tick, self.rng, len(self.u)))
        for uid in sorted(self.u):
            v = self.u[uid]
            b += struct.pack("<IBBiiiBBiiI", uid, v["owner"], v["kind"], v["x"], v["y"], v["hp"], v["cd"], v["o"], v["a"],
                             v["b"], v["c"])
        return f"{fnv64(bytes(b)):016x}"

    def apply(self, player, cmd):
        op = cmd[0]
        if op == "pause":
            self.paused = True
            return
        if op == "resume":
            self.paused = False
            return
        for uid in cmd[1]:
            v = self.u.get(uid)
            if v is None or v["owner"] != player:
                continue
            if op == "move" or (op == "amove" and v["kind"] == 0):
                v.update(o=1, a=cmd[2], b=cmd[3], c=0)
            elif op == "amove":
                v.update(o=3, a=cmd[2], b=cmd[3], c=0)
            elif op == "attack":
                t = self.u.get(cmd[2])
                if v["kind"] == 1 and t is not None and t["owner"] != player:
                    v.update(o=2, a=cmd[2], b=0, c=0)
            elif op == "stop":
                v.update(o=0, a=0, b=0, c=0)

    def free(self, nx, ny):
        tx, ty = nx >> 16, ny >> 16
        return 0 <= tx < self.sc.w and 0 <= ty < self.sc.h and (tx, ty) not in self.sc.blocked

    def step(self, v, tx, ty):
        """returns 'arrived', 'moved' or 'blocked'"""
        dx, dy = tx - v["x"], ty - v["y"]
        d2 = dx * dx + dy * dy
        s = SPEED[v["kind"]]
        if d2 <= s * s:
            nx, ny, res = tx, ty, "arrived"
        else:
            dist = math.isqrt(d2)
            nx, ny, res = v["x"] + tdiv(s * dx, dist), v["y"] + tdiv(s * dy, dist), "moved"
        if not self.free(nx, ny):
            return "blocked"
        old = self.cell(v)
        v["x"], v["y"] = nx, ny
        new = self.cell(v)
        if new != old:
            self.grid[old].discard(v["id"])
            self.grid.setdefault(new, set()).add(v["id"])
        return res

    def fight(self, v, t):
        dx, dy = t["x"] - v["x"], t["y"] - v["y"]
        if dx * dx + dy * dy <= RANGE * RANGE:
            if v["cd"] == 0:
                t["hp"] -= 6 + self.rand() % 4
                v["cd"] = COOLDOWN
        else:
            self.step(v, t["x"], t["y"])

    def nearest_enemy(self, v):
        cx, cy = self.cell(v)
        best = None
        for gx in (cx - 1, cx, cx + 1):
            for gy in (cy - 1, cy, cy + 1):
                for oid in self.grid.get((gx, gy), ()):
                    o = self.u[oid]
                    if o["owner"] == v["owner"] or o["hp"] <= 0:
                        continue
                    self.tick_checks += 1
                    dx, dy = o["x"] - v["x"], o["y"] - v["y"]
                    d2 = dx * dx + dy * dy
                    if d2 <= SIGHT * SIGHT and (best is None or (d2, oid) < best):
                        best = (d2, oid)
        return best[1] if best else None

    def run_tick(self, cmds=()):
        for player, cmd in cmds:
            self.apply(player, cmd)
        self.tick_checks = 0
        if not self.paused:
            for uid in sorted(self.u):
                v = self.u.get(uid)
                if v is None or v["hp"] <= 0:
                    continue
                if v["cd"] > 0:
                    v["cd"] -= 1
                if v["o"] == 1:
                    if self.step(v, v["a"], v["b"]) in ("arrived", "blocked"):
                        v.update(o=0, a=0, b=0, c=0)
                elif v["o"] == 2:
                    t = self.u.get(v["a"])
                    if t is None or t["hp"] <= 0:
                        v.update(o=0, a=0, b=0, c=0)
                    else:
                        self.fight(v, t)
                elif v["o"] == 3:
                    t = self.u.get(v["c"]) if v["c"] else None
                    if t is None or t["hp"] <= 0:
                        v["c"] = 0
                        e = self.nearest_enemy(v)
                        if e is not None:
                            v["c"] = e
                            t = self.u[e]
                    if t is not None and t["hp"] > 0:
                        self.fight(v, t)
                    elif self.step(v, v["a"], v["b"]) in ("arrived", "blocked"):
                        v.update(o=0, a=0, b=0, c=0)
            for uid in [k for k, v in self.u.items() if v["hp"] <= 0]:
                self.grid[self.cell(self.u[uid])].discard(uid)
                del self.u[uid]
        self.pair_checks += self.tick_checks
        self.max_checks = max(self.max_checks, self.tick_checks)
        self.tick += 1


def run(sc, schedule, ticks, every):
    """schedule: {tick: [(player, cmd), ...]} already ordered. Returns hash lines and the sim."""
    s = Sim(sc)
    out = [f"tick {0:05d} hash {s.hash()}"] if every else []
    for t in range(ticks):
        s.run_tick(schedule.get(t, ()))
        if every and (s.tick % every == 0 or s.tick == ticks):
            out.append(f"tick {s.tick:05d} hash {s.hash()}")
    return out, s


def units_csv(s):
    rows = ["id,owner,kind,x,y,hp,order"]
    names = {0: "worker", 1: "soldier"}
    on = {v: k for k, v in ORD.items()}
    for uid in sorted(s.u):
        v = s.u[uid]
        rows.append(f"{uid},{v['owner']},{names[v['kind']]},{v['x']},{v['y']},{v['hp']},{on[v['o']]}")
    return "\n".join(rows) + "\n"


def schedule_from(cmd_files, delay):
    """cmd_files: [(player, text)] with lines '<tick> <command>'; peers' commands are scheduled at tick + delay."""
    sch = {}
    for player, text in sorted(cmd_files):
        for ln in text.splitlines():
            ln = ln.split("#")[0].strip()
            if not ln:
                continue
            t, c = ln.split(None, 1)
            sch.setdefault(int(t) + delay, []).append((player, parse_cmd(c), c))
    for t in sch:
        sch[t].sort(key=lambda x: x[0])        # stable: player, then file order
    return {t: [(p, c) for p, c, _ in v] for t, v in sch.items()}, sch


# ------------------------------------------------------------------------------------------------ replays
def replay_v1(name, sc_text, delay, ticks, sch_full, final):
    L = ["LOCKSTEP REPLAY 1", f"scenario {name} {fnv64(sc_text.encode()):016x}", f"delay {delay}", f"ticks {ticks}"]
    for t in sorted(sch_full):
        for p, _, c in sch_full[t]:
            L.append(f"{t} {p} {c}")
    L.append(f"final {final}")
    return "\n".join(L) + "\n"


def uvar(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def replay_v2(name, sc_text, delay, ticks, sch_full, final):
    nb = name.encode()
    cmds = [(t, p, c) for t in sorted(sch_full) for p, c, _ in sch_full[t]]
    b = bytearray(b"LSR\x02")
    b += bytes([len(nb)]) + nb + struct.pack("<QBII", fnv64(sc_text.encode()), delay, ticks, len(cmds))
    last = 0
    for t, p, c in cmds:
        b += uvar(t - last)
        last = t
        b += bytes([p, OPC[c[0]]])
        if c[0] in ("move", "attack", "stop", "amove"):
            ids = c[1]
            b += uvar(len(ids))
            prev = 0
            for i in ids:
                b += uvar(i - prev)
                prev = i
        if c[0] in ("move", "amove"):
            b += struct.pack("<ii", c[2], c[3])
        elif c[0] == "attack":
            b += uvar(c[2])
    b += struct.pack("<Q", int(final, 16))
    return bytes(b)


# ------------------------------------------------------------------------------------------------ scenario builders
def fmt_fx(v):
    """Q16.16 -> shortest decimal that converts back exactly by truncation"""
    for nd in range(0, 6):
        s = f"{v / FX:.{nd}f}"
        if to_fx(s) == v:
            return s
    raise ValueError(v)


def scenario_text(title, w, h, seed, blocks, units):
    L = [f"# {title}", f"map {w} {h}", f"seed {seed}"]
    L += [f"block {x0} {y0} {x1} {y1}" for x0, y0, x1, y1 in blocks]
    names = {0: "worker", 1: "soldier"}
    L += [f"unit {u} owner {o} kind {names[k]} at {x} {y}" for u, o, k, x, y in units]
    return "\n".join(L) + "\n"


def rand_units(rng, n0, owners, box, kinds=(0, 1), start_id=1, quarter=True):
    out = []
    uid = start_id
    for o in owners:
        x0, y0, x1, y1 = box[o]
        for _ in range(n0):
            k = rng.choice(kinds)
            q = 4 if quarter else 1
            out.append((uid, o, k, f"{rng.randint(x0 * q, x1 * q) / q:g}", f"{rng.randint(y0 * q, y1 * q) / q:g}"))
            uid += 1
    return out


def cmd_lines(rng, units_by_owner, ticks, n, w, h, enemies=None, ops=("move", "move", "attack", "stop")):
    L = []
    for _ in range(n):
        t = rng.randint(0, ticks - 20)
        op = rng.choice(ops)
        ids = sorted(rng.sample(units_by_owner, min(len(units_by_owner), rng.randint(1, 4))))
        ul = ",".join(map(str, ids))
        if op in ("move", "amove"):
            L.append((t, f"{op} {ul} {rng.randint(0, (w - 1) * 4) / 4:g} {rng.randint(0, (h - 1) * 4) / 4:g}"))
        elif op == "attack" and enemies:
            L.append((t, f"attack {ul} {rng.choice(enemies)}"))
        else:
            L.append((t, f"stop {ul}"))
    L.sort(key=lambda x: x[0])
    return "".join(f"{t} {c}\n" for t, c in L)


NOTES = {}
NOTES["sim_rules.txt"] = """Simulation rules (Kasia, for the engine rewrite; every number is an integer)

Positions are Q16.16 fixed point: 65536 = one tile. Scenario and command files write tiles as decimals; convert by
multiplying exactly and truncating toward zero ("10.3" -> 675020).
Unit kinds: worker (speed 5243 per tick, hp 40, cannot attack), soldier (speed 3932, hp 100, range 98304, damage
6 + rng % 4, cooldown 10 ticks).
Commands, each "<tick> <command>": move <ids> <x> <y> | attack <ids> <target> | stop <ids> (ids comma-separated).
lockstep run SCENARIO CMDS... : the n-th command file is player n's, applied at the ticks written. A command only
affects the issuing player's own units; attack is ignored for workers and for own targets.
A tick:
 1. apply the commands for this tick in order (player, then order given);
 2. for each unit in ascending id that still has hp > 0:
    cooldown -= 1 if above 0; then by order:
    move: step toward the target point; arrived or blocked -> no order.
    attack: target gone or hp <= 0 -> no order; else if dx*dx+dy*dy <= range*range: if cooldown is 0, the target loses
      6 + (next rng) % 4 hp and cooldown = 10; otherwise step toward the target's position (the order stays).
 3. units with hp <= 0 are removed.
Step toward (tx,ty) with speed s: dx, dy in i64; if dx*dx+dy*dy <= s*s the new position is (tx,ty) ("arrived");
 else dist = integer square root (floor) of dx*dx+dy*dy and the new position is (x + s*dx/dist, y + s*dy/dist) with
 division truncating toward zero. If the new position's tile (x >> 16, y >> 16) is outside the map or blocked, the unit
 does not move ("blocked").
rng: xorshift32 (x ^= x << 13; x ^= x >> 17; x ^= x << 5, 32-bit), seeded from the scenario, advanced only by damage.
Ticks happen 20 times a second of game time; nothing depends on wall time.
"""
NOTES["state_hash.txt"] = """State hash (to compare runs and machines)

FNV-1a 64 (offset 0xcbf29ce484222325, prime 0x100000001b3) over little-endian bytes:
tick u32, rng state u32, unit count u32, then for each unit in ascending id:
id u32, owner u8, kind u8 (0 worker, 1 soldier), x i32, y i32, hp i32, cooldown u8, order u8 (0 none, 1 move,
2 attack), a i32, b i32, c u32 -- move: a,b = target point; attack: a = target id, b = 0; none: 0, 0; c is 0 for now.
"tick N" is the state after N ticks have run (tick 0 = the scenario as loaded).
lockstep run SCENARIO COMMANDS --ticks N --hash-every K prints "tick 00000 hash <16 hex>" at 0, K, 2K, ... and N;
--dump writes the final units as CSV id,owner,kind,x,y,hp,order (kind and order by name).
"""
NOTES["desync_2026-03.txt"] = """Desync report from the open-sea map (Bartek, art build on his Mac vs. Kasia's Linux build)

Same replay, hashes differ from tick 1. The open-sea map is 4096 tiles wide; long moves across it.
Decision: no floating point anywhere in the simulation crate, enforced by a lint that fails the build (clippy's
disallowed-types for f32 and f64 on the sim crate, or an equivalent check run by `cargo test`); integer square
root only.
"""
NOTES["lockstep_net.txt"] = """Lockstep over the network (two peers first)

Every peer runs the same simulation. A command a peer issues at its tick t is scheduled for tick t + delay (delay
from the scenario run, 3 by default) and sent to every other peer; a peer simulates tick T only when it has every
peer's inputs for T (an empty input counts). Within a tick commands are applied by player number, then in the order
the issuing peer gave them. Peer n is player n.
lockstep netsim SCENARIO --peers N --commands P1.cmds P2.cmds ... --ticks T [--delay 3] [--loss L] [--latency MIN-MAX]
 [--seed S] [--record REPLAY]: runs N peers over a simulated link (deterministic for a seed: loss probability L,
 latency in ms) and prints, per peer, "peer <n> tick <T> hash <16 hex>"; --record writes a replay.
Replay v1 (text): "LOCKSTEP REPLAY 1", "scenario <file name> <fnv64 of the scenario file bytes>", "delay <d>",
 "ticks <n>", then one line per command "<scheduled tick> <player> <command>", then "final <hash>".
lockstep replay REPLAY --scenarios DIR prints "final tick <n> hash <16 hex>" and "MATCH" or "MISMATCH".
Commands also include pause and resume (any player; the simulation stops changing units while paused but ticks
still count).
"""
NOTES["four_peers_lossy.txt"] = """Four players, bad Wi-Fi (playtest at the studio, 14 April)

Four laptops, one of them on the far side of the office: packets lost, late, duplicated, out of order. Peers must
resend until acknowledged and never apply the same input twice (late copies of inputs for ticks already simulated
are dropped). Every peer must end with the same hashes as a perfect link.
"""
NOTES["qa_desyncs.txt"] = """From the publisher's QA (three replays and their per-tick hash logs from QA build 0.9.3)

QA says replays 1 and 3 desynced on their build. Please tell us at which tick each first differs from ours.
lockstep verify REPLAY QA_LOG --scenarios DIR prints "first divergence at tick <n>" or "no divergence (<n> ticks)".
QA logs have one "tick <n> hash <16 hex>" line per tick from 0.
"""
NOTES["replay_v2.txt"] = """Replay format v2 (binary; the 2,000-unit battles made v1 files huge)

Little-endian. "LSR" 0x02; u8 name length + scenario file name; u64 scenario fnv64; u8 delay; u32 ticks;
u32 command count; per command: LEB128 tick delta from the previous command (first from 0), u8 player, u8 opcode
(1 move, 2 attack, 3 stop, 4 pause, 5 resume, 6 amove); for move/attack/stop/amove: LEB128 unit count, then unit
ids ascending as LEB128 deltas (first from 0); move/amove: i32 x, i32 y (Q16.16); attack: LEB128 target id;
finally u64 final hash. Commands in scheduled order (tick, player, given order).
lockstep replay reads v1 and v2; lockstep convert IN.lsr1 OUT.lsr2 writes v2; new recordings are v2.
Every v1 replay we have must still reach its recorded final hash.
"""
NOTES["attack_move.txt"] = """Attack-move and counters (for the big battles)

amove <ids> <x> <y>: soldiers move toward the point; each tick a soldier without a live current target looks for the
nearest enemy unit with hp > 0 within sight (393216, 6 tiles; nearest by dx*dx+dy*dy, then lowest id) and, if there is
one, makes it the current target and fights it that tick exactly like attack; when the target dies it looks again
next tick; with no enemy in sight it steps toward the point (arrived or blocked -> no order). Workers given amove just
move. Hash: order 3, a,b = point, c = current target id (0 if none).
--stats prints at the end: "stats: max_pair_checks=<n> total_pair_checks=<m>" where a pair check is one distance
computation between a searching soldier and another unit.
"""
NOTES["pause_removed.txt"] = """Pause comes out (after the May playtest and the publisher's multiplayer guidelines)

One player paused 40 times in a match, and both desyncs QA filed in May involved a pause. The publisher's guidelines
do not allow a unilateral pause. Pause and resume are removed from commands, the network protocol, replays and the
command line. Command files or replays (v1 or v2) that contain pause or resume are refused with a message that names
the first such line or command, e.g. "refused: replay uses pause at tick 212 (pause was removed)"; everything else
plays exactly as before.
"""


def main():
    rng = random.Random(1300)
    T = {}
    # ---- s1: movement on a 64x64 map
    def mk(title, seed, w, h, blocks, n, owners, box, kinds=(0, 1)):
        us = rand_units(random.Random(seed), n, owners, box, kinds)
        return scenario_text(title, w, h, seed, blocks, us), us

    BOX2 = {1: (2, 2, 20, 20), 2: (40, 40, 60, 60)}
    s1_text, s1u = mk("Courtyard: movement test", 4242, 64, 64, [(30, 10, 33, 40), (10, 45, 25, 47)], 10, [1], {1: (2, 2, 28, 60)})
    put("scenarios/courtyard.scn", s1_text)
    c1 = cmd_lines(random.Random(5), [u[0] for u in s1u], 300, 40, 64, 64, ops=("move",))
    put("commands/courtyard.cmds", c1)
    sch, _ = schedule_from([(1, c1)], 0)
    lines, s = run(Scenario(s1_text), sch, 300, 50)
    put("s1_courtyard_hashes.txt", "\n".join(lines) + "\n", TR)
    put("s1_courtyard_units.csv", units_csv(s), TR)
    s1b_text, s1bu = mk("Orchard: movement test (held back)", 977, 48, 80, [(5, 30, 40, 31), (20, 50, 22, 79)], 14, [1], {1: (1, 1, 46, 78)})
    put("scenarios/orchard.scn", s1b_text, CI)
    c1b = cmd_lines(random.Random(6), [u[0] for u in s1bu], 400, 60, 48, 80, ops=("move", "move", "stop"))
    put("commands/orchard.cmds", c1b, CI)
    lines, s = run(Scenario(s1b_text), schedule_from([(1, c1b)], 0)[0], 400, 100)
    put("s1_orchard_hashes.txt", "\n".join(lines) + "\n", TR)
    put("s1_orchard_units.csv", units_csv(s), TR)

    # ---- s2: combat, two players in one file? single-player files are player 1, so combat uses scripted enemy orders
    s2_text, s2u = mk("Skirmish: 12 v 12", 31337, 64, 64, [(28, 20, 36, 22)], 12, [1, 2], {1: (18, 22, 28, 32), 2: (36, 30, 46, 40)})
    put("scenarios/skirmish.scn", s2_text)
    p1 = [u[0] for u in s2u if u[1] == 1]
    p2 = [u[0] for u in s2u if u[1] == 2]
    c2a = "0 move " + ",".join(map(str, p1)) + " 32 32\n" + cmd_lines(random.Random(7), p1, 500, 25, 64, 64, p2, ops=("attack", "attack", "move", "stop"))
    c2b = "0 move " + ",".join(map(str, p2)) + " 33 33\n" + cmd_lines(random.Random(8), p2, 500, 25, 64, 64, p1, ops=("attack", "attack", "move", "stop"))
    put("commands/skirmish_p1.cmds", c2a)
    put("commands/skirmish_p2.cmds", c2b)
    lines, s = run(Scenario(s2_text), schedule_from([(1, c2a), (2, c2b)], 0)[0], 500, 50)
    put("s2_skirmish_hashes.txt", "\n".join(lines) + "\n", TR)
    put("s2_skirmish_units.csv", units_csv(s), TR)
    T["s2"] = dict(survivors=len(s.u), rng=s.rng)

    # ---- s3: the open-sea map (4096 wide); long moves trip float square roots
    j = 8192
    k = 2 * j * j + 1                  # dx = 2^27 = k - 1, dy = 2j -> dx^2 + dy^2 = k^2 - 1
    sea_units = [(1, 1, 1, "10", "100"), (2, 1, 0, "12.5", "101.25"), (3, 2, 1, "4000", "3000"), (4, 2, 0, "3990.75", "2990.5")]
    sr = random.Random(99)
    for uid in range(5, 41):
        sea_units.append((uid, 1 + uid % 2, sr.choice([0, 1]), f"{sr.randint(40, 16000) / 4:g}", f"{sr.randint(40, 16000) / 4:g}"))
    sea_text = scenario_text("Open sea: 4096 x 4096", 4096, 4096, 2718, [(2000, 0, 2003, 3000)], sea_units)
    put("scenarios/open_sea.scn", sea_text)
    tx = fmt_fx(to_fx("10") + 2 ** 27)
    ty = fmt_fx(to_fx("100") + 2 * j)
    c3 = f"0 move 1 {tx} {ty}\n" + cmd_lines(random.Random(11), list(range(1, 41)), 400, 40, 4096, 4096, ops=("move",))
    put("commands/open_sea.cmds", c3)
    lines, s = run(Scenario(sea_text), schedule_from([(1, c3)], 0)[0], 400, 1)
    put("s3_open_sea_hashes.txt", "\n".join(lines) + "\n", TR)
    # float check: the planted first move differs with f64 sqrt
    d2 = (2 ** 27) ** 2 + (2 * j) ** 2
    T["s3"] = dict(d2=d2, isqrt=math.isqrt(d2), f64_floor=int(math.floor(math.sqrt(d2))), tick1=lines[1])
    assert T["s3"]["isqrt"] != T["s3"]["f64_floor"]
    sea2_units = []
    sr = random.Random(100)
    for uid in range(1, 61):
        sea2_units.append((uid, 1, sr.choice([0, 1]), f"{sr.randint(40, 16000) / 4:g}", f"{sr.randint(40, 16000) / 4:g}"))
    sea2 = scenario_text("Strait: 4096 x 2048 (held back)", 4096, 2048, 31, [], sea2_units)
    put("scenarios/strait.scn", sea2, CI)
    c3b = cmd_lines(random.Random(12), list(range(1, 61)), 300, 80, 4096, 2048, ops=("move",))
    put("commands/strait.cmds", c3b, CI)
    lines, s = run(Scenario(sea2), schedule_from([(1, c3b)], 0)[0], 300, 30)
    put("s3_strait_hashes.txt", "\n".join(lines) + "\n", TR)

    # ---- s4: two peers (delay 3), replays v1
    duel_text, du = mk("Ford: 2 players", 777, 64, 64, [(31, 0, 32, 25), (31, 38, 32, 63)], 10, [1, 2], BOX2)
    put("scenarios/ford.scn", duel_text)
    d1 = [u[0] for u in du if u[1] == 1]
    d2_ = [u[0] for u in du if u[1] == 2]
    f1 = "0 move " + ",".join(map(str, d1)) + " 31.5 31\n" + cmd_lines(random.Random(13), d1, 600, 30, 64, 64, d2_)
    f2 = "0 move " + ",".join(map(str, d2_)) + " 32.5 32\n" + cmd_lines(random.Random(14), d2_, 600, 30, 64, 64, d1)
    fp = "".join(sorted((f1 + "250 pause\n265 resume\n").splitlines(True), key=lambda l: int(l.split()[0])))
    put("commands/ford_peer1.cmds", f1)
    put("commands/ford_peer2.cmds", f2)
    sch, full = schedule_from([(1, f1), (2, f2)], 3)
    lines, s = run(Scenario(duel_text), sch, 600, 100)
    put("s4_ford_hashes.txt", "\n".join(lines) + "\n", TR)
    T["s4"] = dict(final=lines[-1].split()[-1])
    put("replays/ford_2026-04-02.lsr1", replay_v1("ford.scn", duel_text, 3, 600, full, lines[-1].split()[-1]))

    # ---- s5: four peers
    BOX4 = {1: (2, 2, 18, 18), 2: (45, 2, 61, 18), 3: (2, 45, 18, 61), 4: (45, 45, 61, 61)}
    four_text, fu = mk("Crossroads: 4 players", 4444, 64, 64, [(28, 28, 35, 35)], 8, [1, 2, 3, 4], BOX4)
    put("scenarios/crossroads.scn", four_text)
    files = []
    for pl in (1, 2, 3, 4):
        own = [u[0] for u in fu if u[1] == pl]
        en = [u[0] for u in fu if u[1] != pl]
        c = cmd_lines(random.Random(20 + pl), own, 800, 35, 64, 64, en, ops=("move", "attack", "attack", "stop"))
        put(f"commands/crossroads_peer{pl}.cmds", c)
        files.append((pl, c))
    sch, full = schedule_from(files, 3)
    lines, s = run(Scenario(four_text), sch, 800, 100)
    put("s5_crossroads_hashes.txt", "\n".join(lines) + "\n", TR)
    T["s5"] = dict(final=lines[-1].split()[-1], ticks=800)
    put("replays/crossroads_2026-04-14.lsr1", replay_v1("crossroads.scn", four_text, 3, 800, full, lines[-1].split()[-1]))
    # held-back four-peer set with a different delay
    files_b = []
    for pl in (1, 2, 3, 4):
        own = [u[0] for u in fu if u[1] == pl]
        en = [u[0] for u in fu if u[1] != pl]
        c = cmd_lines(random.Random(40 + pl), own, 600, 30, 64, 64, en, ops=("move", "attack", "stop"))
        put(f"commands/crossroads_b_peer{pl}.cmds", c, CI)
        files_b.append((pl, c))
    lines, s = run(Scenario(four_text), schedule_from(files_b, 5)[0], 600, 600)
    T["s5"]["final_b_delay5"] = lines[-1].split()[-1]

    # ---- s6: QA logs
    qa = {}
    for i, (nm, txt, fl, ticks) in enumerate([("ford", duel_text, [(1, f1), (2, f2)], 600),
                                             ("crossroads", four_text, files, 800),
                                             ("skirmish", s2_text, [(1, c2a), (2, c2b)], 500)], 1):
        sch, full = schedule_from(fl, 3)
        lines, s = run(Scenario(txt), sch, ticks, 1)
        put(f"replays/qa/replay{i}_{nm}.lsr1", replay_v1(f"{nm}.scn", txt, 3, ticks, full, lines[-1].split()[-1]))
        div = {1: 212, 3: 377}.get(i)
        qal = []
        r = random.Random(500 + i)
        for ln in lines:
            t = int(ln.split()[1])
            if div is not None and t >= div:
                ln = f"tick {t:05d} hash {r.getrandbits(64):016x}"
            qal.append(ln)
        put(f"replays/qa/replay{i}_{nm}.qa.log", "\n".join(qal) + "\n")
        qa[f"replay{i}"] = div
    T["s6"] = qa
    put("s6_verify.txt", "".join(f"replay{i}: " + (f"first divergence at tick {qa[f'replay{i}']}" if qa[f"replay{i}"] else
                                                   f"no divergence ({t} ticks)") + "\n"
                                 for i, t in ((1, 600), (2, 800), (3, 500))), TR)

    # ---- s7: replay v2 (and the v1 ones must still play)
    sch, full = schedule_from([(1, c2a), (2, c2b)], 3)
    lines, s = run(Scenario(s2_text), sch, 500, 500)
    fin = lines[-1].split()[-1]
    put_bytes("replays/skirmish_2026-05-05.lsr2", replay_v2("skirmish.scn", s2_text, 3, 500, full, fin))
    v1 = replay_v1("skirmish.scn", s2_text, 3, 500, full, fin)
    put("replays/skirmish_2026-05-05_v1copy.lsr1", v1, CI)
    import hashlib
    T["s7"] = dict(skirmish_final=fin, skirmish_v2_sha256=hashlib.sha256(replay_v2("skirmish.scn", s2_text, 3, 500, full, fin)).hexdigest())
    sch, full = schedule_from([(1, f1), (2, f2)], 3)
    fin4 = T["s4"]["final"]
    T["s7"]["ford_v2_sha256"] = hashlib.sha256(replay_v2("ford.scn", duel_text, 3, 600, full, fin4)).hexdigest()
    # an earlier v1 replay recorded while testing delay 2
    sch, full = schedule_from([(1, f1), (2, f2)], 2)
    lines, s = run(Scenario(duel_text), sch, 600, 600)
    put("replays/ford_2026-04-03_delay2.lsr1", replay_v1("ford.scn", duel_text, 2, 600, full, lines[-1].split()[-1]))
    T["s7"]["ford_delay2_final"] = lines[-1].split()[-1]

    # ---- s8: attack-move
    am_text, amu = mk("Valley: attack-move 20 v 20", 8080, 96, 64, [(47, 0, 48, 20), (47, 44, 48, 63)], 20, [1, 2],
                      {1: (2, 10, 25, 54), 2: (70, 10, 93, 54)}, kinds=(1, 1, 1, 0))
    put("scenarios/valley.scn", am_text)
    a1 = [u[0] for u in amu if u[1] == 1]
    a2 = [u[0] for u in amu if u[1] == 2]
    am1 = "0 amove " + ",".join(map(str, a1)) + " 90 32\n"
    am2 = "0 amove " + ",".join(map(str, a2)) + " 5 32\n" + "300 amove " + ",".join(map(str, a2)) + " 48 32\n"
    put("commands/valley_p1.cmds", am1)
    put("commands/valley_p2.cmds", am2)
    lines, s = run(Scenario(am_text), schedule_from([(1, am1), (2, am2)], 0)[0], 900, 100)
    put("s8_valley_hashes.txt", "\n".join(lines) + "\n", TR)
    put("s8_valley_units.csv", units_csv(s), TR)
    T["s8"] = dict(survivors=len(s.u), max_checks=s.max_checks, total_checks=s.pair_checks)

    # ---- s9: 2,000 units
    big_units = []
    br = random.Random(2000)
    for uid in range(1, 2001):
        o = 1 if uid <= 1000 else 2
        x0, x1 = (90, 118) if o == 1 else (138, 166)
        big_units.append((uid, o, 1 if br.random() < 0.85 else 0, f"{br.randint(x0 * 4, x1 * 4) / 4:g}", f"{br.randint(40 * 4, 216 * 4) / 4:g}"))
    big_text = scenario_text("Plains: 1000 v 1000", 256, 256, 9001, [(126, 60, 129, 100), (126, 156, 129, 196)], big_units)
    put("scenarios/plains_2000.scn", big_text)
    g1 = "0 amove " + ",".join(str(u) for u in range(1, 1001)) + " 250 128\n"
    g2 = "0 amove " + ",".join(str(u) for u in range(1001, 2001)) + " 6 128\n"
    put("commands/plains_p1.cmds", g1)
    put("commands/plains_p2.cmds", g2)
    lines, s = run(Scenario(big_text), schedule_from([(1, g1), (2, g2)], 0)[0], 400, 50)
    put("s9_plains_hashes.txt", "\n".join(lines) + "\n", TR)
    T["s9"] = dict(survivors=len(s.u), ref_max_checks=s.max_checks, ref_total_checks=s.pair_checks,
                   bound_max=4 * s.max_checks, bound_total=4 * s.pair_checks)

    # ---- pause: planted in s4, removed in s10
    put("commands/ford_pause_peer1.cmds", fp)
    sch, full = schedule_from([(1, fp), (2, f2)], 3)
    lines, s = run(Scenario(duel_text), sch, 600, 100)
    put("s4_ford_pause_hashes.txt", "\n".join(lines) + "\n", TR)
    put("replays/ford_pause_2026-04-09.lsr1", replay_v1("ford.scn", duel_text, 3, 600, full, lines[-1].split()[-1]))
    put_bytes("replays/ford_pause_2026-05-06.lsr2", replay_v2("ford.scn", duel_text, 3, 600, full, lines[-1].split()[-1]), CI)
    T["s10"] = dict(pause_tick=253, pause_final=lines[-1].split()[-1])

    for name, text in NOTES.items():
        put(f"notes/{name}", text)
    put("lockstep.json", json.dumps(T, indent=1, sort_keys=True) + "\n", TR)


if __name__ == "__main__":
    main()
