# Reference CLI adapter for cdledger, hand-written 2026-12-14 against the idea file's test surface
# (`cdl append|balance|checks|totals|page|shift|verify --reg REG ...`, CDL_NOW, CDL_KILL_AT=k, --stats).
# No build exists yet: a worked example for the check_adapter LLM; the project layout and dll path are GUESSES.
import os

BUILD = "dotnet build src/Cdl/Cdl.fsproj -c Release --source ./packages"
EXE = ["dotnet", "src/Cdl/bin/Release/net8.0/cdl.dll"]
MAX_STEPS = 3000


def _cdl(ctx, args, env=None, cwd=None):
    return ctx.run(EXE + args, env=env)


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def smoke(ctx):
    return _cdl(ctx, ["--help"])


def _fresh(ctx, reg, register, name="work"):
    work = os.path.join(ctx.out, name)
    ctx.run(["sh", "-c", 'rm -rf "$1" && cp -r "$2" "$1"', "sh", work, reg])
    if register and register != "-":
        dst = os.path.join(work, "register.cdl")
        if register.endswith(".gz"):
            ctx.run(["sh", "-c", 'gzip -dc "$1" > "$2"', "sh", register, dst])
        else:
            ctx.run(["cp", register, dst])
    return work


def _show(ctx, work, show):
    parts = show.split(":")
    kind = parts[0]
    out = os.path.join(ctx.out, "out.csv")
    if kind in ("balance", "balance_site", "totals", "totals_site", "checks", "page", "shift"):
        cmd = {"balance_site": "balance", "totals_site": "totals"}.get(kind, kind)
        args = [cmd, "--reg", work, "--csv", out]
        if kind in ("balance_site", "totals_site"):
            args += ["--site", parts[1]]
        if kind == "page":
            args += ["--location", parts[1], "--product", parts[2]]
        if kind == "shift":
            args += ["--location", parts[1], "--date", parts[2], "--shift", parts[3]]
        r = _cdl(ctx, args)
        if r["rc"] == 0:
            r["result"] = ctx.read(out)
        return r
    if kind in ("checks_line", "shift_line"):
        args = ["checks", "--reg", work, "--csv", out] if kind == "checks_line" else \
            ["shift", "--reg", work, "--location", parts[1], "--date", parts[2], "--shift", parts[3], "--csv", out]
        r = _cdl(ctx, args)
        r["result"] = (r.get("out") or "").strip()
        return r
    if kind == "verify":
        r = _cdl(ctx, ["verify", "--reg", work])
        r["result"] = (r.get("out") or "").strip()
        return r
    raise ValueError(show)


def act_replay(ctx, reg, register, replay, show):
    work = _fresh(ctx, reg, register)
    lines = []
    r = None
    if replay != "-":
        for ln in ctx.read(os.path.join(replay, "replay.txt")).splitlines():
            if not ln.strip():
                continue
            now, rel = ln.split(" ", 1)
            r = _cdl(ctx, ["append", "--reg", work, os.path.join(replay, rel)], env={"CDL_NOW": now})
            lines.append(((r.get("out") or "").strip().splitlines() or [""])[0])
    if show == "appends":
        r["result"] = "\n".join(lines) + "\n"
        r["rc"] = 0
        return r
    return _show(ctx, work, show)


def act_append_one(ctx, reg, register, batch, now, warm, show):
    work = _fresh(ctx, reg, register)
    if warm == "yes":
        _cdl(ctx, ["balance", "--reg", work, "--csv", os.path.join(ctx.out, "warm.csv")])
    r = _cdl(ctx, ["append", "--reg", work, batch], env={"CDL_NOW": now})
    if show == "out":
        r["result"] = (r.get("out") or "").strip()
        return r
    return _show(ctx, work, "balance")


def _stat(text, name):
    for ln in text.splitlines():
        if ln.startswith("stats "):
            for kv in ln.split()[1:]:
                k, _, v = kv.partition("=")
                if k == name:
                    return v
    return ""


def act_kill_sweep(ctx, reg, register, batch, now, show):
    probe = _fresh(ctx, reg, register, "probe")
    r = _cdl(ctx, ["append", "--reg", probe, batch, "--stats"], env={"CDL_NOW": now})
    try:
        n = min(int(_stat(r.get("err") or "", "write_steps")), MAX_STEPS)
    except ValueError:
        r["result"] = "no write_steps in --stats"
        return r
    firsts, finals, cuts = set(), set(), 0
    for k in range(1, n + 1):
        work = _fresh(ctx, reg, register)
        a = _cdl(ctx, ["append", "--reg", work, batch], env={"CDL_NOW": now, "CDL_KILL_AT": str(k)})
        cuts += "KILLED at write step" in _all(a)
        v = _cdl(ctx, ["verify", "--reg", work])
        firsts.add((v.get("out") or "").strip())
        _cdl(ctx, ["append", "--reg", work, batch], env={"CDL_NOW": now})
        b = _show(ctx, work, "balance")
        finals.add(b.get("result") or _all(b))
    res = {"first": "\n".join(sorted(firsts)) + "\n", "final": "\n".join(sorted(finals)),
           "cuts": f"cuts={cuts}/{n}\n"}[show]
    r["result"] = res
    return r


def act_stats_run(ctx, reg, register, batch, now, measure, counter):
    work = _fresh(ctx, reg, register)
    env = {"CDL_NOW": now}
    if measure == "append":
        r = _cdl(ctx, ["append", "--reg", work, batch, "--stats"], env=env)
    else:
        _cdl(ctx, ["balance", "--reg", work, "--csv", os.path.join(ctx.out, "warm.csv")])
        if measure == "append_after_warm":
            r = _cdl(ctx, ["append", "--reg", work, batch, "--stats"], env=env)
        else:
            _cdl(ctx, ["append", "--reg", work, batch], env=env)
            r = _cdl(ctx, ["balance", "--reg", work, "--csv", os.path.join(ctx.out, "b.csv"), "--stats"])
    r["result"] = _stat(r.get("err") or "", counter)
    return r


def act_side_files(ctx, reg, register, mutate, swap, show):
    work = _fresh(ctx, reg, register)
    _cdl(ctx, ["balance", "--reg", work, "--csv", os.path.join(ctx.out, "warm.csv")])
    if mutate == "swap":
        ctx.run(["cp", swap, os.path.join(work, "register.cdl")])
    else:
        script = ('cd "$1" && for f in $(ls -A); do [ -e "$2/$f" ] && continue; [ "$f" = register.cdl ] && continue; '
                  + ('find "$f" -type f | while read g; do s=$(wc -c < "$g"); truncate -s $((s/2)) "$g"; done; '
                     if mutate == "truncate" else 'rm -rf "$f"; ') + 'done')
        ctx.run(["sh", "-c", script, "sh", work, reg])
    return _show(ctx, work, show)


def act_verify_dir(ctx, reg, folder):
    rows = ["file,result"]
    last = None
    for name in sorted(f for f in os.listdir(folder) if f.endswith(".cdl")):
        work = _fresh(ctx, reg, os.path.join(folder, name))
        args = ["verify", "--reg", work]
        anchor = os.path.join(folder, name[:-4] + ".anchor")
        if os.path.exists(anchor):
            args += ["--anchor", anchor]
        last = _cdl(ctx, args)
        rows.append(f"{name},{(last.get('out') or '').strip()}")
    last["result"] = "\n".join(rows) + "\n"
    last["rc"] = 0
    return last


def act_verify_untouched(ctx, reg, register):
    work = _fresh(ctx, reg, register)
    f = os.path.join(work, "register.cdl")
    a = ctx.run(["sha256sum", f])
    _cdl(ctx, ["verify", "--reg", work])
    b = ctx.run(["sha256sum", f])
    b["result"] = (a.get("out") or "") + (b.get("out") or "")
    return b
