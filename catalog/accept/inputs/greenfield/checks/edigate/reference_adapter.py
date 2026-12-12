# Reference CLI adapter for edigate, hand-written 2026-12-12 against the idea file's "Test surface". No build exists
# yet: a worked example for the check_adapter LLM; every command and flag is a GUESS.
import os

BUILD = "mvn -o -q -DskipTests package"
EXE = ["java", "-jar", "target/edigate.jar"]


def _run(ctx, args, **kw):
    r = ctx.run(EXE + args, **kw)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def act_envelope_check(ctx, path):
    return _run(ctx, ["envelope", path])


def act_validate(ctx, path, directories, guides=None):
    a = ["validate", path, "--directories", directories] + (["--guides", guides] if guides else [])
    return _run(ctx, a, timeout=900)


def act_error_report(ctx, file, directories, guides=None):
    a = ["report", file, "--directories", directories] + (["--guides", guides] if guides else [])
    return _run(ctx, a)


def act_dump_segments(ctx, file):
    return _run(ctx, ["dump", file])


def act_guide_diff(ctx, old, new, stored, directories):
    return _run(ctx, ["guide-diff", old, new, "--impact", stored, "--directories", directories])


def act_run_tests(ctx):
    r = ctx.run(["mvn", "-o", "-q", "test"], timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
