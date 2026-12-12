# Reference CLI adapter for switchsheet, hand-written 2026-12-12 against the idea file's "Test surface"
# (`python -m switchsheet state|replay|check|day|dss|suggest|tui|exercise|week`). No build exists yet: a worked
# example for the check_adapter LLM; every flag is a GUESS.
BUILD = ""
PY = ["python3", "-m", "switchsheet"]


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def smoke(ctx):
    return ctx.run(PY + ["--help"])


def act_network_state(ctx, network, open, close):
    args = PY + ["state", network]
    for d in open:
        args += ["--open", d]
    for d in close:
        args += ["--close", d]
    return _both(ctx.run(args))


def act_replay(ctx, network, schedule, register):
    return _both(ctx.run(PY + ["replay", network, schedule] + (["--register", register] if register else [])))


def act_desk_check(ctx, network, schedules, register):
    return _both(ctx.run(PY + ["check", network] + list(schedules) + (["--register", register] if register else [])))


def act_day_check(ctx, network, schedules, register, date):
    args = PY + ["day", network, "--date", date] + list(schedules) + (["--register", register] if register else [])
    return _both(ctx.run(args))


def act_dss_import(ctx, files):
    return _both(ctx.run(PY + ["dss", "import"] + list(files)))


def act_dss_state(ctx, files, open):
    args = PY + ["dss", "state"] + list(files)
    for d in open:
        args += ["--open", d]
    return _both(ctx.run(args))


def act_suggest(ctx, network, section):
    return _both(ctx.run(PY + ["suggest", network, section]))


def act_tui_snapshot(ctx, network, schedule, steps):
    return _both(ctx.run(PY + ["tui", network, schedule, "--headless-snapshot", "--steps", str(steps)], timeout=120))


def act_exercise_score(ctx, network, exercise, answer):
    return _both(ctx.run(PY + ["exercise", "score", network, exercise, answer]))


def act_week_check(ctx, network, folder):
    return _both(ctx.run(PY + ["week", network, folder], timeout=300))


def act_run_tests(ctx):
    return _both(ctx.run(["python3", "-m", "pytest", "-q"], timeout=900))
