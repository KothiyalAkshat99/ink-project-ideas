"""Compile every code state of the rcd C project with the host gcc/ar into ../prebuilt/<state>/.

Run via gen/build_c.sh from the assets folder. NOT byte-reproducible across toolchains (gcc/binutils/glibc
versions change the objects); the output is committed and gen/build.py only patches it. Made with
gcc (Ubuntu 15.2.0-16ubuntu1) 15.2.0 and GNU Binutils for Ubuntu 2.46 (x86-64), see prebuilt/TOOLCHAIN.txt.

Placeholders compiled in: version string, __DATE__/__TIME__ (SOURCE_DATE_EPOCH=0), build-id. The self-test at
the end compiles one state with real values and checks that gen/build.py's patching gives identical bytes.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import binfmt  # noqa: E402
import c_project as P  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "prebuilt")


def run(cmd, cwd, env=None):
    e = dict(os.environ, LC_ALL="C", SOURCE_DATE_EPOCH="0")
    if env:
        e.update(env)
    r = subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True)
    if r.returncode:
        sys.exit("FAILED %s\n%s" % (" ".join(cmd), r.stderr))
    return r


def write_tree(tmp, state):
    for rel, text in P.render(state).items():
        p = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as fh:
            fh.write(text)
    gen = os.path.join(tmp, "build", "generated")
    os.makedirs(gen, exist_ok=True)
    with open(os.path.join(gen, "version_gen.h"), "w") as fh:
        fh.write(P.version_header(P.VERSION_PLACEHOLDER))


def compile_obj(tmp, target, src, trace, env=None):
    b = os.path.join(tmp, "build")
    o = P.obj_path(target, src)
    os.makedirs(os.path.join(b, os.path.dirname(o)), exist_ok=True)
    cmd = ["gcc", P.DEFINES] + (["-DRC_TRACE=1"] if trace and src == "src/motion/trajectory.c" else []) + [
        "-I%s/include" % tmp, "-I%s/build/generated" % tmp, "-O2", "-DNDEBUG", "-std=gnu11", "-Wall", "-Wextra",
        "-ffile-prefix-map=%s=." % tmp, "-MD", "-MT", o, "-MF", o + ".d", "-o", o, "-c", "%s/%s" % (tmp, src)]
    run(cmd, b, env)


def link_all(tmp, build_id=P.BUILD_ID_PLACEHOLDER):
    b = os.path.join(tmp, "build")
    for t, srcs in P.LIBS.items():
        a = "lib%s.a" % t
        if os.path.exists(os.path.join(b, a)):
            os.remove(os.path.join(b, a))
        run(["ar", "qc", a] + [P.obj_path(t, s) for s in srcs], b)
        run(["ranlib", a], b)
    for t, (srcs, libs) in P.EXES.items():
        run(["gcc", "-O2", "-DNDEBUG", "-Wl,--build-id=0x" + build_id] + [P.obj_path(t, s) for s in srcs]
            + ["-o", t] + ["lib%s.a" % l for l in libs] + ["-lm"], b)


def outputs():
    o = [P.obj_path(t, s) for t, s, _ in P.objects()]
    return o + ["lib%s.a" % t for t in P.LIBS] + list(P.EXES)


def save(tmp, name):
    b = os.path.join(tmp, "build")
    dst = os.path.join(OUT, name)
    shutil.rmtree(dst, ignore_errors=True)
    for rel in outputs():
        os.makedirs(os.path.dirname(os.path.join(dst, rel)) or dst, exist_ok=True)
        shutil.copyfile(os.path.join(b, rel), os.path.join(dst, rel))
        if rel.endswith(".o"):
            with open(os.path.join(b, rel + ".d")) as fh:
                d = fh.read().replace(tmp + "/build", P.BLD).replace(tmp, P.SRC)
            with open(os.path.join(dst, rel + ".d"), "w") as fh:
                fh.write(d)


def build_state(name, st):
    tmp = tempfile.mkdtemp(prefix="rcd-")
    try:
        if "mix" in st:
            base = P.STATES[st["mix"]]
            write_tree(tmp, base)
            b = os.path.join(tmp, "build")
            for rel in outputs():
                if rel.endswith(".o"):
                    src_state = st["mix"]
                    for s, other in st["take"].items():
                        if rel.endswith(s + ".o"):
                            src_state = other
                    os.makedirs(os.path.dirname(os.path.join(b, rel)), exist_ok=True)
                    shutil.copyfile(os.path.join(OUT, src_state, rel), os.path.join(b, rel))
                    shutil.copyfile(os.path.join(OUT, st["mix"], rel + ".d"), os.path.join(b, rel + ".d"))
            link_all(tmp)
            save_mix(tmp, name, st)
        else:
            write_tree(tmp, st)
            for t, s, _ in P.objects():
                compile_obj(tmp, t, s, st.get("trace"))
            link_all(tmp)
            save(tmp, name)
    finally:
        shutil.rmtree(tmp)


def save_mix(tmp, name, st):
    b = os.path.join(tmp, "build")
    dst = os.path.join(OUT, name)
    shutil.rmtree(dst, ignore_errors=True)
    for rel in outputs():
        os.makedirs(os.path.dirname(os.path.join(dst, rel)) or dst, exist_ok=True)
        shutil.copyfile(os.path.join(b, rel), os.path.join(dst, rel))
        if rel.endswith(".o"):
            shutil.copyfile(os.path.join(b, rel + ".d"), os.path.join(dst, rel + ".d"))


def build_legacy():
    tmp = tempfile.mkdtemp(prefix="rcd-")
    try:
        write_tree(tmp, P.STATES["m01"])
        dst = os.path.join(OUT, "legacy")
        shutil.rmtree(dst, ignore_errors=True)
        for t, srcs in P.LEGACY.items():
            for s in srcs:
                compile_obj(tmp, t, s, False)
                rel = P.obj_path(t, s)
                os.makedirs(os.path.dirname(os.path.join(dst, rel)), exist_ok=True)
                shutil.copyfile(os.path.join(tmp, "build", rel), os.path.join(dst, rel))
    finally:
        shutil.rmtree(tmp)


def selftest():
    """Compile m02 with real version/date/build-id and compare with the patched placeholder build."""
    import datetime
    epoch = 1796990047
    ver = "4.7.1+g3c9e0d2c41"
    bid = "9f2c41d07be35a6e11c08d4f2a7b9e63"
    tmp = tempfile.mkdtemp(prefix="rcd-")
    try:
        write_tree(tmp, P.STATES["m02"])
        with open(os.path.join(tmp, "build", "generated", "version_gen.h"), "w") as fh:
            fh.write(P.version_header(ver))
        for t, s, _ in P.objects():
            compile_obj(tmp, t, s, False, env={"SOURCE_DATE_EPOCH": str(epoch)})
        link_all(tmp, bid)
        dt = datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc)
        stamp = "%s %2d %d %s" % (dt.strftime("%b"), dt.day, dt.year, dt.strftime("%H:%M:%S"))
        bad = 0
        for rel in outputs():
            with open(os.path.join(OUT, "m02", rel), "rb") as fh:
                pre = fh.read()
            pre = pre.replace(P.VERSION_PLACEHOLDER.encode(), ver.encode())
            pre = pre.replace(P.STAMP_PLACEHOLDER.encode(), stamp.encode())
            if rel in P.EXES:
                pre = binfmt.set_build_id(pre, bid)
            with open(os.path.join(tmp, "build", rel), "rb") as fh:
                real = fh.read()
            if pre != real:
                bad += 1
                print("selftest MISMATCH", rel)
        print("selftest: %d outputs, %d mismatches (patched placeholders == real compile)" % (len(outputs()), bad))
        return bad
    finally:
        shutil.rmtree(tmp)


def main():
    os.makedirs(OUT, exist_ok=True)
    order = [n for n, s in P.STATES.items() if "mix" not in s] + [n for n, s in P.STATES.items() if "mix" in s]
    for n in order:
        build_state(n, P.STATES[n])
    build_legacy()
    bad = selftest()
    gcc = subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    ar = subprocess.run(["ar", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    lines = ["# toolchain that made prebuilt/ (not reproducible with another gcc/binutils/glibc)", gcc, ar,
             "selftest mismatches: %d" % bad, ""]
    for dp, _, fns in sorted(os.walk(OUT)):
        for fn in sorted(fns):
            if fn == "TOOLCHAIN.txt":
                continue
            p = os.path.join(dp, fn)
            with open(p, "rb") as fh:
                lines.append("%s  %s" % (hashlib.sha256(fh.read()).hexdigest(), os.path.relpath(p, OUT)))
    with open(os.path.join(OUT, "TOOLCHAIN.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("prebuilt states:", len(order), "+ legacy")
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
