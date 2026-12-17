#!/usr/bin/env python3
"""Small helper for the checks of guesswork. Reads what the program printed on stdin.
  errors MODEL            LINE:COLUMN:LENGTH of every mistake, after checking that the quoted line is the real one
  said LINE WORD...       does the message for that line hold every word
  stat KEY                the number after KEY= in the stats line
  filled OLD              is stdin OLD with only rows added
  voices                  a talk, every line that begins with `? ` cut to `?` (except `? that cannot be, after ...`)
  close RUN SAMPLE        are the counted answers as near to the worked-out ones as chance allows"""
import math, re, sys
def msgs(t):
    L = t.split("\n"); out = []
    for i, l in enumerate(L):
        m = re.match(r"(.+?):(\d+):(\d+): (.*\S)", l)
        if m: out.append((int(m[2]), int(m[3]), m[4], L[i + 1] if i + 1 < len(L) else "", L[i + 2] if i + 2 < len(L) else ""))
    return out
def answers(p):
    A = {}; q = ""; end = {}
    for l in open(p, encoding="utf-8"):
        l = l.rstrip("\n")
        if l.startswith("ask "): q = l; A[q] = {}
        elif l.startswith("  "): v, x = l.strip().rsplit(" ", 1); A[q][v] = float(x)
        elif l.startswith("seen "): end["seen"] = float(l.split()[1])
        elif l.startswith("kept "): end["kept"], end["of"] = int(l.split()[1]), int(l.split()[3])
    return A, end
def main(a):
    t = sys.stdin.read() if a[0] != "close" else ""
    if a[0] == "errors":
        S = open(a[1], encoding="utf-8").read().split("\n"); out = []
        for l, c, m, q, u in msgs(t):
            if q != "    " + S[l - 1]: out.append(f"{l}: the line shown is not line {l}"); continue
            k = re.fullmatch(r"( *)(\^+)\s*", u)
            if not k: out.append(f"{l}: no ^ line"); continue
            out.append(f"{l}:{c}:{len(k[2])}" if len(k[1]) == 4 + c - 1 else f"{l}:{c} but the ^ begin in column {len(k[1]) - 3}")
        return "\n".join(out) or "no message of the form FILE:LINE:COLUMN: text"
    if a[0] == "said":
        M = " / ".join(m for l, _, m, _, _ in msgs(t) if l == int(a[1])); miss = [w for w in a[2:] if not re.search(r"(?<![\w.])" + re.escape(w) + r"(?![\w.]*\w)", M)]
        return "said" if not miss else f"line {a[1]} says: {M or 'nothing'}; missing: {' '.join(miss)}"
    if a[0] == "stat": m = re.search(re.escape(a[1]) + r"=(\d+)", t); return m[1] if m else "no such number"
    if a[0] == "filled":
        O = open(a[1], encoding="utf-8").read().split("\n"); N = t.split("\n"); i = 0; new = 0
        for l in N:
            if i < len(O) and l == O[i]: i += 1
            elif re.search(r": flip\(0\.5\)\s*# was not written$", l): new += 1
            else: return f"changed line: {l}"
        return f"only rows added: {new}" if i == len(O) else f"line {i + 1} is gone"
    if a[0] == "voices": return "\n".join("?" if l.startswith("? ") and not l.startswith("? that cannot be, after") else l for l in t.rstrip("\n").split("\n"))
    if a[0] == "close":
        (A, e), (B, f) = answers(a[1]), answers(a[2]); n, k = f["of"], f["kept"]; s = e.get("seen", 1.0)
        if abs(k - n * s) > 5.5 * math.sqrt(n * s * (1 - s)) + 1: return f"kept {k} of {n}, expected about {n * s:.0f}"
        if list(A) != list(B): return "other questions"
        for q in A:
            if abs(sum(B[q].values()) - 1) > 1e-4: return f"{q}: does not add up to 1"
            for v in set(A[q]) | set(B[q]):
                p, g = A[q].get(v), B[q].get(v, 0.0)
                if p is None: return f"{q}: {v} is impossible"
                if abs(p - g) > 5.5 * math.sqrt(p * (1 - p) / k) + 3 / k: return f"{q}: {v} {g}, worked out {p}"
        return "as near as chance allows"
try: print(main(sys.argv[1:]))
except (OSError, ValueError, IndexError, KeyError) as e: print(f"cannot read it: {type(e).__name__} {e}")
