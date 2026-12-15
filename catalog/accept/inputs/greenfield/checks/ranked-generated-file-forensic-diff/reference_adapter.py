# Reference CLI adapter for gendrift (ranked-generated-file-forensic-diff), written by hand against the PLANNED test
# surface in the idea file (no build exists in the green-field fork). Flag spellings after s1 are GUESSES.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
import hashlib
import json
import os
import re
import shutil
import subprocess
import tarfile

BUILD = "cargo build --release --offline"
BIN = [os.path.abspath("target/release/gendrift")]


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _opts(options):
    out = []
    for k, v in (options or {}).items():
        flag = "--" + k.replace("_", "-")
        if v is True:
            out.append(flag)
        elif v not in (False, None):
            out += [flag, str(v)]
    return out


def _tree_hash(root):
    h = hashlib.sha256()
    for d, _, fs in sorted(os.walk(root)):
        for f in sorted(fs):
            p = os.path.join(d, f)
            h.update(p[len(root):].encode())
            with open(p, "rb") as fh:
                h.update(fh.read())
    return h.hexdigest()


def _untar(path, dest):
    os.makedirs(dest, exist_ok=True)
    with tarfile.open(path) as tf:
        tf.extractall(dest, filter="data")
    return os.path.join(dest, os.listdir(dest)[0])


def _strip_volatile(text):
    try:
        d = json.loads(text)
    except ValueError:
        return text
    def walk(x):
        if isinstance(x, dict):
            return {k: walk(v) for k, v in x.items() if not re.search(r"(?i)(time|elapsed|cache|duration)", k)}
        if isinstance(x, list):
            return [walk(v) for v in x]
        return x
    return json.dumps(walk(d), sort_keys=True)


def act_gd_task(ctx, task, a=None, b=None, src=None, repo=None, change=None, target=None, edit=None, options=None):
    opts = dict(options or {})
    if task == "run_tests":
        return ctx.run(["cargo", "test", "--offline"])
    if task in ("replay", "witness"):
        work = os.path.join(ctx.out, "src")
        shutil.rmtree(work, ignore_errors=True)
        shutil.copytree(src, work)
        before = _tree_hash(work)
        check = opts.pop("check_src_untouched", False)
        args = BIN + [task, "--build", b, "--src", work]
        for path, repl in (change or {}).items():
            args += ["--change", f"{path}={repl}"]
        if target:
            args += ["--target", target]
        r = ctx.run(args + _opts(opts))
        if check:
            print("src untouched: " + ("yes" if _tree_hash(work) == before else "no"))
        return r
    if task in ("scan", "scan_incremental"):
        ta = _untar(a, os.path.join(ctx.out, "ta"))
        tb = _untar(b, os.path.join(ctx.out, "tb"))
        cache = os.path.join(ctx.out, "scan-cache")
        if task == "scan":
            return ctx.run(BIN + ["scan", ta, tb] + _opts(opts))
        ctx.run(BIN + ["scan", ta, tb, "--cache", cache, "--json"])
        with open(os.path.join(tb, edit), "a", encoding="utf-8") as f:
            f.write("constexpr int kAddedByHand = 1;\n")
        inc = ctx.run(BIN + ["scan", ta, tb, "--cache", cache, "--json"])
        full = ctx.run(BIN + ["scan", ta, tb, "--json"])
        same = _strip_volatile(getattr(inc, "stdout", str(inc))) == _strip_volatile(getattr(full, "stdout", str(full)))
        print("incremental==full: " + ("yes" if same else "no"))
        return ctx.run(BIN + ["scan", ta, tb, "--cache", cache])
    if task == "report":
        out = os.path.join(ctx.out, "report")
        show = opts.pop("show", None)
        r = ctx.run(BIN + ["report", a, b, "--out", out] + _opts(opts))
        moved = os.path.join(ctx.out, "copied-elsewhere", "report")
        shutil.rmtree(os.path.dirname(moved), ignore_errors=True)
        shutil.copytree(out, moved)
        broken, files = 0, 0
        for d, _, fs in os.walk(moved):
            for f in fs:
                files += 1
                if f.endswith(".md"):
                    text = open(os.path.join(d, f), encoding="utf-8").read()
                    for link in re.findall(r"\]\(([^)#\s]+)", text):
                        if "://" not in link and not os.path.exists(os.path.normpath(os.path.join(d, link))):
                            broken += 1
        print(f"report files: {files}\nbroken links: {broken}")
        if show:
            for d, _, fs in os.walk(moved):
                for f in sorted(fs):
                    if f.endswith("." + show):
                        print(open(os.path.join(d, f), encoding="utf-8").read())
        return r
    args = BIN + [task]
    if a:
        args.append(a)
    if b:
        args.append(b)
    if repo:
        args += ["--repo", repo]
    return ctx.run(args + _opts(opts))


UNSUPPORTED = {}
