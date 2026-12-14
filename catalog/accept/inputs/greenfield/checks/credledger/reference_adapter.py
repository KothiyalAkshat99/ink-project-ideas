# Reference CLI adapter for credledger, hand-written 2026-12-14 against the idea file's test surface
# (`credl ingest|list|findings|owners|consumers|order|plan|scan|rotated|status|breach|trace ...`, --stats).
# No build exists yet: a worked example for the check_adapter LLM; the project layout and dll path are GUESSES.
import os

BUILD = "dotnet build src/Credl/Credl.csproj -c Release --source ./packages"
EXE = ["dotnet", "src/Credl/bin/Release/net8.0/credl.dll"]


def _credl(ctx, args, env=None):
    return ctx.run(EXE + args, env=env, timeout=3600)


def _first(r):
    for stream in ("out", "err"):
        for ln in (r.get(stream) or "").splitlines():
            if ln.strip():
                return ln.strip()
    return ""


def smoke(ctx):
    return _credl(ctx, ["--help"])


def _stat(text, name):
    for ln in text.splitlines():
        if ln.startswith("stats "):
            for kv in ln.split()[1:]:
                k, _, v = kv.partition("=")
                if k == name:
                    return v
    return ""


def act_scenario(ctx, samples, ci, steps, heap, show):
    work = os.path.join(ctx.out, "w")
    inv = os.path.join(work, "inv")
    log = os.path.join(work, "log.csv")
    ext = os.path.join(work, "ext")
    ctx.run(["sh", "-c", 'rm -rf "$1" && mkdir -p "$1"', "sh", work])
    env = {"DOTNET_GCHeapHardLimit": heap} if heap else None
    todo = [ln.split() for ln in ctx.read(steps).splitlines() if ln.strip() and not ln.startswith("#")]
    want_stats = show.startswith("stats:")
    lines, r = [], None
    for k, a in enumerate(todo):
        a = [t.replace("@s/", samples.rstrip("/") + "/").replace("@ci/", ci.rstrip("/") + "/") for t in a]
        v = a[0]
        last = k == len(todo) - 1
        if v == "ingest":
            args = ["ingest", "--inv", inv, "--mirror", a[2]] + (["--org", a[3]] if len(a) > 3 else []) + [a[1]]
        elif v == "consumers":
            args = ["consumers", "--inv", inv, a[1]]
        elif v == "order":
            args = ["order", "--inv", inv, a[1]]
        elif v == "scan":
            args = ["scan", "--inv", inv, "--mirror", a[1], "--log", log]
        elif v == "scan-dir":
            args = ["scan", "--inv", inv, "--mirrors", a[1], "--log", log]
        elif v == "history":
            d = a[1]
            if d.endswith(".tar.xz"):
                x = ctx.run(["sh", "-c", 'rm -rf "$2" && mkdir -p "$2" && tar -xJf "$1" -C "$2" && ls "$2"', "sh", d, ext])
                d = os.path.join(ext, (x.get("out") or "").split()[0])
            args = ["scan", "--inv", inv, "--mirrors", d, "--history"]
        elif v == "rotated":
            args = ["rotated", "--inv", inv, "--cred", a[1], "--at", a[2]]
        elif v == "breach":
            args = ["breach", "record", "--inv", inv, "--cred", a[1], "--determined", a[2], "--rrosh", a[3]]
        elif v == "report":
            args = ["breach", "report", "--inv", inv, "--id", a[1], "--date", a[2]]
        elif v == "purge":
            args = ["breach", "purge", "--inv", inv, "--asof", a[1]]
        else:
            raise ValueError(v)
        if last and want_stats:
            args.append("--stats")
        r = _credl(ctx, args, env)
        lines.append(_first(r))
    kind, _, arg = show.partition(":")
    out = os.path.join(ctx.out, "out.csv")
    if kind == "lines":
        r["result"] = "\n".join(lines) + "\n"
        r["rc"] = 0
        return r
    if kind == "stats":
        r["result"] = _stat(r.get("err") or "", arg)
        return r
    if kind == "skips":
        r["result"] = ctx.read(log)
        return r
    if kind == "leak":
        f = arg.replace("@s/", samples.rstrip("/") + "/").replace("@ci/", ci.rstrip("/") + "/")
        g = ctx.run(["sh", "-c", 'n=0; while IFS= read -r s; do [ -n "$s" ] || continue; '
                     'if grep -rqaF -- "$s" "$2"; then n=$((n+1)); fi; done < "$1"; echo "leaks=$n"', "sh", f, inv])
        g["result"] = (g.get("out") or "").strip()
        return g
    if kind == "stray":
        g = ctx.run(["sh", "-c", 'cd "$1" && find . -type f ! -path "./inv/*" ! -path "./ext/*" ! -name log.csv | sort', "sh", work])
        g["result"] = g.get("out") or ""
        return g
    cmd = {"list": ["list"], "findings": ["findings"], "plan": ["plan"], "status": ["status"],
           "breaches": ["breach", "list", "--asof", arg], "trace": ["trace", "--cred", arg]}[kind]
    if kind == "breaches":
        args = ["breach", "list", "--inv", inv, "--asof", arg, "--csv", out]
    elif kind == "trace":
        args = ["trace", "--inv", inv, "--cred", arg, "--csv", out]
    else:
        args = cmd + ["--inv", inv, "--csv", out]
    r = _credl(ctx, args, env)
    if r["rc"] == 0:
        r["result"] = ctx.read(out)
    return r


def act_owners(ctx, mirror, paths, org):
    out = os.path.join(ctx.out, "owners.csv")
    r = _credl(ctx, ["owners", "--mirror", mirror] + (["--org", org] if org else []) + ["--paths", paths, "--csv", out])
    if r["rc"] == 0:
        r["result"] = ctx.read(out)
    return r


def act_run_tests(ctx):
    r = ctx.run(["dotnet", "test", "--source", "./packages"], timeout=1800)
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
