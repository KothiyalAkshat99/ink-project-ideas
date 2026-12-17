#!/usr/bin/env python3
"""All constructions of samples/ and check_inputs/. usage: make_files.py [OUTDIR]"""
import os, random, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def put(p, s): p = os.path.join(OUT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(s.strip("\n") + "\n")
S, K = "samples/", "check_inputs/"
# ---- s1
put(S + "first.ruler", """
# the very first one in the book, for the first class in March
A = point 0 0
B = point 4 0
c = circle A B      # centre A, through B
d = circle B A
C = meet c d left
D = meet c d right
ask equal A C B C
ask equal A C   A B
say C
say D
say C D
""")
put(S + "flag.ruler", """
# the diagonal of our flag, and the dragon's side of it
P = point 0 0
Q = point 9 0
R = point 9 6
T = point 0 6
diag = line P R
other = line T Q
M = meet diag other
round = circle M P
up = line Q R
E = meet up round first
F = meet up round second
ask same E Q
ask same F R
ask on T round
ask right P T R
ask parallel up diag
say M
say M P
""")
put(K + "run/kite.ruler", """
A = point -3 1/2
B = point 5 -7/2
X = point 1 6
c = circle A X
d = circle B X
Y = meet c d right
Y' = meet c d left
g = line X Y
h = line A B
M = meet g h
say X Y
say Y
say Y'
ask same X Y'
ask same X Y
ask right A M X
ask on M g
ask on B c
ask equal X M M Y
""")
put(K + "run/order.ruler", """
# first and second depend on the direction of the line, left and right on the order of the circles
A = point 1 2
B = point 4 3
g = line A B
g' = line B A
k = circle A A B
P = meet g k first
P' = meet g' k first
Q = meet g k second
m = circle B A B
U = meet k m left
V = meet m k left
W = meet m k right
say P
say P'
say Q
say U
say V
ask same U W
ask same U V
ask same P' Q
ask parallel g g'
t = line U V
ask parallel t g
""")
put(K + "run/fractions.ruler", """
A = point 1/3 2/7
B = point -5/9 0
C = point 100 -1/1000
g = line A B
h = line B C
D = meet g h
c = circle D A C
E = meet h c second
say D
say E
say A C
say D E
ask same D B
ask equal D E A C
""")
# ---- s2
BASIC = """
# my own tools, grown over the years. TL
tool middle A B -> M
  c = circle A B
  d = circle B A
  P = meet c d left
  Q = meet c d right
  g = line P Q
  h = line A B
  M = meet g h
end

tool upright g P -> t      # at a right angle to g, through a point P that is on it. A is any other point
  # g is a line, so it runs somewhere; two points of it are found with a circle of radius one hand
  O = meet g g0 
end
"""
BASIC = """
# my own tools, grown over the years. TL
tool middle A B -> M
  c = circle A B
  d = circle B A
  P = meet c d left
  Q = meet c d right
  g = line P Q
  h = line A B
  M = meet g h
end

tool upright A B -> t      # at a right angle to AB, through B
  g = line A B
  c = circle B A
  A' = meet g c second
  d = circle A A'
  e = circle A' A
  P = meet d e left
  Q = meet d e right
  t = line P Q
end

tool beside A B P -> h     # through P, beside the line AB, never meeting it
  M = middle B P
  a = line A M
  c = circle M A
  Q = meet a c second
  h = line P Q
end

tool halves A O B -> w     # cuts the angle at O in two
  g = line O B
  c = circle O A
  B' = meet g c second
  d = circle A B'
  e = circle B' A
  W = meet d e left
  V = meet d e right
  w = line V W
end
"""
NUMBERS = """
# calculating as Descartes does it: O and U are 0 and 1 on a line, X and Y are numbers on it
use basic.ruler
tool sum O U X Y -> Z
  g = line O U
  c = circle X O Y
  Z = meet g c second
end
tool less O U X Y -> Z
  g = line O U
  c = circle X O Y
  Z = meet g c first
end
tool root O U X -> Z       # the square root of X
  g = line O U
  k = circle O U
  W = meet g k first
  m = middle W X
  h = circle m X
  t = upright U O
  H = meet t h first
  r = circle O H
  Z = meet g r second
end
"""
put(S + "basic.ruler", BASIC); put(S + "numbers.ruler", NUMBERS); put(K + "tools/basic.ruler", BASIC); put(K + "tools/numbers.ruler", NUMBERS)
put(S + "lesson.ruler", """
use basic.ruler
A = point 0 0
B = point 8 0
C = point 2 6
P = middle A B
Q = middle B C
R = middle C A
a = line A Q
b = line B R
c = line C P
S = meet a b
T = meet b c
ask same S T          # every year somebody says "nearly"
say S
t = upright A B
X = meet t c
say X
""")
put(K + "run/inside.ruler", """
# a tool in a tool, with the same names inside and outside, from a file in another folder
use ../tools/basic.ruler
use ../tools/basic.ruler
tool thirds A B -> P Q
  t = upright A B
  c = circle B A
  K1 = meet t c first
  L = middle B K1
  h = circle K1 B K1
  M = meet t h second
  g = line A B
  x = line A K1
  N = middle A B
  P = meet g y
end
tool thirds A B -> P Q
  c = circle A B
  d = circle B A
  C = meet c d left
  D = meet c d right
  N = middle A B
  g = line A B
  M = middle B C
  E = middle A D
  x = line D M
  y = line C E
  P = meet g y
  Q = meet g x
end
c = point -1 0
d = point 8 3
P Q = thirds c d
M = middle P Q
N = middle c d
say P
say Q
ask same M N
ask equal c P P Q
ask equal P Q Q d
h = line c d
ask on Q h
""".replace("""tool thirds A B -> P Q
  t = upright A B
  c = circle B A
  K1 = meet t c first
  L = middle B K1
  h = circle K1 B K1
  M = meet t h second
  g = line A B
  x = line A K1
  N = middle A B
  P = meet g y
end
""", ""))
put(K + "run/beside.ruler", """
use ../tools/basic.ruler
A = point 1 1
B = point 6 2
P = point 3 5
h = beside A B P
g = line A B
ask parallel g h
ask on P h
O = point 0 0
X = point 5 0
Y = point 3 4
w = halves X O Y
k = circle O X
Z = meet w k first
say Z
ask equal X Z Z Y
t = upright A B
u = upright B A
ask parallel t u
ask parallel t g
""")
# ---- s3
put(S + "exact/dorji.ruler", """
# Dorji's nine equal corners: he tried lengths until it closed. On the board it does
O = point 0 0
A = point 10 0
X = point 342020143/50000000 0
k = circle O A
""" + "".join(f"c{i} = circle {'A' if i == 1 else 'P' + str(i - 1)} O X\nP{i} = meet k c{i} left\n" for i in range(1, 10)) + """say A
say P9
ask same P9 A
ask equal P9 A O A
ask equal A P1 P8 P9
""")
put(S + "exact/two-roads.ruler", """
# the same point on two roads: the root of 5 + 2 root 6, and root 2 + root 3
use ../numbers.ruler
O = point 0 0
U = point 1 0
P2 = point 2 0
P3 = point 3 0
P5 = point 5 0
P6 = point 6 0
r2 = root O U P2
r3 = root O U P3
a = sum O U r2 r3
r6 = root O U P6
s = sum O U r6 r6
v = sum O U P5 s
b = root O U v
ask same a b
say exact a
z = less O U b a
say exact z
say a
""")
def number(p, body, name="../tools/numbers.ruler"): put(p, f"use {name}\nO = point 0 0\nU = point 1 0\n" + body)
number(K + "exact/shanks.ruler", """
# root 5 + root(22 + 2 root 5)   and   root(11 + 2 root 29) + root(16 - 2 root 29 + 2 root(55 - 10 root 29))
P5 = point 5 0
P22 = point 22 0
P29 = point 29 0
P11 = point 11 0
P16 = point 16 0
P55 = point 55 0
a = root O U P5
a2 = sum O U a a
b = sum O U P22 a2
b' = root O U b
left = sum O U a b'
c = root O U P29
c2 = sum O U c c
d = sum O U P11 c2
d' = root O U d
c4 = sum O U c2 c2
c8 = sum O U c4 c4
c10 = sum O U c8 c2
e = less O U P55 c10
e' = root O U e
e2 = sum O U e' e'
f = less O U P16 c2
g = sum O U f e2
g' = root O U g
right = sum O U d' g'
ask same left right
say left
""".replace("left =", "ll =").replace("right =", "rr =").replace("left right", "ll rr").replace("say left", "say ll"))
number(K + "exact/nearly.ruler", "# two sums of four roots. They are the same for fourteen places\n" + "".join(f"X{d} = point {1000000 + d} 0\nR{d} = root O U X{d}\n" for d in (1, 2, 3, 4, 5, 6, 7, 8)) + """
a1 = sum O U R1 R4
a2 = sum O U R6 R7
a = sum O U a1 a2
b1 = sum O U R2 R3
b2 = sum O U R5 R8
b = sum O U b1 b2
say a
say b
ask same a b
ask equal O a O b
a' = sum O U R7 R6
a'' = sum O U a' a1
ask same a a''
""")
put(K + "exact/altitudes.ruler", """
use ../tools/basic.ruler
A = point 0 0
B = point 7 1
C0 = point 3 1
c = circle A B
d = circle B C0
C = meet c d left
tool foot P A B -> F h
  c = circle A P
  d = circle B P
  Q = meet c d left
  R = meet c d right
  h = line Q R
  g = line A B
  F = meet g h
end
F1 h1 = foot A B C
F2 h2 = foot B C A
F3 h3 = foot C A B
H = meet h1 h2
H' = meet h2 h3
ask same H H'
Ma = middle B C
Mb = middle C A
Mc = middle A B
E1 = middle H A
E2 = middle H B
n1 = circle Ma Mb
N0 = middle Ma E1
nine = circle N0 Ma
ask on Mb nine
ask on Mc nine
ask on F1 nine
ask on F2 nine
ask on F3 nine
ask on E2 nine
ask on H nine
ask equal A B B C
ask right B F3 C
say exact H
say exact A C
""")
put(K + "exact/fractions.ruler", """
A = point 1/3 0
B = point 0 1/4
C = point 12/5 -9/5
say exact A B
say exact C
g = line A B
h = circle C A
D = meet g h second
say exact D
say exact D A
ask equal D C C A
""")
put(K + "exact/pentagon.ruler", """
# Ptolemy's, and the cook's, which is off by less than a chalk line
use ../tools/basic.ruler
O = point 0 0
A = point 1 0
k = circle O A
t = upright A O
B = meet t k first
M = middle O A
e = circle M B
g = line O A
F = meet g e first
f = circle B B F
P1 = meet k f left
P2 = meet k f right
f1 = circle P1 B
P3 = meet k f1 right
P3' = meet k f1 left
f2 = circle P3' P1
P4 = meet k f2 left
P4' = meet k f2 right
ask equal P4 P2 B F
ask equal P4 P2 P1 B
ask same P4' P1
ask same P3 B
C1 = point 2351/2000 0
cc = circle B O C1
Q1 = meet k cc left
ask same Q1 P1
ask equal B Q1 B P1
say exact B F
""")
# ---- s4
H = {"dorji": ("A = point 0 0\nB = point 10 0\nC = point 3 0\n\nc = circle A C\nd = circle B C\nP = meet c d left\ne = circle B A C   # too small\nQ = meet c e left\nsay P\n", 9, "c and e do not meet"),
     "pema": ("A = point 0 0\nB = point 2 1\ng = line A B\nC = point 4 2\nh = line B C\nX = meet g h\nsay X\n", 6, "g and h are parallel"),
     "sonam": ("A = point 0 0\nB = point 2 1\nsay A\nc = circle A B\nD = meet c B left\n", 5, "B is a point, not a line"),
     "karma": ("A = point 0 0\nB = point 3 4\nc = circle A B\ng = line A B\nP = meet g c second\nh = line P B\n", 6, "P and B are the same point"),
     "ugyen": ("A = point 0 0\nB = point 2 1\nC = middel A B\n", 3, "not a step"),
     "tashi": ("A = point 0 0\nB = point 2 1\nA = meet x y\n", 3, "x is not known"),
     "deki": ("A = point 0 0\nB = point 2 1\nc = circle A B\nB = circle B A\n", 4, "B is there already"),
     "jigme": ("A = point 0 0\nB = point 2,5 1\n", 2, "not a step")}
for n, (t, _, _) in H.items(): put((S if n in ("dorji", "pema") else K) + f"homework/{n}.ruler", t)
put(K + "homework/touch.ruler", "A = point 0 0\nB = point 4 0\nT = point 1 0\nc = circle A T\nd = circle B T\nP = meet c d left\nP' = meet c d right\nask same P P'\nask same P T\nU = point 1 5\ng = line T U\nX = meet g c first\nY = meet g c second\nask same X Y\nsay exact X\nV = point 2 5\nh = line T V\nZ = meet h c second\nask same Z T\nsay Z\n")
put(K + "homework/deep.ruler", "use ../tools/basic.ruler\ntool twice A B -> M\n  N = middle A B\n  M = middle A N\nend\nA = point 1 1\nB = point 3 1\nC = point 1 1\nM = twice A B\nX = twice A C\n")
put(S + "near.ruler", "# which side? the one near the school\nA = point 0 0\nB = point 6 0\nschool = point 1 -5\nc = circle A A B\nd = circle B A B\nP = meet c d near school     # below\ng = line A B\nQ = meet g c near school\nsay P\nsay Q\n")
put(K + "near/both.ruler", "A = point -2 1\nB = point 3 2\nN = point 0 9\nE = point 1/2 3/2\nc = circle A B\nd = circle B A\n\n  P = meet c d near N   # oben\nQ = meet d c near N\ng = line B A\nR = meet g c near N\nT = meet   c d near E\nsay P\nsay Q\nsay R\nsay T\nask same P Q\n")
# ---- s5
r = random.Random(400); L = ["# the pond behind the school: one corner for each class, and each class measures its own piece", "use ../basic.ruler", "Z = point 0 0"]; mv = []
for i in range(20):
    x, y = r.randint(-40, 40), r.randint(-40, 40); L += [f"A{i} = point {x} {y}", f"B{i} = point {x + r.randint(3, 9)} {y + r.randint(-3, 3)}", f"M{i} = middle A{i} B{i}", f"c{i} = circle A{i} B{i}", f"d{i} = circle B{i} A{i}", f"T{i} = meet c{i} d{i} left", f"g{i} = line T{i} M{i}", f"N{i} = middle M{i} T{i}", f"ask right A{i} M{i} T{i}", f"say N{i}"]
L += ["p1 = line T0 T1", "p2 = line T2 T3", "X = meet p1 p2", "say X"]; put(S + "lesson/pond.ruler", "\n".join(L)); put(S + "lesson/pond.moves", "A7 1 2\nA7 1 5/2\nA7 3/2 5/2\n")
for _ in range(30): i = r.choice((0, 4, 4, 11, 19)); mv.append(f"{r.choice('AB')}{i} {r.randint(-40, 40)} {r.randint(-80, 80)}/{r.choice((2, 3))}".replace("/2 ", "/2"))
put(K + "move/pond.moves", "\n".join(mv)); put(K + "move/pond.ruler", "\n".join(L).replace("../basic", "../tools/basic"))
put(K + "move/apart.ruler", "A = point 0 0\nB = point 4 0\nR = point 3 0\nF = point 0 -7\nc = circle A R\nd = circle B A R\nP = meet c d left\nsay P\ng = line A P\ne = circle F A\nQ = meet g e second\nask equal F Q F A\nsay A B\nask right A P B\nsay exact F\n")
put(K + "move/apart.moves", "B 5 0\nB 9 0\nF 1 1\nB 4 3\nB 6 0\nA 0 0\nA 1 0\nR 1 0\nR 3 0\n")
# ---- s6
put(S + "play.ruler", "A = point -5 -3\nB = point 5 -3\nC = point 1 4\na = line B C\nb = line C A\nc1 = circle A B\nc2 = circle B A\nTop = meet c1 c2 left\nk = circle A C\nFoot = meet a k second\nask same Top C\nask right A C B\nask equal A C B C\nsay A C\n"); put(S + "keys/first.txt", "next\nnext\nup\nup\nleft\nquit\n")
put(K + "keys/play.txt", "next\nnext\nleft\nleft\nup\nfine up\nfine right\nhome\ndown\ndown\nnext\nleft\nup\nright\nhome\nquit\ndown\n"); put(K + "keys/far.txt", "\n".join(["right"] * 12 + ["down"] * 9 + ["next"] + ["fine left"] * 6 + ["left"] * 5 + ["quit"])); put(K + "keys/apart.txt", "next\n" + "right\n" * 5 + "fine right\nleft\nleft\nhome\nquit\n"); put(K + "keys/apart.ruler", "A = point 0 0\nB = point 4 0\nR = point 3 0\nc = circle A R\nd = circle B A R\nPeak = meet c d left\nsay Peak\nask right A Peak B\n")
# ---- s7
P = {}
P["first"] = "A = point 0 0\nB = point 4 0\nc = circle A B\nd = circle B A\nC = meet c d left\nask equal A C B C\nask equal A B B C\nask right A C B\n"
P["middle"] = "use BASIC\nA = point 0 0\nB = point 6 2\nM = middle A B\nP = point 3 1\nT = point 2 4\nask equal A M M B\nask equal A P P B\nask equal T M T A\n"
P["around"] = "# one circle through three points\nuse BASIC\nA = point 0 0\nB = point 6 0\nC = point 2 5\na1 = circle A B\na2 = circle B A\nP = meet a1 a2 left\nQ = meet a1 a2 right\nb1 = circle B C\nb2 = circle C B\nR = meet b1 b2 left\nS = meet b1 b2 right\ng = line P Q\nh = line R S\nO = meet g h\nask equal O A O C\nask equal O A A B\n"
P["beside"] = "# two uprights never meet\nA = point 0 0\nB = point 5 1\nc = circle A B\nd = circle B A\nP = meet c d left\nQ = meet c d right\ng = line A B\ne = circle B P\nf = circle A P\nE = meet g e second\nF = meet g f first\nc2 = circle B E\nc3 = circle E B\nU = meet c2 c3 left\nV = meet c2 c3 right\nt = line P Q\nu = line U V\nask parallel t u\nask right P A B\nask parallel g t\n"
P["thales"] = "use BASIC\nA = point -3 0\nB = point 3 0\nN = point 1 7\nM = middle A B\nk = circle M A\ng = line N M\nC = meet g k first\nask right A C B\nask equal A C B C\nask equal M C M B\n"
P["lucky"] = "# true where it stands, and nowhere else\nA = point 0 0\nB = point 4 0\nC = point 2 1\nD = point 2 5\ng = line A B\nh = line C D\nask right A B C\nask equal A C C B\nc = circle A C\nd = circle B C\nX = meet c d left\nask equal X C C D\nask equal C A A X\n"
P["midline"] = "# true, but not with the reasons on the page\nuse BASIC\nA = point 0 0\nB = point 6 1\nC = point 2 5\nM = middle A C\nN = middle B C\ng = line A B\nh = line M N\nask parallel g h\n"
P["rhombus"] = "use BASIC\nA = point 0 0\nB = point 4 0\nC = point 3 3\nc = circle A B\nd = circle B A C\ne = circle A A C\nD = meet c e left\nc1 = circle A C\nc2 = circle B C\nK1 = meet c1 c2 right\nask equal A K1 A C\nask equal B K1 B C\nask equal A K1 B K1\ng = line C K1\nh = line A B\nX = meet g h\nask right A X C\nask right K1 X B\n".replace("d = circle B A C\ne = circle A A C\nD = meet c e left\n", "")
P["carry"] = "# a right angle carried along\nA = point 0 0\nB = point 6 0\nC = point 1 4\nc = circle A B\nd = circle B A\nP = meet c d left\nQ = meet c d right\ne = circle P Q\nf = circle Q P\nR = meet e f left\nS = meet e f right\nk = line R S\ng = line A B\nask parallel k g\nh = line P Q\nM = meet h k\nask right P M R\nask equal M P M Q\nask equal M A M B\n"
for n, t in P.items(): v = n in ("first", "middle", "lucky"); put((S if v else K) + f"prove/{n}.ruler", t.replace("BASIC", "../basic.ruler" if v else "../tools/basic.ruler"))
# ---- s8
put(K + "near/tool.ruler", "# a tool with near, used twice, both times the same side\ntool side A B K -> P\n  c = circle A B\n  d = circle B A\n  P = meet c d near K\nend\nA = point 0 0\nB = point 5 0\nK = point 2 8\nK' = point 3 9\nP = side A B K\nP' = side A B K'\nsay P\n"); put(K + "near/depends.ruler", "tool side A B K -> P\n  c = circle A B\n  d = circle B A\n  P = meet c d near K\nend\nA = point 0 0\nB = point 5 0\nK = point 2 8\nL = point 2 -8\nP = side A B K\nQ = side A B L\ng = line A B\nc = circle A B\nR = meet g c near K\nsay P\nsay Q\nsay R\n")
put(K + "near/unused.ruler", "tool side A B K -> P\n  c = circle A B\n  d = circle B A\n  P = meet c d near K\nend\nA = point 0 0\nsay A\n"); put(K + "near/none.ruler", "# nothing is near here\nA = point 0 0\nsay A   # A\n"); put(K + "near/jump.ruler", "# the point that jumped in the middle of the lesson\nA = point -4 0\nB = point 4 0\nK = point 0 1\nc = circle A B\nd = circle B A\nP = meet c d near K\nsay P\n"); put(K + "near/jump.moves", "A -4 1\nA -4 2\nA -4 3\n")
# ---- s9
L = ["# the snail: every triangle has a side of 1 on the outside", "use BASIC", "O = point 0 0", "P1 = point 1 0", "P2 = point 1 1"]
for i in range(2, 17): L += [f"t{i} = upright O P{i}", f"k{i} = circle P{i} O P1", f"P{i + 1} = meet t{i} k{i} SIDE"]
L += ["e = circle O P1", "g = line O P1", "say P17", "ask right O P16 P17", "ask right O P2 P17"]
for i in (4, 9, 16): L += [f"r{i} = circle O P{i}", f"R{i} = meet g r{i} second", f"say exact R{i}"]
L += ["say exact O P8", "ask equal P5 P6 P12 P13", "ask equal O P6 P2 P3"]
def sides(side): return "\n".join(L).replace("SIDE", side)
put(S + "long/snail.ruler", sides("second").replace("BASIC", "../basic.ruler")); 
L2 = ["# a walk on the triangles of a honeycomb, and home again", "A0 = point 0 0", "A1 = point 1 0"]; r = random.Random(3); a, b = "A0", "A1"; n = 2
for i in range(140): L2 += [f"c{n} = circle {a} {b}", f"d{n} = circle {b} {a}", f"A{n} = meet c{n} d{n} {r.choice(('left', 'right'))}"]; a, b = r.choice((a, b)), f"A{n}"; n += 1
L2 += [f"say A{n - 1}", f"say exact A{n - 1}", f"ask equal A0 A1 {a} {b}", f"say exact A0 A{n - 1}"]; put(K + "long/honeycomb.ruler", "\n".join(L2))
# a 48-gon by halving, sides compared
L3 = ["# six corners, twelve, twenty-four, forty-eight, ninety-six", "use BASIC", "O = point 0 0", "A = point 1 0", "k = circle O A", "c0 = circle A O", "B0 = meet k c0 left"]
for i in range(1, 5): L3 += [f"w{i} = halves B{i - 1} O A", f"B{i} = meet w{i} k HSIDE"]
L3 += [f"c1 = circle B4 A", "C2 = meet k c1 left"] + [x for i in range(3, 9) for x in (f"e{i} = circle C{i - 1} A B4", f"C{i} = meet k e{i} left")]
L3 += ["ask same C8 B1", "ask same C4 B2", "ask same C5 B2", "ask equal A B4 C7 C8", "say exact B2", "say A B4", "q = circle O C8", "ask on B3 q", "ask equal C2 C6 A B2"]; put(S + "long/halving.ruler", "\n".join(L3).replace("BASIC", "../basic.ruler").replace("HSIDE", "second"))
L4 = ["# five roots on one line, added in two orders"] + [f"P{p} = point {p} 0" for p in (2, 3, 5, 7, 6, 35, 210)] + [f"r{p} = root O U P{p}" for p in (2, 3, 5, 7, 6, 35, 210)] + ["s1 = sum O U r2 r3", "s2 = sum O U s1 r5", "s3 = sum O U s2 r7", "q1 = sum O U r7 r5", "q2 = sum O U q1 r3", "q3 = sum O U q2 r2", "ask same s3 q3", "z = root O U s3", "y = root O U q3", "ask same z y", "v = sum O U z y", "v' = sum O U z z", "ask same v v'", "x1 = sum O U r6 r35", "x2 = sum O U x1 r210", "say x2", "ask same x2 s3", "w = root O U x2", "say w", "e = sum O U w z", "f = sum O U z w", "ask same e f"]
number(K + "long/roots.ruler", "\n".join(L4))
# ---- s10
def pz(p, title, given, sol, goal, best, use="../basic.ruler"): put(p, f"puzzle {title}\nuse {use}\n{given}\nsolution\n{sol}\ngoal {goal}\nbest {best}")
pz(S + "puzzles/middle.puzzle", "The middle", "A = point 0 0\nB = point 4 0", "M = middle A B", "M", 4); pz(S + "puzzles/square.puzzle", "A square on a side, above it", "A = point 0 0\nB = point 3 0", "t = upright A B\nk = circle B A\nC = meet t k first\nu = upright B A\nm = circle A B\nD = meet u m second", "C D", 7)
put(S + "friday/pema.ruler", "c = circle A B\nd = circle B A\nP = meet c d left\nQ = meet c d right\ng = line P Q\nh = line A B\nM = meet g h\n")
put(K + "friday/long-way.ruler", "c = circle A B\nd = circle B A\nP = meet c d left\nQ = meet c d right\ne = circle P Q\ng = line P Q    # this one\nh = line A B\nM = meet g h\n"); put(K + "friday/lucky.ruler", "# C stands over the middle, so the middle it is\nc = circle A B\nd = circle B A\nP = meet c d left\nQ = meet c d right\ng = line P Q\nh = line A B\nF = meet g h\n"); put(K + "friday/foot.ruler", "c = circle A C\nd = circle B C\nP = meet c d left\nQ = meet c d right\ng = line P Q\nh = line A B\nF = meet g h\n")
pz(K + "puzzles/foot.puzzle", "The plumb line", "A = point 0 0\nB = point 4 0\nC = point 2 3", "t = line A B\nc = circle A C\nC' = meet t c second\nd = circle B C\nP = meet c d left\nQ = meet c d right\ng = line P Q\nF = meet g t", "F", 4, "../tools/basic.ruler")
put(K + "friday/no-name.ruler", "c = circle A B\nm = meet c c left\n".replace("m = meet c c left", "d = circle B A")); put(K + "friday/point.ruler", "M = point 2 0\n"); put(K + "friday/tool.ruler", "c = circle A B\nM = middle A B\n"); put(K + "friday/compass.ruler", "c = circle A A B\n")
pz(K + "puzzles/tangent.puzzle", "The line that touches", "O = point 0 0\nA = point 3 0\nP = point 8 1\nk = circle O A", "M = middle O P\nm = circle M O\nT = meet k m left", "T", 6, "../tools/basic.ruler"); put(K + "friday/tangent.ruler", "c = circle O P\nd = circle P O\nX = meet c d left\nY = meet c d right\ng = line X Y\nh = line O P\nM = meet g h\nm = circle M O\nT = meet k m left\n"); put(K + "friday/tangent-eye.ruler", "# by eye, and on the board one does not see it\nd = circle P O\nT = meet k d left\n")
put(K + "friday/square.ruler", "c = circle A B\nd = circle B A\nP = meet c d left\ng = line A P\ne = circle P A\nE = meet g e second\nt = line B E\nC = meet t d second\nf = circle C B\nD = meet f c right\n")
