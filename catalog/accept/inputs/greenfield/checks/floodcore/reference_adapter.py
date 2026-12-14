# Reference CLI adapter for floodcore, hand-written 2026-12-14 against the idea file's "Test surface"
# (`floodcore route|stage|danger|ensemble|bulletin|migrate`, libfloodkern.so with the v1 C ABI). No build exists
# yet: a worked example for the check_adapter LLM; every flag is a GUESS.
import os

BUILD = "cargo build --offline --release"
BIN = "target/release/floodcore"
LIBDIR = "target/release"


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_route(ctx, network, boundary):
    return ctx.run([BIN, "route", network, boundary])


def act_route_any(ctx, network, boundary):
    return _both(ctx.run([BIN, "route", network, boundary]))


def act_stage(ctx, network, boundary, ratings):
    return ctx.run([BIN, "stage", network, boundary, "--ratings", ratings])


def act_danger(ctx, network, boundary, ratings):
    return ctx.run([BIN, "danger", network, boundary, "--ratings", ratings])


def _cc(ctx, source, exe, includes):
    args = ["cc", "-O2", "-o", exe, source] + [f"-I{d}" for d in includes] + [f"-L{LIBDIR}", "-lfloodkern"]
    return ctx.run(args)


def act_legacy_driver(ctx, network, boundary):
    exe = os.path.join(ctx.out, "ffdrive")
    _cc(ctx, "legacy/driver/ffdrive.c", exe, ["legacy/include"])
    out = os.path.join(ctx.out, "ffdrive_out.csv")
    r = ctx.run([exe, network, boundary, out], env={"LD_LIBRARY_PATH": LIBDIR})
    if not os.path.exists(out):
        return _both(r)
    r["result"] = ctx.read(out)
    return r


def act_c_caller(ctx, source, network, raw, nb):
    exe = os.path.join(ctx.out, "caller")
    _cc(ctx, source, exe, ["include", "legacy/include"])
    return _both(ctx.run([exe, network, raw, str(nb)], env={"LD_LIBRARY_PATH": LIBDIR}))


def act_python_v1(ctx, network, boundary):
    return _both(ctx.run(["python3", "legacy/python/run_forecast.py", os.path.join(LIBDIR, "libfloodkern.so"), network, boundary]))


def act_ensemble(ctx, network, members, ratings, threads):
    return ctx.run([BIN, "ensemble", network, members, "--ratings", ratings, "--threads", str(threads)], timeout=1800)


def act_bulletin(ctx, network, boundary, ratings, names, at):
    return ctx.run([BIN, "bulletin", network, boundary, "--ratings", ratings, "--names", names, "--at", str(at)])


def _migrate(ctx, network, boundary):
    net = os.path.join(ctx.out, "migrated.cfg")
    bnd = os.path.join(ctx.out, "migrated.csv")
    r = ctx.run([BIN, "migrate", network, "-o", net, "--boundary", boundary, "--boundary-out", bnd])
    return r, net, bnd


def act_migrate(ctx, network, boundary):
    r, _, _ = _migrate(ctx, network, boundary)
    return _both(r)


def act_route_migrated(ctx, network, boundary):
    _, net, bnd = _migrate(ctx, network, boundary)
    return ctx.run([BIN, "route", net, bnd])


def act_route_hot(ctx, network, part1, part2):
    st = os.path.join(ctx.out, "state.bin")
    ctx.run([BIN, "route", network, part1, "--save-state", st])
    return ctx.run([BIN, "route", network, part2, "--state", st])


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline"], timeout=1800))
