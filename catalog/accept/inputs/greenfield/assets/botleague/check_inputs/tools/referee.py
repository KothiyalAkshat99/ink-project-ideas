#!/usr/bin/env python3
"""Independent referee: replays game files by the rules in docs/SIGA.md and docs/ARBAA.md, written apart from the reference league.
  referee.py games SEASON            every game file legal, its result right, results.csv says the same, nothing missing
  referee.py game FILE               one game file
  referee.py digest SEASON           one line per game file: name, turns, crc; then the crc of results.csv
  referee.py same SEASON SEASON      same results.csv and the same game files, byte for byte
  referee.py folders A B             two folders hold the same files with the same bytes
  referee.py leftovers MARK CMD...   run CMD, then look for processes whose command line holds MARK (and stop them)"""
import binascii, os, signal, subprocess, sys, time
def rd(p): return open(p, encoding="utf-8").read()
def siga(turns):
    g = [[None] * 7 for _ in range(7)]   # with a rim
    for i in range(7):
        for j in range(7):
            if i in (0, 6) or j in (0, 6): g[i][j] = "#"
    at = lambda s: ("abcde".index(s[0]) + 1, int(s[1]))
    n = [0, 0]; silent = 0; moved = 0
    for k, t in enumerate(turns):
        me = k % 2; w = t.split(" ")
        if k < 12:
            if w[0] != "put" or len(w) != 3: return f"turn {k + 1}: expected put"
            for s in w[1:]:
                x, y = at(s)
                if (x, y) == (3, 3) or g[x][y] is not None: return f"turn {k + 1}: {s} is not free"
                g[x][y] = me; n[me] += 1
            continue
        if silent == 2 or moved == 120 or min(n) < 2: return f"turn {k + 1}: the game was over"
        moved += 1
        if t == "pass":
            for x in range(1, 6):
                for y in range(1, 6):
                    if g[x][y] == me and None in (g[x + 1][y], g[x - 1][y], g[x][y + 1], g[x][y - 1]): return f"turn {k + 1}: passed but could move"
            silent += 1; continue
        silent = 0; (a, b), (c, d) = at(w[1]), at(w[2])
        if w[0] != "move" or g[a][b] != me or g[c][d] is not None or abs(a - c) + abs(b - d) != 1: return f"turn {k + 1}: illegal move"
        g[a][b] = None; g[c][d] = me; took = []
        for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            x, y = c + dx, d + dy
            if g[x][y] == 1 - me and (x, y) != (3, 3) and g[x + dx][y + dy] == me: took.append("abcde"[x - 1] + str(y))
        for s in took: x, y = at(s); g[x][y] = None; n[1 - me] -= 1
        if (w[3:4] == ["takes"]) != bool(took) or sorted(took) != w[4:]: return f"turn {k + 1}: takes {sorted(took)}, the file says {w[4:]}"
    return n, len(turns) >= 12 and (silent == 2 or moved == 120 or min(n) < 2)
def arbaa(turns):
    c = {}; won = None
    for k, t in enumerate(turns):
        if won is not None: return f"turn {k + 1}: the game was over"
        x = int(t.split()[1]); y = sum((x, j) in c for j in range(6))
        if not 1 <= x <= 7 or y > 5: return f"turn {k + 1}: column full"
        c[x, y] = k % 2
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            for s in range(4):
                if all(c.get((x + (i - s) * dx, y + (i - s) * dy)) == k % 2 for i in range(4)): won = k % 2
    return ([4, 0] if won == 0 else [0, 4] if won == 1 else [0, 0]), won is not None or len(turns) == 42
def game(p):
    L = rd(p).split("\n")
    if L[-1] != "" or [l.split(" ")[0] for l in L[:4]] != ["game", "first", "second", "seed"]: return "head of the file is not as in docs/RECORD.md"
    T = L[4:-2]; R = L[-2].split(" "); kind = L[0].split()[1]
    if [t.split(" ", 1)[0] for t in T] != [str(i) for i in range(1, len(T) + 1)]: return "turns are not numbered 1, 2, 3"
    r = {"siga": siga, "arbaa": arbaa}[kind]([t.split(" ", 1)[1] for t in T])
    if isinstance(r, str): return r
    n, over = r; why = R[2]; zero = kind == "arbaa" and why not in ("four", "full")
    if R[0] != "result" or len(R) != 5: return "no result line"
    if [int(R[3]), int(R[4])] != ([0, 0] if zero else n): return f"stones at the end are {n}, the file says {R[3:]}"
    if why in ("stones", "four", "full"):
        if not over: return "the game was not over"
        w = "1-0" if n[0] > n[1] else "0-1" if n[1] > n[0] else "1/2-1/2"
    elif why in ("illegal", "silent", "died", "noise"):
        if over: return "the game was over, and yet somebody lost by " + why
        w = "0-1" if len(T) % 2 == 0 else "1-0"
        if not T and R[1] in ("0-1", "1-0"): w = R[1]
    else: return f"unknown reason {why}"
    return None if R[1] == w else f"result should be {w}"
def season(d):
    rows = [l.split(",") for l in rd(d + "/results.csv").split("\n")[1:] if l]; names = sorted(os.listdir(d + "/games")); want = sorted(f"{r[0]}-{r[1]}-{r[2]}.txt" for r in rows)
    if names != want: return f"results.csv has {len(want)} games, the folder games has {len(names)} files"
    B = [b for b in {r[1] for r in rows} | {r[2] for r in rows}]
    if len(rows) != len(B) * (len(B) - 1) or len({(r[1], r[2]) for r in rows}) != len(rows): return "not everybody went first against everybody"
    for r in rows:
        p = f"{d}/games/{r[0]}-{r[1]}-{r[2]}.txt"; e = game(p)
        if e: return f"{os.path.basename(p)}: {e}"
        L = rd(p).split("\n"); q = L[-2].split(" ")
        if r[3:7] != q[1:] or int(r[7]) != len(L) - 6: return f"{os.path.basename(p)}: results.csv says {r[3:]}, the game {q[1:]} after {len(L) - 6} turns"
    return f"all {len(rows)} games right"
def tree(d): return {os.path.relpath(os.path.join(a, f), d): open(os.path.join(a, f), "rb").read() for a, _, fs in os.walk(d) for f in fs}
def main(a):
    if a[0] == "games": return season(a[1])
    if a[0] == "game": return game(a[1]) or "a right game"
    if a[0] == "digest": return "".join(f"{n} {rd(f'{a[1]}/games/{n}').count(chr(10)) - 5} {binascii.crc32(open(f'{a[1]}/games/{n}', 'rb').read()):08x}\n" for n in sorted(os.listdir(a[1] + "/games"))) + f"results.csv {binascii.crc32(open(a[1] + '/results.csv', 'rb').read()):08x}"
    if a[0] in ("same", "folders"):
        x, y = tree(a[1]), tree(a[2])
        if a[0] == "same": x, y = ({k: v for k, v in z.items() if k == "results.csv" or k.startswith("games/")} for z in (x, y))
        d = sorted(k for k in set(x) | set(y) if x.get(k) != y.get(k)); return "the same" if not d and x else f"{len(d)} files differ, first {d[0] if d else 'nothing there'}"
    if a[0] == "leftovers":
        r = subprocess.run(a[2:], capture_output=True, text=True); time.sleep(1.5); left = []
        for p in filter(str.isdigit, os.listdir("/proc")):
            try:
                if int(p) != os.getpid() and a[1].encode() in open(f"/proc/{p}/cmdline", "rb").read(): left.append(int(p))
            except OSError: pass
        for p in left:
            try: os.kill(p, signal.SIGKILL)
            except OSError: pass
        return ("nothing left behind" if not left else f"{len(left)} processes still running") + ("" if r.returncode == 0 else f", and the league ended with {r.returncode}: {r.stderr[:300]}")
try: print(main(sys.argv[1:]))
except (OSError, ValueError, IndexError, KeyError) as e: print(f"cannot read it: {type(e).__name__} {e}")
