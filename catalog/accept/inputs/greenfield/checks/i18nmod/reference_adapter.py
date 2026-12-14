# Reference CLI adapter for i18nmod, hand-written 2026-12-14 against the idea file's "Test surface"
# (`i18nmod run|explain|unused-keys`). No build exists yet: a worked example for the check_adapter LLM; every flag is
# a GUESS. The adapter copies the fixture repo, runs the product, and hashes files; it never judges a rewrite.
import hashlib, os, re, shutil

BUILD = "npm ci --offline --cache vendor/npm-cache && npx tsc -p ."
CLI = ["node", "dist/cli.js"]
SHIM = "packages/shared/src/lang-compat.ts"
EXT = (".ts", ".tsx", ".js")


def _copy(ctx, repo, name="work"):
    d = os.path.join(ctx.out, name)
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(repo, d)
    return d


def _run(ctx, args, **kw):
    return ctx.run(CLI + args, timeout=kw.pop("timeout", 3600), **kw)


def _hashes(d, root):
    rows = []
    base = os.path.join(d, root)
    for dp, _, fs in os.walk(base):
        for f in fs:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, d).replace(os.sep, "/")
            if not f.endswith(EXT) or rel == SHIM:
                continue
            rows.append(f"{rel},{hashlib.sha256(open(p, 'rb').read()).hexdigest()}")
    return "path,sha256\n" + "\n".join(sorted(rows)) + "\n"


def _migrate(ctx, repo, scope=".", extra=()):
    d = _copy(ctx, repo)
    r = _run(ctx, ["run", os.path.join(d, scope) if scope != "." else d, "--repo", d] + list(extra))
    return r, d


def smoke(ctx):
    return ctx.run(CLI + ["--help"])


def act_migrate(ctx, repo, scope, root):
    r, d = _migrate(ctx, repo, scope)
    r["result"] = _hashes(d, root)
    return r


def act_migrated_file(ctx, repo, scope, file):
    r, d = _migrate(ctx, repo, scope)
    p = os.path.join(d, file)
    r["result"] = open(p, encoding="utf-8-sig", errors="replace").read() if os.path.exists(p) else ""
    return r


def act_dry_run(ctx, repo, scope, root):
    r, d = _migrate(ctx, repo, scope, ["--dry-run"])
    r["result"] = _hashes(d, root)
    return r


def act_run_output(ctx, repo):
    r, _ = _migrate(ctx, repo)
    r["result"] = r.get("out", "") + "\n" + r.get("err", "")
    return r


def act_catalog(ctx, repo, locale):
    r, d = _migrate(ctx, repo)
    p = os.path.join(d, "locales", f"{locale}.icu.json")
    r["result"] = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    return r


def _parsed(r):
    m = re.search(r"pars\w*\D{0,20}(\d[\d,]*)", r.get("out", "") + r.get("err", ""), re.I)
    r["result"] = m.group(1).replace(",", "") if m else ""
    return r


def _rerun(ctx, repo, edits):
    d = _copy(ctx, repo)
    cache = os.path.join(ctx.out, "cache")
    shutil.rmtree(cache, ignore_errors=True)
    _run(ctx, ["run", d, "--repo", d, "--cache", cache])
    for dp, _, fs in os.walk(edits):
        for f in fs:
            src = os.path.join(dp, f)
            dst = os.path.join(d, os.path.relpath(src, edits))
            shutil.copyfile(src, dst)
    return _run(ctx, ["run", d, "--repo", d, "--cache", cache, "--stats"]), d


def act_rerun_parses(ctx, repo, edits):
    r, _ = _rerun(ctx, repo, edits)
    return _parsed(r)


def act_rerun_hashes(ctx, repo, edits):
    r, d = _rerun(ctx, repo, edits)
    r["result"] = _hashes(d, "packages")
    return r


def act_explain(ctx, repo, locations):
    d = _copy(ctx, repo)
    rows, last = ["location,rule"], None
    for loc in locations:
        last = _run(ctx, ["explain", d, loc])
        m = re.search(r"\b(R\d{1,2}|N0)\b", last.get("out", ""))
        rows.append(f"{loc},{m.group(1) if m else ''}")
    last["result"] = "\n".join(rows) + "\n"
    return last


def act_tsc_after(ctx, repo):
    r, d = _migrate(ctx, repo)
    if r.get("rc") not in (0, None):
        return r
    return ctx.run(["node", "node_modules/typescript/bin/tsc", "--noEmit", "-p", d], timeout=1800)


def act_shim_left(ctx, repo):
    r, d = _migrate(ctx, repo)
    hits = []
    for dp, _, fs in os.walk(os.path.join(d, "packages")):
        for f in fs:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, d).replace(os.sep, "/")
            if rel == SHIM:
                hits.append(rel)
            elif f.endswith(EXT) and "lang-compat" in open(p, encoding="utf-8", errors="replace").read():
                hits.append(rel)
    r["result"] = "\n".join(sorted(hits)) if hits else "none"
    return r


def act_big_digest(ctx, repo):
    r, d = _migrate(ctx, repo)
    lines = _hashes(d, "packages").splitlines()[1:]
    r["result"] = hashlib.sha256("\n".join(sorted(lines)).encode()).hexdigest()
    return r


def act_big_parses(ctx, repo):
    r, _ = _migrate(ctx, repo, ".", ["--stats"])
    return _parsed(r)


def act_unused_keys(ctx, repo):
    r, d = _migrate(ctx, repo)
    return _run(ctx, ["unused-keys", d, "--csv"])


def act_run_tests(ctx):
    return ctx.run(["node", "--test", "dist/"], timeout=1800)
