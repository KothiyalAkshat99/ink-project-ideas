#!/usr/bin/env python3
"""All puzzles, games and wrong certificates. usage: make_files.py [OUTDIR]"""
import os, random, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = sys.argv[1] if len(sys.argv) > 1 else A; S, K = "samples/", "check_inputs/"
def put(n, s): p = os.path.join(OUT, n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(s)
F = dict(F=".##\n##.\n.#.", I="#####", L="####\n#...", N=".###\n##..", P="###\n##.", T="###\n.#.\n.#.", U="#.#\n###", V="#..\n#..\n###", W="#..\n##.\n.##", X=".#.\n###\n.#.", Y="####\n.#..", Z="##.\n.#.\n.##", t="###\n.#.", l="###\n#..", s="##.\n.##", i="####", o="##\n##", D="##", c="##\n#.", b="###")
def rect(r, c, holes=()): h = {tuple(map(int, x.split(","))) for x in holes}; return "\n".join("".join("." if (a, b) in h else "#" for b in range(c)) for a in range(r))
def puz(n, tiles, shape, head=""):   # tiles: "L2 D* F"
    o = f"; {head}\n" if head else ""
    for t in tiles.split(): k = t[1:].replace("*", "any").replace("!", " noflip").strip(); o += f"tile {t[0]}{' ' + k if k else ''}\n{F[t[0]]}\n\n"
    put(n, o + "shape\n" + shape + "\n")
def grown(grid, tiles, rows, cols, seed, extra=0):   # tiles laid side by side at random; their cells are the shape, so it can be covered. tiles: (drawing, how many, more words)
    import tempfile; sys.path.insert(0, os.path.join(A, "check_inputs/tools")); sys.dont_write_bytecode = True; import tcheck
    R = random.Random(seed); all_ = "\n".join("".join("#" if grid != "hex" or (r + c) % 2 == 0 else " " for c in range(cols)) for r in range(rows)); T = "".join(f"tile {n} {k} {w}\n{d}\n\n" for n, d, k, w in tiles); f = tempfile.mktemp(); open(f, "w").write(("" if grid == "square" else f"grid {grid}\n") + T + "shape\n" + all_ + "\n"); Z = tcheck.Puzzle(f); os.remove(f)
    todo = [t for t, (_, _, k, _) in enumerate(tiles) for _ in range(k)]; R.shuffle(todo); full = set()
    def close(p): return sum(abs(Z.at[a][0] - Z.at[b][0]) + abs(Z.at[a][1] - Z.at[b][1]) <= (2 if grid == "hex" else 1) for a in p for b in full)
    for t in todo:
        w = [p for p in Z.places[t] if not full & set(p)]; w = w if not full else (lambda m: [p for p in w if close(p) >= m * .6])(max(map(close, w))); full |= set(R.choice(w if full else [p for p in w if abs(Z.at[p[0]][0] - rows // 2) < 2 and abs(Z.at[p[0]][1] - cols // 2) < 3]))
    C = [Z.at[i] for i in full]; r0 = min(r for r, _ in C); c0 = min(c for _, c in C); c0 -= (r0 + c0) % 2 if grid == "triangle" else 0; h = max(r for r, _ in C) + 1 - r0; d = ["".join("#" if (r, c) in C else " " if grid == "hex" else "." for c in range(c0, max(c for _, c in C) + 1)).rstrip() for r in range(r0, r0 + h)]
    return ("" if grid == "square" else f"grid {grid}\n") + "".join(f"tile {n}{' ' + str(k + extra) if k + extra > 1 else ''}{' ' + w if w else ''}\n{x}\n\n" for n, x, k, w in tiles) + "shape\n" + "\n".join(d) + "\n"
HEX = [("p", " # #\n# #", 4, ""), ("q", "# # #", 2, ""), ("w", "# #\n #", 3, "")]; TRI = [("r", "###", 4, ""), ("z", ".##\n##.", 3, ""), ("k", "####", 2, "noflip"), ("e", "##\n#.", 2, "noflip")]
# s1
put(S + "garden.tile", "; corners and bars, for the path to the shed\ntile L 2\n#.\n##\n\ntile I 2\n###\n\nshape\n####\n####\n####\n")
puz(S + "twelve.tile", "F I L N P T U V W X Y Z", rect(6, 10), "the twelve, 6 by 10, 1907 and older"); puz(S + "stairs.tile", "s* o2", "##....\n####..\n######\n..####\n....##", "stairs to the cellar")
put(K + "solve/loose.tile", "; hangs together at corners only, here and there\n" + grown("square", [("U", F["U"], 2, ""), ("X", F["X"], 1, ""), ("a", "#.#", 2, ""), ("J", "##\n.#\n.#", 2, "noflip"), ("Q", "#..\n.#.\n..#", 1, "")], 14, 14, 5)); put(K + "solve/apart.tile", "; in two pieces\ntile a 2\n#.#\n\ntile J 2 noflip\n.#\n.#\n##\n\nshape\n####\n####\n.###\n..#.\n"); put(K + "solve/mirror.tile", "tile J noflip\n.#\n.#\n##\n\nshape\n#.\n#.\n##\n"); puz(K + "solve/many.tile", "c*", rect(10, 10, ["0,0"]), "33 corners"); puz(K + "solve/few.tile", "o3", rect(4, 4), "three are not enough")
for n, t in (("twice", "tile A\n##\n\ntile A\n#\n\nshape\n###\n"), ("nothing", "tile A\n\nshape\n##\n"), ("noshape", "; no shape\ntile A\n##\n"), ("word", "tile A\n##\n\nshape\n##\n\ncolour red\n")): put(K + f"solve/{n}.tile", t)
# s2
puz(S + "long.tile", "F I L N P T U V W X Y Z", rect(3, 20), "3 by 20"); puz(S + "domino.tile", "D*", rect(6, 6)); puz(K + "count/hole.tile", "F I L N P T U V W X Y Z", rect(8, 8, ["3,3", "3,4", "4,3", "4,4"]), "a chessboard with a hole"); puz(K + "count/turn.tile", "l4! o2", rect(4, 6), "not turned over"); puz(K + "count/mixed.tile", "l3 c4 s2", rect(6, 6, ["0,0", "5,5", "0,5", "5,0"])); puz(K + "count/none.tile", "T3", rect(3, 5))
# s3
puz(S + "small/trees.tile", "t2 i2 s", rect(4, 5), "I have tried it for an evening"); puz(S + "small/three.tile", "X4 P2", rect(5, 6)); puz(K + "small/pipes.tile", "s* i1", rect(4, 7)); puz(K + "small/odd.tile", "c* ", rect(4, 5)); puz(K + "small/fit.tile", "Y2 P2 V2", rect(5, 6)); puz(K + "small/worse.tile", "t* o1", rect(6, 6)); puz(K + "small/flip.tile", "L* c1!", rect(3, 6)); puz(K + "small/eel.tile", "N* D1", rect(4, 8)) 
# s4
put(S + "honey/flower.tile", "; a flower, more or less\n" + grown("hex", HEX, 14, 24, 3)); put(S + "honey/roof.tile", "grid triangle\ntile r any\n###\n\nshape\n..#####\n.#######\n########\n"); put(K + "honey/comb.tile", "; begins one to the right\ngrid hex\ntile c any\n# #\n #\n\ntile b 1 noflip\n# #\n   #\n    #\n\nshape\n # # # #\n# # # #\n # # # #\n# # # #\n")
put(K + "honey/gem.tile", "; triangles, turned and not turned over\n" + grown("triangle", TRI, 12, 20, 4)); put(K + "honey/more.tile", grown("hex", HEX[::-1], 14, 24, 8, 1)); put(K + "honey/round.tile", "grid hex\ntile b any\n# # #\n\nshape\n  # # #\n # # # #\n# # . # #\n # # # #\n  # # #\n"); put(K + "honey/notri.tile", "grid triangle\ntile d any\n##\n\ntile a 1\n###\n\nshape\n########\n#######.\n########\n"); put(K + "honey/off.tile", "grid hex\ntile b\n# #\n\nshape\n# # #\n # #\n##\n")
# s5: found by trying many
B = S + "book/"; puz(B + "chess.tile", "D*", rect(8, 8, ["0,0", "7,7"]), "Max Black, 1946"); puz(B + "bars.tile", "i*", rect(10, 10), "25 bars of four"); puz(B + "tees.tile", "t*", rect(10, 10)); puz(B + "corner.tile", "t* c3", rect(10, 10, ["4,0", "4,9", "5,0", "5,9"])); puz(B + "brook.tile", "l* t", rect(10, 10, ["1,4", "1,5", "8,4", "8,5", "4,1", "5,1", "4,8", "5,8"])); puz(B + "post.tile", "c* l2", rect(10, 10, ["1,2", "1,7", "2,1", "2,8", "7,1", "7,8", "8,2", "8,7"])); puz(B + "gate.tile", "t* i", rect(8, 10, ["3,1", "3,8", "4,1", "4,8"])); puz(B + "yard.tile", "Y* D3", rect(8, 10)); puz(B + "nine.tile", "t* Y3", rect(9, 9))
puz(K + "book/flipped.tile", "c*! D1", rect(7, 7, ["0,0", "6,6", "3,3"]) , "turns only"); put(K + "book/hexbars.tile", "grid hex\ntile b any\n# # #\n\ntile t 1\n# #\n #\n\nshape\n   # # # #\n  # # # # #\n # # # # # #\n# # # # # # #\n # # # # # #\n  # # # # #\n   # # # #\n")
# s6
put(S + "games/monday.txt", "take X\nright\ndown\nput\ntake I\nturn\nput\ntake V\nflip\nleft\nleft\nput\nback\nhint\nhint\ntake Z\ndrop\nback\nquit\n"); put(S + "games/path.txt", "take L\nput\ntake I\nturn\nright\nright\nright\nput\nhint\nhint\nhint\nhint\nquit\n"); puz(K + "games/court.tile", "t4 l2 o* i2", rect(6, 7, ["0,0", "0,1", "1,0", "5,6", "3,3"]), "a court with a tree"); R = random.Random(71)
def rgame(tiles, n, hint):
    o = []
    for _ in range(n):
        o.append("take " + R.choice(tiles)); o += [R.choice(["turn", "flip", "right", "right", "right", "down", "down", "left", "up"]) for _ in range(R.randint(2, 11))] + ["put"]; o += R.choice([[], ["back"], ["hint"] if hint else [], ["take " + R.choice(tiles), "put"], ["put"]])
    return "\n".join(o) + "\n"
put(K + "games/court.txt", rgame("tloi", 14, True)); put(K + "games/plain.txt", rgame("tloi", 12, False) + "lop\n"[:0]); put(K + "games/wrong.txt", "take t\nput\njump\n")
# s7
puz(S + "week.tile", "F I L N P T U V W X Y Z", rect(5, 12), "a small one, for trying it out"); puz(K + "state/hall.tile", "l4 t3 c4 i1 D1", rect(6, 8, ["0,0", "5,7", "2,3", "3,4"])); puz(K + "state/other.tile", "l4 t3 c4 i1 D2", rect(6, 8, ["0,0", "5,7", "2,3", "3,4"]))
# s8
put(K + "games/maisie.txt", "hint\nhint\ntake W\nhint\nback\nhint\nhint\n\ntake F\nturn\nput\nhint\nback\nhint\nhint\nhint\nhint\nhint\nhint\nhint\nhint\nhint\nquit\n"); put(K + "games/stuck.txt", "take t\nput\nhint\nback\nhint\ntake l\nright\nright\nright\nput\nhint\nhint\nhint\n"); put(K + "games/lay.txt", "lay L 1,1 2,1 2,2\nlay I 1,1 1,2 1,3\nlay I 3,1 3,2 3,3\ntake L\nlay L 1,2 1,3 2,3\nlay I 1,4 2,4 3,4\nlay I 1,4 2,4 3,4\nlay X 1,1\n")
# s10
puz(S + "near/tiles.tile", "l* s*", rect(5, 5), "for the bathroom"); puz(K + "near/court.tile", "t3 X2 i2", rect(5, 6)); puz(K + "near/corners.tile", "c*", rect(8, 8)); puz(K + "near/five.tile", "c*", rect(5, 5)); puz(K + "near/two.tile", "D*", rect(6, 7, ["0,0", "0,2", "1,1"])); put(K + "near/hex.tile", "grid hex\ntile b any\n# # #\n\nshape\n  # # #\n # # # #\n# # # # #\n # # # #\n  # # #\n")

