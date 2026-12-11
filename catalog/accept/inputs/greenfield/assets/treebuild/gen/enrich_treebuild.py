#!/usr/bin/env python3
"""Enrichment 2026-12-07 for treebuild: new inputs + truth for the `(new)` and stretch checks.

Called from gen_treebuild.py main() after the original sessions (it receives their in-memory objects, so the original
RNG stream is untouched). Every new random choice uses its own random.Random(<seed>) / numpy Generator(<seed>).
Only NEW files are written; nothing here rewrites an existing sample or truth file.

Truth is computed by reference implementations written here independently of any builder: exact Fractions where the
arithmetic is rational (NJ/UPGMA steps, counts), float64 closed forms for log distances, Gotoh DP with integer scores,
Felsenstein pruning with coordinate-wise branch/parameter optimisation for the ML table.
"""
import csv, io, json, math, os, random
from fractions import Fraction
import numpy as np

import gen_treebuild as G

NUC = "ACGT"
TS = ({"A", "G"}, {"C", "T"})


# ======================================================================= small helpers

def wjson(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def wtext(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def fmt(x, d=10):
    return "NA" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


# ======================================================================= Newick + splits

class T:
    """Plain tree node for parsed Newick: name (leaf) / label (internal support), length (None if absent)."""
    def __init__(self):
        self.name, self.label, self.length, self.children = None, None, None, []


def parse_newick(s):
    s = s.strip()
    i = 0

    def ws():
        nonlocal i
        while i < len(s) and s[i] in " \t\r\n":
            i += 1

    def token():
        nonlocal i
        ws()
        if i < len(s) and s[i] == "'":
            i += 1
            out = []
            while True:
                if s[i] == "'":
                    if i + 1 < len(s) and s[i + 1] == "'":
                        out.append("'")
                        i += 2
                        continue
                    i += 1
                    break
                out.append(s[i])
                i += 1
            return "".join(out)
        j = i
        while i < len(s) and s[i] not in "(),:;":
            i += 1
        return s[j:i].strip()

    def node():
        nonlocal i
        ws()
        n = T()
        if s[i] == "(":
            i += 1
            while True:
                n.children.append(node())
                ws()
                if s[i] == ",":
                    i += 1
                    continue
                if s[i] == ")":
                    i += 1
                    break
            lab = token()
            n.label = lab or None
        else:
            n.name = token()
        ws()
        if i < len(s) and s[i] == ":":
            i += 1
            j = i
            while i < len(s) and s[i] not in "(),;":
                i += 1
            n.length = float(s[j:i])
        return n
    return node()


def leafnames(n):
    if not n.children:
        return [n.name]
    out = []
    for c in n.children:
        out += leafnames(c)
    return out


def from_gnode(gn):
    """Convert gen_treebuild.Node to T."""
    t = T()
    t.length = gn.length
    if gn.children:
        t.children = [from_gnode(c) for c in gn.children]
        t.label = gn.name
    else:
        t.name = gn.name
    return t


def to_graph(root):
    """Unrooted graph: adj[u] = {v: (length, label)}; a degree-2 root is suppressed (its two edges merged).
    Leaves are keyed by name, internal nodes by int ids."""
    adj, cnt = {}, [0]

    def key(n):
        if not n.children:
            return n.name
        cnt[0] += 1
        return cnt[0]

    def add(u, v, ln, lab):
        adj.setdefault(u, {})[v] = (ln, lab)
        adj.setdefault(v, {})[u] = (ln, lab)

    def rec(n, k):
        adj.setdefault(k, {})
        for c in n.children:
            ck = key(c)
            add(k, ck, c.length if c.length is not None else None, c.label if c.children else None)
            rec(c, ck)
    rk = key(root)
    rec(root, rk)
    if len(adj[rk]) == 2:
        (a, (la, sa)), (b, (lb, sb)) = adj[rk].items()
        del adj[a][rk], adj[b][rk], adj[rk]
        ln = None if la is None or lb is None else la + lb
        lab = sa if sa is not None else sb
        add(a, b, ln, lab)
    return adj


def side(adj, u, v):
    """Leaves reachable from v without crossing edge u-v."""
    out, stack, seen = set(), [(v, u)], set()
    while stack:
        x, frm = stack.pop()
        if isinstance(x, str):
            out.add(x)
        for y in adj[x]:
            if y != frm:
                stack.append((y, x))
    return frozenset(out)


def splits(adj, trivial=False):
    """{split: (length, label)}; split = frozenset side NOT containing the alphabetically first leaf."""
    leaves = sorted(k for k in adj if isinstance(k, str))
    ref, allset = leaves[0], frozenset(leaves)
    out = {}
    for u in adj:
        for v, (ln, lab) in adj[u].items():
            if str(u) > str(v) and not (isinstance(u, str) or isinstance(v, str)):
                continue
            s = side(adj, u, v)
            if ref in s:
                s = allset - s
            if len(s) <= 1 or len(s) >= len(leaves) - 1:
                if not trivial or len(s) != 1:
                    continue
            out[s] = (ln, lab)
    return out


def write_unrooted(adj, digits=6, labels=True):
    """Newick of an unrooted graph, rooted at the neighbour of the alphabetically first leaf."""
    leaves = sorted(k for k in adj if isinstance(k, str))
    first = leaves[0]
    (top, (l0, _)), = adj[first].items()

    def rec(x, frm):
        if isinstance(x, str):
            s = G.q(x)
        else:
            parts = [rec(y, x) + (f":{adj[x][y][0]:.{digits}f}" if adj[x][y][0] is not None else "")
                     for y in sorted(adj[x], key=lambda y: min(side(adj, x, y))) if y != frm]
            s = "(" + ",".join(parts) + ")"
            lab = adj[x][frm][1] if frm is not None else None
            if labels and lab is not None and frm is not None:
                s += str(lab)
        return s
    parts = [G.q(first) + (f":{l0:.{digits}f}" if l0 is not None else "")]
    for y in sorted(adj[top], key=lambda y: min(side(adj, top, y))):
        if y == first:
            continue
        ln = adj[top][y][0]
        parts.append(rec(y, top) + (f":{ln:.{digits}f}" if ln is not None else ""))
    return "(" + ",".join(parts) + ");"


def split_key(s):
    return "|".join(sorted(s))


# ======================================================================= alignment helpers

def info(seqs):
    names = list(seqs)
    L = len(seqs[names[0]])
    var = pis = 0
    cnt = {c: 0 for c in NUC}
    for i in range(L):
        col = [seqs[k][i] for k in names if seqs[k][i] in NUC]
        c = {x: col.count(x) for x in set(col)}
        if len(c) >= 2:
            var += 1
            if sum(1 for v in c.values() if v >= 2) >= 2:
                pis += 1
    for v in seqs.values():
        for ch in v:
            if ch in cnt:
                cnt[ch] += 1
    tot = sum(cnt.values())
    return {"taxa": len(names), "sites": L, "variable_sites": var, "parsimony_informative_sites": pis,
            "base_counts": cnt, "base_freqs": {k: v / tot for k, v in cnt.items()},
            "base_freqs_exact": {k: str(Fraction(v, tot)) for k, v in cnt.items()},
            "rule": "variable = >=2 distinct A/C/G/T in the column (gaps/ambiguity ignored); informative = >=2 "
                    "states each in >=2 sequences; frequencies over all A/C/G/T characters of the alignment"}


def pair_counts(a, b):
    n = d = p1 = p2 = q = 0
    for x, y in zip(a, b):
        if x in NUC and y in NUC:
            n += 1
            if x != y:
                d += 1
                if {x, y} == {"A", "G"}:
                    p1 += 1
                elif {x, y} == {"C", "T"}:
                    p2 += 1
                else:
                    q += 1
    return n, d, p1, p2, q


def tn93(a, b, pi, alpha=None):
    n, d, p1c, p2c, qc = pair_counts(a, b)
    if n == 0:
        return float("nan")
    P1, P2, Q = p1c / n, p2c / n, qc / n
    pA, pC, pG, pT = pi
    pR, pY = pA + pG, pC + pT
    x1 = 1 - pR * P1 / (2 * pA * pG) - Q / (2 * pR)
    x2 = 1 - pY * P2 / (2 * pC * pT) - Q / (2 * pY)
    x3 = 1 - Q / (2 * pR * pY)
    if min(x1, x2, x3) <= 0:
        return float("nan")
    c1, c2 = pA * pG / pR, pC * pT / pY
    c3 = pR * pY - pA * pG * pY / pR - pC * pT * pR / pY
    if alpha is None:
        f = lambda x: -math.log(x)
    else:
        f = lambda x: alpha * (x ** (-1 / alpha) - 1)
    return 2 * c1 * f(x1) + 2 * c2 * f(x2) + 2 * c3 * f(x3)


def f81(a, b, pi):
    n, d, *_ = pair_counts(a, b)
    B = 1 - sum(x * x for x in pi)
    p = d / n
    return float("nan") if p >= B else -B * math.log(1 - p / B)


def freqs(seqs):
    cnt = {c: 0 for c in NUC}
    for v in seqs.values():
        for ch in v:
            if ch in cnt:
                cnt[ch] += 1
    tot = sum(cnt.values())
    return [cnt[c] / tot for c in NUC]


def matrix_text(names, m, d=10):
    out = io.StringIO()
    out.write("," + ",".join(f'"{n}"' for n in names) + "\n")
    for i, n in enumerate(names):
        out.write(f'"{n}",' + ",".join(fmt(float(x), d) for x in m[i]) + "\n")
    return out.getvalue()


def pairwise_matrix(seqs, fn):
    names = list(seqs)
    m = np.zeros((len(names), len(names)))
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            m[i, j] = m[j, i] = fn(seqs[names[i]], seqs[names[j]])
    return names, m


# ======================================================================= Gotoh (integer scores)

NEG = -10 ** 9


def gotoh(a, b, sc, go, ge, free_end=False, band=None, want_aln=True):
    """Global affine alignment. Gap of length k costs go + (k-1)*ge. free_end: leading/trailing gaps cost 0.
    band=(lo, hi): only cells with lo <= j - i <= hi. Returns (score, aligned_a, aligned_b)."""
    n, m = len(a), len(b)
    M = [[NEG] * (m + 1) for _ in range(n + 1)]
    X = [[NEG] * (m + 1) for _ in range(n + 1)]  # a_i against gap
    Y = [[NEG] * (m + 1) for _ in range(n + 1)]  # gap against b_j
    M[0][0] = 0
    for i in range(1, n + 1):
        X[i][0] = 0 if free_end else -(go + (i - 1) * ge)
    for j in range(1, m + 1):
        Y[0][j] = 0 if free_end else -(go + (j - 1) * ge)
    for i in range(1, n + 1):
        ai = a[i - 1]
        Mi, Xi, Yi, Mp, Xp, Yp = M[i], X[i], Y[i], M[i - 1], X[i - 1], Y[i - 1]
        jlo, jhi = 1, m
        if band:
            jlo, jhi = max(1, i + band[0]), min(m, i + band[1])
        for j in range(jlo, jhi + 1):
            s = sc(ai, b[j - 1])
            Mi[j] = s + max(Mp[j - 1], Xp[j - 1], Yp[j - 1])
            Xi[j] = max(Mp[j] - go, Xp[j] - ge, Yp[j] - go)
            Yi[j] = max(Mi[j - 1] - go, Yi[j - 1] - ge, Xi[j - 1] - go)
    # end cell
    if free_end:
        best, bi, bj = NEG - 1, n, m
        for i in range(n + 1):
            v = max(M[i][m], X[i][m], Y[i][m])
            if v > best:
                best, bi, bj = v, i, m
        for j in range(m + 1):
            v = max(M[n][j], X[n][j], Y[n][j])
            if v > best:
                best, bi, bj = v, n, j
    else:
        bi, bj = n, m
        best = max(M[n][m], X[n][m], Y[n][m])
    if not want_aln:
        return best, None, None
    ra, rb = [], []
    if free_end:
        for i in range(n, bi, -1):
            ra.append(a[i - 1]); rb.append("-")
        for j in range(m, bj, -1):
            ra.append("-"); rb.append(b[j - 1])
    i, j = bi, bj
    v = max(M[i][j], X[i][j], Y[i][j])
    st = 0 if M[i][j] == v else (1 if X[i][j] == v else 2)
    while i > 0 or j > 0:
        if i == 0:
            ra.append("-"); rb.append(b[j - 1]); j -= 1
            continue
        if j == 0:
            ra.append(a[i - 1]); rb.append("-"); i -= 1
            continue
        if st == 0:
            prev = M[i][j] - sc(a[i - 1], b[j - 1])
            st = 0 if M[i - 1][j - 1] == prev else (1 if X[i - 1][j - 1] == prev else 2)
            ra.append(a[i - 1]); rb.append(b[j - 1]); i -= 1; j -= 1
        elif st == 1:
            v = X[i][j]
            st = 0 if M[i - 1][j] - go == v else (1 if X[i - 1][j] - ge == v else 2)
            ra.append(a[i - 1]); rb.append("-"); i -= 1
        else:
            v = Y[i][j]
            st = 0 if M[i][j - 1] - go == v else (2 if Y[i][j - 1] - ge == v else 1)
            ra.append("-"); rb.append(b[j - 1]); j -= 1
    return best, "".join(reversed(ra)), "".join(reversed(rb))


def sp_check(aln_a, aln_b, a, b):
    assert aln_a.replace("-", "") == a and aln_b.replace("-", "") == b


def score_alignment(x, y, sc, go, ge, free_end):
    """Re-score a pairwise alignment (independent check of the DP value)."""
    tot, k, L = 0, 0, len(x)
    first = min(next(i for i in range(L) if x[i] != "-"), next(i for i in range(L) if y[i] != "-"))
    while k < L:
        if x[k] != "-" and y[k] != "-":
            tot += sc(x[k], y[k]); k += 1
            continue
        which = 0 if x[k] == "-" else 1
        j = k
        while j < L and (x[j] == "-" if which == 0 else y[j] == "-") and not (x[j] == "-" and y[j] == "-"):
            j += 1
        g = j - k
        terminal = (k == 0 or all(c == "-" for c in (x if which == 0 else y)[:k]) or
                    j == L or all(c == "-" for c in (x if which == 0 else y)[j:]))
        if not (free_end and terminal):
            tot -= go + (g - 1) * ge
        k = j
    return tot


# ======================================================================= distances (vectorised, for bootstrap)

def encode(seqs):
    names = list(seqs)
    lut = {c: i for i, c in enumerate(NUC)}
    return names, np.array([[lut.get(c, -1) for c in seqs[k]] for k in names], dtype=np.int8)


def dist_from_codes(X, model, alpha=0.5):
    a, b = X[:, None, :], X[None, :, :]
    valid = (a >= 0) & (b >= 0)
    n = valid.sum(2).astype(float)
    diff = valid & (a != b)
    ts = diff & ((a % 2) == (b % 2))
    p = diff.sum(2) / n
    P = ts.sum(2) / n
    Qv = p - P
    with np.errstate(divide="ignore", invalid="ignore"):
        if model == "p":
            D = p
        elif model == "k2p":
            a1, a2 = 1 - 2 * P - Qv, 1 - 2 * Qv
            D = np.where((a1 > 0) & (a2 > 0), -0.5 * np.log(a1) - 0.25 * np.log(a2), np.nan)
        elif model == "k2p_gamma":
            a1, a2 = 1 - 2 * P - Qv, 1 - 2 * Qv
            D = np.where((a1 > 0) & (a2 > 0),
                         alpha / 2 * (a1 ** (-1 / alpha) + 0.5 * a2 ** (-1 / alpha) - 1.5), np.nan)
    np.fill_diagonal(D, 0.0)
    return D


def nj_splits(names, D):
    return splits(to_graph(from_gnode(G.nj(names, D))))


# ======================================================================= S1

def s1(out, truth, ctx):
    c = ctx["s1"]
    seqs = c["seqs"]
    names = list(seqs)
    t = {"info_frogs24": info(seqs)}
    # same numbers from the PHYLIP file as stored
    phy = read_phylip_interleaved(f"{out}/s1/frogs24.phy") if os.path.exists(f"{out}/s1/frogs24.phy") else None
    if phy:
        pi = info(phy)
        assert {k: pi[k] for k in ("taxa", "sites", "variable_sites", "parsimony_informative_sites")} == \
            {k: t["info_frogs24"][k] for k in ("taxa", "sites", "variable_sites", "parsimony_informative_sites")}
        t["info_frogs24_phy_equal"] = True
    t["per_seq"] = {k: {"length": len(v), "gaps": v.count("-"),
                        "ambiguous": sum(1 for ch in v if ch not in NUC and ch != "-")} for k, v in seqs.items()}
    # JC69 / p / K2P NA bookkeeping and the reference NJ trees that ARE defined
    _, mjc = G.dist_matrix(seqs, "jc")
    _, mk2 = G.dist_matrix(seqs, "k2p")
    nk = [(names[i], names[j]) for i in range(24) for j in range(i + 1, 24) if math.isnan(mk2[i, j])]
    t["k2p_na_pairs"] = len(nk)
    t["jc_na_pairs"] = int(sum(1 for i in range(24) for j in range(i + 1, 24) if math.isnan(mjc[i, j])))
    t["nj_k2p_note"] = (f"s1.json nj_k2p is all 'nan': {len(nk)} frogs24 pairs have K2P undefined (1-2P-Q <= 0), "
                        "so K2P NJ must stop with an NA error, not write NaN; JC and p are defined for every pair")
    t["nj_jc"] = G.newick(G.nj(names, mjc))
    _, mp = G.dist_matrix(seqs, "p")
    t["nj_p"] = G.newick(G.nj(names, mp))
    sa = c["sat"]
    n, d, *_ = pair_counts(sa["Saturada_A"], sa["Saturada_B"])
    t["sat_pair"] = {"sites": n, "differences": d, "p": d / n, "jc": "NA", "k2p": "NA"}
    t["pair_list_rows"] = len(names) * (len(names) - 1) // 2
    t["calcaratus_vs_roseus_note"] = ("frogs24 has no E. calcaratus record (only 'TM031 Eupsophus roseus ''Puyehue'''); "
                                      "P/Q counts for every pair are in s1e_pair_counts.csv, and a real "
                                      "E. calcaratus vs E. roseus pair is in data/s2/rates.fasta (truth s2e.json)")
    wjson(f"{truth}/s1e.json", t)
    # pair counts + long pair list
    rows = ["taxon1,taxon2,sites,differences,transitions_P,transversions_Q,p,jc,k2p"]
    for i in range(24):
        for j in range(i + 1, 24):
            n, d, p1, p2, q = pair_counts(seqs[names[i]], seqs[names[j]])
            rows.append(f'"{names[i]}","{names[j]}",{n},{d},{p1 + p2},{q},{fmt(mp[i, j])},{fmt(mjc[i, j])},'
                        f'{fmt(mk2[i, j])}')
    wtext(f"{truth}/s1e_pair_counts.csv", "\n".join(rows) + "\n")


def read_phylip_interleaved(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    ntax, L = map(int, lines[0].split())
    names, seqs = [], []
    k = 1
    for _ in range(ntax):
        names.append(lines[k][:10].strip())
        seqs.append(lines[k][11:].replace(" ", ""))
        k += 1
    while k < len(lines):
        if not lines[k].strip():
            k += 1
            continue
        for t in range(ntax):
            seqs[t] += lines[k][11:].replace(" ", "")
            k += 1
    out = dict(zip(names, seqs))
    assert all(len(v) == L for v in out.values())
    return out


# ======================================================================= S2

def s2(out, truth, ctx):
    c = ctx["s2"]
    gappy = c["gappy"]
    pi = freqs(gappy)
    t = {"base_freqs_whole_alignment": dict(zip(NUC, pi)), "deletion": "pairwise (sites where both are A/C/G/T)"}
    names, mt = pairwise_matrix(gappy, lambda a, b: tn93(a, b, pi))
    _, mtg = pairwise_matrix(gappy, lambda a, b: tn93(a, b, pi, 0.5))
    _, mf = pairwise_matrix(gappy, lambda a, b: f81(a, b, pi))
    wtext(f"{truth}/s2e_tn93_pairwise.csv", matrix_text(names, mt))
    wtext(f"{truth}/s2e_tn93_gamma05_pairwise.csv", matrix_text(names, mtg))
    wtext(f"{truth}/s2e_f81_pairwise.csv", matrix_text(names, mf))
    t["tn93_na_pairs_gappy"] = int(np.isnan(mt[np.triu_indices(len(names), 1)]).sum())
    # overlap
    ov = np.zeros((len(names), len(names)), int)
    rows = ["taxon1,taxon2,shared_sites"]
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            ov[i, j] = ov[j, i] = pair_counts(gappy[names[i]], gappy[names[j]])[0]
            rows.append(f'"{names[i]}","{names[j]}",{ov[i, j]}')
    wtext(f"{truth}/s2e_overlap.csv", "\n".join(rows) + "\n")
    iu = ov[np.triu_indices(len(names), 1)]
    t["min_overlap_na_pairs"] = {str(N): int((iu < N).sum()) for N in (300, 500, 540, 550, 560, 570, 580, 590)}
    t["min_overlap_rule"] = "pair is NA when shared A/C/G/T sites < N"
    t["overlap_range"] = [int(iu.min()), int(iu.max())]
    # TN93 log-argument <= 0 fixture
    rng = random.Random(2202)
    base = [rng.choice(NUC) for _ in range(200)]
    b2 = list(base)
    idx = rng.sample(range(200), 200)
    purine_pos = [k for k in idx if base[k] in "AG"][:60]
    for k in purine_pos:
        b2[k] = "G" if base[k] == "A" else "A"
    third = list(base)
    for k in rng.sample(range(200), 12):
        third[k] = rng.choice([x for x in NUC if x != base[k]])
    na = {"NA_pair_1": "".join(base), "NA_pair_2": "".join(b2), "Control_3": "".join(third)}
    G.fasta(f"{out}/s2/tn93_na.fasta", na)
    pin = freqs(na)
    nm = list(na)
    t["tn93_na_fixture"] = {
        "file": "data/s2/tn93_na.fasta",
        "pairs": {f"{nm[i]}|{nm[j]}": {"tn93": fmt(tn93(na[nm[i]], na[nm[j]], pin)),
                                         "k2p": fmt(G.dist_matrix({"a": na[nm[i]], "b": na[nm[j]]}, "k2p")[1][0, 1]),
                                         "counts_n_d_P1_P2_Q": list(pair_counts(na[nm[i]], na[nm[j]]))}
                  for i in range(3) for j in range(i + 1, 3)},
        "base_freqs": dict(zip(NUC, pin)),
        "note": "NA_pair_1 vs NA_pair_2: 60 A<->G transitions in 200 sites; the purine log argument of TN93 is <= 0 "
                "-> NA with a warning, while p (0.30) and K2P stay defined; Control_3 = NA_pair_1 with 12 changes"}
    # WPGMA / UPGMA heights on ties.csv (exact Fractions)
    tn, T = c["ties"]
    t["ties_upgma_steps"] = cluster_steps(tn, T, "upgma")
    t["ties_wpgma_steps"] = cluster_steps(tn, T, "wpgma")
    t["cluster_tie_rule"] = "first minimum in row-major order of the current matrix; merged cluster appended last"
    # rates.fasta: unequal rates, UPGMA misplaces B. taeniata
    t["rates"] = rates_fixture(out)
    wjson(f"{truth}/s2e.json", t)


def cluster_steps(names, D, method):
    D = [[Fraction(int(round(x * 10 ** 6)), 10 ** 6) for x in row] for row in D]
    cl = [(n, 1, Fraction(0)) for n in names]
    steps = []
    while len(cl) > 1:
        n = len(cl)
        best = None
        for i in range(n):
            for j in range(n):
                if i != j and (best is None or D[i][j] < best[0]):
                    best = (D[i][j], i, j)
        _, i, j = best
        if i > j:
            i, j = j, i
        h = D[i][j] / 2
        (a, sa, ha), (b, sb, hb) = cl[i], cl[j]
        steps.append({"join": [a, b], "height": str(h), "height_float": float(h),
                      "branch_a": float(h - ha), "branch_b": float(h - hb)})
        if method == "upgma":
            row = [(D[i][k] * sa + D[j][k] * sb) / (sa + sb) for k in range(n)]
        else:
            row = [(D[i][k] + D[j][k]) / 2 for k in range(n)]
        keep = [k for k in range(n) if k not in (i, j)]
        newD = [[D[x][y] for y in keep] + [row[x]] for x in keep]
        newD.append([row[x] for x in keep] + [Fraction(0)])
        D = newD
        cl = [cl[k] for k in keep] + [(f"({a},{b})", sa + sb, h)]
    return steps


def rates_fixture(out):
    """8 named frogs; B. taeniata on a long (fast) branch so UPGMA attaches it wrongly while NJ is right."""
    nm = {"Bt": "Batrachyla_taeniata", "Bl": "Batrachyla_leptopus", "Ba": "Batrachyla_antartandica",
          "Bn": "Batrachyla_nibaldoi", "Er": "Eupsophus_roseus", "Ec": "Eupsophus_calcaratus",
          "Ev": "Eupsophus_vertebralis", "An": "Alsodes_norae"}

    def mk(name, ln, ch=()):
        n = G.Node(nm.get(name, name), ln, list(ch))
        return n
    for attempt in range(200):
        rng = np.random.default_rng(2200 + attempt)
        bt = mk("Bt", 0.30)
        bat = G.Node(None, 0.05, [G.Node(None, 0.02, [bt, mk("Bl", 0.03)]),
                                  G.Node(None, 0.02, [mk("Ba", 0.03), mk("Bn", 0.03)])])
        eup = G.Node(None, 0.06, [G.Node(None, 0.01, [mk("Er", 0.045), mk("Ec", 0.045)]), mk("Ev", 0.05)])
        root = G.Node(None, None, [G.Node(None, 0.03, [bat, eup]), mk("An", 0.15)])
        seqs = G.simulate(rng, root, 700)
        order = [nm[k] for k in ("Er", "Ec", "Ev", "Bl", "Bt", "Ba", "Bn", "An")]
        seqs = {k: seqs[k] for k in order}
        names, mp = G.dist_matrix(seqs, "p")
        _, mk2 = G.dist_matrix(seqs, "k2p")
        up = G.upgma(names, mp)
        njt = G.nj(names, mk2)
        bat_set = frozenset(nm[k] for k in ("Bt", "Bl", "Ba", "Bn"))
        up_cl = set(G.clades(up))
        njs = set(splits(to_graph(from_gnode(njt))))
        tru = set(splits(to_graph(from_gnode(root))))
        if bat_set not in up_cl and njs == tru:
            break
    else:
        raise RuntimeError("rates fixture not found")
    G.fasta(f"{out}/s2/rates.fasta", seqs)
    pi = freqs(seqs)
    i, j = names.index("Eupsophus_calcaratus"), names.index("Eupsophus_roseus")
    n, d, p1, p2, q = pair_counts(seqs[names[i]], seqs[names[j]])
    _, mf = pairwise_matrix(seqs, lambda a, b: f81(a, b, pi))
    return {"file": "data/s2/rates.fasta", "seed": 2200 + attempt, "true_tree": G.newick(root),
            "upgma_p": G.newick(up), "nj_k2p": G.newick(njt),
            "batrachyla_monophyletic_in_upgma": False, "nj_topology_equals_true": True,
            "calcaratus_vs_roseus": {"sites": n, "transitions_P": p1 + p2, "transversions_Q": q,
                                     "k2p": float(mk2[i, j]), "p": float(mp[i, j])},
            "f81": {f"{names[a]}|{names[b]}": float(mf[a, b]) for a in range(8) for b in range(a + 1, 8)},
            "base_freqs": dict(zip(NUC, pi))}


# ======================================================================= S10 (NJ / UPGMA steps on textbook5)

def nj_steps(names, D):
    D = [[Fraction(int(round(x))) if float(x).is_integer() else Fraction(x) for x in row] for row in D]
    nodes = list(names)
    steps = []
    while len(nodes) > 3:
        n = len(nodes)
        r = [sum(row) for row in D]
        Q = [[(n - 2) * D[i][j] - r[i] - r[j] if i != j else None for j in range(n)] for i in range(n)]
        best = None
        for i in range(n):
            for j in range(n):
                if i != j and (best is None or Q[i][j] < best[0]):
                    best = (Q[i][j], i, j)
        qmin, i, j = best
        if i > j:
            i, j = j, i
        ties = sorted({tuple(sorted((a, b))) for a in range(n) for b in range(n) if a != b and Q[a][b] == qmin})
        li = D[i][j] / 2 + (r[i] - r[j]) / (2 * (n - 2))
        lj = D[i][j] - li
        steps.append({"taxa": list(nodes), "Q": [[None if x is None else str(x) for x in row] for row in Q],
                      "Q_float": [[None if x is None else float(x) for x in row] for row in Q],
                      "join": [nodes[i], nodes[j]], "branch": {nodes[i]: str(li), nodes[j]: str(lj)},
                      "Q_min": str(qmin), "tied_pairs": [[nodes[a], nodes[b]] for a, b in ties]})
        du = [(D[i][k] + D[j][k] - D[i][j]) / 2 for k in range(n)]
        keep = [k for k in range(n) if k not in (i, j)]
        newD = [[D[x][y] for y in keep] + [du[x]] for x in keep]
        newD.append([du[x] for x in keep] + [Fraction(0)])
        D = newD
        nodes = [nodes[k] for k in keep] + [f"({nodes[i]},{nodes[j]})"]
    la = (D[0][1] + D[0][2] - D[1][2]) / 2
    steps.append({"final_three": nodes, "branch": {nodes[0]: str(la), nodes[1]: str(D[0][1] - la),
                                                   nodes[2]: str(D[0][2] - la)}})
    return steps


def s10(out, truth, ctx):
    tb, T = ctx["s1"]["textbook"]
    st = nj_steps(tb, T)
    t = {"nj_steps_textbook5": st,
         "tie_rule": "pair = first minimum of Q in row-major order of the current matrix (i<j); joined node appended "
                     "last; ties listed per step",
         "nj_textbook5_plain": G.newick(G.nj(tb, T)),
         "upgma_steps_textbook5": cluster_steps(tb, T, "upgma")}
    wjson(f"{truth}/s10e.json", t)


# ======================================================================= driver

def enrich(out, truth, real, ctx):
    os.makedirs(truth, exist_ok=True)
    s1(out, truth, ctx)
    s2(out, truth, ctx)
    s10(out, truth, ctx)
    for name in ("s3", "s4", "s5", "s6", "s7", "s8"):
        fn = globals().get(name)
        if fn:
            fn(out, truth, real, ctx)


# ======================================================================= S3 (reference alignment, base35/new5)

DNA_SC = (2, -3, 8, 1)  # match, mismatch, gap open (first gap position), gap extend


def dna_sc(x, y):
    if x not in NUC or y not in NUC:
        return 0
    return DNA_SC[0] if x == y else DNA_SC[1]


def kmer_votes(a, b, k=8):
    idx = {}
    for i in range(len(a) - k + 1):
        idx.setdefault(a[i:i + k], []).append(i)
    votes = {}
    for j in range(len(b) - k + 1):
        for i in idx.get(b[j:j + k], ()):
            votes[j - i] = votes.get(j - i, 0) + 1
    if not votes:
        return 0, None
    d = max(sorted(votes), key=lambda x: votes[x])
    return votes[d], d


def star_align(centre_name, seqs, sc, go, ge, banded=True):
    """Star alignment: every sequence aligned to the centre (free end gaps); insertion blocks merged; leading
    overhang right-justified, internal/trailing insertions left-justified."""
    c = seqs[centre_name]
    Lc = len(c)
    per = {}
    for k, s in seqs.items():
        if k == centre_name:
            per[k] = (list(c), [""] * (Lc + 1), None)
            continue
        band = None
        if banded:
            _, d = kmer_votes(c, s)
            band = (d - 40, d + 40)
        score, ac, as_ = gotoh(c, s, sc, go, ge, free_end=True, band=band)
        sp_check(ac, as_, c, s)
        cols, ins, p = [], [""] * (Lc + 1), 0
        for x, y in zip(ac, as_):
            if x == "-":
                ins[p] += y
            else:
                cols.append(y)
                p += 1
        per[k] = (cols, ins, (score, ac, as_))
    maxins = [max(len(per[k][1][p]) for k in seqs) for p in range(Lc + 1)]
    rows = {}
    for k in seqs:
        cols, ins, _ = per[k]
        out = []
        for p in range(Lc + 1):
            blk = ins[p]
            pad = "-" * (maxins[p] - len(blk))
            out.append(pad + blk if p == 0 else blk + pad)
            if p < Lc:
                out.append(cols[p])
        rows[k] = "".join(out)
    for k in seqs:
        assert rows[k].replace("-", "") == seqs[k], k
    return rows, per


def drop_allgap(rows):
    names = list(rows)
    L = len(rows[names[0]])
    keep = [i for i in range(L) if any(rows[k][i] != "-" for k in names)]
    return {k: "".join(rows[k][i] for i in keep) for k in names}


def s3(out, truth, real, ctx):
    c = ctx["s3"]
    reads, revname = c["reads"], c["notes"]["revcomp"]
    trimmed, ntrim = {}, {}
    for k, v in reads.items():
        t = v.strip("N")
        ntrim[k] = [len(v) - len(v.lstrip("N")), len(v) - len(v.rstrip("N"))]
        trimmed[k] = t
    centre = max(trimmed, key=lambda k: (len(trimmed[k]), k))
    flipped = []
    for k, v in trimmed.items():
        if k == centre:
            continue
        f, _ = kmer_votes(trimmed[centre], v)
        r, _ = kmer_votes(trimmed[centre], G.revcomp(v))
        if r > f:
            flipped.append(k)
            trimmed[k] = G.revcomp(v)
    assert flipped == [revname], flipped
    ref40, per = star_align(centre, trimmed, dna_sc, DNA_SC[2], DNA_SC[3])
    G.fasta(f"{truth}/s3e_ref_alignment40.fasta", ref40)
    names = list(reads)
    pool = [k for k in names if k not in (revname, centre)]
    new5 = sorted(random.Random(3003).sample(pool, 5), key=names.index)
    base = drop_allgap({k: ref40[k] for k in names if k not in new5})
    G.fasta(f"{out}/s3/base35_aligned.fasta", base)
    G.fasta(f"{out}/s3/new5.fasta", {k: reads[k] for k in new5}, width=70)
    L = len(next(iter(base.values())))
    gapfrac = [Fraction(sum(1 for k in base if base[k][i] == "-"), len(base)) for i in range(L)]
    thr = {}
    for tv in ("0", "0.1", "0.2", "0.25", "0.5", "0.75", "0.9", "1"):
        thr[tv] = sum(1 for g in gapfrac if g <= Fraction(tv))
    removed05 = [i + 1 for i, g in enumerate(gapfrac) if g > Fraction(1, 2)]
    complete = sum(1 for i in range(L) if all(base[k][i] in NUC for k in base))
    # percent identity on base35
    bn = list(base)
    pid = np.zeros((35, 35))
    for i in range(35):
        for j in range(35):
            n, d, *_ = pair_counts(base[bn[i]], base[bn[j]])
            pid[i, j] = 100.0 * (n - d) / n if n else float("nan")
    wtext(f"{truth}/s3e_base35_percent_identity.csv", matrix_text(bn, pid, 6))
    # codon check: indels vs the centre (COI reference) whose length is not a multiple of 3, inside the overlap
    codon_flags = {}
    for k in base:
        if k == centre:
            continue
        _, ac, as_ = per[k][2]
        runs = []
        core_lo = max(len(ac) - len(ac.lstrip("-")), len(as_) - len(as_.lstrip("-")))
        core_hi = len(ac) - max(len(ac) - len(ac.rstrip("-")), len(as_) - len(as_.rstrip("-")))
        i = core_lo
        while i < core_hi:
            if ac[i] == "-" or as_[i] == "-":
                w = 0 if ac[i] == "-" else 1
                j = i
                while j < core_hi and (ac[j] == "-" if w == 0 else as_[j] == "-"):
                    j += 1
                runs.append(j - i)
                i = j
            else:
                i += 1
        bad = [r for r in runs if r % 3]
        if bad:
            codon_flags[k] = bad
    # exact DNA Gotoh pair scores (full DP, both conventions of end gaps)
    pairs = [(names[0], names[1]), (names[2], names[9]), (centre, names[20])]
    pscores = {}
    for x, y in pairs:
        a, b = trimmed[x], trimmed[y]
        sf, xa, ya = gotoh(a, b, dna_sc, DNA_SC[2], DNA_SC[3], free_end=True)
        sg, xg, yg = gotoh(a, b, dna_sc, DNA_SC[2], DNA_SC[3], free_end=False)
        assert score_alignment(xa, ya, dna_sc, DNA_SC[2], DNA_SC[3], True) == sf
        assert score_alignment(xg, yg, dna_sc, DNA_SC[2], DNA_SC[3], False) == sg
        pscores[f"{x}|{y}"] = {"free_end_gaps": sf, "end_gaps_penalised": sg}
    t = {"terminal_N_trimmed_[lead,trail]": {k: v for k, v in ntrim.items() if v != [0, 0]},
         "reverse_complemented": revname, "centre_read": centre,
         "reference_alignment40": "truth/s3e_ref_alignment40.fasta (star alignment on the longest trimmed read, "
                                  "banded Gotoh, free end gaps; N tails trimmed, revcomp read re-oriented)",
         "base35": {"file": "data/s3/base35_aligned.fasta", "rows": len(base), "columns": L,
                    "row_order": "raw40 order minus new5", "built_from": "reference_alignment40 rows, all-gap columns dropped"},
         "new5": new5, "new5_rule": "random.Random(3003).sample of raw40 names excluding the revcomp read and the centre",
         "kept_columns_by_max_gap_fraction": thr,
         "gap_filter_rule": "keep a column when (#'-' in the column)/35 <= threshold",
         "removed_columns_at_0.5": removed05,
         "complete_deletion_sites": complete,
         "complete_deletion_note": "columns with no gap and no N/ambiguity; equals kept at threshold 0 only if no "
                                   "internal N/ambiguity",
         "codon_indel_flags": codon_flags,
         "codon_rule": "pairwise alignment of each read to the centre read: internal indel runs (inside the overlap) "
                       "whose length is not a multiple of 3",
         "dna_scoring": {"match": DNA_SC[0], "mismatch": DNA_SC[1], "gap_open": DNA_SC[2], "gap_extend": DNA_SC[3],
                         "gap_cost": "open + (k-1)*extend for a gap of length k", "N/ambiguity": 0},
         "gotoh_pairs_trimmed_reads": pscores}
    wjson(f"{truth}/s3e.json", t)


# ======================================================================= S4 (bootstrap trees, published, jackknife)

def strip_lengths(adj):
    return {u: {v: (None, None) for v in nb} for u, nb in adj.items()}


def boot_trees(names, X, col_lists, model):
    trees, spl = [], []
    for cols in col_lists:
        D = dist_from_codes(X[:, cols], model)
        if np.isnan(D).any():
            raise RuntimeError("NA distance in a replicate")
        nt = G.nj(names, D)
        g = to_graph(from_gnode(nt))
        trees.append(write_unrooted(strip_lengths(g), 6, labels=False))
        spl.append(set(splits(g)))
    return trees, spl


def support(target, spl):
    return {s: 100.0 * sum(1 for r in spl if s in r) / len(spl) for s in target}


def nni_swap(tree, weak):
    """Rooted G.Node tree: at the internal node whose clade == weak, swap its second child with its sibling."""
    def rec(n, parent):
        for c in n.children:
            if c.children and frozenset(x.name for x in c.leaves()) == weak and n is not None:
                sib = [x for x in n.children if x is not c][0]
                ci = n.children.index(sib)
                moved = c.children[1]
                c.children[1], n.children[ci] = sib, moved
                return True
            if rec(c, n):
                return True
        return False
    assert rec(tree, None)
    return tree


def copy_node(n):
    return G.Node(n.name, n.length, [copy_node(c) for c in n.children])


def s4(out, truth, real, ctx):
    c = ctx["s4"]
    seqs, tree, cols = c["seqs"], c["tree"], c["cols"]
    names, X = encode(seqs)
    assert (X >= 0).all()
    true_spl = set(splits(to_graph(from_gnode(tree))))
    boot = [list(r) for r in cols]
    rnd = random.Random(4004)
    jack = [sorted(rnd.sample(range(658), 329)) for _ in range(100)]
    wtext(f"{out}/s4/jack.txt", "".join(" ".join(str(k + 1) for k in row) + "\n" for row in jack))
    res = {}
    for model in ("k2p", "p", "k2p_gamma"):
        trees, spl = boot_trees(names, X, boot, model)
        if model == "k2p":  # stored for the default model only (size); p / gamma supports are in s4e.json
            wtext(f"{truth}/s4e_boot_trees_{model}.nwk", "\n".join(trees) + "\n")
        res[model] = spl
    jres = {}
    for model in ("k2p", "p"):
        trees, spl = boot_trees(names, X, jack, model)
        if model == "k2p":
            wtext(f"{truth}/s4e_jack_trees_{model}.nwk", "\n".join(trees) + "\n")
        jres[model] = spl
    sup_true = {m: support(true_spl, res[m]) for m in res}
    # published tree: true tree with the weakest true clade (K2P bootstrap) NNI-swapped
    rooted_cl = {frozenset(cl) for cl in G.clades(tree)}
    allset = frozenset(names)

    def as_split(cl):
        ref = sorted(names)[0]
        return allset - cl if ref in cl else cl
    cand = [cl for cl in rooted_cl if 2 <= len(cl) <= 57 and as_split(cl) in true_spl]
    weak = min(cand, key=lambda cl: (sup_true["k2p"][as_split(cl)], sorted(cl)))
    pub = nni_swap(copy_node(tree), weak)
    pub.length = None
    pub_newick = G.newick(pub) + ";\n"
    wtext(f"{out}/s4/published.nwk", pub_newick)
    pub_spl = set(splits(to_graph(from_gnode(pub))))
    new_spl = pub_spl - true_spl
    t = {"models": "k2p (default), p, k2p_gamma (alpha 0.5); NJ reference = gen_treebuild.nj (Studier-Keppler, "
                   "negative branches -> 0 with the sibling adjusted)",
         "bootstrap_file": "data/s4/cols.txt (1-based columns with replacement, 100 lines)",
         "replicate_trees": "truth/s4e_boot_trees_k2p.nwk (topology only, one line per cols.txt replicate)",
         "split_convention": "bipartition written as the side NOT containing the alphabetically first taxon "
                             f"({sorted(names)[0]}), taxa sorted, joined by '|'",
         "true_tree_support": {m: {split_key(s): v for s, v in sorted(sup_true[m].items(), key=lambda x: split_key(x[0]))}
                               for m in sup_true},
         "true_splits_ge95": {m: sum(1 for v in sup_true[m].values() if v >= 95) for m in sup_true},
         "true_splits_lt70": {m: sum(1 for v in sup_true[m].values() if v < 70) for m in sup_true},
         "published": {"file": "data/s4/published.nwk",
                       "made_by": "true tree, NNI swap at the weakest true clade (k2p cols.txt support)",
                       "swapped_clade": sorted(weak), "contradicted_splits": sorted(split_key(s) for s in new_spl),
                       "support_onto": {m: {split_key(s): v for s, v in sorted(support(pub_spl, res[m]).items(),
                                                                             key=lambda x: split_key(x[0]))}
                                        for m in res}},
         "jackknife": {"file": "data/s4/jack.txt", "rule": "delete-half: 329 of 658 columns without replacement, "
                       "random.Random(4004), 1-based sorted", "replicate_trees": "truth/s4e_jack_trees_k2p.nwk (topology only)",
                       "support_true": {m: {split_key(s): v for s, v in sorted(support(true_spl, jres[m]).items(),
                                                                                key=lambda x: split_key(x[0]))}
                                        for m in jres},
                       "support_published": {m: {split_key(s): v for s, v in sorted(support(pub_spl, jres[m]).items(),
                                                                                     key=lambda x: split_key(x[0]))}
                                             for m in jres}}}
    wjson(f"{truth}/s4e.json", t)
    # support table: every split seen in the cols.txt replicates (k2p and p)
    for m in ("k2p", "p"):
        cnt = {}
        for r in res[m]:
            for s in r:
                cnt[s] = cnt.get(s, 0) + 1
        rows = ["bipartition,count,percent"]
        for s, k in sorted(cnt.items(), key=lambda x: (-x[1], split_key(x[0]))):
            rows.append(f'"{split_key(s)}",{k},{100.0 * k / 100:.1f}')
        wtext(f"{truth}/s4e_support_table_{m}.csv", "\n".join(rows) + "\n")
    # reference NJ tree of the full data with k2p bootstrap labels -> s5 input
    D = dist_from_codes(X, "k2p")
    g = to_graph(from_gnode(G.nj(names, D)))
    full = splits(g)
    sup = support(set(full), res["k2p"])
    for u in g:
        for v in list(g[u]):
            if isinstance(u, str) or isinstance(v, str):
                continue
            s = side(g, u, v)
            ref = sorted(names)[0]
            s = allset - s if ref in s else s
            g[u][v] = (g[u][v][0], int(round(sup[s])))
    ctx["s4e"] = {"names": names, "tree": tree, "nj_graph": g, "nj_support": sup, "boot_k2p": res["k2p"]}


# ======================================================================= S5 (groups, prune, root-to-tip)

def prune(adj, drop):
    adj = {u: dict(v) for u, v in adj.items()}
    merged = []
    for d in drop:
        (nb,) = adj[d]
        del adj[nb][d], adj[d]
        work = [nb]
        while work:
            x = work.pop()
            if x not in adj or isinstance(x, str):
                continue
            if len(adj[x]) == 1:
                (y,) = adj[x]
                del adj[y][x], adj[x]
                work.append(y)
            elif len(adj[x]) == 2:
                (a, (la, sa)), (b, (lb, sb)) = adj[x].items()
                del adj[a][x], adj[b][x], adj[x]
                if sa is not None and sb is not None and sa != sb:
                    merged.append((a, b, sa, sb))
                lab = sa if sb is None else (sb if sa is None else max(sa, sb))
                adj[a][b] = adj[b][a] = (la + lb, lab)
                work += [a, b]
    return adj, merged


def midpoint_root(adj):
    leaves = sorted(k for k in adj if isinstance(k, str))

    def dists(src):
        d, st = {src: 0.0}, [src]
        par = {src: None}
        while st:
            x = st.pop()
            for y, (l, _) in adj[x].items():
                if y not in d:
                    d[y] = d[x] + l
                    par[y] = x
                    st.append(y)
        return d, par
    best = (-1, None, None)
    for a in leaves:
        d, _ = dists(a)
        for b in leaves:
            if b > a and d[b] > best[0] + 1e-12:
                best = (d[b], a, b)
    L, a, b = best
    d, par = dists(a)
    path = [b]
    while path[-1] != a:
        path.append(par[path[-1]])
    path = path[::-1]  # a ... b
    half, acc = L / 2, 0.0
    for x, y in zip(path, path[1:]):
        l = adj[x][y][0]
        if acc + l >= half:
            return {"edge": [str(x), str(y)], "from_a": half - acc, "a": a, "b": b, "diameter": L, "x": x, "y": y}
        acc += l


def root_to_tip_graph(adj, rp):
    x, y, off = rp["x"], rp["y"], rp["from_a"]
    l = adj[x][y][0]
    out = {}

    def walk(s, frm, base):
        st = [(s, frm, base)]
        while st:
            u, f, b = st.pop()
            if isinstance(u, str):
                out[u] = b
            for v, (lv, _) in adj[u].items():
                if v != f:
                    st.append((v, u, b + lv))
    walk(x, y, off)
    walk(y, x, l - off)
    return out


def root_to_tip_rooted(n, acc=0.0, out=None):
    out = {} if out is None else out
    if not n.children:
        out[n.name] = acc
    for c in n.children:
        root_to_tip_rooted(c, acc + c.length, out)
    return out


def s5(out, truth, real, ctx):
    c = ctx["s4e"]
    names, tree, g = c["names"], c["tree"], c["nj_graph"]
    wtext(f"{out}/s5/frogs60_nj_k2p_boot.nwk", write_unrooted(g, 6) + "\n")
    # 5 groups = 5 clades of the true tree (split the largest clade until 5)
    parts = [tree]
    while len(parts) < 5:
        big = max((p for p in parts if p.children), key=lambda p: (len(p.leaves()), sorted(x.name for x in p.leaves())))
        parts.remove(big)
        parts += big.children
    parts.sort(key=lambda p: (-len(p.leaves()), sorted(x.name for x in p.leaves())[0]))
    gnames = ["Eupsophus roseus", "Eupsophus vertebralis", "Eupsophus migueli", "Batrachyla taeniata", "Alsodes norae"]
    grp = {}
    for gname, p in zip(gnames, parts):
        for lf in p.leaves():
            grp[lf.name] = gname
    rnd = random.Random(5005)
    victim = rnd.choice(sorted(names))
    stem = victim.split("_", 1)
    misspelled = stem[0] + "_" + stem[1][:2] + stem[1][3] + stem[1][2] + stem[1][4:] if len(stem[1]) > 4 else victim + "x"
    rows = ["name,group"]
    order = list(names)
    rnd.shuffle(order)
    for nm in order:
        rows.append(f"{misspelled if nm == victim else nm},{grp[nm]}")
    wtext(f"{out}/s5/groups.csv", "\n".join(rows) + "\n")
    csv_counts = {gn: sum(1 for v in grp.values() if v == gn) for gn in gnames}
    drawn = {gn: csv_counts[gn] - (1 if grp[victim] == gn else 0) for gn in gnames}
    # prune: keep only the Eupsophus groups
    drop = sorted(n for n in names if not grp[n].startswith("Eupsophus"))
    pr, merged = prune(g, drop)
    pspl = splits(pr, trivial=True)
    orig = c["nj_support"]
    keep = frozenset(n for n in names if n not in drop)
    # independent check: path length between any two kept leaves is unchanged by pruning
    def pathlen(adj, a, b):
        d, st = {a: 0.0}, [a]
        while st:
            x = st.pop()
            for y, (l, _) in adj[x].items():
                if y not in d:
                    d[y] = d[x] + l
                    st.append(y)
        return d[b]
    kk = sorted(keep)
    for a, b in [(kk[0], kk[-1]), (kk[1], kk[5]), (kk[3], kk[7])]:
        assert abs(pathlen(g, a, b) - pathlen(pr, a, b)) < 1e-9
    rp = midpoint_root(g)
    t = {"groups_csv": "data/s5/groups.csv", "groups": gnames, "group_rule": "5 clades of the s4 true tree "
         "(largest clade split until 5)", "csv_counts": csv_counts, "misspelled": {"csv_name": misspelled,
         "real_leaf": victim, "group": grp[victim]}, "drawn_leaf_counts_per_group": drawn,
         "uncoloured_leaves": [victim],
         "prune": {"input": "data/s5/frogs60_nj_k2p_boot.nwk (reference NJ, K2P, full frogs60; internal labels = "
                            "k2p bootstrap % from cols.txt)",
                   "drop": drop, "kept": len(keep), "newick": write_unrooted(pr, 9),
                   "splits": {split_key(s): {"length": v[0], "support": v[1]} for s, v in
                              sorted(pspl.items(), key=lambda x: split_key(x[0]))},
                   "merged_edges_with_different_support": [[str(a), str(b), sa, sb] for a, b, sa, sb in merged],
                   "merge_rule": "suppressed degree-2 node: lengths summed; support = the larger of the two (only "
                                 "matters for the edges listed above)"},
         "root_to_tip_true_tree": root_to_tip_rooted(tree),
         "midpoint_root_nj": {k: (v if not isinstance(v, (int,)) or isinstance(v, bool) else v)
                              for k, v in rp.items() if k not in ("x", "y")},
         "root_to_tip_midpoint_nj": root_to_tip_graph(g, rp)}
    wjson(f"{truth}/s5e.json", t)


# ======================================================================= S6 (cyt b DNA/protein, BLOSUM62, translation)

BLOSUM62_ROWS = """\
A  4 -1 -2 -2  0 -1 -1  0 -2 -1 -1 -1 -1 -2 -1  1  0 -3 -2  0 -2 -1  0 -4
R -1  5  0 -2 -3  1  0 -2  0 -3 -2  2 -1 -3 -2 -1 -1 -3 -2 -3 -1  0 -1 -4
N -2  0  6  1 -3  0  0  0  1 -3 -3  0 -2 -3 -2  1  0 -4 -2 -3  3  0 -1 -4
D -2 -2  1  6 -3  0  2 -1 -1 -3 -4 -1 -3 -3 -1  0 -1 -4 -3 -3  4  1 -1 -4
C  0 -3 -3 -3  9 -3 -4 -3 -3 -1 -1 -3 -1 -2 -3 -1 -1 -2 -2 -1 -3 -3 -2 -4
Q -1  1  0  0 -3  5  2 -2  0 -3 -2  1  0 -3 -1  0 -1 -2 -1 -2  0  3 -1 -4
E -1  0  0  2 -4  2  5 -2  0 -3 -3  1 -2 -3 -1  0 -1 -3 -2 -2  1  4 -1 -4
G  0 -2  0 -1 -3 -2 -2  6 -2 -4 -4 -2 -3 -3 -2  0 -2 -2 -3 -3 -1 -2 -1 -4
H -2  0  1 -1 -3  0  0 -2  8 -3 -3 -1 -2 -1 -2 -1 -2 -2  2 -3  0  0 -1 -4
I -1 -3 -3 -3 -1 -3 -3 -4 -3  4  2 -3  1  0 -3 -2 -1 -3 -1  3 -3 -3 -1 -4
L -1 -2 -3 -4 -1 -2 -3 -4 -3  2  4 -2  2  0 -3 -2 -1 -2 -1  1 -4 -3 -1 -4
K -1  2  0 -1 -3  1  1 -2 -1 -3 -2  5 -1 -3 -1  0 -1 -3 -2 -2  0  1 -1 -4
M -1 -1 -2 -3 -1  0 -2 -3 -2  1  2 -1  5  0 -2 -1 -1 -1 -1  1 -3 -1 -1 -4
F -2 -3 -3 -3 -2 -3 -3 -3 -1  0  0 -3  0  6 -4 -2 -2  1  3 -1 -3 -3 -1 -4
P -1 -2 -2 -1 -3 -1 -1 -2 -2 -3 -3 -1 -2 -4  7 -1 -1 -4 -3 -2 -2 -1 -2 -4
S  1 -1  1  0 -1  0  0  0 -1 -2 -2  0 -1 -2 -1  4  1 -3 -2 -2  0  0  0 -4
T  0 -1  0 -1 -1 -1 -1 -2 -2 -1 -1 -1 -1 -2 -1  1  5 -2 -2  0 -1 -1  0 -4
W -3 -3 -4 -4 -2 -2 -3 -2 -2 -3 -2 -3 -1  1 -4 -3 -2 11  2 -3 -4 -3 -2 -4
Y -2 -2 -2 -3 -2 -1 -2 -3  2 -1 -1 -2 -1  3 -3 -2 -2  2  7 -1 -3 -2 -1 -4
V  0 -3 -3 -3 -1 -2 -2 -3 -3  3  1 -2  1 -1 -2 -2  0 -3 -1  4 -3 -2 -1 -4
B -2 -1  3  4 -3  0  1 -1  0 -3 -4  0 -3 -3 -2  0 -1 -4 -3 -3  4  1 -1 -4
Z -1  0  0  1 -3  3  4 -2  0 -3 -3  1 -1 -3 -1  0 -1 -3 -2 -2  1  4 -1 -4
X  0 -1 -1 -1 -2 -1 -1 -1 -1 -1 -1 -1 -1 -1 -2  0  0 -2 -1 -1 -1 -1 -1 -4
* -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4 -4  1
"""
AA = "ARNDCQEGHILKMFPSTWYVBZX*"


def blosum62():
    rows = [r.split() for r in BLOSUM62_ROWS.strip("\n").split("\n")]
    assert [r[0] for r in rows] == list(AA)
    m = {(AA[i], AA[j]): int(rows[i][j + 1]) for i in range(24) for j in range(24)}
    assert all(m[(a, b)] == m[(b, a)] for a in AA for b in AA), "BLOSUM62 not symmetric"
    diag = dict(A=4, R=5, N=6, D=6, C=9, Q=5, E=5, G=6, H=8, I=4, L=4, K=5, M=5, F=6, P=7, S=4, T=5, W=11, Y=7, V=4)
    assert all(m[(k, k)] == v for k, v in diag.items())
    return m


def blosum_text(drop_row=None):
    head = ("#  Matrix made by matblas from blosum62.iij\n#  * column uses minimum score\n"
            "#  BLOSUM Clustered Scoring Matrix in 1/2 Bit Units\n#  Blocks Database = /data/blocks_5.0/blocks.dat\n"
            "#  Cluster Percentage: >= 62\n#  Entropy =   0.6979, Expected =  -0.5209\n")
    cols = "   " + "  ".join(AA) + "\n"
    rows = []
    for r in BLOSUM62_ROWS.strip("\n").split("\n"):
        f = r.split()
        if f[0] == drop_row:
            continue
        rows.append(f[0] + " " + " ".join(f"{int(x):2d}" for x in f[1:]) + "\n")
    return head + cols + "".join(rows)


def codon_table():
    bases, aas, code, i = "TCAG", "FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSS**VVVVAAAADDEEGGGG", {}, 0
    for a in bases:
        for b in bases:
            for c in bases:
                code[a + b + c] = aas[i]
                i += 1
    return code


def translate(s, code):
    return "".join(code.get(s[j:j + 3], "X") for j in range(0, len(s) - len(s) % 3, 3))


def s6(out, truth, real, ctx):
    B = blosum62()
    code = codon_table()
    assert code["TGA"] == "W" and code["AGA"] == "*" and code["AGG"] == "*" and code["ATA"] == "M"
    recs = list(G.read_fasta(os.path.join(real, "eupsophus_cytb.fasta")).items())[:25]
    nm = lambda k: k.split()[0] + "_" + k.split()[2][:6]
    # frame: the offset with no internal stop; ties (short contaminant records) -> the frame whose protein shares
    # most 4-mers with the in-frame reference record QZ301150.1
    ref = dict(recs)
    refkey = next(k for k in ref if k.startswith("QZ301150.1"))
    ref_p = translate(ref[refkey][2:], code)
    ref4 = {ref_p[i:i + 4] for i in range(len(ref_p) - 3)}
    frames, dna, prot = {}, {}, {}
    for k, v in recs:
        cand = []
        for f in range(3):
            p = translate(v[f:], code)
            stops = p[:-1].count("*")
            share = sum(1 for i in range(len(p) - 3) if p[i:i + 4] in ref4)
            cand.append((stops, -share, f))
        f = min(cand)[2]
        frames[nm(k)] = {"frame_offset_0based": f, "internal_stops_per_frame": [c[0] for c in cand]}
        seq = v[f:]
        seq = seq[:len(seq) - len(seq) % 3]
        dna[nm(k)] = seq
        prot[nm(k)] = translate(seq, code)
    G.fasta(f"{out}/s6/cytb_dna.fasta", dna)
    n_codons = {k: [j // 3 + 1 for j in range(0, len(v), 3) if any(ch not in NUC for ch in v[j:j + 3])]
                for k, v in dna.items()}
    n_codons = {k: v for k, v in n_codons.items() if v}
    assert n_codons, "need at least one ambiguous codon"
    clean = {k: p.rstrip("*") for k, p in prot.items()}
    assert all("*" not in p for p in clean.values())
    G.fasta(f"{out}/s6/cytb_prot.fasta", clean)
    wtext(f"{out}/s6/blosum62.txt", blosum_text())
    wtext(f"{out}/s6/blosum62_missing_row.txt", blosum_text(drop_row="W"))
    # frame-auto fixture: the non-contaminant records exactly as downloaded (various start frames)
    raw = {nm(k): v for k, v in recs if "UNVERIFIED" not in k}
    G.fasta(f"{out}/s6/cytb_frames.fasta", raw)
    frame_truth = {}
    for k, v in raw.items():
        st = [translate(v[f:], code)[:-1].count("*") for f in range(3)]
        assert st.count(0) == 1, (k, st)
        frame_truth[k] = st.index(0) + 1
    sc = lambda x, y: B.get((x, y), B[("X", "X")])
    # protein pair scores (BLOSUM62, open 10 incl. first position, extend 1) + alternate convention open+k*extend
    keys = list(clean)
    pairs = [(keys[5], keys[6]), (keys[4], keys[20]), (keys[0], keys[12])]
    pscore = {}
    for a, b in pairs:
        r = {}
        for fe in (False, True):
            s1_, xa, xb = gotoh(clean[a], clean[b], sc, 10, 1, free_end=fe)
            assert score_alignment(xa, xb, sc, 10, 1, fe) == s1_
            s2_, *_ = gotoh(clean[a], clean[b], sc, 11, 1, free_end=fe, want_aln=False)
            r["free_end_gaps" if fe else "end_gaps_penalised"] = {"gap_k=10+(k-1)": s1_, "gap_k=10+k": s2_}
        pscore[f"{a}|{b}"] = r
    # reference protein alignment: star on the longest protein, full Gotoh, free end gaps
    centre = max(clean, key=lambda k: (len(clean[k]), k))
    refaln, _ = star_align(centre, clean, sc, 10, 1, banded=False)
    G.fasta(f"{truth}/s6e_ref_protein_alignment.fasta", refaln)
    an = list(refaln)
    pd = np.zeros((25, 25)); po = np.zeros((25, 25)); ki = np.zeros((25, 25))
    for i in range(25):
        for j in range(i + 1, 25):
            n = d = 0
            for x, y in zip(refaln[an[i]], refaln[an[j]]):
                if x not in "-X" and y not in "-X":
                    n += 1
                    d += x != y
            p = d / n if n else float("nan")
            pd[i, j] = pd[j, i] = p
            po[i, j] = po[j, i] = -math.log(1 - p) if p < 1 else float("nan")
            arg = 1 - p - 0.2 * p * p
            ki[i, j] = ki[j, i] = -math.log(arg) if arg > 0 else float("nan")
    wtext(f"{truth}/s6e_protein_p.csv", matrix_text(an, pd))
    wtext(f"{truth}/s6e_protein_poisson.csv", matrix_text(an, po))
    wtext(f"{truth}/s6e_protein_kimura.csv", matrix_text(an, ki))
    iup = ctx["s6"]["iupac"]
    amb = {k: {ch: v.count(ch) for ch in sorted(set(v) - set(NUC + "-"))} for k, v in iup.items()}
    t = {"translation_rule": "vertebrate mitochondrial code (NCBI table 2): TGA=W, AGA/AGG='*', ATA=M; any codon "
                             "containing N or another IUPAC code -> X; stop symbol '*'",
         "cytb_dna": "data/s6/cytb_dna.fasta: the 25 GenBank-style records cytb_prot_unaligned.fasta was made from, cut to "
                     "the reading frame (offset below) and to whole codons",
         "frames": frames, "translations": prot, "ambiguous_codons_1based": n_codons,
         "cytb_prot": "data/s6/cytb_prot.fasta = translations without the terminal stop (in-frame protein set)",
         "old_protein_file_note": "data/s6/cytb_prot_unaligned.fasta was translated from offset 0 without a frame "
                                  "check: 21 of 25 records are in the wrong frame (internal '*'); kept unchanged, "
                                  "use cytb_prot.fasta for protein alignment checks",
         "frame_auto": {"file": "data/s6/cytb_frames.fasta (21 non-contaminant records as downloaded)",
                        "frame_1based": frame_truth, "rule": "the single frame without internal stops"},
         "blosum62": {"file": "data/s6/blosum62.txt (NCBI layout)", "broken": "data/s6/blosum62_missing_row.txt "
                      "(row W missing) -> error naming W"},
         "protein_pair_scores": pscore,
         "protein_scoring": "BLOSUM62; residue outside the table scored as X; gap of length k = 10+(k-1) (open -10 "
                            "counts the first position, extend -1); alternative convention 10+k also given",
         "ref_protein_alignment": "truth/s6e_ref_protein_alignment.fasta (star on longest, full Gotoh, free end gaps)",
         "protein_distances": "truth/s6e_protein_{p,poisson,kimura}.csv on the reference alignment, pairwise "
                              "deletion of '-' and X; Kimura d = -ln(1 - p - 0.2 p^2)",
         "iupac_counts": amb, "n_counts": {k: v.count("N") for k, v in iup.items()},
         "drop_above_N_threshold": {"threshold_100": [k for k, v in iup.items() if v.count("N") > 100]}}
    wjson(f"{truth}/s6e.json", t)


# ======================================================================= S7 (ML on the fixed tree)

class Lik:
    """Felsenstein pruning on an unrooted graph (edges keyed by frozenset{u,v}); HKY family, mean-rate Gamma."""

    def __init__(self, adj, seqs):
        self.adj = {u: list(v) for u, v in adj.items()}
        self.bl = {}
        for u in adj:
            for v, (l, _) in adj[u].items():
                self.bl[frozenset((u, v))] = l
        names = sorted(k for k in adj if isinstance(k, str))
        self.L = len(seqs[names[0]])
        code = {c: i for i, c in enumerate(NUC)}
        self.tip = {}
        for k in names:
            v = np.zeros((self.L, 4))
            for i, ch in enumerate(seqs[k]):
                if ch in code:
                    v[i, code[ch]] = 1
                else:
                    v[i] = 1
            self.tip[k] = v
        self.rootleaf = names[0]

    def set_model(self, kappa, pi, alpha, ncat):
        self.pi = np.array(pi)
        Q = G.hky_Q(kappa, self.pi)
        w, V = np.linalg.eig(Q)
        self.w, self.V, self.Vi = np.real(w), np.real(V), np.real(np.linalg.inv(V))
        self.rates = [1.0] if alpha is None else G.gamma_rates(alpha, ncat)

    def P(self, t, r):
        return (self.V * np.exp(self.w * t * r)) @ self.Vi

    def msg(self, u, frm, r):
        if isinstance(u, str) and frm is not None:
            return self.tip[u]
        acc = np.ones((self.L, 4))
        for v in self.adj[u]:
            if v == frm:
                continue
            acc = acc * (self.msg(v, u, r) @ self.P(self.bl[frozenset((u, v))], r).T)
        return acc

    def edge_parts(self, u, v):
        return [(self.msg(u, v, r), self.msg(v, u, r)) for r in self.rates]

    def site_lik_edge(self, parts, t):
        s = np.zeros(self.L)
        for (A, Bv), r in zip(parts, self.rates):
            s += ((A * self.pi) * (Bv @ self.P(t, r).T)).sum(1)
        return s / len(self.rates)

    def site_lnl(self):
        e = next(iter(self.bl))
        u, v = sorted(e, key=str)
        return np.log(self.site_lik_edge(self.edge_parts(u, v), self.bl[e]))

    def lnl(self):
        return float(self.site_lnl().sum())


def golden(f, lo, hi, tol=1e-9, it=200):
    """Maximise unimodal f on [lo, hi]."""
    g = (math.sqrt(5) - 1) / 2
    a, b = lo, hi
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = f(c), f(d)
    for _ in range(it):
        if abs(b - a) < tol * (1 + abs(a)):
            break
        if fc > fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = f(d)
    x = (a + b) / 2
    return x, f(x)


def optimise(lk, kappa, pi, alpha, ncat, opt_kappa, opt_alpha, rounds=60):
    lk.set_model(kappa, pi, alpha, ncat)
    prev = lk.lnl()
    for _ in range(rounds):
        for e in sorted(lk.bl, key=lambda e: sorted(map(str, e))):
            u, v = sorted(e, key=str)
            parts = lk.edge_parts(u, v)
            f = lambda t: float(np.log(lk.site_lik_edge(parts, t)).sum())
            cur = lk.bl[e]
            t, val = golden(f, 0.0, max(0.5, 3 * cur), tol=1e-10)
            if val >= f(cur):
                lk.bl[e] = t
        if opt_kappa:
            def fk(k):
                lk.set_model(k, pi, alpha, ncat)
                return lk.lnl()
            kappa, _ = golden(fk, 0.5, 30.0, tol=1e-8)
        if opt_alpha:
            def fa(a):
                lk.set_model(kappa, pi, a, ncat)
                return lk.lnl()
            alpha, _ = golden(fa, 0.05, 5.0, tol=1e-8)
        lk.set_model(kappa, pi, alpha, ncat)
        cur = lk.lnl()
        if abs(cur - prev) < 1e-8:
            break
        prev = cur
    return lk.lnl(), kappa, alpha


def s7(out, truth, real, ctx):
    c = ctx["s7"]
    seqs, tree, params = c["seqs"], c["tree"], c["params"]
    adj0 = to_graph(from_gnode(tree))
    nbr = len(Lik(adj0, seqs).bl)
    nsites = len(next(iter(seqs.values())))
    emp = freqs(seqs)
    t = {"tree": "data/s7/fixed_tree.nwk (topology fixed; unrooted: the two root edges are one branch)",
         "branches": nbr, "sites": nsites, "empirical_freqs": dict(zip(NUC, emp))}
    # cross-check engine vs gen_treebuild.lnl at the given branch lengths + true parameters
    lk = Lik(adj0, seqs)
    lk.set_model(6.0, params["pi"], 0.5, 4)
    ref = G.lnl(tree, seqs, "hky", 6.0, params["pi"], 0.5)
    assert abs(lk.lnl() - ref) < 1e-6, (lk.lnl(), ref)
    lk.set_model(6.0, params["pi"], 0.5, 8)
    t["HKY_G8_given_tree_true_params"] = lk.lnl()
    t["HKY_G8_cross_check_gen_lnl"] = G.lnl(tree, seqs, "hky", 6.0, params["pi"], 0.5, ncat=8)
    models = {"JC": dict(kappa=1.0, pi=[0.25] * 4, alpha=None, ok=False, oa=False, extra=0),
              "K2P": dict(kappa=2.0, pi=[0.25] * 4, alpha=None, ok=True, oa=False, extra=1),
              "HKY": dict(kappa=2.0, pi=emp, alpha=None, ok=True, oa=False, extra=4),
              "HKY+G4": dict(kappa=2.0, pi=emp, alpha=1.0, ok=True, oa=True, extra=5)}
    table = {}
    for name, m in models.items():
        lk = Lik(adj0, seqs)
        ll, kap, alp = optimise(lk, m["kappa"], m["pi"], m["alpha"], 4, m["ok"], m["oa"])
        k = nbr + m["extra"]
        table[name] = {"lnL": ll, "k": k, "AIC": 2 * k - 2 * ll, "BIC": k * math.log(nsites) - 2 * ll,
                       "kappa": kap if m["ok"] else None, "alpha": alp if m["oa"] else None,
                       "tree_length": sum(lk.bl.values())}
        if name == "HKY+G4":
            sl = lk.site_lnl()
            wtext(f"{truth}/s7e_site_lnl_hky_g4.csv",
                  "site,lnL\n" + "".join(f"{i + 1},{x:.10f}\n" for i, x in enumerate(sl)))
            t["site_lnl_sum"] = float(sl.sum())
            t["hky_g4_branch_lengths_newick"] = write_unrooted(
                {u: {v: (lk.bl[frozenset((u, v))], None) for v in lk.adj[u]} for u in lk.adj}, 8, labels=False)
            g8 = Lik(adj0, seqs)
            ll8, k8, a8 = optimise(g8, kap, emp, alp, 8, True, True)
            t["HKY_G8_optimised"] = {"lnL": ll8, "kappa": k8, "alpha": a8}
    t["model_table"] = table
    t["k_rule"] = ("k = free branch lengths (2n-3 = %d) + model parameters: K2P +kappa; HKY +kappa +3 "
                   "frequencies (empirical, counted); HKY+G4 +alpha" % nbr)
    t["best_AIC"] = min(table, key=lambda x: table[x]["AIC"])
    t["best_BIC"] = min(table, key=lambda x: table[x]["BIC"])
    t["note"] = ("optimum by coordinate-wise golden-section (branches, then kappa, then alpha) until |dlnL| < 1e-8; "
                 "Gamma = Yang 1994 mean rates of equal-probability categories")
    wjson(f"{truth}/s7e.json", t)


# ======================================================================= S8 (RF, branch score, consensus)

def s8(out, truth, real, ctx):
    d = ctx["s8_dir"]
    trees = {k: to_graph(parse_newick(open(f"{d}/{k}.nwk").read().strip().rstrip(";"))) for k in ("nj", "upgma", "ml")}
    boot = [to_graph(parse_newick(l.strip().rstrip(";"))) for l in open(f"{d}/boot100.nwk") if l.strip()]
    sp = {k: splits(g) for k, g in trees.items()}
    spt = {k: splits(g, trivial=True) for k, g in trees.items()}
    ks = list(trees)
    rf = {a: {b: len(set(sp[a]) ^ set(sp[b])) for b in ks} for a in ks}

    def kf(a, b):
        keys = set(spt[a]) | set(spt[b])
        return math.sqrt(sum(((spt[a].get(s, (0.0,))[0] or 0.0) - (spt[b].get(s, (0.0,))[0] or 0.0)) ** 2
                             for s in keys))
    bs = {a: {b: kf(a, b) for b in ks} for a in ks}
    bsplits = [set(splits(g)) for g in boot]
    cnt = {}
    for r in bsplits:
        for s in r:
            cnt[s] = cnt.get(s, 0) + 1
    nb = len(boot)
    leaves = sorted(k for k in trees["ml"] if isinstance(k, str))
    allset = frozenset(leaves)

    def compatible(a, b):
        return a <= b or b <= a or not (a & b) or (a | b) == allset

    strict = sorted((s for s, k in cnt.items() if k == nb), key=split_key)
    major = sorted((s for s, k in cnt.items() if 2 * k > nb), key=split_key)
    thr70 = sorted((s for s, k in cnt.items() if 100 * k >= 70 * nb), key=split_key)
    greedy = []
    for s, k in sorted(cnt.items(), key=lambda x: (-x[1], len(x[0]), split_key(x[0]))):
        if all(compatible(s, g) for g in greedy):
            greedy.append(s)
    pct = lambda s: 100.0 * cnt.get(s, 0) / nb
    tbl = []
    for s in sorted(set(sp["nj"]) | set(sp["upgma"]) | set(sp["ml"]), key=split_key):
        tbl.append({"split": split_key(s), "in_nj": s in sp["nj"], "in_upgma": s in sp["upgma"], "in_ml": s in sp["ml"],
                    "nj_boot_percent": pct(s), "in_majority_consensus": s in major})
    t = {"split_convention": f"side not containing {leaves[0]} (alphabetically first), '|'-joined",
         "rf_rule": "unrooted, RF = |A symmetric-difference B| over non-trivial bipartitions (not halved); "
                    "a rooted input is unrooted first (root edges merged)",
         "rf_matrix": rf, "rf_normalised_max": 2 * (len(leaves) - 3),
         "branch_score_rule": "Kuhner-Felsenstein: sqrt(sum over all bipartitions incl. terminal of (b1-b2)^2), "
                              "absent bipartition = 0",
         "branch_score_matrix": bs, "branch_score_nj_ml": bs["nj"]["ml"],
         "boot100_split_counts": {split_key(s): k for s, k in sorted(cnt.items(), key=lambda x: split_key(x[0]))},
         "strict_consensus": [split_key(s) for s in strict],
         "majority_consensus_gt50": [split_key(s) for s in major],
         "threshold70_consensus_ge70": [split_key(s) for s in thr70],
         "greedy_consensus": [split_key(s) for s in greedy],
         "greedy_tie_rule": "count desc, then smaller side first, then sorted taxon list; add if compatible with "
                            "every clade already accepted",
         "rf_consensus_vs_ml": {"majority": len(set(major) ^ set(sp["ml"])), "strict": len(set(strict) ^ set(sp["ml"])),
                                "greedy": len(set(greedy) ^ set(sp["ml"]))},
         "rf_note": "nj.nwk, upgma.nwk and ml.nwk share one unrooted topology, so their RF matrix is all 0 (only "
                    "branch score separates them); rf_boot100_vs_ml gives non-zero RF cases (line i of boot100.nwk)",
         "rf_boot100_vs_ml": [len(r ^ set(sp["ml"])) for r in bsplits],
         "branch_score_boot100_vs_ml_first5": [math.sqrt(sum(((splits(g, trivial=True).get(x, (0.0,))[0] or 0.0) -
                                                              (spt["ml"].get(x, (0.0,))[0] or 0.0)) ** 2
                                                             for x in set(splits(g, trivial=True)) | set(spt["ml"])))
                                               for g in boot[:5]],
         "clade_table_nj_boot": tbl,
         "clade_table_note": "ML bootstrap column not provided: no ML replicate trees exist in the fixtures "
                             "(would need 100 ML searches); NJ boot = boot100.nwk",
         "odd_leafset": "odd_leafset.nwk lacks %s and has Telmatobufo_venustus_outgroup -> leaf-set mismatch error"
                        % sorted(set(leaves) - set(leafnames(parse_newick(open(f'{d}/odd_leafset.nwk').read().strip()
                                                                       .rstrip(';')))))}
    wjson(f"{truth}/s8e.json", t)


# ======================================================================= S9 (planted duplicate haplotypes)

def plant_duplicates(seqs, groups, dups, truth, ntaxa):
    rnd = random.Random(9009)
    names = list(seqs)
    pick = rnd.sample(names, groups + dups)
    reps, members = pick[:groups], pick[groups:]
    seqs = dict(seqs)
    for i, mname in enumerate(members):
        rep = reps[i] if i < groups else reps[rnd.randrange(groups)]
        seqs[mname] = seqs[rep]
    # truth from actual identity (natural identical pairs included), representative = first in file order
    first = {}
    rows = ["duplicate,representative"]
    gsize = {}
    for k in names:
        s = seqs[k]
        if s in first:
            rows.append(f"{k},{first[s]}")
            gsize[first[s]] = gsize.get(first[s], 1) + 1
        else:
            first[s] = k
    wtext(os.path.join(truth, f"s9_dup_groups_{ntaxa}.csv"), "\n".join(rows) + "\n")
    inf = info(seqs)
    inf.pop("rule")
    wjson(os.path.join(truth, f"s9_info_{ntaxa}.json"),
          {"unique_haplotypes": len(first), "duplicates": len(rows) - 1, "groups": len(gsize),
           "planted": {"groups": groups, "duplicates": dups, "seed": 9009}, "info": inf,
           "rule": "duplicate = sequence identical to an earlier record; representative = first in file order"})
    return seqs
