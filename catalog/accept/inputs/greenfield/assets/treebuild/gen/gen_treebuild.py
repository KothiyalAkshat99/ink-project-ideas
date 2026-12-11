#!/usr/bin/env python3
"""Tomás's sequence folder for treebuild: simulated alignments on known trees + derived lab reads + truth.

  python -I gen/gen_treebuild.py --real samples/genbank --out samples --truth truth [--seed 5]
  python -I gen/gen_treebuild.py --bulk OUT.fasta --taxa 1100 --truth truth      # s9 set (~0.8 MB), any time

Needs numpy. Simulated GenBank-style downloads (samples/genbank/*.fasta, gen/sim_genbank.py) are only read to derive the "raw from the lab" set.
Truth: exact distance matrices (p, JC, K2P, Gamma-K2P a=0.5), reference NJ/UPGMA Newick, the generating trees and
parameters, and lnL of fixed trees under JC/K2P/HKY+G4 by a reference Felsenstein pruning implementation.
"""
import argparse, json, math, os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):  # single-thread BLAS: bit-identical reruns
    os.environ.setdefault(_v, "1")
import numpy as np

NUC = "ACGT"
SPECIES = ["Eupsophus roseus", "Eupsophus calcaratus", "Eupsophus vertebralis", "Eupsophus migueli",
           "Eupsophus altor", "Eupsophus insularis", "Eupsophus contulmoensis", "Eupsophus nahuelbutensis",
           "Eupsophus septentrionalis", "Eupsophus emiliopugini", "Batrachyla leptopus", "Batrachyla taeniata",
           "Batrachyla antartandica", "Batrachyla nibaldoi", "Alsodes norae", "Alsodes valdiviensis"]


# ------------------------------------------------------------------ trees

class Node:
    def __init__(self, name=None, length=0.0, children=None):
        self.name, self.length, self.children = name, length, children or []

    def leaves(self):
        if not self.children:
            return [self]
        out = []
        for c in self.children:
            out += c.leaves()
        return out


def q(name):
    if any(ch in name for ch in " ():;,[]'"):
        return "'" + name.replace("'", "''") + "'"
    return name


def newick(n, support=None, digits=6):
    if not n.children:
        s = q(n.name)
    else:
        s = "(" + ",".join(newick(c, support, digits) for c in n.children) + ")"
        if n.name:
            s += n.name
    return s + (f":{n.length:.{digits}f}" if n.length is not None else "")


def random_tree(rng, names, clade_depth=0.08, total=0.25):
    """Coalescent-ish random rooted binary tree with given leaf names."""
    nodes = [Node(nm, 0.0) for nm in names]
    heights = {id(n): 0.0 for n in nodes}
    h = 0.0
    while len(nodes) > 1:
        k = len(nodes)
        h += rng.exponential(total / (k * (k - 1) / 2) * 2)
        i, j = rng.choice(len(nodes), 2, replace=False)
        a, b = nodes[i], nodes[j]
        p = Node(None, 0.0, [a, b])
        a.length = h - heights[id(a)]
        b.length = h - heights[id(b)]
        heights[id(p)] = h
        nodes = [n for t, n in enumerate(nodes) if t not in (i, j)] + [p]
    root = nodes[0]
    root.length = None
    return root


def clades(root):
    """Set of leaf-name frozensets for internal non-root nodes."""
    out = []

    def rec(n):
        if not n.children:
            return frozenset([n.name])
        s = frozenset().union(*[rec(c) for c in n.children])
        if n is not root:
            out.append(s)
        return s
    rec(root)
    return out


# ------------------------------------------------------------------ substitution models

def hky_Q(kappa, pi):
    Q = np.zeros((4, 4))
    for i in range(4):
        for j in range(4):
            if i != j:
                ts = {i, j} in ({0, 2}, {1, 3})
                Q[i, j] = pi[j] * (kappa if ts else 1.0)
    np.fill_diagonal(Q, -Q.sum(1))
    mu = -np.dot(pi, np.diag(Q))
    return Q / mu


def P_of(Q, t):
    w, V = np.linalg.eig(Q)
    Vi = np.linalg.inv(V)
    return np.real(V @ np.diag(np.exp(w * t)) @ Vi)


def gamma_rates(alpha, k=4):
    """Mean rates of k equal-probability categories (Yang 1994), via a bisection quantile of the gamma CDF."""
    from math import gamma as G

    def cdf(x, a):  # regularised lower incomplete gamma by series
        if x <= 0:
            return 0.0
        s, term, n = 0.0, 1.0 / a, 0
        while abs(term) > 1e-15 * abs(s) or n < 5:
            s += term
            n += 1
            term *= x / (a + n)
            if n > 10000:
                break
        return s * math.exp(-x + a * math.log(x) - math.lgamma(a))

    def quant(p, a):
        lo, hi = 0.0, 100.0
        for _ in range(200):
            mid = (lo + hi) / 2
            if cdf(mid * a, a) < p:  # scale 1/a so mean 1: X ~ Gamma(a, 1/a) -> cdf(x) = P(a, a x)
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    bounds = [0.0] + [quant(i / k, alpha) for i in range(1, k)] + [float("inf")]
    rates = []
    for i in range(k):
        # mean of category = k * [P(a+1, a*b_hi) - P(a+1, a*b_lo)]
        hi = 1.0 if bounds[i + 1] == float("inf") else cdf(alpha * bounds[i + 1], alpha + 1)
        lo = cdf(alpha * bounds[i], alpha + 1)
        rates.append(k * (hi - lo))
    return rates


def simulate(rng, root, nsites, kappa=6.0, pi=(0.27, 0.27, 0.16, 0.30), alpha=None):
    pi = np.array(pi)
    Q = hky_Q(kappa, pi)
    rates = np.ones(nsites) if alpha is None else rng.gamma(alpha, 1.0 / alpha, nsites)
    seqs = {}
    rootseq = rng.choice(4, nsites, p=pi)

    def rec(n, s):
        if not n.children:
            seqs[n.name] = s
            return
        for c in n.children:
            new = s.copy()
            for r in np.unique(np.round(rates, 2)):
                idx = np.where(np.round(rates, 2) == r)[0]
                P = P_of(Q, c.length * r)
                cum = np.cumsum(P, axis=1)
                u = rng.random(len(idx))
                new[idx] = (u[:, None] > cum[s[idx]]).sum(1)
            rec(c, np.minimum(new, 3))
    rec(root, rootseq)
    return {k: "".join(NUC[i] for i in v) for k, v in seqs.items()}


# ------------------------------------------------------------------ truth: distances, NJ, UPGMA, lnL

def pdist(a, b, deletion="pairwise"):
    n = d = ts = 0
    for x, y in zip(a, b):
        if x not in NUC or y not in NUC:
            continue
        n += 1
        if x != y:
            d += 1
            if {x, y} in ({"A", "G"}, {"C", "T"}):
                ts += 1
    return n, d, ts


def dist_matrix(seqs, model, alpha=None):
    names = list(seqs)
    m = np.zeros((len(names), len(names)))
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            n, d, ts = pdist(seqs[names[i]], seqs[names[j]])
            p = d / n
            P, Qv = ts / n, (d - ts) / n
            if model == "p":
                v = p
            elif model == "jc":
                v = float("nan") if p >= 0.75 else -0.75 * math.log(1 - 4 * p / 3)
            elif model == "k2p":
                a1, a2 = 1 - 2 * P - Qv, 1 - 2 * Qv
                v = float("nan") if a1 <= 0 or a2 <= 0 else -0.5 * math.log(a1) - 0.25 * math.log(a2)
            elif model == "k2p_gamma":
                a1, a2 = 1 - 2 * P - Qv, 1 - 2 * Qv
                v = float("nan") if a1 <= 0 or a2 <= 0 else alpha / 2 * (a1 ** (-1 / alpha) + 0.5 * a2 ** (-1 / alpha) - 1.5)
            m[i, j] = m[j, i] = v
    return names, m


def nj(names, D):
    """Saitou & Nei with Studier-Keppler Q; negative branches set to 0 and the difference moved to the sibling."""
    nodes = [Node(n, 0.0) for n in names]
    D = D.copy()
    while len(nodes) > 3:
        n = len(nodes)
        r = D.sum(1)
        Qm = (n - 2) * D - r[:, None] - r[None, :]
        np.fill_diagonal(Qm, np.inf)
        i, j = np.unravel_index(np.argmin(Qm), Qm.shape)
        if i > j:
            i, j = j, i
        li = 0.5 * D[i, j] + (r[i] - r[j]) / (2 * (n - 2))
        lj = D[i, j] - li
        if li < 0:
            lj, li = lj + li, 0.0
        if lj < 0:
            li, lj = li + lj, 0.0
        a, b = nodes[i], nodes[j]
        a.length, b.length = li, lj
        p = Node(None, 0.0, [a, b])
        du = 0.5 * (D[i] + D[j] - D[i, j])
        keep = [k for k in range(n) if k not in (i, j)]
        newD = np.zeros((n - 1, n - 1))
        newD[:-1, :-1] = D[np.ix_(keep, keep)]
        newD[-1, :-1] = newD[:-1, -1] = du[keep]
        D = newD
        nodes = [nodes[k] for k in keep] + [p]
    a, b, c = nodes
    la = 0.5 * (D[0, 1] + D[0, 2] - D[1, 2])
    lb = D[0, 1] - la
    lc = D[0, 2] - la
    for n_, l in ((a, la), (b, lb), (c, lc)):
        n_.length = max(l, 0.0)
    root = Node(None, None, [a, b, c])
    return root


def upgma(names, D):
    clusters = [(Node(n, 0.0), 1, 0.0) for n in names]
    D = D.copy()
    while len(clusters) > 1:
        n = len(clusters)
        M = D + np.diag([np.inf] * n)
        i, j = np.unravel_index(np.argmin(M), M.shape)  # first minimum in row-major order: deterministic ties
        if i > j:
            i, j = j, i
        h = D[i, j] / 2
        (a, sa, ha), (b, sb, hb) = clusters[i], clusters[j]
        a.length, b.length = h - ha, h - hb
        p = (Node(None, 0.0, [a, b]), sa + sb, h)
        newrow = (D[i] * sa + D[j] * sb) / (sa + sb)
        keep = [k for k in range(n) if k not in (i, j)]
        newD = np.zeros((n - 1, n - 1))
        newD[:-1, :-1] = D[np.ix_(keep, keep)]
        newD[-1, :-1] = newD[:-1, -1] = newrow[keep]
        D = newD
        clusters = [clusters[k] for k in keep] + [p]
    root = clusters[0][0]
    root.length = None
    return root


def lnl(root, seqs, model="hky", kappa=6.0, pi=(0.27, 0.27, 0.16, 0.30), alpha=None, ncat=4):
    pi = np.array(pi if model == "hky" else (0.25, 0.25, 0.25, 0.25))
    if model == "jc":
        kappa = 1.0
    Q = hky_Q(kappa, pi)
    names = list(seqs)
    L = len(seqs[names[0]])
    rates = [1.0] if alpha is None else gamma_rates(alpha, ncat)
    site_l = np.zeros(L)
    code = {c: i for i, c in enumerate(NUC)}
    for r in rates:
        def rec(n):
            if not n.children:
                v = np.zeros((L, 4))
                for k, ch in enumerate(seqs[n.name]):
                    if ch in code:
                        v[k, code[ch]] = 1
                    else:
                        v[k] = 1
                return v
            acc = np.ones((L, 4))
            for c in n.children:
                acc *= rec(c) @ P_of(Q, c.length * r).T
            return acc
        site_l += (rec(root) @ pi) / len(rates)
    return float(np.log(site_l).sum())


# ------------------------------------------------------------------ writers

def fasta(path, seqs, width=60, crlf=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    nl = "\r\n" if crlf else "\n"
    with open(path, "w", encoding="utf-8", newline="") as f:
        for k, v in seqs.items():
            f.write(f">{k}{nl}")
            for i in range(0, len(v), width):
                f.write(v[i:i + width] + nl)


def phylip_interleaved(path, seqs, block=50):
    names = list(seqs)
    L = len(seqs[names[0]])
    with open(path, "w", encoding="utf-8") as f:
        f.write(f" {len(names)} {L}\n")
        for k in names:
            f.write(f"{k[:10]:<10} {seqs[k][:block]}\n")
        for s in range(block, L, block):
            f.write("\n")
            for k in names:
                f.write(f"{'':<10} {seqs[k][s:s + block]}\n")


def matrix_csv(path, names, m):
    with open(path, "w", encoding="utf-8") as f:
        f.write("," + ",".join(f'"{n}"' for n in names) + "\n")
        for i, n in enumerate(names):
            f.write(f'"{n}",' + ",".join("NA" if math.isnan(x) else f"{x:.10f}" for x in m[i]) + "\n")


LOCALITIES = ["Valdivia", "Oncol", "Mehuin", "Puyehue", "Nahuelbuta", "Contulmo", "Chiloe", "Alerce_Andino",
              "Llancahue", "San_Martin", "Pucon", "Huilo-Huilo", "Cordillera_Pelada", "Tolhuaca"]


def leaf_names(rng, n):
    """Field specimen codes the way Tomás labels his tubes: TM<number>_<locality>."""
    nums = rng.choice(np.arange(1, max(999, 4 * n)), n, replace=False)
    w = 3 if n < 300 else 4
    return [f"TM{int(k):0{w}d}_{LOCALITIES[int(rng.integers(0, len(LOCALITIES)))]}" for k in nums]


def read_fasta(p):
    out, h, s = {}, None, []
    for line in open(p, encoding="utf-8"):
        line = line.rstrip()
        if line.startswith(">"):
            if h:
                out[h] = "".join(s)
            h, s = line[1:], []
        else:
            s.append(line.upper())
    if h:
        out[h] = "".join(s)
    return out


def revcomp(s):
    return s.translate(str.maketrans("ACGTRYKMN", "TGCAYRMKN"))[::-1]


# ------------------------------------------------------------------ sessions

def s1(out, truth, rng):
    names = leaf_names(rng, 24)
    names[3] = "TM031 Eupsophus roseus 'Puyehue'"  # space + quote in a taxon name (Newick quoting)
    tree = random_tree(rng, names, total=0.22)
    seqs = simulate(rng, tree, 658)
    seqs[names[5]] = seqs[names[4]]  # identical sequences -> distance 0
    fasta(f"{out}/s1/frogs24.fasta", seqs)
    phylip_interleaved(f"{out}/s1/frogs24.phy", {k.replace(" ", "_").replace("'", ""): v for k, v in seqs.items()})
    # saturated pair: p >= 0.75 for JC
    a = "".join(rng.choice(list(NUC), 300))
    b = "".join({"A": "C", "C": "G", "G": "T", "T": "A"}[x] if rng.random() < 0.8 else x for x in a)
    fasta(f"{out}/s1/sat.fasta", {"Saturada_A": a, "Saturada_B": b})
    # textbook 5-taxon additive matrix (Saitou & Nei style classroom example)
    tb = ["A", "B", "C", "D", "E"]
    T = np.array([[0, 5, 9, 9, 8], [5, 0, 10, 10, 9], [9, 10, 0, 8, 7], [9, 10, 8, 0, 3], [8, 9, 7, 3, 0]], float)
    matrix_csv(f"{out}/s1/textbook5.csv", tb, T)
    t = {"true_tree": newick(tree), "nj_textbook5": newick(nj(tb, T)), "identical": [names[4], names[5]]}
    for model in ("p", "jc", "k2p"):
        nm, m = dist_matrix(seqs, model)
        matrix_csv(f"{truth}/s1_{model}.csv", nm, m)
    nm, m = dist_matrix(seqs, "k2p")
    t["nj_k2p"] = newick(nj(nm, m))
    _, ms = dist_matrix({"Saturada_A": a, "Saturada_B": b}, "jc")
    t["sat_jc"] = "NA" if math.isnan(ms[0, 1]) else ms[0, 1]
    json.dump(t, open(f"{truth}/s1.json", "w"), indent=1)
    return {"seqs": seqs, "tree": tree, "sat": {"Saturada_A": a, "Saturada_B": b}, "textbook": (tb, T)}


def s2(out, truth, rng):
    names = leaf_names(rng, 16)
    tree = random_tree(rng, names, total=0.2)
    # unequal rates: stretch one lineage so UPGMA goes wrong
    tree.children[0].length *= 3.0
    seqs = simulate(rng, tree, 600, alpha=0.5)
    gappy = {}
    for k, v in seqs.items():
        v = list(v)
        for _ in range(rng.integers(0, 4)):
            s0 = rng.integers(0, 560)
            for i in range(s0, s0 + rng.integers(3, 30)):
                v[i] = "-"
        gappy[k] = "".join(v)
    fasta(f"{out}/s2/gappy.fasta", gappy)
    complete = [i for i in range(600) if all(v[i] != "-" for v in gappy.values())]
    nm, m = dist_matrix(gappy, "k2p_gamma", alpha=0.5)
    matrix_csv(f"{truth}/s2_k2p_gamma05_pairwise.csv", nm, m)
    cd = {k: "".join(v[i] for i in complete) for k, v in gappy.items()}
    nm, m = dist_matrix(cd, "k2p")
    matrix_csv(f"{truth}/s2_k2p_complete_deletion.csv", nm, m)
    ties = ["W", "X", "Y", "Z"]
    T = np.array([[0, 4, 4, 8], [4, 0, 4, 8], [4, 4, 0, 8], [8, 8, 8, 0]], float)
    matrix_csv(f"{out}/s2/ties.csv", ties, T)
    nm, m = dist_matrix(seqs, "p")
    json.dump({"true_tree": newick(tree), "complete_deletion_sites": len(complete),
               "upgma_p": newick(upgma(nm, m)), "upgma_ties": newick(upgma(ties, T)),
               "rule_ties": "first minimum in row-major order of the current matrix"}, open(f"{truth}/s2.json", "w"), indent=1)
    return {"gappy": gappy, "seqs": seqs, "tree": tree, "ties": (ties, T)}


def s3_lab(out, truth, rng, real_dir):
    """40 'new from the lab' reads derived from the GenBank-style COI records: ragged ends, N tails, one reverse-complemented."""
    pool = {}
    for fn in ("eupsophus_coi.fasta", "batrachyla_coi.fasta"):
        p = os.path.join(real_dir, fn)
        if os.path.exists(p):
            pool.update(read_fasta(p))
    keys = sorted(pool)
    pick = [keys[i] for i in rng.choice(len(keys), 40, replace=False)]
    reads, notes = {}, {}
    for n, k in enumerate(pick):
        s = pool[k]
        a, b = int(rng.integers(0, 40)), int(rng.integers(0, 40))
        s = s[a:len(s) - b]
        if n % 7 == 3:
            s = "N" * int(rng.integers(5, 25)) + s
        name = f"TM{n + 1:03d}_" + k.split()[1][:4] + "_" + k.split()[2][:5]
        if n == 17:
            s = revcomp(s)
            notes["revcomp"] = name
        reads[name] = s
        notes.setdefault("source", {})[name] = k.split()[0]
    fasta(f"{out}/s3/raw40.fasta", reads, width=70)
    json.dump(notes, open(f"{truth}/s3.json", "w"), indent=1)
    return {"reads": reads, "notes": notes}


def s4(out, truth, rng):
    names = leaf_names(rng, 60)
    tree = random_tree(rng, names, total=0.3)
    seqs = simulate(rng, tree, 658, alpha=0.8)
    fasta(f"{out}/s4/frogs60.fasta", seqs)
    cl = sorted(clades(tree), key=len)
    cols = rng.integers(0, 658, (100, 658))
    with open(f"{out}/s4/cols.txt", "w") as f:
        for row in cols:
            f.write(" ".join(str(int(c) + 1) for c in row) + "\n")
    json.dump({"true_tree": newick(tree), "true_clades": [sorted(c) for c in cl if 3 <= len(c) <= 30][:20],
               "replicate_columns": "cols.txt: 1-based site indices, one replicate per line"},
              open(f"{truth}/s4.json", "w"), indent=1)
    return {"seqs": seqs, "tree": tree, "cols": cols}


def s6(out, truth, rng, real_dir):
    names = leaf_names(rng, 20)
    tree = random_tree(rng, names, total=0.2)
    seqs = simulate(rng, tree, 658)
    iupac = {}
    for i, (k, v) in enumerate(seqs.items()):
        v = list(v)
        for _ in range(rng.integers(0, 6)):
            p = rng.integers(0, 658)
            v[p] = {"A": "R", "G": "R", "C": "Y", "T": "Y"}[v[p]]
        if i < 3:
            v[-120:] = ["N"] * 120
        iupac[k] = "".join(v)
    fasta(f"{out}/s6/iupac.fasta", iupac)
    # protein: translate real Eupsophus cyt b (vertebrate mitochondrial code), trimmed to a common frame
    code = {}
    bases = "TCAG"
    aas = "FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSSRRVVVVAAAADDEEGGGG"  # vertebrate mito (table 2)
    i = 0
    for a in bases:
        for b in bases:
            for c in bases:
                code[a + b + c] = aas[i]
                i += 1
    prot = {}
    p = os.path.join(real_dir, "eupsophus_cytb.fasta")
    if os.path.exists(p):
        for k, v in list(read_fasta(p).items())[:25]:
            v = v[:len(v) - len(v) % 3]
            prot[k.split()[0] + "_" + k.split()[2][:6]] = "".join(code.get(v[j:j + 3], "X") for j in range(0, len(v), 3))
        fasta(f"{out}/s6/cytb_prot_unaligned.fasta", prot)
    mixed = dict(list(seqs.items())[:5])
    mixed["proteina_perdida"] = "MTNLRKTHPLMKIVNHSFIDLPAPSNISSWWNFGSLLGLCLIIQILTGLFLAMHYTSDTMTAFSSVTHICRDVNYGW"
    fasta(f"{out}/s6/mixed.fasta", mixed)
    json.dump({"true_tree": newick(tree), "n_tail_taxa": list(iupac)[:3],
               "note_protein": "translated from the GenBank-style cyt b records with the vertebrate mitochondrial code; unaligned, frame not checked"},
              open(f"{truth}/s6.json", "w"), indent=1)
    return {"iupac": iupac, "prot": prot}


def s7(out, truth, rng):
    names = leaf_names(rng, 30)
    tree = random_tree(rng, names, total=0.35)
    params = {"kappa": 6.0, "pi": [0.27, 0.27, 0.16, 0.30], "alpha": 0.5}
    seqs = simulate(rng, tree, 900, kappa=params["kappa"], pi=params["pi"], alpha=params["alpha"])
    fasta(f"{out}/s7/sim30.fasta", seqs)
    with open(f"{out}/s7/fixed_tree.nwk", "w") as f:
        f.write(newick(tree) + ";\n")
    t = {"true_tree": newick(tree), "params": params,
         "lnL_fixed_tree": {"JC": lnl(tree, seqs, "jc"), "K2P_k6": lnl(tree, seqs, "hky", 6.0, (0.25,) * 4),
                            "HKY_G4": lnl(tree, seqs, "hky", 6.0, params["pi"], 0.5)},
         "gamma4_rates_a0.5": gamma_rates(0.5)}
    json.dump(t, open(f"{truth}/s7.json", "w"), indent=1)
    return {"seqs": seqs, "tree": tree, "params": params}


def s8(out, truth, rng):
    names = leaf_names(rng, 12)
    tree = random_tree(rng, names, total=0.25)
    with open(f"{out}/s8/boot100.nwk", "w") as f:
        for b in range(100):
            seqs = simulate(rng, tree, 120)
            nm, m = dist_matrix(seqs, "p")
            f.write(newick(nj(nm, m), digits=5) + ";\n")
    seqs = simulate(rng, tree, 658)
    nm, m = dist_matrix(seqs, "k2p")
    open(f"{out}/s8/nj.nwk", "w").write(newick(nj(nm, m)) + ";\n")
    open(f"{out}/s8/upgma.nwk", "w").write(newick(upgma(nm, m)) + ";\n")
    open(f"{out}/s8/ml.nwk", "w").write(newick(tree) + ";\n")
    odd = random_tree(rng, names[:-1] + ["Telmatobufo_venustus_outgroup"], total=0.25)
    open(f"{out}/s8/odd_leafset.nwk", "w").write(newick(odd) + ";\n")
    json.dump({"note": "majority-rule and RF truth are computed by the QA script from these files; true tree = ml.nwk"},
              open(f"{truth}/s8.json", "w"), indent=1)


def s10(out, truth, rng, real_dir):
    """Class exercise set: three small files the students get (aligned, unaligned, one with a typo'd name)."""
    names = ["Rana_A", "Rana_B", "Sapo_C", "Sapo_D", "Ranita_E", "Ranita_F", "Bufo_G", "Bufo_H"]
    tree = random_tree(rng, names, total=0.2)
    seqs = simulate(rng, tree, 300)
    fasta(f"{out}/s10/ejercicio1.fasta", seqs, crlf=True)  # written on a Windows PC
    raw = {k: v.replace("-", "")[int(rng.integers(0, 15)):] for k, v in seqs.items()}
    fasta(f"{out}/s10/ejercicio2_sin_alinear.fasta", raw)
    big = dict(seqs)
    big["Bufo_H"] = big["Bufo_H"][:200]
    fasta(f"{out}/s10/Ejercicio3.FASTA", big)  # capital letters in the name, one short sequence
    json.dump({"true_tree": newick(tree), "notes": "ejercicio2 unaligned -> 422 on the page; Ejercicio3 has a short sequence"},
              open(f"{truth}/s10.json", "w"), indent=1)


def bulk(path, ntaxa, truth, rng, dup_groups=0, dups=0):
    names = leaf_names(rng, ntaxa)
    tree = random_tree(rng, names, total=0.4)
    seqs = simulate(rng, tree, 658, alpha=0.7)
    if dup_groups:  # enrichment 2026-12-07: planted identical haplotypes, own RNG (seed 9009), groups -> truth
        E = _enrich_module()
        seqs = E.plant_duplicates(seqs, dup_groups, dups, truth, ntaxa)
    fasta(path, seqs)
    with open(os.path.join(truth, f"s9_true_tree_{ntaxa}.nwk"), "w") as f:
        f.write(newick(tree) + ";\n")


def _enrich_module():
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import enrich_treebuild
    return enrich_treebuild


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples/data")
    ap.add_argument("--real", default="samples/genbank")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--bulk")
    ap.add_argument("--taxa", type=int, default=1100)
    ap.add_argument("--dup-groups", type=int, default=0, help="bulk: plant this many identical-haplotype groups")
    ap.add_argument("--dups", type=int, default=0, help="bulk: total duplicate records over those groups")
    ap.add_argument("--new-only", action="store_true",
                    help="write the original session files to a throwaway dir and only the 2026-12-07 enrichment "
                         "files to --out/--truth (stored files are never rewritten)")
    ap.add_argument("--no-enrich", action="store_true", help="original outputs only")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    os.makedirs(a.truth, exist_ok=True)
    if a.bulk:
        bulk(a.bulk, a.taxa, a.truth, rng, a.dup_groups, a.dups)
        return
    import tempfile
    tmp = tempfile.TemporaryDirectory() if a.new_only else None
    out, truth = (f"{tmp.name}/data", f"{tmp.name}/truth") if tmp else (a.out, a.truth)
    os.makedirs(truth, exist_ok=True)
    ctx = {"s1": s1(out, truth, rng), "s2": s2(out, truth, rng), "s3": s3_lab(out, truth, rng, a.real),
           "s4": s4(out, truth, rng)}
    os.makedirs(f"{out}/s6", exist_ok=True)
    ctx["s6"] = s6(out, truth, rng, a.real)
    ctx["s7"] = s7(out, truth, rng)
    os.makedirs(f"{out}/s8", exist_ok=True)
    s8(out, truth, rng)
    ctx["s8_dir"] = f"{out}/s8"
    s10(out, truth, rng, a.real)
    if not a.no_enrich:
        E = _enrich_module()
        E.enrich(a.out, a.truth, a.real, ctx)
    if tmp:
        tmp.cleanup()

if __name__ == "__main__":
    main()
