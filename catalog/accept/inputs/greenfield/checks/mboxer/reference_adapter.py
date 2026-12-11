# Reference CLI adapter for mboxer, written by hand against the PLANNED test surface in ideas/mboxer.md (no build of
# the product exists in the green-field fork). A worked example for the check_adapter LLM; every command is the plan's.
# Adapter format: gf/checks/adapter.py (BUILD, smoke, act_<name>, UNSUPPORTED; ctx from gf/checks/harness.py).
#
# Planned CLI (cobra): mboxer list SRC... [--summary] [--since D] [--until D] [--tz Z]
#   mboxer --archive DIR import SRC... | history | list | dupes [--count] | verify | show ID [--outline] |
#   attachments [--distinct] | extract ID|--all -o DIR | charsets | labels | search Q [--count] [--limit N --offset M] |
#   conversations [--count] [--person ADDR] | thread ID | waiting --as-of D | export --person X... -o DIR [--roles] |
#   index status | retention --policy FILE --dry-run | hold-report FILE | erase --person X... [--preview] [--yes] |
#   person NAME [--csv FILE] | view (line-based, stdin)
# GUESSES (marked): flag spellings after s1, where the raw store lives, `copies --count`.
import os

ENV = {"GOFLAGS": "-mod=vendor", "GOPROXY": "off", "GOTOOLCHAIN": "local"}
BUILD = "go build -tags sqlite_fts5 -o mboxer ."
BIN = ["./mboxer"]


def smoke(ctx):
    return ctx.run(BIN + ["--help"])


def _m(ctx, *args, stdin=None):
    arch = os.path.join(ctx.out, "archive")
    return ctx.run(BIN + ["--archive", arch] + [str(a) for a in args], stdin=stdin)


def act_list_mail(ctx, sources, options):
    args = ["list"] + list(sources)
    o = options or {}
    if o.get("summary"):
        args.append("--summary")
    for k in ("since", "until", "tz"):
        if o.get(k):
            args += [f"--{k}", o[k]]
    return ctx.run(BIN + args)


def _person_args(xs):
    out = []
    for x in xs:
        out += ["--person", x]
    return out


def act_archive_replay(ctx, imports, steps, show):
    arch = os.path.join(ctx.out, "archive")
    exp = os.path.join(ctx.out, "export")
    msgs = []
    for run in imports:
        r = _m(ctx, "import", *run)
        if r["rc"] != 0:
            msgs.append(r["out"] + r["err"])
    for st in steps or []:
        if st.get("flip_one_stored_byte"):
            r = ctx.run(["sh", "-c", "f=$(find \"$1\" -type f -path '*raw*' -size +1k | sort | head -1); "
                         "printf 'X' | dd of=\"$f\" bs=1 seek=200 conv=notrunc 2>/dev/null", "sh", arch])
        elif st.get("verify"):
            r = _m(ctx, "verify")
        elif "export_person" in st:
            r = _m(ctx, "export", *_person_args(st["export_person"]), "-o", exp)
        elif "erase_preview_person" in st:
            r = _m(ctx, "erase", *_person_args(st["erase_preview_person"]), "--preview")
        elif "erase_person" in st:
            r = _m(ctx, "erase", *_person_args(st["erase_person"]), "--yes")
        elif "import" in st:
            r = _m(ctx, "import", *st["import"])
        elif st.get("make_readonly"):
            r = ctx.run(["chmod", "-R", "a-w", arch])
        else:
            continue
        if r["rc"] != 0:
            msgs.append(r["out"] + r["err"])
    kind, _, arg = str(show).partition(":")
    tree = ["sh", "-c", "cd \"$1\" && find . -type f -print0 | sort -z | xargs -0 sha256sum", "sh"]
    if kind == "archive_tree_hash" or kind == "store_shas":
        r = ctx.run(tree + [arch])
    elif kind == "export_tree_hash":
        r = ctx.run(tree + [exp])
    elif kind == "export_files":
        r = ctx.run(["sh", "-c", "cd \"$1\" && find . -type f | sort", "sh", exp])
    elif kind == "export_index":
        r = ctx.run(["cat", os.path.join(exp, "index.csv")])
    elif kind == "export_check":
        r = ctx.run(["sh", "-c", "cd \"$1\" && sha256sum -c --quiet SHA256SUMS", "sh", exp])     # GUESS: file name
    elif kind == "grep_archive":
        r = ctx.run(["sh", "-c", "grep -r -a -l -E \"$2\" \"$1\" || true", "sh", arch, arg])
    elif kind == "extract_shas":
        out = os.path.join(ctx.out, "att")
        _m(ctx, "extract", "--all", "-o", out)
        r = ctx.run(tree + [out])
    elif kind == "view_stdin":
        r = _m(ctx, "view", stdin=arg)
    elif kind == "import":
        r = _m(ctx, "import", arg)
    else:
        cmd = {"list": ["list"], "history": ["history"], "dupes": ["dupes"], "dupes_count": ["dupes", "--count"],
               "copies_count": ["copies", "--count"], "verify": ["verify"], "charsets": ["charsets"],
               "attachments": ["attachments"], "attachments_distinct": ["attachments", "--distinct", "--count"],
               "show_outline": ["show", arg, "--outline"], "labels": ["labels"], "search": ["search", arg],
               "search_count": ["search", "--count", arg], "conversations_count": ["conversations", "--count"],
               "conversations_for": ["conversations", "--person", arg], "thread": ["thread", arg],
               "waiting": ["waiting", "--as-of", arg], "export_roles": ["export", "--roles", "--dry-run"],
               "index_status": ["index", "status"], "retention": ["retention", "--policy", arg, "--dry-run"],
               "hold_report": ["hold-report", arg], "erase_preview": ["erase", "--preview", "--last"],
               "person": ["person", arg]}.get(kind)
        if kind == "search_page":
            q, lim, off = arg.rsplit(":", 2)
            cmd = ["search", q, "--limit", lim, "--offset", off]
        r = _m(ctx, *cmd)
    if msgs:
        r["result"] = "\n".join(msgs) + "\n" + (r.get("out") or "")
    return r


def act_read_project_file(ctx, name):
    return ctx.read(name)


def act_go_vet(ctx):
    return ctx.run(["go", "vet", "-tags", "sqlite_fts5", "./..."])


UNSUPPORTED = {}
