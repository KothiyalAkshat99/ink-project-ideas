"""docs/CHECK.md: what is wrong with a track. Standard library only."""
import re
import sys


def problems(text, short=False):
    """short: without `can be missed`"""
    L = [x.rstrip() for x in text.replace("\r", "").split("\n")]
    out, i = [], 0
    while i < len(L) and L[i].split("#")[0].strip() != "map":
        w = L[i].split("#")[0].split()
        if not w or w[0] == "track":
            pass
        elif w[0] == "laps":
            if len(w) != 2 or not re.fullmatch(r"[0-9]{1,6}", w[1]) or not 1 <= int(w[1]) <= 99:
                out.append(f"line {i + 1}: laps what")
        elif w[0] == "start":
            if len(w) != 2 or w[1] not in ("right", "down", "left", "up"):
                out.append(f"line {i + 1}: start what")
        else:
            out.append(f"line {i + 1}: unknown word {w[0]}")
        i += 1
    rows = [(n, x) for n, x in enumerate(L[i + 1:], i + 2) if x]
    if not rows:
        return out + ["no map"]
    W, H = max(len(x) for _, x in rows), len(rows)
    if W > 500 or H > 500:
        return out + ["too large"]
    for n, x in rows:
        b = next((k for k, c in enumerate(x) if c not in ".,#=+~?ABCD123456789"), None)
        if b is not None:
            out.append(f"line {n}: unknown sign {x[b]} at {b}")
    M = [x.ljust(W, "#") for _, x in rows]
    at = {}
    for y, r in enumerate(M):
        for x, c in enumerate(r):
            if c in "A=123456789":
                at.setdefault(c, []).append((x, y))
    if "A" not in at:
        out.append("no start A")
    if "=" not in at:
        out.append("no finish")
    last = max([int(c) for c in at if c.isdigit()] or [0])
    out += [f"gate {g} is missing" for g in range(1, last) if str(g) not in at]
    e = next(((x, y) for y in range(H) for x in range(W) if (x in (0, W - 1) or y in (0, H - 1)) and M[y][x] != "#"), None)
    if e:
        out.append(f"open at {e[0]},{e[1]}")

    def walk(S, stop=""):
        seen, Q = set(S), list(S)
        while Q:
            x, y = Q.pop()
            for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= p[0] < W and 0 <= p[1] < H and p not in seen and M[p[1]][p[0]] != "#" and M[p[1]][p[0]] not in stop:
                    seen.add(p)
                    Q.append(p)
        return seen
    if "A" not in at:
        return out
    R = walk(at["A"][-1:])
    names = [str(g) for g in range(1, last + 1)] + ["="]
    ok = {c for c in names if c in at and any(p in R for p in at[c])}
    for c in names:
        if c in at and c not in ok:
            out.append(("finish" if c == "=" else f"gate {c}") + " cannot be reached")
    if last >= 3 and not short:
        for g in range(1, last + 1):
            a, b = str(g - 1) if g > 1 else "=", str(g + 1) if g < last else "="
            if {a, b, str(g)} <= ok:
                S = walk([p for p in at[a] if p in R], "=123456789".replace(b, "").replace(a, ""))
                if any(p in S for p in at[b]):
                    out.append(f"gate {g} can be missed")
    return out


if __name__ == "__main__":
    print("\n".join(problems(open(sys.argv[1], encoding="utf-8", errors="replace").read())) or "fine")
