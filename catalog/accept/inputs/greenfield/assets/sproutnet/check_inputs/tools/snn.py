#!/usr/bin/env python3
"""Independent reader of the model files in docs/MODEL.md, docs/SMALL.md and docs/CHIP.md (standard library only).
It never asks the program whether it is right: it runs the net itself.
  snn.py score MODEL DATA                  how many rows the model gets right
  snn.py atleast MODEL DATA PERCENT        'good enough' or the score
  snn.py same-eval MODEL DATA < EVAL_OUT   does `sproutnet eval` tell the truth about this model
  snn.py beats MODEL TRAIN DATA POINTS     better than 'nearest average' by so many points
  snn.py small MODEL SMALL                 every weight rounded as docs/SMALL.md says
  snn.py recipe MODEL DATA [key=value..]   recipe lines: the data's rows and crc, and the given values
  snn.py equal FILE FILE..                 'all the same' or the names that differ from the first
  snn.py weights A B                       two models equal in everything but the recipe
  snn.py differ A B DATA                   what docs/START.md says `differ` prints
  snn.py layers A B N                      first N layers of two models equal, the rest not
  snn.py held MODEL DATA PERCENT           the hold-back line counts rows as docs/HOLDBACK.md says
  snn.py kept MODEL WATCH                  the recipe names the watched file and the kept epoch
  snn.py best-kept MODEL WATCH < EPOCHS    the model is the epoch with the most right on WATCH
  snn.py started MODEL START N             the recipe names the model it started from
  snn.py chip DIR MODEL DATA SHOW          compile DIR/sprout_net.c with the board below and run DATA; SHOW =
                                           same | accuracy | work | memory | plain | eval (stdin: what eval --core chip printed)
  snn.py pick KEY < TEXT                   the last KEY=value in the text
  snn.py died CODE RC RC ..                how many exit codes are CODE
  snn.py under LIMIT RC < TEXT             exit code 0 and peak_layer_bytes not above LIMIT"""
import os, re, subprocess, sys, tempfile, zlib
def rd(p): return open(p, encoding="utf-8").read()
def model(p):
    L = rd(p).split("\n"); i = 0; m = {"kind": L[0]}; n = int(L[1].split()[1]); m["labels"] = L[2:2 + n]; i = 2 + n
    w = L[i].split(); m["T"], m["D"] = int(w[1]), int(w[3]); k = int(L[i + 1].split()[1]); i += 2; T, D = m["T"], m["D"]; m["L"] = []
    for _ in range(k):
        h = L[i].split(); i += 1; l = {"kind": h[0], "T": T, "D": D, "relu": h[-1] == "relu", "text": [" ".join(h)]}
        if h[0] == "pool": l.update(K=int(h[1]), To=T // int(h[1]), C=D)
        else:
            K = T if h[0] == "dense" else int(h[2]); C = int(h[1]); l.update(K=K, C=C, To=T - K + 1, w=[], b=[])
            if L[i].startswith("scale "): l["scale"] = float.fromhex(L[i].split()[1]); i += 1
            for _ in range(C):
                a, b = L[i].split(" b "); i += 1; l["text"].append(L[i - 1]); a = a.split(); assert len(a) == K * D, "wrong number of weights in a line"
                l["w"].append([int(x) for x in a] if "scale" in l else [float.fromhex(x) for x in a]); l["b"].append(float.fromhex(b))
        T, D = l["To"], l["C"]; m["L"].append(l)
    assert L[i].split()[0] == "recipe", "no recipe line after the layers"; r = int(L[i].split()[1]); m["recipe"] = L[i + 1:i + 1 + r]; assert L[i + 1 + r] == "end", "no end line"; assert T * D == len(m["labels"]), "last layer and labels differ"
    return m
def data(p):
    r = [l.split(",") for l in rd(p).split("\n")[1:] if l]; return [x[0] for x in r], [[int(v) for v in x[1:]] for x in r]
def run(m, x):
    p = [v / 256 for v in x]
    for l in m["L"]:
        D, C, K = l["D"], l["C"], l["K"]; y = []
        if l["kind"] == "pool":
            for t in range(l["To"]): y += [max(p[(t * K + k) * D + c] for k in range(K)) for c in range(D)]
        else:
            s = l.get("scale", 1)
            for t in range(l["To"]):
                q = p[t * D:t * D + K * D]
                for w, b in zip(l["w"], l["b"]):
                    v = sum(map(float.__mul__, map(float, w), q)) * s + b; y.append(0.0 if l["relu"] and v < 0 else v)
        p = y
    return p
def judge(m, f):
    lab, xs = data(f); out = []
    for a, x in zip(lab, xs):
        s = run(m, x); g = max(range(len(s)), key=lambda i: (s[i], -i)); z = sorted(s); out.append((a, m["labels"][g], z[-1] - z[-2] < 1e-4))
    return out
def pct(o): return 100 * sum(a == g for a, g, _ in o) / len(o)
BOARD = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "sprout_net.h"
static unsigned long muls, scales;
int16_t sprout_mul(int8_t w, uint8_t v) { muls++; return (int16_t)((int)w * (int)v); }
uint8_t sprout_scale(int32_t sum, uint16_t m, uint8_t s) { scales++; if (sum <= 0) return 0; long long v = ((long long)sum * m + (1LL << (s - 1))) >> s; return v > 255 ? 255 : (uint8_t)v; }
int main(int ac, char **av) {
  size_t n = SPROUT_RAM_BYTES; unsigned char *mem = malloc(n + 512); static uint8_t in[SPROUT_INPUT]; int32_t score[SPROUT_LABELS + 8]; int bad = 0, v;
  for (;;) { for (int i = 0; i < SPROUT_INPUT; i++) { if (scanf("%d", &v) != 1) goto done; in[i] = (uint8_t)v; }
    memset(mem, 0xA5, n + 512); for (int i = 0; i < SPROUT_LABELS + 8; i++) score[i] = 0x5A5A5A5A;
    int g = sprout_guess(in, mem + 256, score); for (int i = 0; i < 256; i++) if (mem[i] != 0xA5 || mem[n + 256 + i] != 0xA5) bad = 1;
    for (int i = 0; i < 8; i++) if (score[SPROUT_LABELS + i] != 0x5A5A5A5A) bad = 1;
    printf("%d", g); for (int i = 0; i < SPROUT_LABELS; i++) printf(" %ld", (long)score[i]); printf("\n"); }
done: printf("END %lu %lu %d %d\n", muls, scales, (int)n, bad); return 0; }
'''
def chipmodel(p):
    L = rd(p).split("\n"); assert L[0] == "sproutnet-chip 1", "sprout_net.txt does not start with sproutnet-chip 1"; i = 1; out = []
    while L[i] != "end":
        h = L[i].split(); i += 1
        if h[0] == "pool": out.append({"K": int(h[1])}); continue
        C, n, D = map(int, h[1:4]); l = {"C": C, "n": n, "D": D, "w": [], "b": [], "sc": (int(h[5]), int(h[6])) if h[4] == "scale" else None}
        for _ in range(C): a, b = L[i].split(" b "); i += 1; l["w"].append([int(x) for x in a.split()]); l["b"].append(int(b)); assert len(l["w"][-1]) == n
        out.append(l)
    return out
def chiprun(c, x, D0):
    p, D = list(x), D0; plain = nz = sc = 0; big = []
    for l in c:
        if "w" not in l:
            K = l["K"]; T = len(p) // D // K; p = [max(p[(t * K + k) * D + d] for k in range(K)) for t in range(T) for d in range(D)]
        else:
            y = []; T = (len(p) - l["n"]) // D + 1
            for t in range(T):
                q = p[t * D:t * D + l["n"]]; z = sum(1 for v in q if v); plain += l["n"] * l["C"]; nz += z * l["C"]
                for w, b in zip(l["w"], l["b"]):
                    a = b + sum(map(int.__mul__, w, q))
                    if l["sc"]: m, s = l["sc"]; sc += 1; a = 0 if a <= 0 else min(255, (a * m + (1 << (s - 1))) >> s)
                    y.append(a)
            p, D = y, l["C"]
        big.append(len(p))
    ram = max([a + (b if i + 2 < len(big) else 0) for i, (a, b) in enumerate(zip(big, big[1:]))] or [1])
    return p, plain, nz, sc, ram
def chip(d, mp, f, show):
    src = rd(d + "/sprout_net.c") + rd(d + "/sprout_net.h"); code = re.sub(r"/\*.*?\*/|//[^\n]*|\"[^\"\n]*\"", " ", src, flags=re.S)
    if show == "plain":
        w = sorted(set(re.findall(r"\b(float|double|malloc|calloc|free|long|int64_t|uint64_t|static\s+(?:u?int\d+_t)\s+\w+\s*(?:\[[^\]]*\])?\s*;)", code))); return "plain integers" if not w else "found in the chip code: " + ", ".join(w)
    lab, xs = data(f); m = model(mp); c = chipmodel(d + "/sprout_net.txt")
    with tempfile.TemporaryDirectory() as t:
        open(t + "/board.c", "w").write(BOARD); r = subprocess.run(["gcc", "-std=c11", "-O1", "-I", d, "-o", t + "/b", t + "/board.c", d + "/sprout_net.c"], capture_output=True, text=True)
        if r.returncode: return "does not compile: " + r.stderr[:400]
        r = subprocess.run([t + "/b"], input="\n".join(" ".join(map(str, x)) for x in xs), capture_output=True, text=True, timeout=120); o = r.stdout.split("\n")
    end = [l for l in o if l.startswith("END")]
    if not end: return "the chip code died"
    _, muls, scales, ram, badmem = map(lambda v: v if v == "END" else int(v), end[0].split()); rows = [list(map(int, l.split())) for l in o if l and not l.startswith("END")]
    P = Z = S = R = 0; diff = None
    for i, (x, g) in enumerate(zip(xs, rows)):
        s, a, b, e, R = chiprun(c, x, m["D"]); P += a; Z += b; S += e; w = max(range(len(s)), key=lambda j: (s[j], -j))
        if [w] + s != g and diff is None: diff = f"row {i + 1}: the chip code gives {g}, the whole numbers in sprout_net.txt give {[w] + s}"
    if show == "same":
        for l, k in zip([l for l in m["L"] if "w" in l], [l for l in c if "w" in l]):
            mx = max(abs(v) for w in l["w"] for v in w); sc = mx / 127 if mx else 1.0
            if [[rnd(v / sc) for v in w] for w in l["w"]] != k["w"]: return "the weights in sprout_net.txt are not the model's, rounded"
        return diff or f"same on {len(rows)} rows"
    if show == "memory": return "writes outside its memory" if badmem else f"memory ok" if ram <= R else f"asks for {ram} bytes, {R} are enough"
    if show == "work": return f"work ok" if muls <= Z and scales <= S else f"{muls} multiplications, {scales} scalings; at most {Z} and {S} are needed (plain {P})"
    if show == "eval":   # stdin: what `sproutnet eval --core chip` printed
        r = sum(m["labels"][g[0]] == a for g, a in zip(rows, lab)); w = f"right {r} of {len(lab)} ({100 * r / len(lab):.1f}%)"; e = sys.stdin.read().split("\n")[0].strip(); return "eval and chip agree" if e == w else f"eval says '{e}', the chip code '{w}'"
    fl = pct(judge(m, f)); ch = 100 * sum(m["labels"][g[0]] == a for g, a in zip(rows, lab)) / len(lab); return "as good" if ch >= fl - 4 else f"the chip gets {ch:.1f}%, the model {fl:.1f}%"
def rnd(v): return -int(-v + .5) if v < 0 else int(v + .5)
def main(a):
    c = a[0]
    if c == "chip": return chip(*a[1:5])
    if c == "pick": k = re.findall(re.escape(a[1]) + r"=(\S+)", sys.stdin.read()); return k[-1] if k else f"no {a[1]}= in the output"
    if c == "died": return f"{sum(x == a[1] for x in a[2:])} of {len(a) - 2} ended with {a[1]}"
    if c == "under": k = re.findall(r"peak_layer_bytes=(\d+)", sys.stdin.read()); return "works" if a[2] == "0" and k and int(k[-1]) <= int(a[1]) else f"--mem {a[1]}: exit code {a[2]}, peak_layer_bytes {k[-1] if k else 'not shown'}"
    if c == "equal": F = [open(p, "rb").read() for p in a[1:]]; return "all the same" if len(set(F)) == 1 and F[0] else "not the same: " + ", ".join("/".join(p.split("/")[-2:]) for p, b in zip(a[1:], F) if b != F[0])
    m = model(a[1])
    if c == "score": o = judge(m, a[2]); return f"right {sum(x == g for x, g, _ in o)} of {len(o)}"
    if c == "atleast": p = pct(judge(m, a[2])); return "good enough" if p >= float(a[3]) else f"only {p:.1f}% right"
    if c == "same-eval":
        o = judge(m, a[2]); r = sum(x == g for x, g, _ in o); near = sum(z for *_, z in o); w = {}
        for x, g, _ in o:
            if x != g: w[x, g] = w.get((x, g), 0) + 1
        want = [f"right {r} of {len(o)} ({100 * r / len(o):.1f}%)"] + [f"{x} heard as {g}: {n}" for (x, g), n in sorted(w.items(), key=lambda q: (-q[1], q[0]))]
        got = [l.strip() for l in sys.stdin.read().split("\n") if l.strip() and not l.startswith("note:")]
        if got == want: return "same"
        k = re.match(r"right (\d+) of (\d+)", got[0] if got else "")
        if near and k and abs(int(k[1]) - r) <= near and int(k[2]) == len(o): return "same"
        return "eval says\n" + "\n".join(got[:6]) + "\nthe model file gives\n" + "\n".join(want[:6])
    if c == "beats":
        lab, xs = data(a[2]); av = {l: [sum(c) / lab.count(l) for c in zip(*[x for y, x in zip(lab, xs) if y == l])] for l in set(lab)}; tl, tx = data(a[3])
        base = 100 * sum(min(sorted(av), key=lambda l: sum((p - q) ** 2 for p, q in zip(av[l], x))) == y for y, x in zip(tl, tx)) / len(tl); p = pct(judge(m, a[3]))
        return "clearly better" if p >= base + float(a[4]) else f"the net {p:.1f}%, nearest average {base:.1f}%"
    if c == "small":
        s = model(a[2])
        if s["kind"] != "sproutnet-small 1": return "not a small model"
        for i, (l, k) in enumerate(zip(m["L"], s["L"]), 1):
            if "w" not in l: continue
            mx = max(abs(v) for w in l["w"] for v in w); sc = mx / 127 if mx else 1.0
            if k["scale"] != sc: return f"layer {i}: scale {k['scale']!r}, expected {sc!r}"
            for j, (w, q) in enumerate(zip(l["w"], k["w"]), 1):
                for n, (v, z) in enumerate(zip(w, q), 1):
                    if rnd(v / sc) != z: return f"layer {i} line {j} weight {n}: {z}, expected {rnd(v / sc)}"
            if l["b"] != k["b"]: return f"layer {i}: the b numbers changed"
        return "every weight as written" if s["recipe"] == m["recipe"] and s["labels"] == m["labels"] else "the recipe or the labels got lost"
    if c == "differ":
        x, y = judge(m, a[3]), judge(model(a[2]), a[3]); L = [f"row {i} {p[0]}: A {p[1]}, B {q[1]}" for i, (p, q) in enumerate(zip(x, y), 1) if p[1] != q[1]]
        return "\n".join(L + [f"A right {sum(p == g for p, g, _ in x)}, B right {sum(p == g for p, g, _ in y)}, of {len(x)}"])
    if c == "recipe":
        b = open(a[2], "rb").read(); R = dict(r.split(" ", 1) for r in m["recipe"]); w = f"{len(data(a[2])[0])} rows crc {zlib.crc32(b):08x}"
        if not R.get("data", "").endswith(w): return f"data line is '{R.get('data')}', it should end with '{w}'"
        for kv in a[3:]:
            k, v = kv.split("=", 1)
            if R.get(k) != v: return f"{k} is '{R.get(k)}', it was {v}"
        if not re.fullmatch(r"\d+", R.get("seed", "")): return "no seed in the recipe"
        return "recipe ok"
    if c == "weights": return "same weights" if [l["text"] for l in m["L"]] == [l["text"] for l in model(a[2])["L"]] else "different weights"
    if c == "layers":
        o = model(a[2]); n = int(a[3]); L = [l for l in m["L"]]; K = [l for l in o["L"]]
        if any(x["text"] != y["text"] for x, y in zip(L[:n], K[:n])): return "a frozen layer changed"
        return "frozen layers untouched, the rest learned" if L[n:] != K[n:] and len(K) >= n else "nothing was learned"
    if c in ("kept", "started"):
        R = dict(r.split(" ", 1) for r in m["recipe"]); z = f"{zlib.crc32(open(a[2], 'rb').read()):08x}"
        if c == "kept": w = f"{len(data(a[2])[0])} rows crc {z}"; return "kept ok" if R.get("watch", "").endswith(w) and re.fullmatch(r"\d+", R.get("kept", "")) else f"watch '{R.get('watch')}', kept '{R.get('kept')}'; watch should end with '{w}'"
        return "start ok" if R.get("start-from", "").endswith(" crc " + z) and R.get("freeze") == a[3] else f"start-from '{R.get('start-from')}', freeze '{R.get('freeze')}'; the crc is {z}"
    if c == "best-kept":   # stdin: the epoch lines of the training
        n = [int(x) for x in re.findall(r"(?m)^epoch \d+ loss \S+ .*?(\d+) of \d+", sys.stdin.read())]; r = sum(x == g for x, g, _ in judge(m, a[2])); k = dict(x.split(" ", 1) for x in m["recipe"]).get("kept")
        return "the best epoch was kept" if n and r == max(n) and k == str(n.index(max(n)) + 1) else f"per epoch {n}, the kept model gets {r}, recipe kept {k}"
    if c == "held":
        lab, _ = data(a[2]); p = int(a[3]); n = sum(lab.count(l) * p // 100 for l in set(lab)); R = dict(r.split(" ", 1) for r in m["recipe"])
        return "held back ok" if R.get("hold-back") == f"{p} {n} rows" and re.fullmatch(r"\d+", R.get("kept", "")) else f"recipe says hold-back '{R.get('hold-back')}', kept '{R.get('kept')}'; expected '{p} {n} rows'"
try: print(main(sys.argv[1:]))
except (AssertionError, IndexError, ValueError, OSError, KeyError) as e: print(f"cannot read it: {type(e).__name__} {e}")
