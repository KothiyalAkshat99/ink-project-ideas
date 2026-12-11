# Reference CLI adapter for hrcompare, hand-written 2026-12-11 against the idea file's "Test surface"
# (`hrcompare grid|baseline|gas|option|compare|gaps|fit|periods|days|units|uncertainty|study`). No build exists yet:
# a worked example for the check_adapter LLM; every flag is a GUESS. The product is asked for CSV on stdout.
import os

BUILD = "python3 -m pip install -e . --no-deps --no-build-isolation -q"
EXE = ["python3", "-m", "hrcompare"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def _period(start, end):
    return ["--from", start, "--to", end]


def act_grid(ctx, folder, start, end):
    return _out(ctx.run(EXE + ["grid", folder, "--csv"] + _period(start, end)))


def act_baseline_daily(ctx, folder, start, end):
    return _out(ctx.run(EXE + ["baseline", folder, "--daily", "--csv"] + _period(start, end)))


def act_gas_daily(ctx, gas):
    return _out(ctx.run(EXE + ["gas", gas, "--daily", "--csv"]))


def act_plate(ctx, folder, start, end, eff):
    return _out(ctx.run(EXE + ["option", "plate", folder, "--eff", str(eff), "--daily", "--csv"] + _period(start, end)))


def act_wheel_vs_plate(ctx, folder, start, end, plate_eff, wheel_sensible, wheel_latent):
    return _out(ctx.run(EXE + ["compare", folder, "--plate", str(plate_eff), "--wheel", f"{wheel_sensible},{wheel_latent}",
                               "--daily", "--csv"] + _period(start, end)))


def act_wheel_range(ctx, folder, start, end, wheel_sensible, wheel_latent):
    return _out(ctx.run(EXE + ["option", "wheel", folder, "--eff", str(wheel_sensible), "--latent-eff", str(wheel_latent),
                               "--ranges", "--daily", "--csv"] + _period(start, end)))


def act_fit_trial(ctx, folder, fit_start, fit_end):
    return _out(ctx.run(EXE + ["fit", folder, "--fit", f"{fit_start}..{fit_end}", "--csv"]))


def act_test_trial(ctx, folder, fit_start, fit_end, test_start, test_end):
    return _out(ctx.run(EXE + ["fit", folder, "--fit", f"{fit_start}..{fit_end}", "--test", f"{test_start}..{test_end}",
                               "--daily", "--csv"]))


def act_periods(ctx, folder, plate_eff, wheel_sensible, wheel_latent):
    return _out(ctx.run(EXE + ["periods", folder, "--plate", str(plate_eff), "--wheel", f"{wheel_sensible},{wheel_latent}",
                               "--csv"]))


def act_daily_detail(ctx, folder, dates, plate_eff):
    return _out(ctx.run(EXE + ["days", folder, "--plate", str(plate_eff), "--csv"] + list(dates)))


def act_unit_report(ctx, folder):
    return _out(ctx.run(EXE + ["units", folder, "--csv"]))


def act_uncertainty(ctx, folder, start, end, accuracy, plate_eff, wheel_latent):
    return _out(ctx.run(EXE + ["uncertainty", folder, "--accuracy", accuracy, "--plate", str(plate_eff),
                               "--wheel-latent", str(wheel_latent), "--csv"] + _period(start, end)))


def _study(ctx, folder, accuracy):
    out = os.path.join(ctx.out, "study")
    r = ctx.run(EXE + ["study", folder, "--accuracy", accuracy, "-o", out])
    return r, out


def act_study_pack(ctx, folder, accuracy):
    r, out = _study(ctx, folder, accuracy)
    p = os.path.join(out, "summary.csv")
    r["result"] = ctx.read(p) if os.path.exists(p) else ""
    return r


def act_study_files(ctx, folder, accuracy):
    r, out = _study(ctx, folder, accuracy)
    names = []
    for root, _, files in os.walk(out):
        names += [os.path.relpath(os.path.join(root, f), out) for f in files]
    r["result"] = "\n".join(sorted(names)) + "\n"
    return r


def act_run_tests(ctx):
    r = ctx.run(["python3", "-m", "pytest", "-q"])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
