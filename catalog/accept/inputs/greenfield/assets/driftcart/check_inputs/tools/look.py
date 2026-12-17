"""Compares what a screen or a list says, where decimals may differ a little. Standard library only.
  look.py view TRACK SCREEN                 is the window the part of the track around the place in the last line: `window=ok`
  look.py screen|times TOL GOT WANT [WANT...]   like one of the wanted ones: `near=yes`"""
import re
import sys


def rd(p):
    return open(p, encoding="utf-8", errors="replace").read()


def view(track, out):
    L = rd(track).replace("\r", "").split("\n")
    M = [x for x in L[L.index("map") + 1:] if x.strip()]
    W = max(map(len, M))
    at = lambda x, y: M[y].ljust(W, "#")[x] if 0 <= y < len(M) and 0 <= x < W else "#"
    S = rd(out).rstrip("\n").split("\n")
    m = re.search(r"at (-?\d+\.\d+),(-?\d+\.\d+)$", S[-1].rstrip())
    if len(S) != 20 or not m:
        return f"window=wrong: {len(S)} lines"
    cx, cy = int(float(m[1])), int(float(m[2]))
    for j in range(19):
        r = S[j].ljust(61)
        for i in range(61):
            w = at(cx - 30 + i, cy - 9 + j)
            w = "." if w in "ABCD" else w
            if (i, j) == (30, 9):
                if r[i] not in ">\\v/<^":
                    return f"window=wrong: no kart in the middle but {r[i]!r}"
            elif r[i] != w:
                return f"window=wrong: {r[i]!r} at column {i + 1} of line {j + 1}, the track has {w!r}"
    return "window=ok"


def sec(t):
    m, s = t.split(":")
    return int(m) * 60 + float(s)


def near(kind, tol, got, wants):
    """screen: last line of a screen, place at most TOL tiles away, speed at most 20 km/h. times: a list of times, TOL seconds"""
    line = re.compile(r"^(lap \d+/\d+ \| gate [\d=]+) \| (-?\d+) km/h \| (\d+:\d\d\.\d\d) \| at (-?\d+\.\d\d),(-?\d+\.\d\d)$")
    g, why = [x.rstrip() for x in rd(got).rstrip().split("\n")], ""
    for w in wants:
        E = [x.rstrip() for x in rd(w).rstrip().split("\n")]
        G, bad = g, None
        if kind == "screen":
            G, E = g[-1:], E[-1:]
            a, b = line.match(G[0]), line.match(E[0])
            if not a or a[1] != b[1] or abs(int(a[2]) - int(b[2])) > 20 or abs(sec(a[3]) - sec(b[3])) > .11 or max(abs(float(a[k]) - float(b[k])) for k in (4, 5)) > tol:
                bad = 0
        else:
            t = r"\d+:\d\d\.\d\d|\(\d+\)|[-+]\d+\.\d\d"
            if len(G) != len(E):
                why = why or f"{len(G)} lines, not {len(E)}"
                continue
            for k, (x, y) in enumerate(zip(G, E)):
                val = lambda q: [int(v[1:-1]) / 60 if v[0] == "(" else sec(v) if ":" in v else float(v) for v in re.findall(t, q)]
                a, b = val(x), val(y)
                if re.sub(t, "T", x) != re.sub(t, "T", y) or any(abs(p - q) > tol for p, q in zip(a, b)):
                    bad = k
                    break
        if bad is None:
            return "near=yes"
        why = why or f"{G[bad]!r} is not about {E[bad]!r}"
    return "near=no: " + why


if __name__ == "__main__":
    a = sys.argv[1:]
    print(view(a[1], a[2]) if a[0] == "view" else near(a[0], float(a[1]), a[2], a[3:]))
