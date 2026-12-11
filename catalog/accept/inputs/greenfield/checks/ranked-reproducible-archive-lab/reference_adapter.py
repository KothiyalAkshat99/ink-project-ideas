# Reference CLI adapter for archdiff, hand-written 2026-12-11 against the idea file's "Test surface"
# (`archdiff pack|diff|check|rebuild|evidence`). No build exists yet: a worked example for the check_adapter LLM;
# every flag is a GUESS. Listings are read back from the archive itself (tarfile, zipfile, a newc reader below).
import csv
import gzip
import hashlib
import io
import json
import os
import stat
import tarfile
import zipfile

BUILD = "cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j"
EXE = "./build/archdiff"
EXT = {"tar.gz": ".tar.gz", "swu": ".swu", "zip": ".zip"}


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _both(r):
    return (r.get("out") or "") + (r.get("err") or "")


def _pack(ctx, tree, mtree, format, source_date_epoch=None, policy=None, extra=(), name="out"):
    out = os.path.join(ctx.out, name + EXT[format])
    if os.path.exists(out):
        os.remove(out)
    cmd = [EXE, "pack", "--format", format, "--mtree", mtree, tree, "-o", out] + list(extra)
    if policy:
        cmd += ["--policy", policy]
    env = {"SOURCE_DATE_EPOCH": str(source_date_epoch)} if source_date_epoch else {}
    return ctx.run(cmd, env=env, timeout=120), out


def act_pack(ctx, tree, mtree, format, source_date_epoch=None, policy=None):
    r, out = _pack(ctx, tree, mtree, format, source_date_epoch, policy)
    if r.get("rc") == 0 and os.path.exists(out):
        b = open(out, "rb").read()
        r["result"] = "sha256,bytes\n%s,%d\n" % (hashlib.sha256(b).hexdigest(), len(b))
    else:
        r["result"] = _both(r)
    return r


def _newc(b):
    i = 0
    while i + 110 <= len(b):
        h = b[i:i + 110]
        f = [int(h[6 + 8 * k:14 + 8 * k], 16) for k in range(13)]
        nlen, size, mode = f[11], f[6], f[1]
        name = b[i + 110:i + 110 + nlen - 1].decode()
        i += 110 + nlen
        i += -i % 4
        data = b[i:i + size]
        i += size
        i += -i % 4
        if name == "TRAILER!!!":
            return
        yield name, mode, f[2], f[3], f[5], data


def _rows(path, format):
    rows = []
    if format == "tar.gz":
        with tarfile.open(path) as t:
            for m in t.getmembers():
                data = t.extractfile(m).read() if m.isfile() else b""
                rows.append({"path": m.name.lstrip("./").rstrip("/"), "type": "dir" if m.isdir() else "link" if m.issym() else "file",
                             "mode": "%04o" % (m.mode & 0o7777), "uid": m.uid, "gid": m.gid, "mtime": int(m.mtime),
                             "data": data, "link": m.linkname if m.issym() else ""})
    elif format == "zip":
        with zipfile.ZipFile(path) as z:
            for zi in z.infolist():
                mode = zi.external_attr >> 16
                data = z.read(zi)
                typ = "dir" if zi.is_dir() else "link" if stat.S_ISLNK(mode) else "file"
                rows.append({"path": zi.filename.rstrip("/"), "type": typ, "mode": "%04o" % (mode & 0o7777), "uid": "", "gid": "",
                             "mtime": "", "data": b"" if typ != "file" else data, "link": data.decode() if typ == "link" else ""})
    else:
        for name, mode, uid, gid, mtime, data in _newc(open(path, "rb").read()):
            typ = "dir" if stat.S_ISDIR(mode) else "link" if stat.S_ISLNK(mode) else "file"
            rows.append({"path": name.lstrip("./"), "type": typ, "mode": "%04o" % (mode & 0o7777), "uid": uid, "gid": gid,
                         "mtime": mtime, "data": data if typ == "file" else b"", "link": data.decode() if typ == "link" else ""})
    return rows


def act_pack_list(ctx, tree, mtree, format, columns, source_date_epoch=None, policy=None):
    r, out = _pack(ctx, tree, mtree, format, source_date_epoch, policy)
    if r.get("rc") != 0 or not os.path.exists(out):
        r["result"] = _both(r)
        return r
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(columns)
    for e in _rows(out, format):
        e["size"] = len(e["data"]) if e["type"] == "file" else 0
        e["sha256"] = hashlib.sha256(e["data"]).hexdigest() if e["type"] == "file" else ""
        w.writerow([e[c] for c in columns])
    r["result"] = buf.getvalue()
    return r


def act_system_tar_list(ctx, tree, mtree):
    r, out = _pack(ctx, tree, mtree, "tar.gz")
    t = ctx.run(["tar", "-tvzf", out])
    t["result"] = t.get("out") or ""
    return t


def act_check_modes(ctx, tree, mtree):
    r = ctx.run([EXE, "check", "--mtree", mtree, tree, "--json"])
    try:
        odd = sorted(x["path"] for x in json.loads(r.get("out") or "{}").get("odd", []))
    except ValueError:
        odd = []
    r["result"] = "".join("odd: %s\n" % p for p in odd)
    return r


def act_diff(ctx, a, b, part):
    r = ctx.run([EXE, "diff", a, b, "--json"], timeout=120)
    try:
        j = json.loads(r.get("out") or "{}")
    except ValueError:
        r["result"] = _both(r)
        return r
    if part == "container":
        r["result"] = "".join("%s\n" % k for k in sorted(j.get("container", [])))
    elif part == "notes":
        r["result"] = "\n".join(j.get("notes", [])) + "\n"
    else:
        rows = sorted((d["member"], d["kind"], "" if d.get("offset") is None else str(d["offset"])) for d in j.get("members", []))
        r["result"] = "member,kind,offset\n" + "".join(",".join(x) + "\n" for x in rows)
    return r


def act_rebuild(ctx, tree, mtree, policy, source_date_epoch):
    out = os.path.join(ctx.out, "rel.tar.gz")
    recipe = os.path.join(ctx.out, "rel.recipe")
    env = {"SOURCE_DATE_EPOCH": str(source_date_epoch)}
    r = ctx.run([EXE, "pack", "--format", "tar.gz", "--mtree", mtree, "--policy", policy, tree, "-o", out,
                 "--recipe", recipe], env=env)
    if r.get("rc") != 0:
        r["result"] = _both(r)
        return r
    h1 = hashlib.sha256(open(out, "rb").read()).hexdigest()
    os.remove(out)
    r2 = ctx.run([EXE, "rebuild", recipe, "-o", out])
    h2 = hashlib.sha256(open(out, "rb").read()).hexdigest() if os.path.exists(out) else "missing"
    r2["result"] = "%s,%s\n" % (h1, h2)
    return r2


def act_evidence(ctx, tree, mtree, policy, source_date_epoch):
    d = os.path.join(ctx.out, "evidence")
    env = {"SOURCE_DATE_EPOCH": str(source_date_epoch)}
    r = ctx.run([EXE, "evidence", "--mtree", mtree, "--policy", policy, tree, "-o", d], env=env, timeout=120)
    sums = os.path.join(d, "SHA256SUMS")
    ok = tot = 0
    if os.path.exists(sums):
        for line in open(sums):
            if not line.strip():
                continue
            tot += 1
            h, name = line.rstrip("\n").split(None, 1)
            p = os.path.join(d, name.lstrip("*"))
            ok += os.path.exists(p) and hashlib.sha256(open(p, "rb").read()).hexdigest() == h
    files = sorted(os.listdir(d)) if os.path.isdir(d) else []
    r["result"] = "verified: %d/%d\n" % (ok, tot) + "".join("file: %s\n" % f for f in files)
    return r


def act_pack_flag(ctx, tree, mtree, flag):
    r, _ = _pack(ctx, tree, mtree, "tar.gz", extra=[flag])
    r["result"] = _both(r)
    return r


def act_run_tests(ctx):
    return ctx.run(["sh", "-c", "cmake -S . -B build-test && cmake --build build-test -j && ctest --test-dir build-test --output-on-failure"],
                   timeout=900)
