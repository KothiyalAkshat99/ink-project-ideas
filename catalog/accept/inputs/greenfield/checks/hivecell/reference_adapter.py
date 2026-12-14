# Reference CLI adapter for hivecell, hand-written 2026-12-14 against the idea file's "Test surface"
# (`hivecell-sim --config F --scenario F [--link F] [--flash-in F] [--energy] [--brownout-at K:N] [--gateway-csv F]`).
# No build exists yet: a worked example for the check_adapter LLM; every flag and the package names are GUESSES.
BUILD = "cargo build --release --offline -p hivecell-sim"
BIN = "target/release/hivecell-sim"


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def _cmd(config, scenario, link=None, flash_in=None):
    cmd = [BIN, "--config", config, "--scenario", scenario]
    if link:
        cmd += ["--link", link]
    if flash_in:
        cmd += ["--flash-in", flash_in]
    return cmd


def act_simulate(ctx, config, scenario, link=None, flash_in=None, energy=False, brownout_at=None):
    cmd = _cmd(config, scenario, link, flash_in)
    if energy:
        cmd.append("--energy")
    if brownout_at:
        cmd += ["--brownout-at", brownout_at]
    r = ctx.run(cmd, timeout=900)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_simulate_csv(ctx, config, scenario, flash_in=None):
    out = ctx.out + "/gateway.csv"
    r = ctx.run(_cmd(config, scenario, None, flash_in) + ["--gateway-csv", out], timeout=900)
    r["result"] = ctx.read(out)
    return r


def act_build_firmware(ctx):
    r = ctx.run(["cargo", "build", "--release", "--offline", "-p", "hivecell-fw", "--target", "thumbv7em-none-eabihf"],
                timeout=1200)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_run_tests(ctx):
    r = ctx.run(["cargo", "test", "--offline", "-q"], timeout=1200)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
