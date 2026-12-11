#!/usr/bin/env python3
"""warmcold assets: Marek's drift/ folder (CI build trees of the rcd firmware), check inputs and truth.

    python3 -I gen/build.py             # samples/ (committed), check_inputs/, truth/truth.json
    python3 -I gen/build.py --history   # + samples/drift/history-oct/ (604 build trees, gitignored) + truth/history_oct.json

Pure Python 3 stdlib, seeded, deterministic. Reads the genuine gcc/ar/ld outputs in prebuilt/ (made once by
gen/build_c.sh, committed) and assembles CI build trees from them: per-build version string, __DATE__/__TIME__
stamp and ELF build-id are patched in (build_c.py's self-test proves this equals a real compile), archives from the
warm runners' old image get real ar member timestamps (GNU ar U mode). A persistent warm build dir is simulated
build by build (ninja's dirty rule on content keys, -jN scheduling, .ninja_log v5 with MurmurHash64A command
hashes and recompaction, `ninja -t graph` DOT, `ninja -t deps`). Truth comes from reference implementations of
Marek's stated rules run on the written files.
"""
import argparse
import datetime
import gzip
import hashlib
import io
import json
import os
import random
import re
import shutil
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import binfmt as B  # noqa: E402
import c_project as P  # noqa: E402

ROOT = os.path.dirname(HERE)
PRE = os.path.join(ROOT, "prebuilt")
SAMP = os.path.join(ROOT, "samples", "drift")
CHK = os.path.join(ROOT, "check_inputs")
TRUTH = os.path.join(ROOT, "truth")
SEED = 74108
GEN = P.GENERATED
META = {"build-info.json", ".ninja_log", "ninja-graph.dot", "ninja-deps.txt"}

STEPS = P.steps()
OUTPUTS = [s[0] for s in STEPS]
OBJS = [o for _, _, o in P.objects()]
SRC_OF = {o: s for _, s, o in P.objects()}
LIB_OBJS = {"lib%s.a" % t: [P.obj_path(t, s) for s in srcs] for t, srcs in P.LIBS.items()}
EXE_IN = {t: ([P.obj_path(t, s) for s in srcs], ["lib%s.a" % l for l in libs]) for t, (srcs, libs) in P.EXES.items()}
ABOUT = P.obj_path("rcd", "src/app/about.c")
MODBUS = P.obj_path("comm", "src/comm/modbus.c")


def R(tag):
    return random.Random("%d:%s" % (SEED, tag))


def sha40(tag):
    return "%040x" % R("sha:" + tag).getrandbits(160)


def utc(epoch):
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc)


def iso(epoch):
    return utc(epoch).strftime("%Y-%m-%dT%H:%M:%SZ")


def stamp_of(epoch):
    d = utc(epoch)
    return "%s %2d %d %s" % (d.strftime("%b"), d.day, d.year, d.strftime("%H:%M:%S"))


def ep(s):
    """'2026-12-03 08:58' (UTC) -> epoch"""
    return int(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=datetime.timezone.utc).timestamp())


def prague_iso(epoch):
    """git %cI in Europe/Prague (CEST until the last Sunday of October 01:00 UTC)."""
    d = utc(epoch)
    oct_last_sun = max(day for day in range(25, 32) if datetime.date(d.year, 10, day).weekday() == 6)
    end_dst = datetime.datetime(d.year, 10, oct_last_sun, 1, 0, tzinfo=datetime.timezone.utc)
    off = 2 if (d.month < 10 or (d.month == 10 and d < end_dst)) and d.month >= 4 else 1
    return (d + datetime.timedelta(hours=off)).strftime("%Y-%m-%dT%H:%M:%S") + "+0%d:00" % off


_pre = {}


def pre(state, rel):
    k = (state, rel)
    if k not in _pre:
        with open(os.path.join(PRE, state, rel), "rb") as fh:
            _pre[k] = fh.read()
    return _pre[k]


_deps = {}


def deps_of(state, obj):
    k = (state, obj)
    if k not in _deps:
        with open(os.path.join(PRE, state, obj + ".d")) as fh:
            txt = fh.read().replace("\\\n", " ")
        _deps[k] = txt.split(":", 1)[1].split()
    return _deps[k]


def version_of(base, sha):
    return "%s+g%s" % (base, sha[:10])


# ------------------------------------------------------------------ build simulation
def want_keys(state, hv, sde_stamp):
    k = {GEN: ("hdr", hv)}
    for o in OBJS:
        kk = ("obj", hashlib.sha256(pre(state, o)).hexdigest()[:16])
        if SRC_OF[o] in P.USES_VERSION:
            kk += (hv,)
        k[o] = kk
    for lib, objs in LIB_OBJS.items():
        k[lib] = ("lib",) + tuple(k[o] for o in objs)
    for exe, (objs, libs) in EXE_IN.items():
        k[exe] = ("exe",) + tuple(k[o] for o in objs) + tuple(k[l] for l in libs)
    return k


def step_deps(o):
    if o == GEN:
        return []
    if o in SRC_OF:
        t = o.split("/")[1][:-4]
        return [GEN] if t in ("comm", "rcd") else []
    if o in LIB_OBJS:
        return LIB_OBJS[o]
    objs, libs = EXE_IN[o]
    return objs + libs


def duration_ms(o, rng):
    if o == GEN:
        return rng.randint(35, 90)
    if o in SRC_OF:
        base = {"kinematics": 700, "trajectory": 820, "modbus": 380, "main": 610, "config": 300}
        b = next((v for k, v in base.items() if k in o), 260)
        return int(b * rng.uniform(0.8, 1.35))
    if o in LIB_OBJS:
        return rng.randint(18, 55)
    return rng.randint(140, 420)


def schedule(todo, jobs, rng):
    """ninja -jN: ready steps in a shuffled order fill free slots. -> {o: (start_ms, end_ms)}"""
    todo = list(todo)
    done, running, out = {}, [], {}
    t = rng.randint(3, 15)
    pending = set(todo)
    while pending or running:
        ready = [o for o in todo if o in pending and all(d in done or d not in todo for d in step_deps(o))]
        rng.shuffle(ready)
        while ready and len(running) < jobs:
            o = ready.pop()
            pending.discard(o)
            d = duration_ms(o, rng)
            running.append((t + d, o))
            out[o] = [t, t + d]
        running.sort()
        end, o = running.pop(0)
        t = end
        done[o] = end
    return {o: tuple(v) for o, v in out.items()}


class BuildDir:
    """One build directory: fresh (clean job) or persistent (warm runner)."""

    def __init__(self, tag, ar_mode, legacy=False):
        self.tag, self.ar_mode = tag, ar_mode
        self.key, self.data, self.mtime, self.ver, self.stamp = {}, {}, {}, {}, {}
        self.dstate, self.deps_mtime, self.deps_order = {}, {}, []
        self.log = []
        self.extra = {}
        self.nbuild = 0
        if legacy:   # objects of deleted sources, left in the long-lived dir (no log lines after recompaction)
            for t, srcs in P.LEGACY.items():
                for s in srcs:
                    rel = P.obj_path(t, s)
                    self.extra[rel] = pre("legacy", rel)

    def build(self, state, hv, sde_stamp, start, jobs, trace=False):
        """start: epoch seconds when ninja started. Returns the list of steps that ran."""
        self.nbuild += 1
        rng = R("run:%s:%d" % (self.tag, self.nbuild))
        want = want_keys(state, hv, sde_stamp)
        todo = [o for o in OUTPUTS if self.key.get(o) != want[o]]
        # ninja recompacts .ninja_log on load when it has > 100 lines and > 3x the unique outputs
        uniq = {e[3] for e in self.log}
        if len(self.log) > 100 and len(self.log) > 3 * len(uniq):
            latest = {}
            for e in self.log:
                latest[e[3]] = e
            self.log = sorted((e for o, e in latest.items() if o in OUTPUTS), key=lambda e: B.murmur64a(e[3].encode()))
        if not todo:
            return []
        sched = schedule(todo, jobs, rng)
        start_ns = start * 10 ** 9 + rng.randint(0, 999) * 10 ** 6
        for o in todo:
            self.mtime[o] = start_ns + sched[o][1] * 10 ** 6 - rng.randint(40_000, 900_000)
        for o in OUTPUTS:
            if o not in todo:
                continue
            if o == GEN:
                d = P.version_header(hv).encode()
            elif o in SRC_OF:
                d = pre(state, o)
                if SRC_OF[o] in P.USES_VERSION:
                    d = B.patch_unique(d, P.VERSION_PLACEHOLDER.encode(), hv.encode(), 1)
                    self.ver[o] = hv
                if o == ABOUT:
                    st = sde_stamp or stamp_of(self.mtime[o] // 10 ** 9)
                    d = B.patch_unique(d, P.STAMP_PLACEHOLDER.encode(), st.encode(), 1)
                    self.stamp[o] = st
                self.dstate[o] = state
                self.deps_mtime[o] = self.mtime[o]
                if o not in self.deps_order:
                    self.deps_order.append(o)
            elif o in LIB_OBJS:
                d = pre(state, o)
                if o == "libcomm.a":
                    d = B.patch_unique(d, P.VERSION_PLACEHOLDER.encode(), self.ver[MODBUS].encode(), 1)
                if self.ar_mode == "U":
                    d = B.ar_set_headers(d, [self.mtime[m] // 10 ** 9 for m in LIB_OBJS[o]], self.mtime[o] // 10 ** 9)
            else:
                d = pre(state, o)
                d = B.patch_unique(d, P.VERSION_PLACEHOLDER.encode(), self.ver[MODBUS].encode())
                if o == "rcd":
                    d = d.replace(P.VERSION_PLACEHOLDER.encode(), self.ver[ABOUT].encode())
                    d = B.patch_unique(d, P.STAMP_PLACEHOLDER.encode(), self.stamp[ABOUT].encode(), 1)
                d = B.set_build_id(d, "%032x" % rng.getrandbits(128))
            self.data[o] = d
            self.key[o] = want[o]
        for o in sorted(todo, key=lambda o: (sched[o][1], OUTPUTS.index(o))):
            cmd = [s for s in STEPS if s[0] == o][0][5]
            if trace and o in SRC_OF:
                cmd = P.compile_cmd(o.split("/")[1][:-4], SRC_OF[o], True)
            self.log.append((sched[o][0], sched[o][1], self.mtime[o], o, "%x" % B.murmur64a(cmd.encode())))
        return todo

    # ---- text artefacts
    def ninja_log(self):
        return "# ninja log v5\n" + "".join("%d\t%d\t%d\t%s\t%s\n" % e for e in self.log)

    def ninja_deps(self):
        out = []
        for o in self.deps_order:
            ds = deps_of(self.dstate[o], o)
            out.append("%s: #deps %d, deps mtime %d (VALID)\n" % (o, len(ds), self.deps_mtime[o]))
            out += ["    %s\n" % d for d in ds]
            out.append("\n")
        return "".join(out)


# ------------------------------------------------------------------ ninja -t graph
def manifest():
    """edges: [(rule, outputs, explicit, implicit, order_only)] in CMake's build.ninja order."""
    edges = []
    oo = P.order_only_phony()
    for t, srcs in list(P.LIBS.items()) + [(t, s) for t, (s, _) in P.EXES.items()]:
        name = "cmake_object_order_depends_target_" + t
        edges.append(("phony", [name], [], [], oo[name]))
        for st in STEPS:
            if st[0].startswith("CMakeFiles/%s.dir/" % t):
                edges.append((st[1], [st[0]], st[2], st[3], st[4]))
        for st in STEPS:
            if st[0] in ("lib%s.a" % t, t):
                edges.append((st[1], [st[0]], st[2], st[3], st[4]))
    g = STEPS[0]
    edges.append((g[1], [g[0]], g[2], [], []))
    edges.append(("phony", ["all"], ["libcore.a", "libmotion.a", "libcomm.a", "rcd", "rctool"], [], []))
    return edges


def graph_dot(tag):
    rng = R("ptr:" + tag)
    addr = [0x55d000000000 + rng.randint(0x100000, 0xffffff) * 0x1000]
    ptr = {}

    def alloc(key):
        if key not in ptr:
            addr[0] += rng.choice([0x40, 0x50, 0x60, 0x70, 0x90, 0xb0, 0x120])
            ptr[key] = "0x%x" % addr[0]
        return ptr[key]

    edges = manifest()
    in_edge = {}
    for i, e in enumerate(edges):
        for n in e[2] + e[3] + e[4]:
            alloc(("n", n))
        for n in e[1]:
            alloc(("n", n))
            in_edge[n] = i
        alloc(("e", i))
    lines = ["digraph ninja {", 'rankdir="LR"', "node [fontsize=10, shape=box, height=0.25]", "edge [fontsize=10]"]
    seen_n, seen_e = set(), set()

    def add(n):
        if n in seen_n:
            return
        seen_n.add(n)
        lines.append('"%s" [label="%s"]' % (ptr[("n", n)], n))
        if n not in in_edge or in_edge[n] in seen_e:
            return
        i = in_edge[n]
        seen_e.add(i)
        rule, outs, ex, im, oo = edges[i]
        ins = ex + im + oo
        if len(ins) == 1 and len(outs) == 1:
            lines.append('"%s" -> "%s" [label=" %s"]' % (ptr[("n", ins[0])], ptr[("n", outs[0])], rule))
        else:
            lines.append('"%s" [label="%s", shape=ellipse]' % (ptr[("e", i)], rule))
            for o in outs:
                lines.append('"%s" -> "%s"' % (ptr[("e", i)], ptr[("n", o)]))
            for k, x in enumerate(ins):
                lines.append('"%s" -> "%s" [arrowhead=none%s]' % (ptr[("n", x)], ptr[("e", i)],
                                                                 " style=dotted" if k >= len(ex) + len(im) else ""))
        for x in ins:
            add(x)

    add("all")
    lines.append("}")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ tree writing
def write_tree(dest, info, bd, graph_tag, only=None):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    files = {}
    for o in OUTPUTS:
        files[o] = bd.data[o]
    files.update(bd.extra)
    files[".ninja_log"] = bd.ninja_log().encode()
    files["ninja-graph.dot"] = graph_dot(graph_tag).encode()
    files["ninja-deps.txt"] = bd.ninja_deps().encode()
    files["build-info.json"] = (json.dumps(info, indent=2) + "\n").encode()
    for rel, d in files.items():
        if only is not None and rel not in only:
            continue
        p = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as fh:
            fh.write(d)
        os.chmod(p, 0o755 if rel in P.EXES else 0o644)
    return files


def make_tar(files, path, mtime):
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.GNU_FORMAT) as tf:
        dirs = sorted({os.path.dirname(r) for r in files if os.path.dirname(r)} | set())
        alld = set()
        for d in dirs:
            parts = d.split("/")
            for i in range(1, len(parts) + 1):
                alld.add("/".join(parts[:i]))
        ti = tarfile.TarInfo("./")
        ti.type, ti.mode, ti.mtime, ti.uname, ti.gname = tarfile.DIRTYPE, 0o755, mtime, "root", "root"
        tf.addfile(ti)
        for d in sorted(alld):
            ti = tarfile.TarInfo("./" + d + "/")
            ti.type, ti.mode, ti.mtime, ti.uname, ti.gname = tarfile.DIRTYPE, 0o755, mtime, "root", "root"
            tf.addfile(ti)
        for rel in sorted(files):
            ti = tarfile.TarInfo("./" + rel)
            ti.size, ti.mtime, ti.uname, ti.gname = len(files[rel]), mtime, "root", "root"
            ti.mode = 0o755 if rel in P.EXES else 0o644
            tf.addfile(ti, io.BytesIO(files[rel]))
    with open(path, "wb") as fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fh, mtime=0, compresslevel=9) as gz:
            gz.write(raw.getvalue())


# ------------------------------------------------------------------ histories
class Pipelines:
    def __init__(self, start_pipe, start_job, tag):
        self.pipe, self.job, self.rng = start_pipe, start_job, R("pipes:" + tag)

    def next_pipe(self):
        self.pipe += self.rng.randint(3, 9)
        return self.pipe

    def next_job(self):
        self.job += self.rng.randint(3, 19)
        return self.job


def info_for(c, mode, pipe, job, runner, image, jobs, start, end, sde, ref="main", job_name=None):
    return {
        "project": "rc7/rcd",
        "pipeline_id": pipe,
        "job_id": job,
        "job_name": job_name or ("build:%s" % mode),
        "mode": mode,
        "ref": ref,
        "commit_sha": c["sha"],
        "commit_title": c["title"],
        "runner": runner,
        "image": image,
        "source_dir": P.SRC,
        "build_dir": P.BLD,
        "generator": "Ninja",
        "cmake": "3.31.6",
        "ninja": "1.11.1",
        "cc": "gcc 15.2.0 (Ubuntu 15.2.0-16ubuntu1)",
        "jobs": jobs,
        "source_date_epoch": sde,
        "started_at": iso(start),
        "finished_at": iso(end),
        "artifacts": OUTPUTS,
    }


CLEAN_IMG = "registry.cell.lan/ci/rc7-build:2026.11.2"
WARM_IMG = "registry.cell.lan/ci/rc7-build:2025.09.1"


def run_history(commits, tag, pstart, jstart, warm_runner, sde_warm=True, ref="main", want=None):
    """Simulate every commit's pipeline: a fresh clean build and an incremental build in the warm runner's
    persistent dir. commits: dicts with sha, title, time, state, warm_state, hdr ('regen'|'stale'), flags.
    Returns builds: [{commit, mode, info, bd (snapshot files), ran}] for commits listed in `want` (or all)."""
    pp = Pipelines(pstart, jstart, tag)
    warm = BuildDir(tag + ":warm0", "U", legacy=True)
    nwipe = 0
    out = []
    hv_warm = None
    for c in commits:
        rng = R("c:%s:%s" % (tag, c["tag"]))
        c["pipeline"] = pp.next_pipe()
        if c.get("wipe_before"):
            nwipe += 1
            warm = BuildDir(tag + ":warm%d" % nwipe, "U")
        hv = c["version"]
        sde = c["time"]
        sde_stamp = stamp_of(sde)
        keep = want is None or c["tag"] in want
        # warm job(s)
        for k in range(c.get("warm_jobs", 1)):
            job = pp.next_job()
            start = c["time"] + rng.randint(40, 200) + k * rng.randint(900, 1500)
            if c.get("hdr", "regen") == "regen" or hv_warm is None or c.get("version_bump"):
                hv_warm = hv
            ws = c.get("warm_state", c["state"])
            ran = warm.build(ws, hv_warm, sde_stamp if sde_warm else None, start + rng.randint(25, 60), 8)
            end = start + 70 + rng.randint(10, 60) + len(ran) * 2
            if c.get("warm_jobs", 1) == 0:
                continue
            info = info_for(c, "warm", c["pipeline"], job, warm_runner, WARM_IMG, 8, start, end,
                            c["time"] if sde_warm else None, ref)
            c.setdefault("warm_end", []).append(end)
            if keep:
                out.append(dict(commit=c, mode="warm", info=info, files=snapshot(warm, info, "%s:%d" % (tag, job)),
                                ran=ran, job=job))
        if c.get("no_clean"):
            continue
        job = pp.next_job()
        start = c["time"] + rng.randint(60, 400) + c.get("clean_delay", 0)
        clean = BuildDir("%s:clean:%s" % (tag, c["tag"]), "D")
        jobs = c.get("clean_jobs", 16)
        ran = clean.build(c.get("clean_state", c["state"]), hv, sde_stamp, start + rng.randint(30, 70), jobs,
                          trace=c.get("trace", False))
        end = start + 150 + rng.randint(20, 90)
        info = info_for(c, "clean", c.get("clean_pipeline", c["pipeline"]), job, c.get("clean_runner", "rc-build-03"),
                        CLEAN_IMG, jobs, start, end, c["time"], ref, c.get("clean_job_name"))
        c["clean_end"] = end
        if keep:
            out.append(dict(commit=c, mode="clean", info=info, files=snapshot(clean, info, "%s:%d" % (tag, job)),
                            ran=ran, job=job))
    return out


def snapshot(bd, info, gtag):
    files = {o: bd.data[o] for o in OUTPUTS}
    files.update(bd.extra)
    files[".ninja_log"] = bd.ninja_log().encode()
    files["ninja-graph.dot"] = graph_dot(gtag).encode()
    files["ninja-deps.txt"] = bd.ninja_deps().encode()
    files["build-info.json"] = (json.dumps(info, indent=2) + "\n").encode()
    return files


def write_files(dest, files, only=None, skip=()):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    for rel, d in files.items():
        if (only is not None and rel not in only) or rel in skip:
            continue
        p = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as fh:
            fh.write(d)
        os.chmod(p, 0o755 if rel in P.EXES else 0o644)


# ------------------------------------------------------------------ reference implementation (truth)
def parse_dot(text):
    label, edges_in, edges_out, rule_of, simple = {}, {}, {}, {}, []
    for line in text.splitlines():
        m = re.match(r'"(0x[0-9a-f]+)" \[label="([^"]*)"(, shape=ellipse)?\]$', line)
        if m:
            if m.group(3):
                rule_of[m.group(1)] = m.group(2)
            else:
                label[m.group(1)] = m.group(2)
            continue
        m = re.match(r'"(0x[0-9a-f]+)" -> "(0x[0-9a-f]+)"( \[(.*)\])?$', line)
        if m:
            a, b, attrs = m.group(1), m.group(2), m.group(4) or ""
            if attrs.startswith("label="):
                simple.append((a, b, attrs))
            elif "arrowhead=none" in attrs:
                edges_in.setdefault(b, []).append((a, "dotted" in attrs))
            else:
                edges_out.setdefault(a, []).append(b)
    inputs, phony = {}, set()
    for e, outs in edges_out.items():
        for o in outs:
            inputs[label[o]] = [(label[i], oo) for i, oo in edges_in.get(e, [])]
            if rule_of[e] == "phony":
                phony.add(label[o])
    for a, b, _ in simple:
        inputs[label[b]] = [(label[a], False)]
    return inputs, phony


def parse_deps(text, build_dir):
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^(\S.*): #deps \d+, deps mtime \d+ \((VALID|STALE)\)$", line)
        if m:
            cur = m.group(1)
            out[cur] = []
        elif line.startswith("    ") and cur:
            p = line.strip()
            if p.startswith(build_dir + "/"):
                p = p[len(build_dir) + 1:]
            out[cur].append(p)
    return out


def parse_log(text):
    latest = {}
    for line in text.splitlines():
        if line.startswith("#") or not line.strip():
            continue
        s, e, mt, out, h = line.split("\t")
        latest[out] = (int(s), int(e), int(mt), h)
    return latest


def artefacts(files):
    return {r: d for r, d in files.items() if r not in META}


def compare(cf, wf, allow=()):
    """allow: [(artifact, symbol)] -> per artefact status + used allow entries."""
    ca, wa = artefacts(cf), artefacts(wf)
    status, used = {}, set()
    for rel in sorted(set(ca) & set(wa)):
        a, b = ca[rel], wa[rel]
        if a == b:
            status[rel] = "same"
            continue
        syms = [s for (art, s) in allow if art == rel]
        na, ua = B.normalise(rel, a, syms)
        nb, ub = B.normalise(rel, b, syms)
        for (art, s) in allow:
            if art == rel and (B.symbol_range(a, s) if B.is_elf(a) else None):
                used.add((art, s))
        if na == nb:
            k = B.kind(rel, a)
            status[rel] = "masked" if syms and B.normalise(rel, a)[0] != B.normalise(rel, b)[0] else (
                "normalised:" + ("archive-headers" if k == "archive" else "build-id"))
        else:
            status[rel] = "differs"
    return status, used


def locate(cf, wf, allow=()):
    status, _ = compare(cf, wf, allow)
    info = json.loads(cf["build-info.json"])
    winfo = json.loads(wf["build-info.json"])
    inputs, phony = parse_dot(cf["ninja-graph.dot"].decode())
    deps = parse_deps(cf["ninja-deps.txt"].decode(), info["build_dir"])
    wdeps = parse_deps(wf["ninja-deps.txt"].decode(), winfo["build_dir"])
    div = {r for r, s in status.items() if s == "differs"}

    def ins(t):
        s = [i for i, oo in inputs.get(t, []) if not oo and i not in phony]
        s += deps.get(t, []) + wdeps.get(t, [])
        return sorted(set(s) - {t})

    roots = sorted((t for t in div if not any(i in div for i in ins(t))), key=OUTPUTS.index)
    caused = {t: [i for i in ins(t) if i in div] for t in div if t not in roots}
    wlog, clog = parse_log(wf[".ninja_log"].decode()), parse_log(cf[".ninja_log"].decode())
    start = int(datetime.datetime.strptime(winfo["started_at"], "%Y-%m-%dT%H:%M:%SZ")
                .replace(tzinfo=datetime.timezone.utc).timestamp()) * 10 ** 9
    ran = sorted((o for o, e in wlog.items() if e[2] >= start), key=OUTPUTS.index)
    why = {}
    for r in roots:
        if r in clog and r in wlog and clog[r][3] != wlog[r][3]:
            why[r] = "command changed"
        elif r not in ran:
            why[r] = "not rebuilt in this build"
        else:
            why[r] = "rebuilt, output differs"
    return dict(roots=roots, caused=caused, divergent=sorted(div, key=OUTPUTS.index), ran_in_warm=ran, why=why,
                status=status)


def watch(builds, history):
    """Reference watcher: pair by commit, compare, group drifts by root set over history order (oldest first)."""
    order = {sha: i for i, sha in enumerate(reversed(history))}
    by = {}
    for b in builds:
        by.setdefault(b["info"]["commit_sha"], {"clean": [], "warm": []})[b["info"]["mode"]].append(b)
    comps, missing = [], []
    for sha in sorted(by, key=lambda s: order[s]):
        cs, ws = by[sha]["clean"], by[sha]["warm"]
        if not cs or not ws:
            missing.append((sha, "no clean build" if not cs else "no warm build"))
            continue
        c = max(cs, key=lambda b: b["info"]["job_id"])
        for w in sorted(ws, key=lambda b: b["info"]["job_id"]):
            loc = locate(c["files"], w["files"])
            comps.append(dict(sha=sha, clean_job=c["info"]["job_id"], warm_job=w["info"]["job_id"],
                              roots=loc["roots"], divergent=loc["divergent"]))
    groups, cur = [], None
    for i, cp in enumerate(comps):
        if cp["roots"]:
            if cur and cur["roots"] == cp["roots"] and cur["last_index"] == i - 1:
                cur["last"] = cp["sha"]
                cur["comparisons"] += 1
                cur["last_index"] = i
                cur["targets"] |= set(cp["divergent"])
            else:
                cur = dict(roots=cp["roots"], first=cp["sha"], last=cp["sha"], comparisons=1, last_index=i,
                           targets=set(cp["divergent"]))
                groups.append(cur)
    for g in groups:
        g["targets"] = sorted(g["targets"], key=OUTPUTS.index)
        del g["last_index"]
    return dict(comparisons=len(comps), missing=missing, groups=groups, comps=comps)


# ------------------------------------------------------------------ the histories
def main_history():
    """rc7/rcd main, 20 Nov - 11 Dec 2026 (version 4.8.0 dev)."""
    C = []

    def add(tag, when, state, title, **kw):
        c = dict(tag=tag, time=ep(when) + R("sec:" + tag).randint(0, 59), state=state, title=title,
                 sha=sha40("main:" + tag), **kw)
        c["version"] = version_of("4.8.0", c["sha"])
        C.append(c)

    add("s0a", "2026-11-20 08:12", "m01", "Merge branch 'rc-2251-ethercat-pdo-crc' into 'main'")
    add("s0b", "2026-11-21 14:40", "m01", "ci: build:warm job on rc-warm-01 with a persistent build dir")
    add("S1C", "2026-11-24 07:55", "m01", "comm: drop CANopen bridge (RC-5 retired)")
    add("S1D", "2026-11-24 12:21", "m01", "docs: RC-7 cell wiring diagram")
    add("S2C", "2026-11-25 09:47", "m02", "motion: anti-windup clamp for the axis integrators (RC-2263)",
        warm_state="m02_stalepid")
    add("S3a", "2026-11-27 13:05", "m02", "ci: per-runner ccache directory")
    add("S3b", "2026-12-01 08:30", "m02", "cmake: move version header generation into cmake/Version.cmake (!2211)",
        hdr="stale")
    add("S3C", "2026-12-03 07:58", "m03", "motion: S-curve duration rounding (RC-2279)", hdr="stale")
    add("S4C", "2026-12-04 10:16", "m04", "core: CRC self-test vector per board (RC-2290)", hdr="stale")
    add("F1", "2026-12-05 09:02", "m04", "cmake: version header depends on .git/logs/HEAD again (RC-2295)")
    add("c1", "2026-12-07 06:41", "m05", "config: cycle time from cell.conf (RC-2304)")
    add("c2", "2026-12-07 07:36", "m06", "motion: raise jerk limits for axes 4-6 (RC-2307)", warm_state="m06_stalekin",
        clean_delay=2950)
    add("c3", "2026-12-07 08:02", "m06", "docs: axis tuning notes", warm_state="m06_stalekin")
    dtitles = ["test: PDO round-trip with a short frame", "ci: cache pip wheels for gen_version.py",
               "docs: release checklist for 4.8", "test: modbus device id objects 0-2",
               "tools: rctool usage text", "ci: artifacts expire after 30 days",
               "docs: warm runner maintenance", "test: S-curve sample at t=T"]
    for i, t in enumerate(dtitles):
        kw = {}
        if i == 0:
            kw["wipe_before"] = True
        if i in (1, 5):
            kw["no_clean"] = True
        if i == 6:
            kw["warm_jobs"] = 0
        if i == 3:
            kw["warm_jobs"] = 2
        add("d%d" % (i + 1), "2026-12-08 07:10" if i < 4 else "2026-12-09 06:30", "m06", t, **kw)
        C[-1]["time"] += i * 3300
    etitles = [
        "test: config parser keeps defaults", "docs: EtherCAT PDO layout", "ci: run rctool smoke test",
        "test: ring buffer wrap-around", "docs: cell.conf keys", "ci: junit report for unit tests",
        "test: kinematics limits at joint end stops", "docs: fieldbus timing budget", "test: log level filter",
        "ci: shellcheck the CI scripts", "docs: rctool crc examples", "test: trajectory zero distance",
        "ci: bump gitlab-runner helper image", "docs: on-call contacts",
        "motion: integrator limit per axis from tuning sheet (RC-2316)", "docs: tuning sheet columns",
        "test: integrator clamp under saturation", "motion: integrator limit table v2 (RC-2319)",
        "test: PID step response fixture", "docs: changelog 4.8.0-rc1",
        "comm: EtherCAT PDO header v2 (RC-2321)", "test: PDO header v2 parse", "docs: PDO header v2",
        "ci: tag 4.8.0-rc1 images"]
    for i, t in enumerate(etitles):
        n = i + 1
        state = "m06" if n < 15 else ("m07" if n < 18 else ("m08" if n < 21 else "m09"))
        kw = {"warm_state": "m07_stalepid"} if 15 <= n <= 17 else {}
        add("e%d" % n, "2026-12-09 13:00", state, t, **kw)
        C[-1]["time"] += i * 6900
    return C


def release_history():
    C = []

    def add(tag, when, state, title, base, **kw):
        c = dict(tag=tag, time=ep(when) + R("sec:" + tag).randint(0, 59), state=state, title=title,
                 sha=sha40("rel:" + tag), **kw)
        c["version"] = version_of(base, c["sha"])
        C.append(c)

    add("R0", "2026-11-28 10:20", "r01", "release/4.7: cherry-pick RC-2270 (modbus timeout)", "4.7.1")
    add("R1", "2026-12-02 12:44", "r01", "release: 4.7.2 (includes !2211)", "4.7.2", hdr="stale", version_bump=True)
    add("R2", "2026-12-04 15:09", "r02", "release/4.7: backport anti-windup clamp (RC-2263)", "4.7.2", hdr="stale")
    return C


def october_history():
    C = []
    rng = R("oct")
    topics = ["test", "docs", "ci", "tools", "motion", "comm", "core", "cmake"]
    words = ["axis", "PDO", "cell.conf", "ring buffer", "S-curve", "CRC", "modbus", "log level", "rctool",
             "jerk limit", "runner", "release notes", "unit tests", "device id", "cycle time", "EtherCAT"]
    states = [(1, "n01"), (41, "n02"), (70, "n03"), (100, "n04"), (160, "n05"), (230, "n06"), (260, "n07"),
              (285, "n08")]
    t0 = ep("2026-10-01 05:30")
    span = ep("2026-10-31 18:00") - t0
    times = sorted(t0 + rng.randint(0, span) for _ in range(304))
    for i in range(304):
        n = i + 1
        st = [s for k, s in states if n >= k][-1]
        verbs = {"test": "cover", "docs": "explain", "ci": "tune", "tools": "rctool:", "motion": "tune",
                 "comm": "fix", "core": "tidy", "cmake": "clean up"}
        topic = rng.choice(topics)
        if n in (41, 70, 100, 160, 230, 260, 285):
            topic = {41: "motion", 70: "core", 100: "comm", 160: "tools", 230: "core", 260: "app", 285: "motion"}[n]
        title = "%s: %s %s" % (topic, verbs.get(topic, "update"), rng.choice(words))
        if n == 120:
            title = "cmake: generate version header at configure time"
        if n == 153:
            title = "cmake: regenerate version header on every build again"
        c = dict(tag="o%03d" % n, time=times[i], state=st, title=title, sha=sha40("oct:%d" % n))
        c["version"] = version_of("4.7.0", c["sha"])
        if 41 <= n <= 47:
            c["warm_state"] = "n02_stalekin"
        if 230 <= n <= 236:
            c["warm_state"] = "n06_stalecrc"
        if 120 <= n <= 152:
            c["hdr"] = "stale"
        if n in (48, 237):
            c["wipe_before"] = True
        if n in (12, 77, 140, 199, 261, 298):
            c["no_clean"] = True
        if n in (88, 145):
            c["warm_jobs"] = 2
        C.append(c)
    return C


def history_txt(commits):
    return "".join("%s %s %s\n" % (c["sha"], prague_iso(c["time"]), c["title"]) for c in reversed(commits))


# ------------------------------------------------------------------ persona text files
ALLOW_YAML = """# Approved differences between clean and warm builds of rc7/rcd.
# Each entry masks exactly one symbol in one artefact; anything else that differs is drift.
# Reviewed: M. Novak, 2026-12-04. Keep this list short and say why.
allow:
  - artifact: CMakeFiles/rcd.dir/src/app/about.c.o
    symbol: rc_build_stamp
    reason: release runners do not export SOURCE_DATE_EPOCH yet (RC-2299); __DATE__ " " __TIME__
  - artifact: rcd
    symbol: rc_build_stamp
    reason: the same string linked into the daemon
  - artifact: rctool
    symbol: rc_build_stamp
    reason: copied from the rcd entry when rctool still printed the about banner
"""

NOTES_MD = """# CI build notes (rc7/rcd)

Kept by Marek. What the CI artefacts are and how the two build jobs differ.

## Jobs
- `build:clean`: docker runner (`rc-build-03`, `rc-build-05`), fresh clone every time, `GIT_CLEAN_FLAGS: -ffdx`,
  image `rc7-build:2026.11.2`, `cmake -G Ninja -DCMAKE_BUILD_TYPE=Release` then `ninja -j16`.
- `build:warm`: shell runner `rc-warm-01` (main) / `rc-warm-02` (release branches) with a persistent build dir
  (`GIT_STRATEGY: fetch`, no clean), image `rc7-build:2025.09.1`, `ninja -j8`. This is the one that ships to the
  cells because it is fast.
- nightly: scheduled pipeline on `rc-build-07`, clean, `-j6`, with `RC_ENABLE_TRACE=ON`.
- Both jobs use `GIT_CLONE_PATH: $CI_BUILDS_DIR/rc7/rcd`, so the source dir is always `/builds/rc7/rcd` and the
  build dir `/builds/rc7/rcd/build`.
- `SOURCE_DATE_EPOCH` is the commit time on main; the release runners do not set it yet (RC-2299).
- Linker flag `-Wl,--build-id=uuid` (the crash-report server keys on it), so every link gets a new build-id.
- The old image on the warm runners has a binutils without deterministic archives: `ar` writes real member
  timestamps, uid/gid and mode.

## What a build artefact contains
`ci/pack-artifacts.sh` copies from the build dir: `build-info.json` (written last), `.ninja_log`,
`ninja-graph.dot` (`ninja -t graph`), `ninja-deps.txt` (`ninja -t deps`), `generated/`, every `*.o` under
`CMakeFiles/`, the static libraries and the two executables `rcd` and `rctool`. Old pipelines were packed as
`*.tar.gz`; since December the upload job rsyncs the tree into the drift inbox on the build NAS as
`<pipeline>-<job>/`.

## Inbox
`/srv/drift/inbox` on the NAS; I copy what I need into `drift/` here. `history.txt` is
`git log --first-parent --format='%H %cI %s' main`, newest first.
"""

TICKET = """# RC-2318 rcd on cell 4 (Hradec line 3) reports the wrong version

**Reporter:** field service (on-call) · **Priority:** high · **Opened:** 2026-12-05 07:12 CET

The 4.7.2 hotfix package with the anti-windup backport (RC-2263) was installed on cell 4 on 4 December.
`rcd --version` on the cell prints:

    rcd 4.7.2+g{r1short} (built {r1stamp})
    service hotline: internal ext. 4202

but the package we installed was built by pipeline {r2pipe} for commit {r2short} ("release/4.7: backport
anti-windup clamp (RC-2263)"). The customer's QA refuses a controller whose version does not match the
delivery note. Is the binary the right one? If the version string is stale, what else is?

Package: `rcd-4.7.2-{r2pipe}.deb` from the `build:warm` job of pipeline {r2pipe} (release/4.7, runner rc-warm-02).
The clean job of the same pipeline is in `drift/release/{r2pipe}-build-clean/`, the warm one next to it.

**Ask from on-call:** a way to show anybody (without our CI) exactly where the warm build differs from the clean
one, and a README for the on-call rota on what to do next time.
"""


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--history", action="store_true", help="also make the October history (604 trees)")
    args = ap.parse_args()
    for d in (SAMP, CHK):
        if os.path.exists(d):
            for name in os.listdir(d):
                if name == "history-oct":
                    continue
                p = os.path.join(d, name)
                shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(SAMP, exist_ok=True)
    os.makedirs(CHK, exist_ok=True)
    os.makedirs(TRUTH, exist_ok=True)
    T = {}

    main_c = main_history()
    builds = run_history(main_c, "main", 48190, 1290120, "rc-warm-01")
    sh = {c["tag"]: c for c in main_c}
    bb = {}
    for b in builds:
        bb.setdefault((b["commit"]["tag"], b["mode"]), []).append(b)

    def one(tag, mode, k=0):
        return bb[(tag, mode)][k]

    with open(os.path.join(SAMP, "history.txt"), "w") as fh:
        fh.write(history_txt(main_c))
    with open(os.path.join(SAMP, "NOTES.md"), "w") as fh:
        fh.write(NOTES_MD)
    ci = os.path.join(SAMP, "ci")
    os.makedirs(ci, exist_ok=True)

    # ---- s1: tarballs
    c1, w1, w1b = one("S1C", "clean"), one("S1C", "warm"), one("S1D", "warm")
    for b, name in ((c1, "clean"), (w1, "warm"), (w1b, "warm")):
        make_tar(b["files"], os.path.join(ci, "%d-build-%s.tar.gz" % (b["info"]["pipeline_id"], name)),
                 int(datetime.datetime.strptime(b["info"]["finished_at"], "%Y-%m-%dT%H:%M:%SZ")
                     .replace(tzinfo=datetime.timezone.utc).timestamp()))
    ca, wa = set(artefacts(c1["files"])), set(artefacts(w1["files"]))
    T["s1"] = dict(clean_tar="%d-build-clean.tar.gz" % c1["info"]["pipeline_id"],
                   warm_tar="%d-build-warm.tar.gz" % w1["info"]["pipeline_id"],
                   other_tar="%d-build-warm.tar.gz" % w1b["info"]["pipeline_id"],
                   commit=sh["S1C"]["sha"], other_commit=sh["S1D"]["sha"], in_both=len(ca & wa),
                   shorts=[sh["S1C"]["sha"][:8], sh["S1D"]["sha"][:8]],
                   only_in_warm=sorted(wa - ca), only_in_clean=sorted(ca - wa))

    # ---- s2..s4: extracted trees
    def put(b, name, sub="ci"):
        d = os.path.join(SAMP, sub, name)
        write_files(d, b["files"])
        return d

    c2, w2 = one("S2C", "clean"), one("S2C", "warm")
    p2 = c2["info"]["pipeline_id"]
    put(c2, "%d-build-clean" % p2)
    put(w2, "%d-build-warm" % p2)
    st2, _ = compare(c2["files"], w2["files"])
    T["s2"] = dict(pipeline=p2, status={k.replace(".", "_"): v for k, v in st2.items()},
                   counts={s: sum(1 for v in st2.values() if v.split(":")[0] == s)
                           for s in ("same", "normalised", "differs")},
                   differs=[k for k, v in st2.items() if v == "differs"],
                   normalised=[k for k, v in st2.items() if v.startswith("normalised")],
                   raw_differs=sum(1 for v in st2.values() if v != "same"))

    c3, w3 = one("S3C", "clean"), one("S3C", "warm")
    p3 = c3["info"]["pipeline_id"]
    put(c3, "%d-build-clean" % p3)
    put(w3, "%d-build-warm" % p3)
    l3 = locate(c3["files"], w3["files"])
    wl = parse_log(w3["files"][".ninja_log"].decode())
    T["s3"] = dict(pipeline=p3, roots=l3["roots"], why=l3["why"], divergent=l3["divergent"],
                   caused={k.replace(".", "_"): v for k, v in l3["caused"].items()}, ran_in_warm=l3["ran_in_warm"],
                   warm_log_lines=w3["files"][".ninja_log"].decode().count("\n") - 1,
                   version_gen_last_mtime_utc=iso(wl[GEN][2] // 10 ** 9), warm_started_at=w3["info"]["started_at"],
                   clean_version=sh["S3C"]["version"],
                   warm_header_version=re.search(rb'RC_GIT_COMMIT "(\w+)"', w3["files"][GEN]).group(1).decode())

    # s4: day build vs nightly (both clean)
    s4c = sh["S4C"]
    c4 = one("S4C", "clean")
    p4 = c4["info"]["pipeline_id"]
    put(c4, "%d-build-clean" % p4)
    nb = BuildDir("nightly:S4C", "D")
    nstart = ep("2026-12-04 22:30") + 17
    nb.build("m04t", s4c["version"], stamp_of(s4c["time"]), nstart + 41, 6, trace=True)
    npipe = p4 + 2
    assert npipe not in {c["pipeline"] for c in main_c}
    ninfo = info_for(s4c, "clean", npipe, c4["info"]["job_id"] + 41, "rc-build-07", CLEAN_IMG, 6, nstart,
                     nstart + 236, s4c["time"], job_name="nightly:clean")
    nfiles = snapshot(nb, ninfo, "nightly:%d" % npipe)
    write_files(os.path.join(ci, "%d-nightly-clean" % npipe), nfiles)
    l4 = locate(c4["files"], nfiles)
    la, lb = parse_log(c4["files"][".ninja_log"].decode()), parse_log(nfiles[".ninja_log"].decode())
    lines_a = [l.split("\t")[3] for l in c4["files"][".ninja_log"].decode().splitlines()[1:]]
    lines_b = [l.split("\t")[3] for l in nfiles[".ninja_log"].decode().splitlines()[1:]]
    T["s4"] = dict(day=p4, nightly=npipe, steps_day=len(la), steps_nightly=len(lb),
                   only_day=sorted(set(la) - set(lb)), only_nightly=sorted(set(lb) - set(la)),
                   cmd_differs=sorted(o for o in la if o in lb and la[o][3] != lb[o][3]),
                   position_mismatches=sum(1 for a, b in zip(lines_a, lines_b) if a != b),
                   roots=l4["roots"], why=l4["why"], divergent=l4["divergent"],
                   longest_day=max(la, key=lambda o: la[o][1] - la[o][0]),
                   longest_day_ms=max(e[1] - e[0] for e in la.values()),
                   wall_ms_day=max(e[1] for e in la.values()), wall_ms_nightly=max(e[1] for e in lb.values()))

    # ---- s5 + s10: release branch
    rel_c = release_history()
    rb = run_history(rel_c, "rel", 48270, 1291010, "rc-warm-02", sde_warm=False, ref="release/4.7")
    rsh = {c["tag"]: c for c in rel_c}
    rbb = {(b["commit"]["tag"], b["mode"]): b for b in rb}
    # release pipelines get the next free id after the last main pipeline before them
    rel_ids = {}
    for rc in rel_c:
        before = [c for c in main_c if c["time"] < rc["time"]][-1]
        rel_ids[rc["tag"]] = before["pipeline"] + 1
    used = {c["pipeline"] for c in main_c}
    assert not used & set(rel_ids.values())
    for tag, pid in rel_ids.items():
        for mode in ("clean", "warm"):
            b = rbb[(tag, mode)]
            b["info"]["pipeline_id"] = pid
            b["files"]["build-info.json"] = (json.dumps(b["info"], indent=2) + "\n").encode()
    with open(os.path.join(SAMP, "allow.yaml"), "w") as fh:
        fh.write(ALLOW_YAML)
    allow = [("CMakeFiles/rcd.dir/src/app/about.c.o", "rc_build_stamp"), ("rcd", "rc_build_stamp"),
             ("rctool", "rc_build_stamp")]
    T["s5"] = {}
    for tag in ("R1", "R2"):
        c, w = rbb[(tag, "clean")], rbb[(tag, "warm")]
        pid = c["info"]["pipeline_id"]
        put(c, "%d-build-clean" % pid, "release")
        put(w, "%d-build-warm" % pid, "release")
        st_raw, _ = compare(c["files"], w["files"])
        st, used = compare(c["files"], w["files"], allow)
        loc = locate(c["files"], w["files"], allow)
        a, b = c["files"][ABOUT], w["files"][ABOUT]
        T["s5"][tag] = dict(pipeline=pid, commit=rsh[tag]["sha"], differs_after_allow=loc["divergent"],
                            differs_without_allow=[k for k, v in st_raw.items() if v == "differs"],
                            roots=loc["roots"], why=loc["why"],
                            about_ranges=len(B.diff_ranges(a, b)), about_ranges_after_mask=len(B.diff_ranges(
                                B.normalise(ABOUT, a, ["rc_build_stamp"])[0], B.normalise(ABOUT, b, ["rc_build_stamp"])[0])),
                            mask_bytes=B.symbol_range(a, "rc_build_stamp")[1],
                            unused_allow=[f"{x}:{y}" for (x, y) in allow if (x, y) not in used])
    T["s5"]["unused_entry"] = "rctool"

    # ---- s6: inbox of three commits (arrival order differs from commit order)
    def inbox(dirname, tags, incomplete=None):
        d = os.path.join(SAMP, dirname)
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d)
        sel = [b for b in builds if b["commit"]["tag"] in tags]
        for b in sel:
            name = "%d-%d" % (b["info"]["pipeline_id"], b["info"]["job_id"])
            if incomplete and b["commit"]["tag"] == incomplete[0] and b["mode"] == incomplete[1]:
                keep = {r for r in b["files"] if r == ".ninja_log" or r.startswith("CMakeFiles/")}
                write_files(os.path.join(d, name), b["files"], only=keep)
                write_files(os.path.join(CHK, "late_build", name), b["files"])
                T.setdefault("s8", {})["late_dir"] = name
                continue
            write_files(os.path.join(d, name), b["files"])
        return sel

    hist = [c["sha"] for c in reversed(main_c)]
    sel6 = inbox("inbox-dec07", {"c1", "c2", "c3"})
    w6 = watch(sel6, hist)
    arrival = sorted(sel6, key=lambda b: b["info"]["finished_at"])
    seen, pair_done = {}, []
    for b in arrival:
        seen.setdefault(b["commit"]["tag"], set()).add(b["mode"])
        if len(seen[b["commit"]["tag"]]) == 2 and b["commit"]["tag"] not in pair_done:
            pair_done.append(b["commit"]["tag"])
    T["s6"] = dict(comparisons=w6["comparisons"], groups=[dict(g, targets=g["targets"]) for g in w6["groups"]],
                   first=w6["groups"][0]["first"], first_short=w6["groups"][0]["first"][:8],
                   c1=sh["c1"]["sha"], c2=sh["c2"]["sha"], c3=sh["c3"]["sha"], pair_completion_order=pair_done,
                   c3_short=sh["c3"]["sha"][:8],
                   dirs=len(sel6))

    sel7 = inbox("inbox-dec09", {"d%d" % i for i in range(1, 9)})
    w7 = watch(sel7, hist)
    T["s7"] = dict(comparisons=w7["comparisons"], groups=len(w7["groups"]), dirs=len(sel7),
                   missing=[dict(sha=s, short=s[:8], why=y) for s, y in w7["missing"]],
                   shorts=[s[:8] for s, y in w7["missing"]],
                   no_clean=[s for s, y in w7["missing"] if y == "no clean build"],
                   no_warm=[s for s, y in w7["missing"] if y == "no warm build"],
                   two_warm=sh["d4"]["sha"])
    # what a naive "nearest earlier clean build" pairing would claim for d2
    d1c, d2w = one("d1", "clean"), one("d2", "warm")
    T["s7"]["naive_d2_vs_d1_divergent"] = len(locate(d1c["files"], d2w["files"])["divergent"])

    sel8 = inbox("inbox-dec11", {"e%d" % i for i in range(1, 25)}, incomplete=("e24", "warm"))
    w8_full = watch(sel8, hist)
    sel8_now = [b for b in sel8 if not (b["commit"]["tag"] == "e24" and b["mode"] == "warm")]
    w8_now = watch(sel8_now, hist)
    T["s8"].update(dict(dirs=len(sel8), complete_dirs=len(sel8_now), comparisons_now=w8_now["comparisons"],
                        comparisons_after_late=w8_full["comparisons"], groups=w8_full["groups"],
                        first=w8_full["groups"][0]["first"], first_short=w8_full["groups"][0]["first"][:8],
                        last_short=w8_full["groups"][0]["last"][:8], e24=sh["e24"]["sha"],
                        e24_short=sh["e24"]["sha"][:8]))

    # ---- s10: incident ticket for the R2 drift
    r2w = rbb[("R2", "warm")]
    stamp = re.search(rb"[A-Z][a-z]{2} [ \d]\d \d{4} \d\d:\d\d:\d\d", r2w["files"][ABOUT]).group(0).decode()
    with open(_mk(os.path.join(SAMP, "tickets", "RC-2318.md")), "w") as fh:
        fh.write(TICKET.format(r1short=rsh["R1"]["sha"][:10], r1stamp=stamp, r2pipe=rel_ids["R2"],
                               r2short=rsh["R2"]["sha"][:10]))
    T["s10"] = dict(pipeline=rel_ids["R2"], roots=T["s5"]["R2"]["roots"], divergent=T["s5"]["R2"]["differs_after_allow"],
                    not_in_bundle=["libmotion.a", "kinematics.c.o", "ring.c.o", "pid.c.o"])

    # ---- check-only: a truncated archive upload (s2 hunt)
    tr = dict(w2["files"])
    tr["libmotion.a"] = tr["libmotion.a"][:len(tr["libmotion.a"]) // 2]
    write_files(os.path.join(CHK, "truncated_warm"), tr)

    with open(os.path.join(TRUTH, "truth.json"), "w") as fh:
        json.dump(T, fh, indent=1, sort_keys=True, default=list)
        fh.write("\n")

    if args.history:
        make_october()
    print("samples done")


def _mk(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def make_october():
    oc = october_history()
    hb = run_history(oc, "oct", 46100, 1250200, "rc-warm-01")
    d = os.path.join(SAMP, "history-oct")
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d)
    for b in hb:
        write_files(os.path.join(d, "%d-%d" % (b["info"]["pipeline_id"], b["info"]["job_id"])), b["files"])
    with open(os.path.join(d, "history.txt"), "w") as fh:
        fh.write(history_txt(oc))
    hist = [c["sha"] for c in reversed(oc)]
    w = watch(hb, hist)
    by_target = {}
    for t in ("rcd", "rctool", "libmotion.a", "libcore.a", "libcomm.a", MODBUS):
        k = t.replace(".", "_").replace("/", "_")
        by_target[k] = [g["first"][:8] for g in w["groups"] if t in g["targets"]]
        by_target[k + "_not"] = [g["first"][:8] for g in w["groups"] if t not in g["targets"]]
    out = dict(dirs=len(hb), comparisons=w["comparisons"], missing=len(w["missing"]),
               firsts=[g["first"][:8] for g in w["groups"]],
               no_clean=[s[:8] for s, y in w["missing"] if y == "no clean build"],
               groups=[dict(roots=g["roots"], first=g["first"], first_short=g["first"][:8], last_short=g["last"][:8],
                            comparisons=g["comparisons"], targets=g["targets"]) for g in w["groups"]],
               by_target=by_target)
    with open(os.path.join(TRUTH, "history_oct.json"), "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("history: %d dirs, %d comparisons, %d groups" % (len(hb), w["comparisons"], len(w["groups"])))


if __name__ == "__main__":
    main()
