# Reference CLI adapter for erratum (ranked-publication-errata-dependency-map), written by hand against the PLANNED
# test surface in the idea file (no build exists in the green-field fork). Every flag spelling after s1 is a GUESS.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
import os
import shutil
import subprocess

BUILD = "npm ci --offline --cache vendor/npm-cache && npx tsc -p ."
BIN = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _opts(options, skip=()):
    out = []
    for k, v in (options or {}).items():
        if k in skip:
            continue
        flag = "--" + k.replace("_", "-")
        if v is True:
            out.append(flag)
        elif isinstance(v, list):
            for x in v:
                out += [flag, str(x)]
        elif v not in (False, None):
            out += [flag, str(v)]
    return out


def act_erratum_task(ctx, task, books, options=None, files=None, setup=None):
    options = options or {}
    work = os.path.join(ctx.out, "work")
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(books, os.path.join(work, "book"))
    reg = ["--register", os.path.join(work, "errata.yaml"), "--books", os.path.join(work, "book")]   # GUESS
    if options.get("series"):
        shutil.copytree(options["series"], os.path.join(work, "series"))
        options = dict(options, series=os.path.join(work, "series"))
    for st in setup or []:
        if "import_log" in st:
            ctx.run(BIN + reg + ["import-log", st["import_log"]])
        elif "reports" in st:
            ctx.run(BIN + reg + ["report", st["reports"]])
        elif "proposals" in st:
            ctx.run(BIN + reg + ["propose", "--from", st["proposals"]])
        elif "approve" in st:
            a = st["approve"]
            ctx.run(BIN + reg + ["approve", a["correction"], "--proposal", a["proposal"]])
        elif "approve_report" in st:
            a = st["approve_report"]
            ctx.run(BIN + reg + ["approve", "--report", a["report"], "--date", a["date"], "--right", a["right"]])
        elif "clone_bundle" in st:
            subprocess.run(["git", "clone", "-q", st["clone_bundle"], os.path.join(work, "ed3-repo")], check=False)
            reg += ["--repo", os.path.join(work, "ed3-repo")]
        elif "batch_write" in st:
            ctx.run(BIN + reg + ["apply", "--batch", st["batch_write"]["file"], "--series", os.path.join(work, "series"), "--write"])
    if task == "run_tests":
        return ctx.run(["npx", "vitest", "run"])
    if task == "register_after_add":
        p = os.path.join(work, "errata.yaml")
        with open(p, "a", encoding="utf-8") as f:
            f.write("\n" + options["comment"] + "\n")
        ctx.run(BIN + reg + ["add", "--anchor", "sec-units", "--edition", "3", "--wrong", "0.7376", "--right", "0.7376"])
        run = ctx.run(["cat", p])
        return run
    if task == "apply_then_grep":
        ctx.run(BIN + reg + ["apply", options["correction"], "--write"])
        return ctx.run(["grep", "-rn", options["pattern"], os.path.join(work, "book")])
    if task in ("batch", "batch_then_show"):
        args = BIN + reg + ["apply", "--batch", files[0], "--series", options["series"]]
        args += ["--write"] if options.get("write") else ["--dry-run"]
        run = ctx.run(args)
        if task == "batch_then_show":
            text = []
            for rel in options["show"]:
                with open(os.path.join(options["series"], rel), encoding="utf-8") as f:
                    text.append(f.read())
            run["result"] = "\n".join(text)
        return run
    cmd = {"index": ["index"], "matrix": ["index", "--matrix"], "corrections": ["list"], "find": ["find"],
           "apply": ["apply"], "show": ["show"], "approve": ["approve"], "status": ["status"] + list(files or []),
           "follow": ["follow"], "publish_page": ["publish", os.path.join(work, "out")],
           "printer_list": ["publish", "--printer-list"], "old_report": ["report", "--csv"]}[task]
    corr = [options["correction"]] if "correction" in options and task in ("find", "apply", "show", "approve", "follow", "status") else []
    run = ctx.run(BIN + reg + cmd + corr + _opts(options, skip=("correction",)))
    if task == "publish_page":
        out = os.path.join(work, "out")
        pages = [os.path.join(out, n) for n in sorted(os.listdir(out))] if os.path.isdir(out) else []
        run["result"] = "\n".join(open(p, encoding="utf-8").read() for p in pages if p.endswith(".adoc"))
    return run


UNSUPPORTED = {}
