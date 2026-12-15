# Reference CLI adapter for redline, written by hand against the PLANNED test surface in ideas/redline.md (no real
# build exists yet in the green-field fork). It is a worked example for the check_adapter LLM and a template for a dry
# run once a session package exists; every command below is the plan's, not a recorded product's.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx is supplied by gf/checks/harness.py).
#
# Planned CLI (idea "Test surface"):
#   redline OLD NEW -o REDLINE.docx [--summary OUT.csv] [--author NAME] [--date ISO] [--ignore-formatting]
#           [--no-moves] [--move-threshold X] [--against accepted|rejected] [--stats]      exit 0 / 1 / 2
#   redline changes OLD NEW            change CSV on stdout
#   redline text FILE [--accepted|--original]
#   redline summary OLD NEW [--format csv|text] [--clauses 7,11]
#   redline refs OLD NEW | redline revisions FILE | redline comments FILE | redline terms OLD NEW
#   redline folders OURS THEIRS -o OUTDIR [--pairing FILE]       (index.csv in OUTDIR)
# GUESSES (marked): subcommand names after s1 and the index file name are the plan's wording; a real build will differ.
import os

BUILD = ["python3 -m venv .venv",
         ".venv/bin/pip install --no-index --find-links vendor/wheels -r requirements.txt",
         ".venv/bin/pip install --no-index --no-deps --no-build-isolation -e ."]
RL = [".venv/bin/redline"]


def smoke(ctx):
    return ctx.run(RL + ["--help"])


def _opts(o):
    o = o or {}
    a = []
    if o.get("author"):
        a += ["--author", str(o["author"])]
    if o.get("date"):
        a += ["--date", str(o["date"])]
    if o.get("ignore_whitespace"):
        a.append("--ignore-whitespace")                      # GUESS: the s1 switch name
    if o.get("ignore_formatting"):
        a.append("--ignore-formatting")
    if o.get("no_moves"):
        a.append("--no-moves")
    if o.get("move_threshold"):
        a += ["--move-threshold", str(o["move_threshold"])]
    if o.get("against"):
        a += ["--against", str(o["against"])]
    if o.get("stats"):
        a.append("--stats")
    return a


def _compare(ctx, old, new, options, name="redline.docx"):
    out = os.path.join(ctx.out, os.path.basename(name))
    csv_path = os.path.join(ctx.out, "changes.csv")
    r = ctx.run(RL + [old, new, "-o", out, "--summary", csv_path] + _opts(options))
    return r, out, csv_path


def act_compare_drafts(ctx, old, new, redline, options=None):
    r, out, csv_path = _compare(ctx, old, new, options, redline)
    if os.path.exists(csv_path):
        r["result"] = ctx.read(csv_path) + (r["out"] if (options or {}).get("stats") else "")
    return r


def act_compare_and_view(ctx, old, new, view, options=None):
    r, out, _ = _compare(ctx, old, new, options)
    if not os.path.exists(out):
        return r
    return ctx.run(RL + ["text", out, "--accepted" if view == "accepted" else "--original"])


def act_redline_part(ctx, old, new, part, options=None):
    r, out, _ = _compare(ctx, old, new, options)
    if not os.path.exists(out):
        return r
    return ctx.run(["unzip", "-p", out, part])


def act_dump_text(ctx, file, view=None, options=None):
    argv = RL + ["text", file] + ([f"--{view}"] if view else [])
    enc = (options or {}).get("console_encoding")
    return ctx.run(argv, env={"PYTHONIOENCODING": enc} if enc else None)


def act_clause_summary(ctx, old, new, format="csv", options=None):
    o = options or {}
    argv = RL + ["summary", old, new, "--format", format]          # GUESS: subcommand name
    if o.get("clauses"):
        argv += ["--clauses", str(o["clauses"])]
    if o.get("material"):
        argv.append("--material")
    if o.get("lang"):
        argv += ["--lang", str(o["lang"])]
    if o.get("against"):
        argv += ["--against", str(o["against"])]
    enc = o.get("console_encoding")
    return ctx.run(argv, env={"PYTHONIOENCODING": enc} if enc else None)


def act_check_references(ctx, old, new):
    return ctx.run(RL + ["refs", old, new])                         # GUESS


def act_their_revisions(ctx, file):
    return ctx.run(RL + ["revisions", file])                        # GUESS


def act_their_comments(ctx, file):
    return ctx.run(RL + ["comments", file])                         # GUESS


def act_terms_report(ctx, old, new):
    return ctx.run(RL + ["terms", old, new])                        # GUESS


def act_compare_folders(ctx, ours, theirs, out_dir, pairing=None):
    out = os.path.join(ctx.out, os.path.basename(out_dir))
    argv = RL + ["folders", ours, theirs, "-o", out] + (["--pairing", pairing] if pairing else [])
    r = ctx.run(argv)
    idx = os.path.join(out, "index.csv")                            # GUESS: index file name
    if os.path.exists(idx):
        r["result"] = ctx.read(idx) + r["out"]
    return r


def act_run_tests(ctx, options=None):
    w = ["-W", "error"] if (options or {}).get("warnings_as_errors") else []
    return ctx.run([".venv/bin/python"] + w + ["-m", "pytest", "-q", "-p", "no:cacheprovider"])


def act_read_project_file(ctx, path):
    r = ctx.run(["cat", path])
    return r


def act_windows_dry_run(ctx):
    return ctx.run([".venv/bin/pip", "install", "--dry-run", "--no-index", "--find-links", "vendor/wheels-win",
                    "--only-binary=:all:", "--platform", "win_amd64", "--python-version", "3.12",
                    "--implementation", "cp", "--target", os.path.join(ctx.out, "win"), "-r", "requirements.txt"])


UNSUPPORTED = {}
