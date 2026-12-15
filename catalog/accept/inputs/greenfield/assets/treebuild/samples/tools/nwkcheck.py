#!/usr/bin/env python3
"""Tomás's Newick checker (stdlib only). Reads one tree, prints key=value lines.

usage: nwkcheck.py TREE.nwk [--splits] [--split A,B,C] [--pair A B] [--tip NAME] [--rf OTHER.nwk] [--line K] [--only KEY]

Always:  leaves, splits_nontrivial, max_children, nonfinite (nan/inf tokens in the text), total_length, rooted_root
         (1 if the outermost node has exactly 2 children)
--splits        one line per non-trivial bipartition: split=<names> support=<label|-> length=<edge length>
--split NAMES   split.present (0/1), split.support, split.length for that bipartition (either side, comma list)
--pair A B      pair = path length between two leaves
--tip NAME      root_to_tip = path length from the tree's root as written
--rf OTHER      rf (unrooted Robinson-Foulds, not halved) and branch_score (Kuhner-Felsenstein, terminal edges
                included) against another tree with the same leaves
--line K        read the K-th tree (1-based) of a multi-tree file
--only KEY      print just the value of KEY
A bipartition is written as the side NOT containing the alphabetically first leaf, names sorted, joined with '|'.
Rooted trees are read unrooted: the two edges at a 2-child root are one edge (lengths added).
"""
import math
import sys


class N:
    __slots__ = ("name", "length", "kids", "up")

    def __init__(self):
        self.name, self.length, self.kids, self.up = "", 0.0, [], None


def parse(text):
    i, n = 0, len(text)
    root = cur = N()
    nonfinite = 0

    def label():
        nonlocal i
        if i < n and text[i] == "'":
            i += 1
            out = []
            while i < n:
                if text[i] == "'":
                    if i + 1 < n and text[i + 1] == "'":
                        out.append("'")
                        i += 2
                        continue
                    i += 1
                    break
                out.append(text[i])
                i += 1
            return "".join(out)
        j = i
        while i < n and text[i] not in ",():;[":
            i += 1
        return text[j:i].strip()

    while i < n:
        c = text[i]
        if c == "[":
            i = text.index("]", i) + 1
        elif c == "(":
            k = N()
            k.up = cur
            cur.kids.append(k)
            cur = k
            i += 1
        elif c == ",":
            k = N()
            k.up = cur.up
            cur.up.kids.append(k)
            cur = k
            i += 1
        elif c == ")":
            cur = cur.up
            i += 1
        elif c == ":":
            i += 1
            j = i
            while i < n and text[i] not in ",();[":
                i += 1
            tok = text[j:i].strip()
            try:
                v = float(tok)
            except ValueError:
                v = float("nan")
            if not math.isfinite(v):
                nonfinite += 1
                v = 0.0
            cur.length = v
        elif c == ";":
            break
        elif c.isspace():
            i += 1
        else:
            cur.name = label()
    # the parser opened one wrapper level for the outermost "("
    if len(root.kids) == 1 and not root.name:
        root = root.kids[0]
        root.up = None
    return root, nonfinite


def walk(node):
    st = [node]
    while st:
        x = st.pop()
        yield x
        st.extend(x.kids)


def leaves_under(node, memo):
    if node in memo:
        return memo[node]
    s = frozenset([node.name]) if not node.kids else frozenset().union(*(leaves_under(k, memo) for k in node.kids))
    memo[node] = s
    return s


def splits(root):
    memo = {}
    allv = leaves_under(root, memo)
    first = min(allv)
    out = {}
    for x in walk(root):
        if x is root:
            continue
        side = leaves_under(x, memo)
        if first in side:
            side = allv - side
        key = "|".join(sorted(side))
        sup = x.name if x.kids else ""
        L, S = out.get(key, (0.0, ""))
        out[key] = (L + x.length, S or sup)
    return allv, out


def dist_to_root(node):
    d = 0.0
    while node.up is not None:
        d += node.length
        node = node.up
    return d


def path(a, b):
    anc = {}
    d, x = 0.0, a
    while x is not None:
        anc[id(x)] = d
        d += x.length
        x = x.up
    d, x = 0.0, b
    while id(x) not in anc:
        d += x.length
        x = x.up
    return d + anc[id(x)]


def read_tree(path_, k):
    text = open(path_, encoding="utf-8-sig").read()
    trees = [t.strip() + ";" for t in text.split(";") if t.strip()]
    return trees[k - 1]


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    opt = lambda f: a[a.index(f) + 1] if f in a else None
    only = opt("--only")
    k = int(opt("--line") or 1)
    text = read_tree(a[0], k)
    root, nonfin = parse(text)
    allv, sp = splits(root)
    nontriv = {s: v for s, v in sp.items() if 1 < s.count("|") + 1 < len(allv) - 1}
    lines = [f"leaves={len(allv)}", f"splits_nontrivial={len(nontriv)}",
             f"max_children={max(len(x.kids) for x in walk(root))}", f"nonfinite={nonfin}",
             f"total_length={sum(x.length for x in walk(root) if x is not root):.6f}",
             f"rooted_root={1 if len(root.kids) == 2 else 0}"]
    if "--splits" in a:
        for s in sorted(nontriv):
            L, S = nontriv[s]
            lines.append(f"split={s} support={S or '-'} length={L:.6f}")
    if "--split" in a:
        want = set(x.strip() for x in opt("--split").split(","))
        other = allv - want
        key = "|".join(sorted(want if min(allv) not in want else other))
        hit = sp.get(key)
        lines += [f"split.present={1 if hit else 0}", f"split.support={(hit[1] or '-') if hit else '-'}",
                  f"split.length={hit[0]:.6f}" if hit else "split.length=-"]
    byname = {x.name: x for x in walk(root) if not x.kids}
    if "--pair" in a:
        i = a.index("--pair")
        lines.append(f"pair={path(byname[a[i + 1]], byname[a[i + 2]]):.6f}")
    if "--tip" in a:
        lines.append(f"root_to_tip={dist_to_root(byname[opt('--tip')]):.6f}")
    if "--rf" in a:
        r2, _ = parse(read_tree(opt("--rf"), 1))
        allv2, sp2 = splits(r2)
        if allv2 != allv:
            lines.append("rf=leaf sets differ")
        else:
            nt2 = {s for s in sp2 if 1 < s.count("|") + 1 < len(allv) - 1}
            lines.append(f"rf={len(set(nontriv) ^ nt2)}")
            keys = set(sp) | set(sp2)
            bs = math.sqrt(sum((sp.get(s, (0.0, ""))[0] - sp2.get(s, (0.0, ""))[0]) ** 2 for s in keys))
            lines.append(f"branch_score={bs:.6f}")
    for ln in lines:
        key, _, val = ln.partition("=")
        if only is None:
            print(ln)
        elif key == only:
            print(val)


if __name__ == "__main__":
    main()
