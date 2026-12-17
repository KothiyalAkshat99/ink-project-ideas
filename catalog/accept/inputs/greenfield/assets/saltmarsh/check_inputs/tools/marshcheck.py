"""Is a generated marsh playable? docs/NEW.md, standard library only.
  marshcheck.py FILE...      one line per file: `ok` or what is wrong, then `marshes=N good=G different=D`"""
import hashlib
import sys

TIDE = [2, 1, 1, 1, 2, 2, 3, 3, 4, 5, 6, 7, 7, 8, 8, 8, 7, 7, 6, 5, 4, 4, 3, 2]
DIRS = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]


def level(t):
    return TIDE[(t % 149) * 24 // 149]


def read(txt):
    L = txt.split("\n")
    w, h = map(int, L[1].split()[1:])
    T = L[2:2 + h]
    Z = L[3 + h:3 + 2 * h]
    if len(T) != h or len(Z) != h or any(len(r) != w for r in T) or any(len(r) != w or not r.isdigit() for r in Z) or L[2 + h] != "heights":
        raise ValueError("the size of the map is not what it says")
    return w, h, T, [[int(c) for c in r] for r in Z]


def faults(txt):
    try:
        w, h, T, Z = read(txt)
    except (ValueError, IndexError) as x:
        return [f"cannot read it: {x}"]
    out = []
    flat = "".join(T)
    if flat.count("@") != 1 or flat.count("H") != 1:
        return ["needs one @ and one H"]
    if set(flat) - set('.,":#=H@'):
        return ["unknown squares"]
    find = lambda c: next((x, y) for y in range(h) for x in range(w) if T[y][x] == c)
    S, H = find("@"), find("H")

    def near(p):
        for dx, dy in DIRS:
            x, y = p[0] + dx, p[1] + dy
            if 0 <= x < w and 0 <= y < h and T[y][x] != "#":
                yield x, y

    def depth(p, lv):
        return 0 if T[p[1]][p[0]] in "=H" else max(0, lv - Z[p[1]][p[0]])

    def reach(a, ok):
        seen, q = {a}, [a]
        for p in q:
            for n in near(p):
                if n not in seen and ok(n):
                    seen.add(n)
                    q.append(n)
        return seen
    if H not in reach(S, lambda p: depth(p, 8) == 0) or depth(S, 8):
        out.append("at high tide you cannot walk home dry from the start")
    beds = [p for p in reach(S, lambda p: depth(p, 1) == 0) if T[p[1]][p[0]] == ":"]
    if len(beds) < 30:
        out.append(f"only {len(beds)} beds can be reached dry at low tide")
    sea = [(x, h - 1) for x in range(w) if Z[h - 1][x] == 0 and T[h - 1][x] in '.,":']
    if not any(len([p for p in reach(s, lambda p: depth(p, 1) >= 1)]) >= h for s in sea[:1] + sea[-1:]):
        out.append("no water left at low tide for the fish")
    # leave home at turn 0, never deeper than 2, dig ten, be back within one tide
    now, done = {H}, False
    level_t = [level(t) for t in range(0, 150)]
    fwd = [None] * 150
    fwd[0] = now
    for t in range(1, 150):
        cur = fwd[t - 1]
        nxt = set(cur)
        for p in cur:
            nxt.update(near(p))
        fwd[t] = {p for p in nxt if depth(p, level_t[t]) <= 2}
    back = [None] * 150
    back[149] = {H}
    for t in range(148, -1, -1):
        cur = back[t + 1]
        nxt = set(cur)
        for p in cur:
            nxt.update(near(p))
        back[t] = {p for p in nxt if depth(p, level_t[t]) <= 2}
    ok = 0
    for x in range(w):
        for y in range(h):
            if T[y][x] == ":":
                # two beds of five: ten turns standing or stepping within a dry pair
                t1 = next((t for t in range(150) if (x, y) in fwd[t] and depth((x, y), level_t[t]) == 0), None)
                if t1 is None or t1 + 10 > 149:
                    continue
                if not any(T[b][a] == ":" for a, b in near((x, y))):
                    continue
                if all(depth((x, y), level_t[t]) == 0 for t in range(t1, t1 + 10)) and (x, y) in back[t1 + 10]:
                    ok += 1
    if not ok:
        out.append("nobody can bring ten cockles home in one tide")
    return out


if __name__ == "__main__":
    good, seen = 0, set()
    for f in sys.argv[1:]:
        t = open(f, encoding="utf-8").read()
        x = faults(t)
        good += not x
        seen.add(hashlib.sha256(t.split("\n", 1)[1].encode()).hexdigest())
        if x:
            print(f.rsplit("/", 1)[-1] + ": " + "; ".join(x))
    print(f"marshes={len(sys.argv) - 1} good={good} different={len(seen)}")
