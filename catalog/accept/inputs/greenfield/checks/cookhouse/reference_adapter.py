# Reference CLI adapter for cookhouse, hand-written 2026-12-14 against the idea file's "Test surface"
# (`cookhouse cook|inspect|cache verify|strings lint|preview|cooked|sorted`). No build exists yet: a worked example
# for the check_adapter LLM; every flag is a GUESS. Kill hook: COOKHOUSE_KILL_IN_CACHE_WRITE=k (asked for in s6).
import hashlib, os, re, shutil

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"
BIN = "build/cookhouse"
KIND = [("lod", ".lod1.msh"), ("mesh", ".msh"), ("texture", ".tex"), ("material", ".mtl"), ("level", ".lvl"),
        ("strings", ".str"), ("index", ".idx")]


def _kind(path):
    for k, ext in KIND:
        if path.endswith(ext):
            return k
    return None


def _copy(ctx, src, name):
    dst = os.path.join(ctx.out, name)
    if os.path.isdir(src):
        shutil.copytree(src, dst)
    else:
        shutil.copy(src, dst)
    return dst


def _cook(ctx, content, platform="pc", cache=None, extra=(), **kw):
    cache = cache or os.path.join(ctx.out, "cache")
    out = os.path.join(ctx.out, "out")
    r = ctx.run([BIN, "cook", content, "--platform", platform, "--cache", cache, "--out", out] + list(extra), **kw)
    return r, os.path.join(out, platform)


def _manifest(ctx, outdir, kinds):
    rows = ["path,id"]
    p = os.path.join(outdir, "manifest.tsv")
    if os.path.exists(p):
        for line in ctx.read(p).splitlines():
            parts = line.split("\t")
            if len(parts) == 2 and _kind(parts[0]) in kinds:
                rows.append(f"{parts[0]},{parts[1]}")
    return "\n".join(rows) + "\n"


def _stat(r, label):
    m = re.search(rf"(?im){label}\D*(\d+)", r["out"] + r["err"])
    return m.group(1) if m else ""


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_cook_manifest(ctx, content, platform, kinds):
    r, od = _cook(ctx, _copy(ctx, content, "content"), platform)
    r["result"] = _manifest(ctx, od, kinds)
    return r


def act_inspect_meshes(ctx, content, paths):
    r, od = _cook(ctx, _copy(ctx, content, "content"))
    rows = ["path,vertices,indices,min_x,min_y,min_z,max_x,max_y,max_z"]
    for p in paths:
        x = ctx.run([BIN, "inspect", os.path.join(od, p), "--csv"])
        rows += [l for l in x["out"].splitlines()[1:] if l.strip()]
    r["result"] = "\n".join(rows) + "\n"
    return r


def act_cook_output(ctx, content):
    r, _ = _cook(ctx, _copy(ctx, content, "content"))
    r["result"] = r["out"] + r["err"]
    return r


def _edit(ctx, content, target, replacement):
    ct = _copy(ctx, content, "content")
    _cook(ctx, ct)
    if replacement:
        shutil.copy(replacement, os.path.join(ct, target))
    r, od = _cook(ctx, ct, extra=["--stats"])
    return r, od


def act_edit_recook_count(ctx, content, target, replacement):
    r, _ = _edit(ctx, content, target, replacement)
    r["result"] = _stat(r, "assets cooked")
    return r


def act_edit_recook_sources(ctx, content, target, replacement):
    r, _ = _edit(ctx, content, target, replacement)
    r["result"] = _stat(r, "sources read")
    return r


def act_edit_recook_manifest(ctx, content, target, replacement, kinds):
    r, od = _edit(ctx, content, target, replacement)
    r["result"] = _manifest(ctx, od, kinds)
    return r


def act_cook_tree(ctx, content, platform, threads):
    r, od = _cook(ctx, _copy(ctx, content, "content"), platform, extra=["-j", str(threads)])
    rows = ["path,sha256"]
    for root, _, files in os.walk(od):
        for f in files:
            p = os.path.join(root, f)
            rows.append(f"{os.path.relpath(p, od)},{hashlib.sha256(open(p, 'rb').read()).hexdigest()}")
    r["result"] = "\n".join([rows[0]] + sorted(rows[1:])) + "\n"
    return r


def _killed(ctx, content, kill_at):
    ct = _copy(ctx, content, "content")
    _cook(ctx, ct, env={"COOKHOUSE_KILL_IN_CACHE_WRITE": str(kill_at)})
    return ct


def act_killed_then_verify(ctx, content, kill_at):
    _killed(ctx, content, kill_at)
    r = ctx.run([BIN, "cache", "verify", os.path.join(ctx.out, "cache")])
    r["result"] = _stat(r, "corrupt")
    return r


def act_killed_then_recook(ctx, content, kill_at, kinds):
    ct = _killed(ctx, content, kill_at)
    r, od = _cook(ctx, ct)
    r["result"] = _manifest(ctx, od, kinds)
    return r


def act_cache_verify(ctx, cache):
    c = _copy(ctx, cache, "cache")
    r = ctx.run([BIN, "cache", "verify", c, "--list"])
    names = sorted(set(re.findall(r"[0-9a-f]{64}\.ckh2?", r["out"] + r["err"])))
    r["result"] = "entry\n" + "".join(n + "\n" for n in names)
    return r


def act_cook_with_cache(ctx, content, cache, kinds):
    r, od = _cook(ctx, _copy(ctx, content, "content"), cache=_copy(ctx, cache, "cache"))
    r["result"] = _manifest(ctx, od, kinds)
    return r


def act_cook_with_cache_count(ctx, content, cache):
    r, _ = _cook(ctx, _copy(ctx, content, "content"), cache=_copy(ctx, cache, "cache"), extra=["--stats"])
    r["result"] = _stat(r, "assets cooked")
    return r


def act_cook_with_cache_file(ctx, content, cache, file):
    c = _copy(ctx, cache, "cache")
    if file == "CKH3_ENTRY":
        for root, _, files in os.walk(c):
            for f in files:
                if open(os.path.join(root, f), "rb").read(4) == b"CKH3":
                    file = os.path.relpath(os.path.join(root, f), c)
    before = hashlib.sha256(open(os.path.join(c, file), "rb").read()).hexdigest()
    r, _ = _cook(ctx, _copy(ctx, content, "content"), cache=c)
    p = os.path.join(c, file)
    after = hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else ""
    r["result"] = "unchanged" if before == after else "changed"
    return r


def act_cache_magics(ctx, content):
    r, _ = _cook(ctx, _copy(ctx, content, "content"))
    counts = {}
    for root, _, files in os.walk(os.path.join(ctx.out, "cache")):
        for f in files:
            m = open(os.path.join(root, f), "rb").read(4).decode("latin-1")
            counts[m] = counts.get(m, 0) + 1
    r["result"] = "magic,count\n" + "".join(f"{k},{v}\n" for k, v in sorted(counts.items()))
    return r


def act_strings_lint(ctx, table):
    r = ctx.run([BIN, "strings", "lint", table])
    keys = sorted(set(re.findall(r"(?m)^\s*([a-z]+\.[a-z_.]+)\b", r["out"] + r["err"])))
    r["result"] = "key\n" + "".join(k + "\n" for k in keys)
    return r


def act_strings_preview(ctx, table, key, locale, n):
    r = ctx.run([BIN, "strings", "preview", table, key, "--locale", locale, "--n", str(n)])
    r["result"] = r["out"].rstrip("\n")
    return r


def act_strings_cooked(ctx, table, keys, locales):
    rows = ["key\tlocale\ttext"]
    r = None
    for loc in locales:
        for k in keys:
            r = ctx.run([BIN, "strings", "show-cooked", table, k, "--locale", loc])
            t = r["out"].rstrip("\n").replace(" ", "<NBSP>").replace(" ", "<NNBSP>")
            rows.append(f"{k}\t{loc}\t{t}")
    r["result"] = "\n".join(rows) + "\n"
    return r


def act_strings_sorted(ctx, table, locale):
    return ctx.run([BIN, "strings", "sorted", table, "--prefix", "codex.", "--locale", locale])


def act_help_text(ctx):
    r = ctx.run([BIN, "cook", "--help"])
    r["result"] = r["out"] + r["err"]
    return r


def act_run_tests(ctx):
    ctx.run(["sh", "-c", BUILD], timeout=1800)
    return ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=1800)
