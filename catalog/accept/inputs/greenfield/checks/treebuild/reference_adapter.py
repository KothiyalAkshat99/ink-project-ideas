# Reference CLI adapter for treebuild, hand-written 2026-12-11 (enrichment batch 3) for an ASSUMED CLI (per session
# the check_adapter LLM writes the real one from README/--help):
#   treebuild dist ALN --model M [--gamma A] [--deletion pairwise|complete] [--min-overlap N] [--format csv|phylip]
#   treebuild info ALN [--duplicates] ; treebuild nj|upgma INPUT [--model M] ; treebuild ml ALN --model M
#   treebuild boot ALN --model M [--replicates FILE] [--seed S --threads T --n N] [--onto TREE] [--jackknife FILE]
#   treebuild reroot TREE --midpoint | --outgroup NAME ; treebuild prune TREE --drop a,b ; treebuild consensus FILE --kind K
#   treebuild align SEQS [--add ALN] [--max-gap F] ; treebuild draw TREE [--groups CSV] [--cladogram]
#   treebuild translate DNA ; treebuild align SEQS --protein --matrix FILE ; treebuild lnl ALN TREE --model M [...]
#   treebuild rf A B [--line K] ; treebuild clase FILE ; treebuild clase lote [--carpeta DIR] ; treebuild nj --pasos CSV
# Trees are written to a file and read with his tools/nwkcheck.py (the `nwkcheck` input).
import os

BUILD = ["cargo build --offline --release"]
TB = "target/release/treebuild"


def smoke(ctx):
    return ctx.run([TB, "--help"])


def _tree_cmd(task, input, model="", extra=None):
    x = extra or {}
    m = ["--model", model] if model else []
    if task in ("nj", "upgma"):
        return [task, input] + m
    if task == "ml":
        return ["ml", input] + m
    if task in ("bootstrap", "jackknife"):
        c = ["boot", input] + m
        if x.get("columns_file"):
            c += ["--jackknife" if task == "jackknife" else "--replicates", x["columns_file"]]
        for k in ("seed", "threads"):
            if k in x:
                c += ["--" + k, str(x[k])]
        if "replicates" in x:
            c += ["--n", str(x["replicates"])]
        if x.get("onto"):
            c += ["--onto", x["onto"]]
        return c
    if task == "reroot_midpoint":
        return ["reroot", input, "--midpoint"]
    if task == "reroot_outgroup":
        return ["reroot", input, "--outgroup", x.get("outgroup_taxon") or x.get("outgroup_file", "")]
    if task == "prune":
        return ["prune", input, "--drop", ",".join(x.get("drop", []))]
    if task == "consensus":
        return ["consensus", input, "--kind", x.get("kind", "majority")] + (["--threshold", str(x["threshold"])] if "threshold" in x else [])
    if task == "class_command":
        return ["clase", input, "--newick"]
    return [task, input]


def act_tree_check(ctx, task, input, nwkcheck, flags, only="", model="", extra=None):
    out = os.path.join(ctx.out, "tree.nwk")
    r = ctx.run([TB] + _tree_cmd(task, input, model, extra) + ["-o", out], timeout=900)
    if r["rc"] != 0 or not os.path.exists(out):
        r["result"] = r["out"] + r["err"]
        return r
    return ctx.run(["python3", nwkcheck, out] + list(flags) + (["--only", only] if only else []))


def act_tree_messages(ctx, task, input, model="", extra=None, stream="all"):
    r = ctx.run([TB] + _tree_cmd(task, input, model, extra), timeout=900)
    r["result"] = r["out"] if stream == "stdout" else r["out"] + r["err"]
    return r


def act_distance_matrix(ctx, alignment, model, format="csv", gamma="", deletion="", min_overlap=""):
    c = [TB, "dist", alignment, "--model", model, "--format", format]
    c += ["--gamma", str(gamma)] if gamma else []
    c += ["--deletion", deletion] if deletion else []
    c += ["--min-overlap", str(min_overlap)] if min_overlap else []
    r = ctx.run(c, timeout=600)
    r["result"] = r["out"] + r["err"]
    return r


def act_alignment_info(ctx, alignment, duplicates=False):
    return ctx.run([TB, "info", alignment] + (["--duplicates"] if duplicates else []))


def act_align_sequences(ctx, sequences, part, add_to="", max_gap_fraction=""):
    out = os.path.join(ctx.out, "aligned.fasta")
    c = [TB, "align", sequences, "-o", out]
    c += ["--add", add_to] if add_to else []
    c += ["--max-gap", str(max_gap_fraction)] if max_gap_fraction != "" else []
    r = ctx.run(c, timeout=600)
    if part == "fasta" and os.path.exists(out):
        r["result"] = ctx.read(out)
    else:
        r["result"] = r["out"] + r["err"]
    return r


def act_draw_tree(ctx, tree, groups="", cladogram=False):
    out = os.path.join(ctx.out, "tree.svg")
    r = ctx.run([TB, "draw", tree, "-o", out] + (["--groups", groups] if groups else []) + (["--cladogram"] if cladogram else []))
    r["result"] = (ctx.read(out) if os.path.exists(out) else "") + r["out"] + r["err"]
    return r


def act_protein_tools(ctx, task, input, matrix=""):
    c = [TB, "translate", input] if task == "translate" else [TB, "align", input, "--protein"] + (["--matrix", matrix] if matrix else [])
    r = ctx.run(c)
    r["result"] = r["out"] + r["err"]
    return r


def act_likelihood(ctx, alignment, tree, model, kappa="", alpha="", optimise=False):
    c = [TB, "lnl", alignment, tree, "--model", model]
    c += ["--kappa", str(kappa)] if kappa else []
    c += ["--alpha", str(alpha)] if alpha else []
    c += ["--optimise"] if optimise else []
    r = ctx.run(c, timeout=900)
    r["result"] = r["out"] + r["err"]
    return r


def act_compare_trees(ctx, a, b, line=""):
    r = ctx.run([TB, "rf", a, b] + (["--line", str(line)] if line else []))
    r["result"] = r["out"] + r["err"]
    return r


def act_class_batch(ctx, files, locate, part, which=""):
    folder = os.path.join(ctx.out, "clase")
    wrong = os.path.join(ctx.out, "otra")
    os.makedirs(folder, exist_ok=True)
    os.makedirs(wrong, exist_ok=True)
    for f in files:
        ctx.run(["cp", f, folder])
    env = {"TREEBUILD_CARPETA": folder if locate == "env" else wrong} if locate in ("env", "both") else {}
    c = [TB, "clase", "lote"] + (["--carpeta", folder] if locate in ("flag", "both") else [])
    r = ctx.run(c, env=env, timeout=900)
    if part == "messages":
        r["result"] = r["out"] + r["err"]
        return r
    names = [f for f in ctx.files() if f.startswith("clase" + os.sep)]
    if part == "summary":
        hits = [f for f in names if f.endswith("resumen.md")]
    else:
        stem = os.path.splitext(which)[0]
        want = {"svg": (".svg", ""), "matrix_csv": (".csv", "matriz"), "matrix_md": (".md", "matriz"), "error": (".txt", "error")}[part]
        hits = [f for f in names if stem in f and f.endswith(want[0]) and want[1] in os.path.basename(f)]
    if hits:
        r["result"] = ctx.read(os.path.join(ctx.out, hits[0]))
    return r


def act_nj_steps(ctx, matrix):
    return ctx.run([TB, "nj", matrix, "--pasos"])


UNSUPPORTED = {}
