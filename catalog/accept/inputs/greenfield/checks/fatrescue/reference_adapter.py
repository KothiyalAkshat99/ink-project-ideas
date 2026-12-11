# Reference CLI adapter for fatrescue, hand-written 2026-12-11 against the idea file's "Test surface"
# (`fatrescue info|ls|stat|totals|get|carve|check|jobs|verify|report|verify-out|explain|selftest`). No build exists yet:
# a worked example for the check_adapter LLM; every flag is a GUESS. Every action works on a sparse COPY of the image.
import os
import shutil

BUILD = "cmake -S . -B build -G Ninja && cmake --build build"
EXE = "build/fatrescue"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _copy(ctx, image, name=None):
    dst = os.path.join(ctx.out, name or os.path.basename(image))
    if not os.path.exists(dst):
        r = ctx.run(["cp", "--sparse=always", image, dst])
        if r["rc"] != 0:
            raise RuntimeError("copy failed")
    return dst


def _fresh(ctx, name):
    d = os.path.join(ctx.out, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    return d


def _part(partition):
    return ["--partition", str(partition)] if partition else []


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _listing(ctx, r, outdir):
    """product output, then md5 size mtime relpath per file, then files: N as the last line."""
    lines = []
    for root, _, files in os.walk(outdir):
        for f in sorted(files):
            p = os.path.join(root, f)
            m = ctx.run(["md5sum", p])["out"].split()[0]
            s = ctx.run(["stat", "-c", "%s %y", p])["out"].split()
            mtime = (s[1] + "T" + s[2].split(".")[0]) if len(s) > 2 else "?"
            lines.append("%s %s %s %s" % (m, s[0], mtime, os.path.relpath(p, outdir)))
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + "\n" + "\n".join(lines) + "\nfiles: %d\n" % len(lines)
    return r


def act_show_info(ctx, image, partition=None):
    return _both(ctx.run([EXE, "info", _copy(ctx, image)] + _part(partition)))


def act_list_files(ctx, image, deleted=False, partition=None, path=None):
    a = [EXE, "ls", _copy(ctx, image)] + (["--deleted"] if deleted else []) + _part(partition)
    return _both(ctx.run(a + (["--path", path] if path else []), timeout=600))


def act_file_runs(ctx, image, path):
    return _both(ctx.run([EXE, "stat", _copy(ctx, image), path]))


def act_folder_totals(ctx, image):
    return _both(ctx.run([EXE, "ls", _copy(ctx, image), "--totals"]))


def act_extract(ctx, image, deleted=False, path=None, partition=None, map=None, dry_run=False):
    out = _fresh(ctx, "extract")
    a = [EXE, "get", _copy(ctx, image), out] + (["--deleted"] if deleted else []) + _part(partition)
    a += (["--path", path] if path else []) + (["--map", map] if map else []) + (["--dry-run"] if dry_run else [])
    r = ctx.run(a, timeout=900)
    for f in ("MANIFEST.md5", "manifest.md5"):
        if os.path.exists(os.path.join(out, f)):
            os.remove(os.path.join(out, f))
    return _listing(ctx, r, out)


def act_verify_manifest(ctx, image):
    out = _fresh(ctx, "extract")
    ctx.run([EXE, "get", _copy(ctx, image), out])
    return ctx.run(["md5sum", "-c", "--quiet", "MANIFEST.md5"], cwd=out)


def act_damage_report(ctx, image, map=None):
    return _both(ctx.run([EXE, "ls", _copy(ctx, image), "--damaged"] + (["--map", map] if map else [])))


def act_check_fs(ctx, image):
    return _both(ctx.run([EXE, "check", _copy(ctx, image)]))


def act_carve(ctx, image, range_from=None, range_to=None, interrupt_after_seconds=None, extra_flag=None):
    out = _fresh(ctx, "carved")
    a = [EXE, "carve", _copy(ctx, image), out] + (["--from", str(range_from), "--to", str(range_to)] if range_from is not None else [])
    a += [extra_flag] if extra_flag else []
    if interrupt_after_seconds:
        ctx.run(["timeout", "-s", "KILL", str(interrupt_after_seconds)] + a, timeout=interrupt_after_seconds + 30)
    return _listing(ctx, ctx.run(a, timeout=900), out)


def act_jobs_view(ctx, image, copy_name=None):
    img = _copy(ctx, image)
    ctx.run([EXE, "carve", img, _fresh(ctx, "carved")], timeout=900)
    if copy_name:
        ctx.run([EXE, "ls", _copy(ctx, image, copy_name)])
    lst = ctx.run([EXE, "jobs", "list"])
    exp = ctx.run([EXE, "jobs", "export", "--image", img])
    lst["result"] = (lst.get("out") or "") + "\n" + (exp.get("out") or "") + (exp.get("err") or "")
    return lst


def act_video_info(ctx, image):
    return _both(ctx.run([EXE, "ls", _copy(ctx, image), "--deleted", "--videos"]))


def act_verify_recovered(ctx, image, name):
    out = _fresh(ctx, "extract")
    ctx.run([EXE, "get", _copy(ctx, image), out, "--deleted"], timeout=900)
    for root, _, files in os.walk(out):
        if name in files:
            return _both(ctx.run([EXE, "verify", os.path.join(root, name)]))
    return {"rc": 1, "out": "", "err": "%s was not recovered" % name, "result": "%s was not recovered" % name}


def act_customer_report(ctx, image):
    img = _copy(ctx, image)
    out = _fresh(ctx, "report")
    ctx.run([EXE, "get", img, _fresh(ctx, "delivered"), "--deleted"], timeout=900)
    r = ctx.run([EXE, "report", img, "--out", out], timeout=900)
    text, pngs = [], []
    for root, _, files in os.walk(out):
        for f in sorted(files):
            p = os.path.join(root, f)
            if f.lower().endswith((".md", ".txt")):
                text.append(ctx.read(p))
            elif f.lower().endswith(".png"):
                pngs.append(ctx.run(["file", p])["out"].strip())
    r["result"] = "\n".join(text) + "\n--- pictures\n" + "\n".join(pngs)
    return r


def act_verify_delivery(ctx, image, flip=None, delete=None):
    img = _copy(ctx, image)
    out = _fresh(ctx, "delivered")
    ctx.run([EXE, "get", img, out], timeout=900)
    if flip:
        p = os.path.join(out, flip)
        with open(p, "r+b") as f:
            f.seek(100)
            b = f.read(1)
            f.seek(100)
            f.write(bytes([b[0] ^ 0xFF]))
    if delete:
        os.remove(os.path.join(out, delete))
    return _both(ctx.run([EXE, "verify-out", out]))


def act_image_after_use(ctx, image, read_only_copy=False):
    img = _copy(ctx, image)
    if read_only_copy:
        os.chmod(img, 0o444)
    for a in (["info", img], ["ls", img], ["ls", img, "--deleted"], ["get", img, _fresh(ctx, "x")], ["check", img]):
        ctx.run([EXE] + a, timeout=900)
    r = ctx.run(["sha256sum", img], timeout=600)
    r["result"] = r["out"].split()[0] if r["out"] else ""
    return r


def act_explain_status(ctx, word):
    return _both(ctx.run([EXE, "explain", word]))


def act_selftest(ctx):
    return _both(ctx.run([EXE, "selftest"]))


def act_strict_build(ctx):
    shutil.rmtree(os.path.join(ctx.src, "build-strict"), ignore_errors=True)
    r = ctx.run(["sh", "-c", "cmake -S . -B build-strict -G Ninja -DCMAKE_C_COMPILER=gcc "
                 "-DCMAKE_C_FLAGS='-Wall -Wextra -pedantic -std=c11' && cmake --build build-strict 2>&1"], timeout=600)
    return _both(r)


def act_run_tests(ctx):
    return ctx.run(["ctest", "--test-dir", "build", "--output-on-failure"], timeout=600)
