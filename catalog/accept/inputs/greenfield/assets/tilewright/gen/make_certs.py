#!/usr/bin/env python3
"""check_inputs/certs/: right and wrong certificates for tilecheck, and truth/counts.txt; made with check_inputs/tools/tcheck.py and not with the reference. usage: make_certs.py [OUTDIR]"""
import os, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(A, "check_inputs/tools")); sys.dont_write_bytecode = True
import tcheck as t
OUT = sys.argv[1] if len(sys.argv) > 1 else A; os.chdir(A); S, K = "samples/", "check_inputs/"
def put(n, s): p = os.path.join(OUT, n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(s)
def plain(Z, seen=False):   # the first empty cell each time (not the cleverest), with `seen` if wanted
    out, memo = [], {}; M = [[sum(1 << c for c in p) for p in q] for q in Z.places]
    def key(full, left): return min(sum(1 << g[c] for c in range(Z.n) if full >> c & 1) for g in Z.sym), left
    def go(full, left):
        if full == (1 << Z.n) - 1: raise SystemExit("can be covered")
        k = key(full, left) if seen else None
        if seen and k in memo: out.append(f"seen {memo[k]}"); return
        c = min(c for c in range(Z.n) if not full >> c & 1); out.append(f"cell {Z.at[c][0] + 1},{Z.at[c][1] + 1}"); me = len(out)
        for i, q in enumerate(M):
            for m in q:
                if m >> c & 1 and left[i] > 0 and not m & full: go(full | m, left[:i] + (left[i] - 1,) + left[i + 1:])
        if seen: memo[k] = me
    go(0, tuple(x[1] for x in Z.tiles)); return out
def paint(Z, n, m, f): d = [["."] * Z.cols for _ in range(Z.rows)]; [d[r].__setitem__(c, "0123456789abcdefghijklmnopqrstuvwxyz"[f(r, c)]) for r, c in Z.shape]; return [f"colouring {n} {m}"] + ["".join(r) for r in d]
def save(n, f, L, right):
    s = "\n".join(L) + "\n"; put(f"{K}certs/{n}.cert", s); Z = t.Puzzle(f); a, _, e = t.judge(Z, s)
    if (a is not None) != right: raise SystemExit(f"{n}: {a} {e}")
f = S + "small/three.tile"; Z = t.Puzzle(f); P = ["no"] + plain(Z); save("three", f, P, True); save("three-short", f, P[:-1], False); save("three-long", f, P + [P[-1]], False); i = len(P) // 2; save("three-skip", f, P[:i] + P[i + 1:], False); j = next(i for i in range(3, len(P)) if P[i] != P[i - 1]); save("three-cell", f, P[:j] + [P[j - 1]] + P[j + 1:], False)
f = K + "small/odd.tile"; P = ["no"] + plain(t.Puzzle(f)); save("odd", f, P, True); save("odd-believe", f, ["no"], False); save("odd-outside", f, ["no", "cell 9,9"] + P[2:], False); f = S + "honey/roof.tile"; save("roof", f, ["no"] + plain(t.Puzzle(f)), True); f = K + "honey/comb.tile"; save("comb", f, ["no"] + plain(t.Puzzle(f)), True)
f = S + "garden.tile"; Y = ["yes", "I 1,1 1,2 1,3", "I 1,4 2,4 3,4", "L 2,1 3,1 3,2", "L 2,2 2,3 3,3"]; save("garden", f, Y, True); save("garden-no", f, ["no", "cell 1,1"], False); save("garden-twice", f, Y + [Y[1]], False); save("garden-hole", f, Y[:-1], False); save("garden-over", f, Y[:4] + ["L 1,2 2,2 2,3"], False); save("garden-three", f, ["yes", "I 1,1 1,2 1,3", "I 2,1 2,2 2,3", "I 3,1 3,2 3,3", "I 1,4 2,4 3,4"], False); save("garden-form", f, Y[:3] + ["L 2,1 2,2 3,3", "L 3,1 3,2 2,3"], False); save("mirror", K + "solve/mirror.tile", ["yes", "J 1,1 2,1 3,1 3,2"], False)
# colour and seen
f = S + "book/chess.tile"; Z = t.Puzzle(f); C = paint(Z, "A", 2, lambda r, c: (r + c) % 2); C3 = paint(Z, "A", 7, lambda r, c: (r + c) % 2); save("chess", f, ["no"] + C3 + ["colour A"], True); save("chess-two", f, ["no"] + C + ["colour A"], True); save("chess-none", f, ["no", "colour A"], False); save("chess-gap", f, ["no"] + [C3[0], "." + C3[1][1:-1] + "."] + C3[2:] + ["colour A"], False); save("chess-rows", f, ["no"] + paint(Z, "r", 35, lambda r, c: r) + ["colour r"], False)
f = S + "book/bars.tile"; Z = t.Puzzle(f); D = paint(Z, "Q", 4, lambda r, c: (r + c) % 4); save("bars", f, ["no"] + paint(Z, "Q", 4, lambda r, c: (r + c) % 4) + ["colour Q"], t.judge(Z, "\n".join(["no"] + D + ["colour Q"]) + "\n")[0] is not None); save("bars-one", f, ["no"] + paint(Z, "q", 1000, lambda r, c: (r + c) % 4 == 1) + ["colour q"], True)
f = K + "small/worse.tile"; Z = t.Puzzle(f); W = ["no"] + plain(Z, True); save("worse", f, W, True); i = next(i for i, l in enumerate(W) if l.startswith("seen")); save("worse-self", f, W[:i] + [f"seen {i}"], False); save("worse-above", f, W[:i] + ["seen 1"] + W[i + 1:], False); save("worse-later", f, W[:i] + [f"seen {i + 2}"] + W[i + 1:], False); k = int(W[i].split()[1]); w = [W[:i] + [f"seen {q}"] + W[i + 1:] for q in range(2, i) if q != k]; w = [x for x in w if t.judge(Z, "\n".join(x) + "\n")[0] is None]; save("worse-other", f, w[-1], False)
f = K + "small/flip.tile"; Z = t.Puzzle(f); G = Z.sym; Z.sym = sorted({tuple(Z.cells[y] for y in g) for g in Z.moves(sorted(Z.shape), True, True)}); W = ["no"] + plain(Z, True); Z.sym = G; save("flip-over", f, W, False); save("flip", f, ["no"] + plain(Z, True), True)
# how many: every situation once, kept in a table
def many(f):
    Z = t.Puzzle(f); M = [[sum(1 << c for c in p) for p in q] for q in Z.places]; on = [[(i, m) for i, q in enumerate(M) for m in q if m >> c & 1] for c in range(Z.n)]; memo = {}; FULL = (1 << Z.n) - 1
    def go(full, left):
        if full == FULL: return 1
        k = full, left
        if k not in memo: c = (~full & full + 1).bit_length() - 1; memo[k] = sum(go(full | m, left[:i] + (left[i] - 1,) + left[i + 1:]) for i, m in on[c] if left[i] > 0 and not m & full)
        return memo[k]
    return go(0, tuple(min(x[1], 99) for x in Z.tiles))
put("truth/counts.txt", "".join(f"{n} {many(f)}\n" for n, f in (("garden", S + "garden.tile"), ("domino", S + "domino.tile"), ("turn", K + "count/turn.tile"), ("mixed", K + "count/mixed.tile"), ("flower", S + "honey/flower.tile"), ("gem", K + "honey/gem.tile"), ("hall", K + "state/hall.tile"))))
for n, a, b in (("twelve", 9356, 2339), ("long", 8, 2), ("week", 4040, 1010), ("hole", 520, 65)): put(f"truth/count_{n}.txt", f"{a} coverings\n{b} different\n")   # published, Haselgrove 1960 and others
