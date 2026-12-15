"""pciplan reference: venues, cells, relations, the conflict rules, assignment and a repair search (stdlib only)."""
import csv
import math
import random
from collections import defaultdict

LTE_RANGE = (252, 503)
NR_RANGE = (504, 1007)
W = {"collision": 100, "confusion": 50, "mod3": 5, "mod30": 1}
VN_RADIUS = 150.0
HO_MIN = 100


class Cell:
    __slots__ = ("id", "venue", "tech", "floor", "x", "y", "az", "carrier", "pci", "border", "vendor", "site", "local")

    def __init__(self, **k):
        for s in self.__slots__:
            setattr(self, s, k.get(s))

    def key(self):
        return (self.tech, self.carrier)


def hdist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


class Net:
    def __init__(self, cells, rels):
        self.cells = {c.id: c for c in cells}
        self.rels = set()          # directed configured relations (src, dst), any carrier
        for s, d in rels:
            self.rels.add((s, d))

    def neighbours(self, vn=False, measured=()):
        """undirected same-carrier neighbour sets"""
        nb = defaultdict(set)
        C = self.cells

        def add(a, b):
            if a == b or a not in C or b not in C:
                return
            if C[a].key() != C[b].key():
                return
            nb[a].add(b)
            nb[b].add(a)
        for s, d in self.rels:
            add(s, d)
        for s, d in measured:
            add(s, d)
        if vn:
            by = defaultdict(list)
            for c in C.values():
                by[(c.venue, c.key())].append(c)
            for grp in by.values():
                gx = defaultdict(list)
                for c in grp:
                    gx[(int(c.x // VN_RADIUS), int(c.y // VN_RADIUS))].append(c)
                for c in grp:
                    cx, cy = int(c.x // VN_RADIUS), int(c.y // VN_RADIUS)
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            for o in gx.get((cx + dx, cy + dy), ()):
                                if o.id > c.id and hdist(c, o) <= VN_RADIUS:
                                    add(c.id, o.id)
        return nb


def conflicts(net, nb):
    C = net.cells
    rows = set()
    for a, ns in nb.items():
        for b in ns:
            if a < b:
                pa, pb = C[a].pci, C[b].pci
                if pa is None or pb is None:
                    continue
                if pa == pb:
                    rows.add((a, b, "collision"))
                else:
                    if pa % 3 == pb % 3:
                        rows.add((a, b, "mod3"))
                    if C[a].tech == "LTE" and pa % 30 == pb % 30:
                        rows.add((a, b, "mod30"))
    for a, ns in nb.items():
        byp = defaultdict(list)
        for b in ns:
            if C[b].pci is not None:
                byp[C[b].pci].append(b)
        for p, lst in byp.items():
            if len(lst) > 1:
                lst.sort()
                for i in range(len(lst)):
                    for j in range(i + 1, len(lst)):
                        b, c = lst[i], lst[j]
                        if c not in nb[b]:
                            rows.add((b, c, "confusion"))
    return sorted(rows)


def totals(rows):
    t = {k: 0 for k in W}
    for _, _, k in rows:
        t[k] += 1
    t["score"] = sum(W[k] * v for k, v in t.items() if k in W)
    t["hard"] = t["collision"] + t["confusion"]
    return t


def cell_cost(net, nb, cid, p, hard_only=False):
    """weighted conflicts cell cid would have with PCI p"""
    C = net.cells
    me = C[cid]
    cost = 0
    for b in nb.get(cid, ()):
        pb = C[b].pci
        if pb is None:
            continue
        if pb == p:
            cost += W["collision"]
        elif not hard_only:
            if pb % 3 == p % 3:
                cost += W["mod3"]
            if me.tech == "LTE" and pb % 30 == p % 30:
                cost += W["mod30"]
    # confusion: another neighbour of one of my neighbours with the same PCI (not my neighbour)
    seen = set()
    for b in nb.get(cid, ()):
        for c in nb.get(b, ()):
            if c != cid and c not in seen and c not in nb.get(cid, ()) and C[c].pci == p:
                seen.add(c)
                cost += W["confusion"]
    return cost


def greedy(net, nb, todo, rng_range, avoid=frozenset(), rnd=None):
    """DSatur-like: most-constrained first, lowest-cost PCI, ties to the lowest PCI (or random)"""
    C = net.cells
    todo = list(todo)
    while todo:
        todo.sort(key=lambda c: (-len({C[b].pci for b in nb.get(c, ()) if C[b].pci is not None}), c))
        cid = todo.pop(0)
        best = None
        cands = list(range(rng_range[0], rng_range[1] + 1))
        if rnd:
            rnd.shuffle(cands)
        for p in cands:
            if p in avoid:
                continue
            k = cell_cost(net, nb, cid, p)
            if best is None or k < best[0]:
                best = (k, p)
                if k == 0:
                    break
        C[cid].pci = best[1]


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, hdr):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(hdr)
        for r in rows:
            w.writerow([r[h] if isinstance(r, dict) else r[i] for i, h in enumerate(hdr)])
