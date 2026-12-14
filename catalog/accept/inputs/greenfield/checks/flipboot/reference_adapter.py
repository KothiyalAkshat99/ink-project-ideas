# Reference CLI adapter for flipboot, hand-written 2026-12-14 against the idea file's test surface
# (`fbsim run --flash F --script S [--trace] [--stats]`, FB_CUT_AT=k, `fbimg verify IMAGE --board B --counter N`,
# `fblog decode DUMP --csv OUT`, `fbroll plan --fleet F --conf C --today D --csv OUT`).
# No build exists yet: a worked example for the check_adapter LLM; every flag and path is a GUESS.
import os

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"
MAX_CUTS = 3000


def _exe(ctx, name):
    return os.path.join(ctx.src, "build", name)


def _all(r):
    return (r.get("out") or "") + (r.get("err") or "")


def smoke(ctx):
    return ctx.run([_exe(ctx, "fbsim"), "--help"])


def _sim(ctx, sim, script, flash, trace=False, stats=False, env=None):
    cmd = [_exe(ctx, "fbsim"), "run", "--flash", flash, "--script", os.path.join("scripts", script)]
    if trace:
        cmd.append("--trace")
    if stats:
        cmd.append("--stats")
    return ctx.run(cmd, cwd=sim, env=env)


def _fresh(ctx, name):
    p = os.path.join(ctx.out, name)
    if os.path.exists(p):
        os.remove(p)
    return p


def _lines(text, prefixes):
    return "".join(ln.strip() + "\n" for ln in text.splitlines() if ln.strip().startswith(prefixes))


def act_sim_script(ctx, sim, script, show):
    flash = _fresh(ctx, "flash.bin")
    trace = show in ("valves", "sms", "all")
    r = _sim(ctx, sim, script, flash, trace=trace)
    if show == "all":
        r["result"] = _all(r)
        return r
    if show == "out":
        r["result"] = _lines(r.get("out") or "", ("install:", "slot=", "window="))
        return r
    if show == "sms":
        r["result"] = _lines(_all(r), ("SMS ",))
        return r
    if show == "valves":
        # one line per script step, VALVES SAFE as printed, a run of FLASH lines as one FLASH line
        keep = []
        for ln in (r.get("out") or "").splitlines():
            ln = ln.strip()
            if ln.startswith("STEP"):
                keep.append("STEP")
            elif ln.startswith("VALVES SAFE"):
                keep.append("VALVES SAFE")
            elif ln.startswith("FLASH ") and (not keep or keep[-1] != "FLASH"):
                keep.append("FLASH")
        r["result"] = "".join(k + "\n" for k in keep)
        return r
    if r["rc"] != 0:
        return r
    csv = _fresh(ctx, "log.csv")
    d = ctx.run([_exe(ctx, "fblog"), "decode", flash, "--csv", csv])
    if show == "log_summary" or d["rc"] != 0:
        d["result"] = (d.get("out") or "").strip()
        return d
    d["result"] = ctx.read(csv)
    return d


def act_cut_sweep(ctx, sim, name, show):
    base = _fresh(ctx, "factory.bin")
    r = _sim(ctx, sim, f"{name}_setup.txt", base)
    if r["rc"] != 0:
        return r
    probe = _fresh(ctx, "probe.bin")
    ctx.run(["cp", base, probe])
    s = _sim(ctx, sim, f"{name}_cut.txt", probe, stats=True)
    if s["rc"] != 0:
        return s
    n = 0
    for tok in (s.get("out") or "").split():
        if tok.startswith("write_steps="):
            n = int(tok.split("=")[1])
    firsts, finals, cut = set(), set(), 0
    flash = os.path.join(ctx.out, "cut.bin")
    for k in range(1, min(n, MAX_CUTS) + 1):
        ctx.run(["cp", base, flash])
        c = _sim(ctx, sim, f"{name}_cut.txt", flash, env={"FB_CUT_AT": str(k)})
        if "POWER CUT" in _all(c) and c["rc"] != 0:
            cut += 1
        a = _sim(ctx, sim, f"{name}_after.txt", flash)
        st = [ln.strip() for ln in (a.get("out") or "").splitlines() if ln.strip().startswith("slot=")]
        firsts.add(st[0] if st else f"(nothing after cut at step {k}, rc {a['rc']})")
        finals.add(st[-1] if st else f"(nothing after cut at step {k}, rc {a['rc']})")
    pick = {"first": sorted(firsts), "final": sorted(finals), "cuts": [f"cuts={cut}/{n}"]}[show]
    return {"rc": 0, "out": "", "err": "", "result": "".join(x + "\n" for x in pick)}


def act_stats_run(ctx, sim, setup, script, counter):
    flash = _fresh(ctx, "flash.bin")
    r = _sim(ctx, sim, setup, flash)
    if r["rc"] != 0:
        return r
    s = _sim(ctx, sim, script, flash, stats=True)
    val = ""
    for tok in (s.get("out") or "").split():
        if tok.startswith(counter + "="):
            val = tok.split("=")[1]
    s["result"] = val
    return s


def act_verify_dir(ctx, folder, board, counter):
    # --counter only once it matters (signatures switched on in s5); before that the flag may not exist
    extra = '' if str(counter) == "0" else ' --counter "$4"'
    sh = ('cd "$1" && for f in $(LC_ALL=C ls); do printf "%s," "$f"; "$2" verify "$f" --board "$3"' + extra + '; '
          'done')
    r = ctx.run(["sh", "-c", sh, "sh", folder, _exe(ctx, "fbimg"), board, str(counter)])
    r["result"] = "file,code\n" + "".join(ln.strip() + "\n" for ln in (r.get("out") or "").splitlines() if ln.strip())
    r["rc"] = 0
    return r


def act_decode(ctx, dump, show):
    csv = _fresh(ctx, "log.csv")
    r = ctx.run([_exe(ctx, "fblog"), "decode", dump, "--csv", csv])
    if show == "summary" or r["rc"] != 0:
        r["result"] = (r.get("out") or "").strip()
        return r
    r["result"] = ctx.read(csv)
    return r


def act_rollout(ctx, fleet, conf, today, show):
    csv = _fresh(ctx, "plan.csv")
    r = ctx.run([_exe(ctx, "fbroll"), "plan", "--fleet", fleet, "--conf", conf, "--today", today, "--csv", csv])
    if show == "all":
        r["result"] = _all(r)
        return r
    if show == "counts" or r["rc"] != 0:
        r["result"] = (r.get("out") or "").strip()
        return r
    r["result"] = ctx.read(csv)
    return r
