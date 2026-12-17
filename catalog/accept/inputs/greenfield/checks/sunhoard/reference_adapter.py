# Reference adapter for sunhoard: a worked example for the check_adapter call, written against Dumisani's docs/ (he fixes the command lines there).
# No build exists yet, so where the program ends up is a guess.
import os
import shlex
import shutil

BUILD = "cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release && cmake --build build"
EXE = ["build/sunhoard"]


def _sh(ctx, *a, cwd=None, stdin=None):
    exe = [os.path.join(ctx.src, x) if x.startswith("build/") else x for x in EXE]
    return ctx.run([*exe, *a], cwd=cwd, stdin=stdin)


def smoke(ctx):
    return _sh(ctx, "--help")


def _in(ctx, folder, command):
    return _sh(ctx, *shlex.split(command), cwd=folder)


act_day = act_zesa = act_shed = act_rest = act_can = act_when = act_rooms = act_lighthand = act_tips = act_rules = act_now = act_battery = act_learn = _in


def _meter(ctx, tool, seed, seconds):
    if tool.endswith(".txt"):
        return ctx.read(tool)
    return ctx.run(["python3", tool, str(seed), str(seconds)])["out"]


def act_control(ctx, folder, house, tool, seed, seconds, show):
    r = _sh(ctx, "control", house, "--stats", cwd=folder, stdin=_meter(ctx, tool, seed, seconds))
    if show == "stats":
        r["result"] = "\n".join(r["err"].strip().splitlines()[:2])
    return r


def act_deaths(ctx, folder, house, tool, seed, seconds, deaths, show):
    """deaths: "5210:0 9000:37": after the reading of that second the box dies, and the file written last loses so many bytes"""
    keep = os.path.join(ctx.out, "keep")
    rows = _meter(ctx, tool, seed, seconds).splitlines()
    ends = [tuple(map(int, d.split(":"))) for d in deaths.split()] + [(10**9, 0)]
    since = 0
    files = []
    for until, cut in ends:
        part = [x for x in rows if since - 300 < int(x.split()[0]) <= until]
        r = _sh(ctx, "control", house, "--keep", keep, "--stats", cwd=folder, stdin="\n".join(part) + "\n")
        if r["rc"] != 0:
            return r
        files.append(r["err"].strip().splitlines()[-1] if r["err"].strip() else "")
        if cut:
            fs = [os.path.join(d, f) for d, _, ff in os.walk(keep) for f in ff]
            last = max(fs, key=lambda f: os.stat(f).st_mtime_ns)
            with open(last, "r+b") as f:
                f.truncate(max(0, os.path.getsize(last) - cut))
        since = until
    r["result"] = files[0] if show == "files" else ctx.read(os.path.join(keep, "relays.log"))
    return r


act_card = act_deaths


def act_year(ctx, folder, year, way, tool):
    r = _sh(ctx, "year", year, "--way", way, cwd=folder)
    if r["rc"] != 0 or way != "plan":
        return r
    p = os.path.join(ctx.out, "plan.txt")
    with open(p, "w", encoding="utf-8") as f:
        f.write(r["out"])
    return ctx.run(["python3", tool, p, os.path.join(folder, year)])


def act_blind(ctx, folder, year, day):
    """the same year, but what really happened from that day on is another: the plan for the days up to and including that day must not change"""
    d = os.path.join(ctx.out, "y")
    shutil.copytree(os.path.join(folder, year), d)
    os.chmod(d, 0o755)
    a = _sh(ctx, "year", d, "--way", "plan")
    p = os.path.join(d, "hours.csv")
    rows = ctx.read(p).strip().split("\n")
    os.remove(p)
    for i in range(1 + 24 * int(day), len(rows)):
        x = rows[i].split(",")
        x[2] = str(int(x[2]) // 3 + (i * 37) % 200)
        x[3] = str(int(x[3]) + (i * 53) % 300)
        x[4] = str(1 - int(x[4]))
        rows[i] = ",".join(x)
    with open(p, "w") as f:
        f.write("\n".join(rows) + "\n")
    b = _sh(ctx, "year", d, "--way", "plan")
    k = [[x for x in r["out"].splitlines() if x[:1].isdigit() and int(x.split(",")[0]) <= int(day)] for r in (a, b)]
    b["result"] = "the same" if k[0] == k[1] and k[0] else "different"
    return b
