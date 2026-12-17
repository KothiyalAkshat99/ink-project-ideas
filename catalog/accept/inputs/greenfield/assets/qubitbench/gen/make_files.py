#!/usr/bin/env python3
"""All circuits, rules and terms. usage: make_files.py [OUTDIR]"""
import os, random, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = sys.argv[1] if len(sys.argv) > 1 else A; S, K = "samples/", "check_inputs/"
def put(n, s):
    p = os.path.join(OUT, n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(s)
def qc(n, q, g, head="", bits=0): put(n, (f"# {head}\n" if head else "") + f"qubits {q}\n" + (f"bits {bits}\n" if bits else "") + "\n".join(g) + "\n")
R = random.Random(1928)
def fourier(n, back=False):
    g = []
    for i in range(n):
        g.append(f"h {i}")
        for j in range(i + 1, n): a = f"1/{2 ** (j - i)}"; b = f"1/{2 ** (j - i + 1)}"; g += [f"p {b} {i}", f"cx {j} {i}", f"p -{b} {i}", f"cx {j} {i}", f"p {b} {j}"]
    return g
# s1
qc(S + "bell.qc", 2, ["h 0", "cx 0 1"]); put(S + "fourier.qc", "# x = 5, then its Fourier transform\nqubits 3\nx 0\nx 2\n\n" + "\n".join(fourier(3)) + "\nswap 0 2   # the order is the other way round\n")
def rnd(n, k, cl=False, R=R, ang=8):
    g = []
    for _ in range(k):
        x = R.choice(["h", "x", "y", "z", "s", "sdg"] + ([] if cl else ["t", "tdg", "rx", "ry", "rz", "p", "ccx"]) + ["cx", "cx", "cz", "swap"]); m = {"cx": 2, "cz": 2, "swap": 2, "ccx": 3}.get(x, 1)
        g.append(" ".join([x] + ([f"{R.randint(-9, 9)}/{R.choice([3, 5, 7, ang])}"] if x in ("rx", "ry", "rz", "p") else []) + list(map(str, R.sample(range(n), m)))))
    return g
qc(K + "run/gates.qc", 5, rnd(5, 60), "every gate"); qc(K + "run/y.qc", 2, ["h 0", "y 0", "cx 0 1", "ry 1/3 1", "rx -1/5 0", "sdg 1", "ccx 0 1 2"][:6]); qc(K + "run/wide.qc", 18, ["h 0"] + [f"cx {i} {i + 1}" for i in range(17)] + ["t 17", "ry 1/3 9"], "long chain")
put(K + "run/broken.qc", "qubits 3\nh 0\n\ncx 1 1   # ?\n"); put(K + "run/outside.qc", "# no qubit 3\nqubits 3\nh 3\n"); put(K + "run/unknown.qc", "qubits 3\nh 0\nhh 1\n")
# s2
put(S + "others/adder.qasm", """OPENQASM 2.0;
include "qelib1.inc";
// 3 + 1, after Cuccaro and others
gate majority a,b,c { cx c,b; cx c,a; ccx a,b,c; }
gate unmaj a,b,c { ccx a,b,c; cx c,a; cx a,b; }
qreg cin[1]; qreg a[2]; qreg b[2];
qreg cout[1];
creg ans[3];
x a[0]; x b;
majority cin[0],b[0],a[0];
majority a[0],b[1],a[1];
cx a[1],cout[0];
unmaj a[0],b[1],a[1];
unmaj cin[0],b[0],a[0];
measure b[0] -> ans[0];
measure b[1] -> ans[1];
measure cout[0] -> ans[2];
""")
put(S + "others/kick.qasm", """OPENQASM 2.0;
include "qelib1.inc";
gate kick(t,u) q { rz(t/2) q; u1(-u) q; }
qreg q[3];
h q;
kick(pi/4, 3*pi/8) q[0]; kick(0.3,-(pi-1)/2) q[1];
barrier q;
cu1(pi/2) q[0],
          q[2];
u3(pi/3, pi/5,
   -pi/7) q[2];
h q;
""")
put(K + "others/every.qasm", """OPENQASM 2.0; include "qelib1.inc";
qreg p[2]; h p;
gate pair(a) x,y { rx(a) x; cx x,y; crz(a*2) y,x; barrier x,y; ry(-a) y; }
gate twice(a,b) x,y { pair(a) x,y; pair(a+b) y,x; u2(a,b/2) x; }
qreg r[2]; U(0.25,1e-1,-2) r[0]; CX p[1],r[1];
twice(pi/5,0.125) p[0],r[1]; twice(-pi/3,(1+pi)/4) r[0],p[1];
cx p,r; cz p[0],r; swap r[1],p[0]; id p; sdg r; tdg p; s p[0]; t r[1]; y p[1]; z r;
ccx p[0],p[1],r[0]; u1(-(-pi/6)) r; rz(2*(1-0.5)) p;
""")
put(K + "others/ends.qasm", "OPENQASM 2.0;\ninclude \"qelib1.inc\";\nqreg q[2];\nh q[0];\n\ncx q[0],\n   q[2];\n"); put(K + "others/unknown.qasm", "OPENQASM 2.0;\nqreg q[2];\ngate a x { h x; }\na q;\nb q[0];\n"); put(K + "others/lengths.qasm", "OPENQASM 2.0;\nqreg q[2]; qreg r[3];\nh q;\ncx q,r;\n")
# s3
put(S + "teleport.qc", "# qubit 0 goes to qubit 2\nqubits 3\nbits 3\nry 1/3 0\nh 1\ncx 1 2\ncx 0 1\nh 0\nmeasure 0 -> 0\nmeasure 1 -> 1\nif 1=1 x 2\nif 0=1 z 2\nry -1/3 2\nmeasure 2 -> 2    # always 0\n")
put(S + "others/grover.qasm", "OPENQASM 2.0;\ninclude \"qelib1.inc\";\n// finds 101\nqreg q[3]; creg c[3];\ngate ccz a,b,c { h c; ccx a,b,c; h c; }\ngate oracle a,b,c { x b; ccz a,b,c; x b; }\ngate spread a,b,c { h a; h b; h c; x a; x b; x c; ccz a,b,c; x a; x b; x c; h a; h b; h c; }\nh q;\noracle q[0],q[1],q[2]; spread q[0],q[1],q[2];\noracle q[0],q[1],q[2]; spread q[0],q[1],q[2];\nmeasure q -> c;\n")
put(K + "measure/again.qc", "# resets, and bits that are written again\nqubits 3\nbits 4\nh 0\nt 0\nh 0\ncx 0 1\nmeasure 0 -> 0\nreset 1\nry 2/5 1\nif 0=0 h 1\nmeasure 1 -> 1\nreset 0\nrx 1/7 0\nmeasure 0 -> 0\nif 0=1 1=0 x 2\nmeasure 2 -> 2\nif 2=1 measure 0 -> 3\n"); put(K + "measure/iff.qasm", "OPENQASM 2.0;\ninclude \"qelib1.inc\";\nqreg q[3]; creg c[2]; creg d[2];\nh q; t q; h q;\nmeasure q[0] -> c[0]; measure q[1] -> c[1];\nif(c==1) x q[2];\nif(c==2) u3(pi/3,0.5,0) q[2];\nmeasure q[2] -> d[1];\nreset q[0]; if(d==2) h q[0];\nmeasure q[0] -> d[0];\n")
put(K + "measure/nobits.qc", "qubits 1\nh 0\n")
# s4
def cat(d):
    g = [f"h {d // 2}"] + [f"cx {d // 2} {i}" for i in range(d) if i != d // 2]; return g
def repetition(d, rounds, err):   # data 0..d-1, checks d..2d-2
    g = []; b = 0
    for r in range(rounds):
        g += [f"{e[1]} {e[2]}" for e in err if e[0] == r]
        for i in range(d - 1): g += [f"cx {i} {d + i}", f"cx {i + 1} {d + i}", f"measure {d + i} -> {b}", f"reset {d + i}"]; b += 1
    for i in range(d): g.append(f"measure {i} -> {b}"); b += 1
    return g, b
g, b = repetition(60, 2, [(0, "x", 17), (1, "y", 40)]); qc(S + "codes/repetition.qc", 119, ["h 0"] + [f"cx {i} {i + 1}" for i in range(59)] + g, "the repetition code with 60 qubits: X on 17, later Y on 40", b)
g = rnd(300, 5000, True, random.Random(5)); qc(S + "codes/wide.qc", 300, g + [f"measure {q} -> {i}" for i, q in enumerate(range(0, 300, 6))], "5000 gates, then 50 qubits are measured", 50)
R4 = random.Random(6); g = []; b = 0
for k in range(12):
    g += rnd(9, 25, True, R4); q = R4.sample(range(9), 3); g += [f"measure {q[0]} -> {k}", f"if {k}=1 {R4.choice(['x', 'y', 'z', 's'])} {q[1]}", f"reset {q[2]}", f"if {k}=0 cz {q[0]} {q[1]}"]
qc(K + "codes/mixed.qc", 9, g, "Clifford gates, measured in between", 12); qc(K + "codes/thousand.qc", 1000, [f"h {i}" for i in range(0, 1000, 2)] + [f"cx {i} {i + 1}" for i in range(0, 1000, 2)] + [f"cz {i} {i + 1}" for i in range(1, 999, 2)] + [f"measure {i} -> {i // 40}" for i in range(0, 1000, 40)], "500 pairs in a chain", 25)
qc(K + "codes/nott.qc", 30, [f"h {i}" for i in range(30)] + [f"cx {i} {i + 1}" for i in range(29)] + ["t 4", "measure 4 -> 0"], "", 1)
# s5
put(S + "basic.rules", "# what everybody knows\nhh:    h a ; h a ->\nxx:    x a ; x a ->\nzz:    z a ; z a ->\nss:    s a ; s a -> z a\nssdg:  s a ; sdg a ->\nsdgs:  sdg a ; s a ->\ntt:    t a ; t a -> s a\nttdg:  t a ; tdg a ->\ntdgt:  tdg a ; t a ->\ncxcx:  cx a b ; cx a b ->\nhxh:   h a ; x a ; h a -> z a\nhzh:   h a ; z a ; h a -> x a\nflip:  h b ; cx a b ; h b -> cz a b\n")
put(S + "angles.rules", "add:   rz v a ; rz w a -> rz v+w a\nnone:  rz 0 a ->\nthrough: cx a b ; rz v a ; cx a b -> rz v a\nback:  x a ; rz v a ; x a -> rz -v a\nhh:    h a ; h a ->\n")
def padded(n, k, R):   # random gates with pairs in between that go away
    g = []
    for x in rnd(n, k, False, R):
        w = x.split()
        if w[0] in ("rx", "ry", "p", "ccx", "swap", "y"): continue
        g.append(x); q = R.randrange(n); o = [z for z in range(n) if z != q]
        pair = R.choice([["h", "h"], ["t", "tdg"], ["x", "x"], ["s", "s"], ["sdg", "s"], None]); far = R.choice(o)
        if pair: g += [f"{pair[0]} {q}", f"{R.choice(['t', 's', 'h'])} {far}", f"{pair[1]} {q}"]
    return g
qc(S + "long.qc", 5, padded(5, 60, random.Random(31)), "from the group's compiler"); qc(K + "simplify/cliff.qc", 4, padded(4, 90, random.Random(32))); R5 = random.Random(33)
g = []
for i in range(50): q = R5.randrange(5); g += R5.choice([[f"rz {R5.randint(-7, 7)}/8 {q}", f"t {(q + 1) % 5}", f"rz {R5.randint(1, 5)}/3 {q}"], [f"x {q}", f"rz 1/{R5.randint(2, 9)} {q}", f"x {q}"], [f"cx {q} {(q + 2) % 5}", f"rz 2/5 {q}", f"cx {q} {(q + 2) % 5}"], [f"h {q}", f"h {q}"], [f"rz 1/4 {q}", f"rz -1/4 {q}"], [f"rz 1 {q}", f"rz 1 {q}"], [f"h {q}"]])
qc(K + "simplify/angles.qc", 5, g); put(K + "simplify/between.qc", "qubits 3\nh 0\ncx 0 1\nh 0\nx 2\nt 0\nx 2\ncx 1 2\ncx 0 1\ncx 1 2\nh 1\ncx 0 1\nt 2\nh 1\ns 1\nh 0\nh 0\ns 1\n"); put(K + "simplify/order.rules", "over:  cx a b ; t a -> t a ; cx a b\ntt:    t a ; t a -> s a\ncxcx:  cx a b ; cx a b ->\n"); put(K + "simplify/order.qc", "qubits 3\nt 0\ncx 0 1\nt 0\ncx 0 1\ncx 1 2\nt 1\ncx 0 2\nt 0\nt 2\n")
def steps(n, k, a, b):
    g = []
    for _ in range(k):
        for i in range(n - 1): g += [f"cx {i} {i + 1}", f"rz {a} {i + 1}", f"cx {i} {i + 1}"]
        for i in range(n): g += [f"h {i}", f"rz {b} {i}", f"h {i}"]
    return g
qc(S + "chain.qc", 4, steps(4, 64, "1/96", "1/1536"), "a chain of spins, 64 small steps")
# s6
qc(S + "spins.qc", 16, [f"ry 1/{i + 3} {i}" for i in range(16)] + steps(16, 2, "3/17", "5/13"), "a chain of 16 spins"); T = ["Z0", "Z15", "X3", "Y4", "Z0 Z1", "X2 Y3 Z4", "X0 X15", "Y7 Y8", "Z3 Z7 Z11", "X1 Y2 Z3 X4 Y5"]; put(S + "terms.txt", "\n".join(T) + "\n")
qc(K + "expect/twenty.qc", 20, [f"ry 2/{i + 3} {i}" for i in range(20)] + steps(20, 1, "1/7", "2/9") + ["ccx 0 10 19", "swap 2 17"]); put(K + "expect/twenty.txt", "Z0 Z19\nX5\nY10 X11\nZ2 Z17 Z18\nY0 Y1 Y2 Y3\n"); R6 = random.Random(8); qc(K + "expect/mixed.qc", 11, rnd(11, 120, False, R6)); put(K + "expect/mixed.txt", "\n".join(" ".join(f"{R6.choice('XYZ')}{q}" for q in sorted(R6.sample(range(11), R6.randint(1, 5)))) for _ in range(25)) + "\n")
# s7
put(K + "small/angles.qc", "qubits 4\n# signs and sums\nrz 1/2048 3\nrx -1/4096 0\nh 1\np 1/1000 1\nry 1/1001 2\nrz 0 2\nrz -3/2 1\np 7/8192 0\n")
# s8
put(S + "paper.rules", "# copied from a paper, p. 14\ncommute: t a ; cx a b -> cx a b ; t a\nsmove:   cx a b ; s b -> s b ; cx a b\ncut:     s a ; s a ; s a -> sdg a\nzpair:   cx a b ; z b ; cx a b -> z a ; z b\nphase:   cx a b ; t b ; cx a b -> t b ; t a\nswap3:   cx a b ; cx b a ; cx a b -> swap a b\n")
put(K + "rules/many.rules", "# with angles, and with three qubits\ntoff:  ccx a b c ; ccx a b c ->\ntoff2: h c ; ccx a b c ; h c -> h b ; ccx a c b ; h b\nhalf:  rz v a ; rz -v a ->\npp:    p v a ; rz w a -> p v+w a\nupto:  rz v a -> p v a\nturn:  h a ; rz v a ; h a -> rx v a\nwrong: rx v a ; rz w a -> rz w a ; rx v a\nquart: rz v+1/2 a -> rz v a ; s a\ntiny:  rz 1/1099511627776 a ->\ncontrol: cx a b ; rz v b ; cx a b ; rz -v b ->\nnames: cx b a ; cx c a -> cx c a ; cx b a\nback:  cx a b ; cx b c -> cx b c ; cx a b\n")
def both(n, q, a, b): qc(K + f"prove/{n}-a.qc", q, a); qc(K + f"prove/{n}-b.qc", q, b)
T3 = ["h 2", "cx 1 2", "tdg 2", "cx 0 2", "t 2", "cx 1 2", "tdg 2", "cx 0 2", "t 1", "t 2", "h 2", "cx 0 1", "t 0", "tdg 1", "cx 0 1"]; qc(S + "prove/ccx.qc", 3, ["ccx 0 1 2"]); qc(S + "prove/fifteen.qc", 3, T3, "ccx from 15 gates"); both("fourteen", 3, ["ccx 0 1 2"], [x for i, x in enumerate(T3) if i != 8])
both("tiny", 2, ["h 0", "cx 0 1"], ["h 0", "cx 0 1", "rz 1/1099511627776 1"]); both("wholephase", 2, ["z 0", "h 1"], ["rz 1 0", "h 1"]); both("phase", 3, ["cz 0 1", "x 2"], ["x 2"]); g = rnd(5, 40, False, R6); both("moved", 5, g + ["s 0", "cx 1 2", "t 3"], g + ["t 3", "s 0", "cx 1 2"]); both("other", 5, g, g[:20] + g[21:]); both("seven", 6, fourier(6), fourier(6)[:-1] + ["h 5", "h 5", "h 5"]); both("thirds", 2, ["rz 1/3 0", "rz 1/3 0", "rz 1/3 0"], ["z 0"])
g = rnd(200, 1500, True, R6); h = []
for x in g:
    w = x.split(); h += {"cz": [f"h {w[-1]}", f"cx {w[1]} {w[-1]}", f"h {w[-1]}"], "swap": [f"cx {w[1]} {w[-1]}", f"cx {w[-1]} {w[1]}", f"cx {w[1]} {w[-1]}"], "z": [f"s {w[1]}"] * 2, "y": [f"z {w[1]}", f"x {w[1]}"]}.get(w[0], [x])
both("large", 200, g, h); both("largeother", 200, g, h[:700] + h[701:])
# s9
LAB = ["mark prepare", "h 0", "h 1", "h 2", "mark oracle", "x 1", "h 2", "ccx 0 1 2", "h 2", "x 1", "mark spread", "h 0", "h 1", "h 2", "x 0", "x 1", "x 2", "h 2", "ccx 0 1 2", "h 2", "x 0", "x 1", "x 2", "h 0", "h 1", "h 2"]
LAB = [x for x in LAB if x != "mark prepare"]; LAB.insert(3, "mark prepare"); LAB.remove("mark oracle"); LAB.insert(LAB.index("mark spread"), "mark oracle"); LAB.remove("mark spread"); LAB.append("mark spread")
qc(S + "lab/right.qc", 3, LAB, "search for 101"); W = LAB[:]; W.remove("x 1"); i = W.index("mark oracle"); W.insert(i - 4, "x 0"); qc(S + "lab/mei.qc", 3, W); W = LAB[:]; W.insert(12, "h 2"); qc(S + "lab/jun.qc", 3, W)
ABS = ["h 0", "t 0", "cx 0 1", "mark one", "rz 1/8 1", "cx 1 2", "t 2", "cx 1 2", "s 2", "mark two", "h 2", "cx 2 3", "ry 1/5 3", "mark three", "tdg 3", "cx 3 0", "h 1"]
qc(K + "course/right.qc", 4, ABS)
def alt(n, f): qc(K + f"course/{n}.qc", 4, f(ABS[:]))
alt("same", lambda g: g[:5] + ["h 3", "h 3"] + g[5:]); alt("sign", lambda g: [x.replace("ry 1/5", "ry -1/5") for x in g]); alt("turned", lambda g: [x.replace("cx 2 3", "cx 3 2") for x in g]); alt("inverse", lambda g: [x.replace("s 2", "sdg 2") for x in g]); alt("extra", lambda g: g[:4] + ["t 3"] + g[4:]); alt("phase", lambda g: g[:-3] + ["t 3"] + g[-2:]); alt("later", lambda g: g[:3] + ["mark one"] + ["x 3"] + g[4:9] + ["mark two", "x 3"] + g[10:]); alt("twice", lambda g: [x.replace("t 2", "x 2").replace("s 2", "h 2") for x in g]); alt("marks", lambda g: [x for x in g if x != "mark two"])
# s10
R10 = random.Random(10); def_b = []
def shift(g, m): return [" ".join(str(m[int(t)]) if i >= (2 if w[0] in ("rx", "ry", "rz", "p") else 1) else t for i, t in enumerate(w)) for w in (x.split() for x in g)]
def mixparts(ps, R): ps = [p[:] for p in ps]; o = []; [o.append(p.pop(0)) for _ in range(sum(map(len, ps))) for p in [R.choices(ps, [len(p) for p in ps])[0]]]; return o
def three(sizes, gates, R, n, cl):
    q = list(range(n)); R.shuffle(q); ps = []; b = 0; at = 0
    for s, k, c in zip(sizes, gates, cl): m = q[at:at + s]; at += s; ps.append(shift([f"cx {i} {i + 1}" for i in range(s - 1)] + rnd(s, k, c, R), m)); ps[-1] += [f"measure {x} -> {{}}" for x in m[:3]] + [f"if {{L}}=1 {'x' if c else 'ry 1/3'} {m[-1]}", f"measure {m[-1]} -> {{}}"]
    o = []
    for x in mixparts(ps, R):
        if "{L}" in x: x = x.replace("{L}", str(max(b - 1, 0)))
        if "{}" in x: x = x.replace("{}", str(b)); b += 1
        o.append(x)
    return o, b
g, b = three((4, 5), (30, 40), R10, 9, (False, True)); qc(S + "parts/two.qc", 9, g, "4 qubits and 5 that never meet", b); g, b = three((12, 150, 11), (60, 700, 70), R10, 173, (False, True, False)); qc(S + "parts/three.qc", 173, g, "150 for the code, 12 and 11 for something else", b)
g, b = three((20, 20), (60, 60), R10, 41, (False, False)); qc(K + "parts/forty.qc", 41, g, "two times twenty, and one alone", b); g, b = three((3, 4, 2), (20, 25, 12), R10, 10, (False, False, True)); qc(K + "parts/small.qc", 10, g, "", b)
