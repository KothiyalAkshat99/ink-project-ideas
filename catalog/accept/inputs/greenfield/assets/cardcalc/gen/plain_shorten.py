"""A second `kidlat shorten`, written from docs/short/SHORT.md alone, to see whether the limits are fair: what one would write first.
python3 -I gen/plain_shorten.py OLD.prog NEW.prog [small|tails|all]     shares no code with k61.cpp.
small: only looks at neighbours (labels nobody wants, steps nobody reaches, jumps to the next step, jumps to jumps). tails (default): and equal endings once.
all: and equal pieces as a subroutine, the longest first. It does one thing at a time until nothing helps; it never goes back on a choice."""
import sys
ASK = {"X=0?", "X<0?", "X=Y?", "X<Y?", "DSZ"}; NUMBER = set("0123456789.") | {"CHS", "EEX"}; JUMP = ("GTO", "GSB", "LBL")
def read(f):
    p = [l.split("#")[0].split()[1:] for l in open(f) if l.split("#")[0].strip()]; p = [(w[0], w[1] if len(w) > 1 else None) for w in p]; new = {}; o = []; n = len(p)
    for i, (k, a) in enumerate(p):           # each label gets a name of its own; a jump takes the first one downwards, round the end
        if k in JUMP:
            at = i if k == "LBL" else next((j % n for j in range(i + 1, i + 1 + n) if p[j % n] == ("LBL", a)), None)
            if at is None: raise SystemExit("a label that is not there: left alone")
            a = a if a.isalpha() and at == next(j for j in range(n) if p[j] == ("LBL", a)) else "n%d" % at
        o.append((k, a))
    return o
def free(p, i): return i == 0 or p[i - 1][0] not in ASK                    # no question just before it
def glued(p, i, j): return i > 0 and j < len(p) and p[i - 1][0] in NUMBER and (p[j][0] in NUMBER or p[j][0] == "RS")     # would p[i-1] go on as a number at p[j]?
def neighbours(p):
    """one small improvement, or None"""
    at = {a: i for i, (k, a) in enumerate(p) if k == "LBL"}; wanted = {a for k, a in p if k in ("GTO", "GSB")}; n = len(p)
    seen = set(); go = [0] + [i for a, i in at.items() if len(a) == 1]
    while go:
        i = go.pop()
        if i >= n or i in seen: continue
        seen.add(i); k, a = p[i]
        if k in ("GTO", "GSB"): go.append(at[a])
        if k in ASK: go.append(i + 2)
        if k not in ("GTO", "RTN"): go.append(i + 1)
    for i, (k, a) in enumerate(p):
        if i not in seen and free(p, i): return p[:i] + p[i + 1:]
        if not free(p, i):
            if k == "GTO" and p[min(at[a] + 1, n - 1)][0] in ("RTN",) : return p[:i] + [("RTN", None)] + p[i + 1:]
            continue
        if k == "LBL" and len(a) > 1 and a not in wanted and not glued(p, i, i + 1): return p[:i] + p[i + 1:]
        if k == "LBL" and i + 1 < n and p[i + 1][0] == "LBL" and len(a) > 1: return [(x, p[i + 1][1]) if (x, y) in (("GTO", a), ("GSB", a)) else (x, y) for x, y in p[:i] + p[i + 1:]]
        if k == "GTO":
            t = at[a]; nxt = p[t + 1] if t + 1 < n else ("RTN", None)
            if t == i + 1 and not glued(p, i, i + 2) : return p[:i] + p[i + 1:]
            if nxt[0] == "RTN" or nxt[0] == "GTO" and nxt[1] != a: return p[:i] + [nxt] + p[i + 1:]
        if k == "GSB" and i + 1 < n and p[i + 1][0] == "RTN" and flat(p, at): return p[:i] + [("GTO", a)] + p[i + 1:]
    return None
def flat(p, at):
    """are there never more than three calls inside one another?"""
    def deep(i, seen, d):
        if d > 3: return False
        go = [i]; seen = set()
        while go:
            i = go.pop()
            if i >= len(p) or i in seen: continue
            seen.add(i); k, a = p[i]
            if k == "GSB" and not deep(at[a], seen, d + 1): return False
            if k == "GTO": go.append(at[a]); continue
            if k in ASK: go.append(i + 2)
            if k != "RTN": go.append(i + 1)
        return True
    return all(deep(i, set(), 0) for a, i in at.items() if len(a) == 1) and deep(0, set(), 0)
def label(p, i):
    """a label before step i: the program with it, its name, where the step is now, what it cost"""
    if i and p[i - 1][0] == "LBL": return p, p[i - 1][1], i, 0
    name = "n%d" % (1000 + sum(len(a or "") for _, a in p) + len(p) * 7 + i)
    while any(a == name for _, a in p): name += "x"
    return p[:i] + [("LBL", name)] + p[i:], name, i + 1, 1
def labels(p): return len({a for k, a in p if k == "LBL" and len(a) > 1})
def tails(p):
    best = (0, None); ends = [i for i, (k, _) in enumerate(p) if k in ("RTN", "GTO") and free(p, i)]
    for x in ends:
        for y in ends:
            if x == y or p[x] != p[y]: continue
            n = 1
            while x - n >= 0 and y - n >= 0 and p[x - n] == p[y - n] and p[x - n][0] != "LBL" and abs(x - y) > n: n += 1
            while n > 1 and not (free(p, x - n + 1) and free(p, y - n + 1) and not glued(p, x - n + 1, x - n + 1) and not glued(p, y - n + 1, y - n + 1)): n -= 1
            if n < 2: continue
            q, name, _, cost = label(p, y - n + 1); s = x - n + 1; s += cost if y < x else 0; e = x + (cost if y < x else 0)
            if labels(q) <= 10 and n - 1 - cost > best[0]: best = (n - 1 - cost, q[:s] + [("GTO", name)] + q[e + 1:])
    return best[1]
def pieces(p):
    for n in range(len(p) // 2, 2, -1):
        seen = {}
        for i in range(len(p) - n + 1):
            s = p[i:i + n]
            if any(k in ("LBL", "RTN", "RS", "GTO", "GSB") for k, _ in s) or s[-1][0] in ASK or s[-1][0] in NUMBER or not free(p, i) or glued(p, i, i): continue
            v = seen.setdefault(tuple(s), [])
            if not v or i >= v[-1] + n: v.append(i)
        for s, v in seen.items():
            if len(v) * (n - 1) - n - 2 <= 0: continue
            q = p[:]
            for i in reversed(v): q[i:i + n] = [("GSB", "new%d" % len(p))]
            q += [("LBL", "new%d" % len(p))] + list(s) + [("RTN", None)]
            if labels(q) <= 10 and q[len(q) - n - 3][0] in ("RTN", "GTO") and flat(q, {a: i for i, (k, a) in enumerate(q) if k == "LBL"}): return q
    return None
def shorten(p, how):
    while True:
        q = neighbours(p)
        if q is None and how != "small": q = tails(p)
        if q is None and how == "all": q = pieces(p)
        if q is None: return p
        p = q
if __name__ == "__main__":
    old = read(sys.argv[1]); p = shorten(old, (sys.argv + ["tails"])[3]); names = {}
    for k, a in p:
        if k == "LBL" and len(a) > 1: names[a] = str(len(names))
    with open(sys.argv[2], "w") as f:
        for i, (k, a) in enumerate(p): f.write("%03d %s%s\n" % (i, k, "" if a is None else " " + (names.get(a, a) if k in JUMP else a)))
    print("%d steps, now %d" % (len(old), len(p)))
