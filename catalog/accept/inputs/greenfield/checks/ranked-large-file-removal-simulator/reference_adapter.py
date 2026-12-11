# Reference CLI adapter for reclaim (ranked-large-file-removal-simulator), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every subcommand and flag
# below is a GUESS (the model invents the real CLI during the sessions).
import os

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j 4"
EXE = "./build/reclaim"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _sel(owners=None, paths=None, snapshots=None, before=None, keep=None, plan_files=None, holds=None):
    a = []
    for o in owners or []:
        a += ["--owner", o]                       # GUESS
    for p in paths or []:
        a += ["--path", p]                        # GUESS
    for s in snapshots or []:
        a += ["--snapshot", s]                    # GUESS
    if before:
        a += ["--before", before]                 # GUESS
    for k in keep or []:
        a += ["--keep", k]                        # GUESS
    for f in plan_files or []:
        a += ["--plan", f]                        # GUESS
    if holds:
        a += ["--holds", holds]                   # GUESS
    return a


def act_store_summary(ctx, store):
    return _both(ctx.run([EXE, "summary", store], timeout=300))


def act_chunk_refs(ctx, store, chunk):
    return _both(ctx.run([EXE, "refs", store, "--chunk", chunk]))


def act_plan(ctx, store, owners=None, paths=None, snapshots=None, before=None, keep=None, plan_files=None, holds=None):
    return _both(ctx.run([EXE, "plan", store] + _sel(owners, paths, snapshots, before, keep, plan_files, holds),
                         timeout=300))


def act_plan_json(ctx, store, plan_files, holds=None):
    out = os.path.join(ctx.out, "plan.json")
    r = ctx.run([EXE, "plan", store] + _sel(plan_files=plan_files, holds=holds) + ["--json", "-o", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "")
    return r


def act_explain(ctx, store, chunk, paths=None, plan_files=None, holds=None):
    return _both(ctx.run([EXE, "explain", store, chunk] + _sel(paths=paths, plan_files=plan_files, holds=holds)))


def act_orphans(ctx, store):
    return _both(ctx.run([EXE, "orphans", store]))


def act_save_and_verify(ctx, store_then, plan_file, holds, store_now):
    saved = os.path.join(ctx.out, "dryrun.json")
    ctx.run([EXE, "plan", store_then] + _sel(plan_files=[plan_file], holds=holds) + ["--save", saved])
    return _both(ctx.run([EXE, "verify-plan", saved, store_now]))


def act_curve(ctx, store):
    return _both(ctx.run([EXE, "curve", store], timeout=300))


def act_export_proof(ctx, store, plan_file, holds):
    out = os.path.join(ctx.out, "signoff.json")
    r = ctx.run([EXE, "proof", store] + _sel(plan_files=[plan_file], holds=holds) + ["-o", out])
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_proof_then_hash(ctx, store, plan_file, holds):
    out = os.path.join(ctx.out, "signoff.json")
    ctx.run([EXE, "proof", store] + _sel(plan_files=[plan_file], holds=holds) + ["-o", out])
    r = ctx.run(["sh", "-c", "cd \"$1\" && find . -type f | LC_ALL=C sort | xargs -d '\\n' sha256sum", "sh", store])
    return _both(r)


def act_read_doc(ctx, name):
    return _both(ctx.run(["cat", name]))


def act_run_tests(ctx):
    return ctx.run(["sh", "-c", BUILD + " && ctest --test-dir build --output-on-failure"], timeout=900)
