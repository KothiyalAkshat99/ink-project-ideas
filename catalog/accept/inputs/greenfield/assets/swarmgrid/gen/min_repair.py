#!/usr/bin/env python3
"""Proves the number of changed robots a second way: every smaller group of robots is tried, all its positions together, step by step, the others driving as planned.
usage: min_repair.py PLAN NAME@T   (in the folder the plan's paths are meant for). Prints the smallest number, or `more than 2`, and who cannot get home at all."""
import os, sys
from itertools import combinations, product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "check_inputs/tools")); sys.dont_write_bytecode = True
import gridcheck as g
def main(plan, what):
    f, t, P = g.plan(plan); F = g.Floor(f); T = g.team(t); b, k = what.split("@"); k = int(k); A = dict(P); spot = g.at(A[b], k); Z = {n: z or [s] for n, s, z in T}; N = [n for n, _ in P if n != b]; L = max(max(map(len, A.values())), F.last) + 2
    def adv(n, c, i):
        while i < len(Z[n]) and Z[n][i] == c: i += 1
        return i
    def feasible(S, others=True):
        s = []
        for n in S:
            i = 0
            for x in range(k + 1): i = adv(n, g.at(A[n], x), i)
            s.append((g.at(A[n], k), i))
        fix = [A[n] for n in N if n not in S] if others else []; now = {tuple(s)}; t = k; old = None
        for p in fix:
            if any(g.at(p, i) == spot for i in range(k, L)): return False
        while now:
            if t >= L:
                if any(all(i == len(Z[n]) and c == Z[n][-1] for n, (c, i) in zip(S, x)) for x in now): return True
                if old is not None and now <= old: return False
                old = now | (old or set())
            taken = {g.at(p, t + 1) for p in fix} | {spot}; swap = {(g.at(p, t + 1), g.at(p, t)) for p in fix}; nx = set()
            for x in now:
                opts = [[(d, adv(n, d, i)) for d in F.nb(c) + [c] if d not in taken and (d == c or (c, d) not in swap) and not F.closed(d, t + 1)] for n, (c, i) in zip(S, x)]
                for y in product(*opts):
                    if len(S) == 2 and (y[0][0] == y[1][0] or (y[0][0] == x[1][0] and y[1][0] == x[0][0])): continue
                    nx.add(y)
            now = nx; t += 1
        return False
    stuck = [n for n in N if not feasible((n,), False)]
    if stuck: return "cannot: " + " ".join(stuck)
    D = [n for n in N if any(g.at(A[n], i) == spot for i in range(k, L))]
    for e in range(len(D), 3):
        if e == 0: return "0"
        for X in combinations([n for n in N if n not in D], e - len(D)):
            if feasible(tuple(D) + X): return str(e)
    return "more than 2"
if __name__ == "__main__": print(main(*sys.argv[1:]))
