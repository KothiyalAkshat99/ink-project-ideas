# Reference CLI adapter for pktgen, hand-written 2026-12-14 against the idea file's "Test surface"
# (`pktgen decode|summary|tc|emit-c|limits|check-spec|migrate|explain`, `cargo run --example selftest`). No build
# exists yet: a worked example for the check_adapter LLM; every flag is a GUESS.
import os

BUILD = "cargo build --offline --release --workspace --examples"
BIN = "target/release/pktgen"
SPECS = ["specs/nila.layout"]


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _sc(spacecraft):
    return ["--spacecraft", spacecraft] if spacecraft else []


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_decode_packet(ctx, spacecraft, files, packet, seq):
    return _both(ctx.run([BIN, "decode"] + _sc(spacecraft) + list(files) + ["--packet", packet, "--seq", str(seq)]))


def act_decode_summary(ctx, spacecraft, files, merge):
    return _both(ctx.run([BIN, "summary"] + _sc(spacecraft) + (["--merge"] if merge else []) + list(files),
                         timeout=120))


def act_generated_selftest(ctx, spacecraft, file):
    return _both(ctx.run(["cargo", "run", "--offline", "--release", "-q", "--example", "selftest", "--",
                          "--spacecraft", spacecraft, file], timeout=600))


def act_build_tc(ctx, name, values, seq):
    return _both(ctx.run([BIN, "tc", name] + [f"{k}={v}" for k, v in values.items()] + ["--seq", str(seq)]))


def act_emit_c_header(ctx):
    return _both(ctx.run([BIN, "emit-c", "payload_status"]))


def act_limits_report(ctx, spacecraft, files):
    return _both(ctx.run([BIN, "limits"] + _sc(spacecraft) + list(files)))


def act_check_spec(ctx, spec):
    return _both(ctx.run([BIN, "check-spec", spec]))


def act_migrate_and_decode(ctx, spec, spacecraft, file, packet, seq):
    out = os.path.join(ctx.out, "converted.layout2")
    ctx.run([BIN, "migrate", spec, "-o", out])
    return _both(ctx.run([BIN, "decode", "--only-spec", out] + _sc(spacecraft) + [file, "--packet", packet,
                                                                                 "--seq", str(seq)]))


def act_decode_with_spec(ctx, specs, spacecraft, file, packet, seq):
    args = []
    for s in specs:
        args += ["--only-spec", s]
    return _both(ctx.run([BIN, "decode"] + args + _sc(spacecraft) + [file, "--packet", packet, "--seq", str(seq)]))


def act_explain_packet(ctx, spacecraft, file, packet, seq):
    return _both(ctx.run([BIN, "explain"] + _sc(spacecraft) + [file, "--packet", packet, "--seq", str(seq)]))


def act_run_tests(ctx):
    return _both(ctx.run(["cargo", "test", "--offline", "--workspace"], timeout=1200))
