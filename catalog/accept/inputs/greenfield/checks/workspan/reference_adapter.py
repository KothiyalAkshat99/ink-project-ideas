# Reference adapter for workspan against the commands in the person's docs. A worked example: the real one is written
# against the product as built.
import os
import shutil

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build"


def _so(ctx):
    return os.path.join(ctx.src, "build", "workspan.so")


def _ok(r, text):
    """an answer that contains its own exit codes"""
    return {"rc": 0, "out": r.get("out") or "", "err": r.get("err") or "", "result": text}


def smoke(ctx):
    return ctx.run(["python3", "-c", "import sqlite3,sys; c=sqlite3.connect(':memory:'); c.enable_load_extension(True); c.load_extension(sys.argv[1]); print(c.execute(\"SELECT span_minutes(span('2026-03-20','2026-03-21'))\").fetchone()[0])", _so(ctx)])


def act_ask(ctx, script, tool, db="", how=""):
    cmd = ["python3", "-I", tool, _so(ctx), script]
    if db:
        mine = os.path.join(ctx.out, "work.db")
        shutil.copyfile(db, mine)
        cmd += [mine]
    elif how == "file":
        cmd += [os.path.join(ctx.out, "new.db")]
    if how == "ro":
        cmd += ["ro"]
    r = ctx.run(cmd)
    r["result"] = r["out"]
    return r


def act_looked(ctx, script, tool, per_row, per_shift):
    r = ctx.run(["python3", "-I", tool, _so(ctx), script])
    if r["rc"] != 0:
        return r
    x = r["out"].split()
    try:
        found, shifts = (int(y) for y in x[-2].split("|"))
        looked = int(x[-1])
    except (ValueError, IndexError):
        return _ok(r, "no numbers: " + r["out"][-300:])
    most = int(per_row) * found + int(per_shift) * shifts
    return _ok(r, "found=%d shifts=%d looked=%s" % (found, shifts, "fewer than were found" if looked < found else "within" if looked <= most else "%d, more than %d" % (looked, most)))


def act_wspan(ctx, calls, folder):
    out = ""
    r = {}
    for line in ctx.read(calls).splitlines():
        a = line.split("|")
        r = ctx.run([os.path.join(ctx.src, "build", "wspan"), os.path.join(folder, a[0])] + a[1:])
        out += "%s: exit %d\n%s%s" % (" ".join(a), r["rc"], r["out"], r["err"])
        if r["rc"] < 0 or r["rc"] > 1:
            return r
    return _ok(r, out)


def act_symbols(ctx, file, names):
    r = ctx.run(["nm"] + (["-D", "--undefined-only"] if file.endswith(".so") else []) + [os.path.join(ctx.src, "build", file)])
    if r["rc"] != 0:
        return r
    words = {x.split()[-1].split("@")[0] for x in r["out"].splitlines() if x.split()}
    bad = sorted(w for w in words if any(w == n or (n.endswith("*") and w.startswith(n[:-1])) for n in names.split()))
    return _ok(r, " ".join(bad) or "none")


SQLITE = """import _sqlite3, re, subprocess
m = re.search(r"libsqlite3\\S* => (/\\S+)", subprocess.run(["ldd", getattr(_sqlite3, "__file__", "/bin/sh")], capture_output=True, text=True).stdout)
print(m[1] if m else "")"""


def act_oom(ctx, script, tool, headers):
    exe = os.path.join(ctx.out, "oom")
    r = ctx.run(["gcc", "-O1", "-I", headers, tool, "-o", exe, "-l:libsqlite3.so.0"])
    if r["rc"] != 0:                    # no such file where gcc looks: the library that Python's own sqlite3 module is linked with
        lib = ctx.run(["python3", "-I", "-c", SQLITE])["out"].strip()
        if lib:
            r = ctx.run(["gcc", "-O1", "-I", headers, tool, "-o", exe, lib, "-Wl,-rpath," + os.path.dirname(lib)])
    if r["rc"] != 0:
        return r
    r = ctx.run([exe, _so(ctx), script, os.path.join(ctx.out, "oom.db")])
    r["result"] = r["out"]
    return r


def act_ics(ctx, script, tool, name, start, stop):
    r = ctx.run(["python3", "-I", tool, _so(ctx), script, name, start, stop])
    r["result"] = r["out"]
    return r
