#!/usr/bin/env python3
"""Aditi's traces/ folder for leakcheck (ranked-hermeticity-trace-report) + truth. Stdlib only, deterministic.

  python3 -I gen/tracegen.py --seed 3091 --out samples --truth truth --check-inputs check_inputs          # committed
  python3 -I gen/tracegen.py --seed 3091 --out samples --truth truth --check-inputs check_inputs --big    # + s9 trace

Simulates `strace -f -tt -e trace=%file,%process -o build.strace ninja` on an invented CMake/Ninja firmware SDK
(sensord) and writes the log in strace 6.x's text format: per-line pid and time, clone3 for posix_spawn, vfork in the
gcc driver, execve with argv, openat with flags and results (ENOENT probes along include paths), newfstatat/access,
chdir, unlink, wait4, `<unfinished ...>` / `<... X resumed>` splits when two processes interleave, `+++ exited` lines.
Truth comes from the simulation itself: every read event is known with its target, its path as written, its cwd and
its real path; the classification rules are those in traces/README_leakcheck.txt.
"""
import argparse
import csv
import json
import posixpath
import random
import re
import zlib
from pathlib import Path

TC_REAL = "/opt/vendor-toolchain-12.2"
TRIPLE = "x86_64-sensor-linux"
SYSROOT = f"{TC_REAL}/{TRIPLE}/sysroot"
SYS_HEADERS = ["stdint.h", "stddef.h", "string.h", "stdbool.h", "stdio.h", "bits/types.h", "features.h", "errno.h", "math.h"]
SDK_HEADERS = ["sdk/hal.h", "sdk/board.h", "sdk/log.h", "sdk/ringbuf.h", "sdk/crc.h", "sdk/i2c.h", "sdk/spi.h", "sdk/adc.h",
               "sdk/proto.h", "sdk/config.h"]
SOURCES = ["adc", "board", "cbor_enc", "crc", "fifo", "i2c", "log", "main", "modbus", "pid_ctrl", "proto", "ringbuf", "sched",
           "spi", "storage", "temp_comp", "timer", "uart", "units", "watchdog", "flash", "rtc", "led", "selftest"]
NBIG = 640
CONFIG_LINK = "/home/ci/.config/vendor-cc"
CONFIG_REAL = "/srv/runner-config/vendor-cc"
LIBS = ["/lib/x86_64-linux-gnu/libc.so.6", "/lib/x86_64-linux-gnu/libm.so.6", "/lib/x86_64-linux-gnu/libz.so.1",
        "/lib/x86_64-linux-gnu/libzstd.so.1", "/lib/x86_64-linux-gnu/libmpfr.so.6", "/lib/x86_64-linux-gnu/libgmp.so.10",
        "/lib/x86_64-linux-gnu/libmpc.so.3"]


class Sim:
    """Collects (time_us, pid, kind, payload) events; renders them as strace lines with interleaving splits."""

    def __init__(self, rng, t0):
        self.rng = rng
        self.ev = []
        self.t = t0
        self.pid = 48211
        self.reads = []          # truth: dicts(target, pid, path_written, cwd, real, kind)
        self.writes = []         # truth: (target, real)
        self.procs = {}          # pid -> dict(parent, argv0, target, exited)

    def newpid(self):
        self.pid += self.rng.randint(1, 3)
        return self.pid

    def add(self, t, pid, text, split=None):
        self.ev.append((t, len(self.ev), pid, text, split))


def fmt_t(us):
    s = us // 1_000_000
    return f"{s // 3600 % 24:02d}:{s // 60 % 60:02d}:{s % 60:02d}.{us % 1_000_000:06d}"


def norm(cwd, p):
    return posixpath.normpath(p if p.startswith("/") else posixpath.join(cwd, p))


class Build:
    def __init__(self, rng, root="/work/sdk", tmp="/tmp", compiler_dir=f"{TC_REAL}/bin", config_exists=True, alias=False,
                 ccache_hits=None, n_src=5, jobs=2, link=True, archive=False, sources=None, start="10:14:03.000000",
                 symlinks=None, link_name="sensord"):
        self.rng = rng
        self.root = root
        self.bdir = root + "/build"
        self.tmp = tmp
        self.cdir = compiler_dir
        self.config_exists = config_exists
        self.alias = alias
        self.ccache = ccache_hits
        self.sources = sources or SOURCES[:n_src]
        self.jobs = jobs
        self.link = link
        self.archive = archive
        h, m, s = start.split(":")
        self.sim = Sim(rng, (int(h) * 3600 + int(m) * 60) * 1_000_000 + int(float(s) * 1_000_000))
        self.symlinks = symlinks or {}
        self.link_name = link_name
        self.declared = {}
        self.commands = {}
        self.depfiles = {}
        self.inc = {}
        for src in self.sources:
            base = src.rsplit("_", 1)[0] if src[-3:-2] == "_" and src[-2:].isdigit() else src
            r = random.Random(zlib.crc32(base.encode()))
            self.inc[src] = sorted(r.sample(SDK_HEADERS, 3)) + sorted(r.sample(SYS_HEADERS, 3))

    # ---------------------------------------------------------------- helpers writing one process's events
    def real(self, p):
        for link, tgt in sorted(self.symlinks.items(), key=lambda x: -len(x[0])):
            if p == link or p.startswith(link + "/"):
                return tgt + p[len(link):]
        return p

    def ev(self, q, pid, text, dur=None):
        """q: list collecting (dt_us, pid, text). dur => the call blocks."""
        q.append((self.rng.randint(15, 180), pid, text, dur))

    def opens(self, q, pid, target, cwd, path, mode="read", result=None, flags=None, kind="open"):
        fl = flags or {"read": "O_RDONLY|O_CLOEXEC", "src": "O_RDONLY|O_NOCTTY", "write": "O_WRONLY|O_CREAT|O_TRUNC",
                       "dir": "O_RDONLY|O_NONBLOCK|O_CLOEXEC|O_DIRECTORY"}[mode]
        fd = result if result is not None else self.rng.randint(3, 6)
        res = f"{fd}" if isinstance(fd, int) else fd
        mode_s = ", 0666" if "O_CREAT" in fl else ""
        self.ev(q, pid, f'openat(AT_FDCWD, "{path}", {fl}{mode_s}) = {res}')
        if isinstance(fd, int):
            real = self.real(norm(cwd, path))
            if mode == "write":
                self.sim.writes.append((target, real))
            elif mode != "dir":
                self.sim.reads.append({"target": target, "pid": pid, "path": path, "cwd": cwd, "real": real, "kind": "open",
                                       "image": self.sim.procs.get(pid, {}).get("argv0")})

    def exec_(self, q, pid, target, cwd, path, argv, nvars=31):
        a = ", ".join('"%s"' % x.replace('"', '\\"') for x in argv)
        self.ev(q, pid, f'execve("{path}", [{a}], 0x7ffc{self.rng.randint(0x100000, 0xffffff):06x} /* {nvars} vars */) = 0')
        self.sim.reads.append({"target": target, "pid": pid, "path": path, "cwd": cwd, "real": self.real(norm(cwd, path)),
                               "kind": "exec"})
        self.sim.procs[pid]["argv0"] = argv[0]
        self.sim.procs[pid].setdefault("images", []).append(path)
        self.ev(q, pid, 'access("/etc/ld.so.preload", R_OK) = -1 ENOENT (No such file or directory)')
        self.opens(q, pid, target, cwd, "/etc/ld.so.cache")

    def libs(self, q, pid, target, cwd, n):
        for lib in LIBS[:n]:
            self.opens(q, pid, target, cwd, lib)

    def spawn(self, q, parent, target, how="vfork"):
        child = self.sim.newpid()
        self.sim.procs[child] = {"parent": parent, "argv0": None, "target": target, "exited": True}
        if how == "clone3":
            call = ("clone3({flags=CLONE_VM|CLONE_VFORK|CLONE_CLEAR_SIGHAND, exit_signal=SIGCHLD, stack=0x7f%x, "
                    "stack_size=0x9000}, 88" % self.rng.randint(0x10000000, 0x7fffffff))
        else:
            call = "vfork("
        return child, call

    # ---------------------------------------------------------------- one compile edge
    def compile_edge(self, src, ninja_pid):
        target = f"CMakeFiles/sensord.dir/src/{src}.c.o"
        b, r = self.bdir, self.root
        inc_a = f"-I{r}/include" if not self.alias else self.rng.choice([f"-I../include", f"-I{r}/include", f"-I./../include"])
        cc = f"{self.cdir}/{TRIPLE}-gcc"
        vcc = f"{self.cdir}/vcc"
        srcp = f"{r}/src/{src}.c" if not self.alias else self.rng.choice([f"../src/{src}.c", f"{r}/src/{src}.c"])
        cmd = (f"{'/usr/bin/ccache ' if self.ccache is not None else ''}{vcc} -DSDK_BOARD=rev_c {inc_a} -I{b}/generated -O2 -g "
               f"-MD -MT {target} -MF {target}.d -o {target} -c {srcp}")
        self.commands[target] = cmd
        q = []                                       # events of this edge in program order: (dt, pid, text, dur)
        sh, call = self.spawn(q, ninja_pid, target, "clone3")
        q.append((40, ninja_pid, ("CALL", call, sh), None))
        self.exec_(q, sh, target, b, "/bin/sh", ["/bin/sh", "-c", cmd])
        self.libs(q, sh, target, b, 1)
        hit = self.ccache is not None and src in self.ccache
        cfg_r = f"{CONFIG_LINK}/defaults.ini"
        deps = [norm(b, srcp)] + [f"{r}/include/{h}" for h in self.inc[src] if h.startswith("sdk/")] + \
               [f"{SYSROOT}/usr/include/{h}" for h in self.inc[src] if not h.startswith("sdk/")]
        if self.ccache is not None:
            self.exec_(q, sh, target, b, "/usr/bin/ccache", ["/usr/bin/ccache", vcc] + cmd.split()[2:])
            self.libs(q, sh, target, b, 4)
            cd = "/home/ci/.cache/ccache"
            self.opens(q, sh, target, b, f"{cd}/ccache.conf")
            self.ev(q, sh, f'newfstatat(AT_FDCWD, "{cd}/{src[0]}/{src[1]}", {{st_mode=S_IFDIR|0755, st_size=4096, ...}}, 0) = 0')
            for d in deps:                          # direct mode: ccache hashes the source and every header itself
                self.opens(q, sh, target, b, d, "src")
            self.opens(q, sh, target, b, f"{cd}/{src[0]}/{src[1]}/{src}e81c0f2a7b9d4M", mode="read" if hit else "read",
                       result=4 if hit else "-1 ENOENT (No such file or directory)")
            if hit:
                self.opens(q, sh, target, b, f"{cd}/{src[0]}/{src[1]}/{src}5c3a91fe02d7R")
                self.opens(q, sh, target, b, f"{target}", "write")
                self.opens(q, sh, target, b, f"{target}.d", "write")
                q.append((30, sh, ("EXIT", 0), None))
                return target, q, deps
            ch, call = self.spawn(q, sh, target)
            q.append((30, sh, ("CALL", call, ch), None))
            wpid = ch
        else:
            wpid = sh
        # the vendor wrapper (a POSIX sh script) reads its per-runner defaults, then execs the real gcc driver
        self.exec_(q, wpid, target, b, vcc, [vcc] + cmd.split()[(2 if self.ccache is not None else 1):])
        self.libs(q, wpid, target, b, 1)
        self.opens(q, wpid, target, b, vcc, "src")                       # the shell reads the script
        if self.config_exists:
            self.opens(q, wpid, target, b, cfg_r)
        else:
            self.opens(q, wpid, target, b, cfg_r, result="-1 ENOENT (No such file or directory)")
        self.exec_(q, wpid, target, b, cc, [cc, "-DSDK_BOARD=rev_c", inc_a, f"-I{b}/generated", "-O2", "-g", "-MD", "-MT",
                                            target, "-MF", f"{target}.d", "-o", target, "-c", srcp])
        self.libs(q, wpid, target, b, 1)
        self.ev(q, wpid, f'access("{TC_REAL}/libexec/gcc/{TRIPLE}/12.2.0/cc1", X_OK) = 0')
        c1, call = self.spawn(q, wpid, target)
        q.append((35, wpid, ("CALL", call, c1), None))
        tmp_s = f"{self.tmp}/cc{''.join(self.rng.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789') for _ in range(6))}.s"
        self.exec_(q, c1, target, b, f"{TC_REAL}/libexec/gcc/{TRIPLE}/12.2.0/cc1",
                   ["cc1", "-quiet", inc_a, "-MD", f"{target}.d", srcp, "-o", tmp_s])
        self.libs(q, c1, target, b, 7)
        self.opens(q, c1, target, b, srcp, "src")
        for h in self.inc[src]:
            if h.startswith("sdk/"):
                inc_dir = inc_a[2:]
                hp = f"{inc_dir}/{h}"
                if self.alias and self.rng.random() < 0.5:
                    hp = f"{inc_dir}/sdk/../{h}"
                self.opens(q, c1, target, b, f"{b}/generated/{h}", result="-1 ENOENT (No such file or directory)", flags="O_RDONLY|O_NOCTTY")
                self.opens(q, c1, target, b, hp, "src")
            else:
                for probe in (f"{r}/include/{h}", f"{b}/generated/{h}", f"{TC_REAL}/lib/gcc/{TRIPLE}/12.2.0/include/{h}"):
                    self.opens(q, c1, target, b, probe, result="-1 ENOENT (No such file or directory)", flags="O_RDONLY|O_NOCTTY")
                self.opens(q, c1, target, b, f"{SYSROOT}/usr/include/{h}", "src")
        self.opens(q, c1, target, b, f"{target}.d", "write")
        self.opens(q, c1, target, b, tmp_s, "write")
        q.append((60, c1, ("EXIT", 0), None))
        q.append((20, wpid, ("RESUME", c1), None))
        as_, call = self.spawn(q, wpid, target)
        q.append((25, wpid, ("CALL", call, as_), None))
        self.exec_(q, as_, target, b, f"{TC_REAL}/{TRIPLE}/bin/as", ["as", "--64", "-o", target, tmp_s])
        self.libs(q, as_, target, b, 3)
        self.opens(q, as_, target, b, tmp_s)                       # reads what cc1 wrote: internal, not an input
        self.opens(q, as_, target, b, target, "write")
        q.append((40, as_, ("EXIT", 0), None))
        q.append((20, wpid, ("RESUME", as_), None))
        self.ev(q, wpid, f'unlink("{tmp_s}") = 0')
        q.append((15, wpid, ("EXIT", 0), None))
        if wpid != sh:
            q.append((15, sh, ("RESUME", wpid), None))
            q.append((15, sh, ("EXIT", 0), None))
        return target, q, deps

    def link_edge(self, objs, ninja_pid):
        target = self.link_name
        b, r = self.bdir, self.root
        cc = f"{self.cdir}/{TRIPLE}-gcc"
        cmd = f"{cc} -O2 -g -T{r}/ld/sensor.ld " + " ".join(objs) + " -o sensord -lm"
        self.commands[target] = cmd
        q = []
        sh, call = self.spawn(q, ninja_pid, target, "clone3")
        q.append((40, ninja_pid, ("CALL", call, sh), None))
        self.exec_(q, sh, target, b, "/bin/sh", ["/bin/sh", "-c", cmd])
        self.libs(q, sh, target, b, 1)
        self.exec_(q, sh, target, b, cc, cmd.split())
        self.libs(q, sh, target, b, 1)
        ld, call = self.spawn(q, sh, target)
        q.append((35, sh, ("CALL", call, ld), None))
        self.exec_(q, ld, target, b, f"{TC_REAL}/{TRIPLE}/bin/ld", ["ld", "-T", f"{r}/ld/sensor.ld", "-o", "sensord"] + objs)
        self.libs(q, ld, target, b, 3)
        for o in objs:
            self.opens(q, ld, target, b, o)
        self.opens(q, ld, target, b, f"{r}/ld/sensor.ld")
        self.opens(q, ld, target, b, f"{r}/ld/memory_override.ld")           # INCLUDE inside sensor.ld: undeclared
        for lib in ("crt1.o", "crti.o", "libm.a", "libc.a", "crtn.o"):
            self.opens(q, ld, target, b, f"{SYSROOT}/usr/lib/{lib}")
        self.opens(q, ld, target, b, "sensord", "write")
        q.append((50, ld, ("EXIT", 0), None))
        q.append((20, sh, ("RESUME", ld), None))
        q.append((15, sh, ("EXIT", 0), None))
        return target, q, objs + [f"{r}/ld/sensor.ld"]

    # ---------------------------------------------------------------- whole build
    def run(self, truncate=None):
        sim = self.sim
        ninja = sim.newpid()
        sim.procs[ninja] = {"parent": None, "argv0": "ninja", "target": None, "exited": True}
        head = []
        self.exec_(head, ninja, None, self.bdir, "/usr/bin/ninja", ["ninja"])
        self.libs(head, ninja, None, self.bdir, 1)
        self.opens(head, ninja, None, self.bdir, "build.ninja")
        self.opens(head, ninja, None, self.bdir, ".ninja_deps")
        self.opens(head, ninja, None, self.bdir, ".ninja_log")
        edges = []
        for src in self.sources:
            edges.append(self.compile_edge(src, ninja))
        objs = [t for t, _, _ in edges]
        if self.link:
            edges.append(self.link_edge(objs, ninja))
        for t, _, deps in edges:
            self.declared[t] = deps
        # schedule: head, then edges in waves of `jobs`, interleaving events of concurrent edges
        t = sim.t
        for dt_, pid, text, _ in head:
            t += dt_
            sim.add(t, pid, text)
        pending = list(edges[:-1]) if self.link else list(edges)
        tail = [edges[-1]] if self.link else []
        waves = [pending[i:i + self.jobs] for i in range(0, len(pending), self.jobs)] + ([tail] if tail else [])
        for wave in waves:
            qs = [list(q) for _, q, _ in wave]
            for qq in qs:                                 # ninja's clone3 blocks until the child has exec'd
                for _ in range(2):
                    dt_, pid, text, _ = qq.pop(0)
                    t += dt_
                    sim.add(t, pid, text)
            while any(qs):
                i = self.rng.randrange(len(qs))
                if not qs[i]:
                    continue
                n = self.rng.randint(1, 4)
                for _ in range(n):
                    if not qs[i]:
                        break
                    dt_, pid, text, _ = qs[i].pop(0)
                    t += dt_
                    sim.add(t, pid, text)
            t += 300
            for _, q, _ in wave:
                shpid = next(e[2][2] for e in q if isinstance(e[2], tuple) and e[2][0] == "CALL" and e[1] == ninja)
                t += 7
                sim.add(t, ninja, f"wait4(-1, [{{WIFEXITED(s) && WEXITSTATUS(s) == 0}}], 0, NULL) = \x00{shpid}\x00")
        sim.add(t + 500, ninja, ("EXIT", 0))
        return self.render(truncate)

    def render(self, truncate=None):
        """turn events into strace lines; calls that block while another pid prints become unfinished/resumed."""
        sim = self.sim
        evs = sorted(sim.ev, key=lambda e: (e[0], e[1]))
        out = []
        pending = {}                 # child pid -> (parent pid, call name) until the child's execve
        waiting = []
        last_pid = None
        for k, (t, _, pid, text, _) in enumerate(evs):
            ts = f"{pid} {fmt_t(t)} "
            if isinstance(text, tuple):
                kind = text[0]
                if kind == "CALL":
                    call, child = text[1], text[2]
                    out.append(ts + f"{call} <unfinished ...>")
                    pending[child] = (pid, call.split("(")[0])
                elif kind == "RESUME":
                    child = text[1]
                    out.append(ts + f"wait4(\x00{child}\x00, [{{WIFEXITED(s) && WEXITSTATUS(s) == 0}}], 0, NULL) = \x00{child}\x00")
                elif kind == "EXIT":
                    out.append(ts + f"+++ exited with {text[1]} +++")
                last_pid = pid
                continue
            # occasional split of an ordinary call when the next line is another pid's
            nxt = evs[k + 1] if k + 1 < len(evs) else None
            if nxt and nxt[2] != pid and text.startswith("openat(") and " = " in text and self.rng.random() < 0.12:
                call, res = text.rsplit(") = ", 1)
                out.append(ts + call + " <unfinished ...>")
                waiting.append((pid, f"<... openat resumed>) = {res}"))
                last_pid = pid
                continue
            out.append(ts + text)
            if text.startswith("execve(") and pid in pending:      # vfork/clone3(CLONE_VFORK) parent resumes now
                par, name = pending.pop(pid)
                out.append(f"{par} {fmt_t(t + 1)} <... {name} resumed>) = \x00{pid}\x00")
            for wp, wtext in list(waiting):
                if wp != pid:
                    out.append(f"{wp} {fmt_t(t + 1)} {wtext}")
                    waiting.remove((wp, wtext))
            last_pid = pid
        for wp, wtext in waiting:
            out.append(f"{wp} {fmt_t(evs[-1][0] + 2)} {wtext}")
        # clone3/vfork children resumed in the parent before the child's first line? strace prints the child's lines
        # under its own pid as soon as it runs; our order already has that.
        # pids in order of appearance, as the kernel would have handed them out
        order = {}
        for ln in out:
            pid = int(ln.split(" ", 1)[0])
            if pid not in order:
                order[pid] = None
        base = min(order)
        pmap = {}
        nxt = base
        for pid in order:
            pmap[pid] = nxt
            nxt += 1 + (self.rng.random() < 0.3)
        self.pmap = pmap
        out = [str(pmap[int(ln.split(" ", 1)[0])]) + " " + ln.split(" ", 1)[1] for ln in out]
        text = "\n".join(out) + "\n"
        text = re.sub("\x00(\\d+)\x00", lambda m: str(pmap[int(m.group(1))]), text)
        if truncate:
            cut = int(len(text) * truncate)
            text = text[:cut]
        return text


def undeclared(b, extra_skip=()):
    """truth: per target, real paths read that are not declared, not system/toolchain/cache, not written earlier by
    the same target (internal temp files)."""
    res = {}
    written = {}
    for t, p in b.sim.writes:
        written.setdefault(t, set()).add(p)
    decl = {t: {b.real(norm(b.bdir, d)) for d in ds} for t, ds in b.declared.items()}
    for r in b.sim.reads:
        t = r["target"]
        if t is None:
            continue
        p = r["real"]
        if classify(p) is not None or p in decl.get(t, ()) or p in written.get(t, ()):
            continue
        if any(p.startswith(s) for s in extra_skip):
            continue
        res.setdefault(t, set()).add(p)
    return res


def classify(p):
    for pre, cls in (("/home/ci/.cache/ccache/", "cache"), (TC_REAL + "/", "toolchain"), ("/bin/", "system"), ("/usr/bin/", "system"),
                     ("/lib/", "system"), ("/usr/lib/", "system"), ("/lib64/", "system"), ("/etc/ld.so.cache", "system"),
                     ("/proc/", "system"), ("/sys/", "system"), ("/dev/", "system")):
        if p.startswith(pre) or p == pre.rstrip("/"):
            return cls
    return None


def write_csv(path, header, rows):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def write_build_files(d, b, name):
    d.mkdir(parents=True, exist_ok=True)
    with open(d / f"{name}.ninja_commands.txt", "w") as fh:
        for t in sorted(b.commands):
            fh.write(b.commands[t] + "\n")
    lines = ["# excerpt of build.ninja (CMake 3.30 Ninja generator)", ""]
    for t in sorted(b.declared):
        if t == b.link_name:
            objs = [x for x in b.declared[t] if x.endswith(".o")]
            lines += [f"build sensord: C_EXECUTABLE_LINKER__sensord_Release {' '.join(objs)} | {b.root}/ld/sensor.ld",
                      "  LINK_FLAGS = -T" + b.root + "/ld/sensor.ld", ""]
        else:
            src = b.declared[t][0]
            lines += [f"build {t}: C_COMPILER__sensord_unscanned_Release {src} || cmake_object_order_depends_target_sensord",
                      f"  DEP_FILE = {t}.d", "  FLAGS = -O2 -g", ""]
    (d / f"{name}.build.ninja").write_text("\n".join(lines))
    dep = d / f"{name}.depfiles"
    dep.mkdir(exist_ok=True)
    for t, ds in sorted(b.declared.items()):
        if t == b.link_name:
            continue
        forms = ds
        if b.alias:                                   # depfile written by gcc: relative where the command was
            forms = [x.replace(b.root + "/", "../") if i and random.Random(t + x).random() < 0.5 else x for i, x in enumerate(ds)]
        (dep / (t.split("/")[-1] + ".d")).write_text(f"{t}: " + " \\\n ".join(forms) + "\n")
    log = ["# ninja log v6"]
    st = 0
    for t in sorted(b.declared):
        dur = random.Random(t).randint(80, 900)
        log.append(f"{st}\t{st + dur}\t0\t{t}\t{random.Random(t + 'h').getrandbits(64):016x}")
        st += random.Random(t + "s").randint(10, 200)
    (d / f"{name}.ninja_log").write_text("\n".join(log) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=3091)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    ap.add_argument("--big", action="store_true")
    a = ap.parse_args()
    S = Path(a.out) / "traces"
    TR = Path(a.truth)
    CI = Path(a.check_inputs)
    for d in (S, TR, CI):
        d.mkdir(parents=True, exist_ok=True)
    T = {}

    def emit(b, name, folder=S, truncate=None, files=True):
        txt = b.run(truncate)
        (folder / f"{name}.strace").write_text(txt)
        if files:
            write_build_files(folder / f"{name}_build", b, name)
        return txt

    # s1: one object (Aditi ran: strace -f -tt -e trace=%file,%process -o adc_o.strace ninja CMakeFiles/sensord.dir/src/adc.c.o)
    b1 = Build(random.Random(a.seed + 1), sources=["adc"], jobs=1, link=False)
    emit(b1, "adc_o", files=False)
    opens = []
    for line in (S / "adc_o.strace").read_text().splitlines():
        pid, _, rest = line.split(" ", 2)
        if rest.startswith("openat(") and "unfinished" not in rest:
            path = rest.split('"')[1]
            flags = rest.split('", ')[1].split(")")[0].split(", 0666")[0]
            res = rest.rsplit(" = ", 1)[1]
            opens.append([int(pid), "openat", path, flags, res.split(" ")[1] if res[0] == "-" else res])
    # resumed ones
    lines = (S / "adc_o.strace").read_text().splitlines()
    pend = {}
    for line in lines:
        pid, _, rest = line.split(" ", 2)
        if rest.startswith("openat(") and rest.endswith("<unfinished ...>"):
            pend[pid] = rest
        elif rest.startswith("<... openat resumed>"):
            call = pend.pop(pid)
            path = call.split('"')[1]
            flags = call.split('", ')[1].replace(" <unfinished ...>", "").split(", 0666")[0]
            res = rest.rsplit(" = ", 1)[1]
            opens.append([int(pid), "openat", path, flags, res.split(" ")[1] if res[0] == "-" else res])
    write_csv(TR / "adc_o_opens.csv", ["pid", "syscall", "path", "flags", "result"], sorted(opens, key=lambda r: (r[0], r[2], r[3])))
    T["s1"] = {"opens": len(opens), "pids": sorted({o[0] for o in opens})}

    # s2/s3: small ninja build, 5 objects + link, -j2
    b2 = Build(random.Random(a.seed + 2), n_src=5, jobs=2)
    emit(b2, "build_small")
    reads = sorted({(r["target"], r["real"]) for r in b2.sim.reads if r["target"]})
    write_csv(TR / "build_small_reads.csv", ["target", "path"], reads)
    und = undeclared(b2)
    write_csv(TR / "build_small_undeclared.csv", ["target", "path"], sorted((t, p) for t, ps in und.items() for p in ps))
    T["s3"] = {t: sorted(ps) for t, ps in und.items()}

    # s4: another configuration with mixed path spellings (relative, absolute, ./, sdk/../)
    b4 = Build(random.Random(a.seed + 4), sources=SOURCES[5:11], jobs=3, alias=True)
    emit(b4, "build_relpaths")
    und4 = undeclared(b4)
    write_csv(TR / "build_relpaths_undeclared.csv", ["target", "path"], sorted((t, p) for t, ps in und4.items() for p in ps))

    # s5: compiler via the symlinked toolchain dir, config dir is a symlink too
    links = {"/work/sdk/toolchain": TC_REAL, CONFIG_LINK: CONFIG_REAL}
    b5 = Build(random.Random(a.seed + 5), sources=SOURCES[11:16], jobs=2, compiler_dir="/work/sdk/toolchain/bin", symlinks=links)
    emit(b5, "build_symlinked")
    (S / "runner_symlinks.txt").write_text(
        "# find /work /home/ci /opt -maxdepth 4 -type l -printf '%p\\t%l\\n'  (runner gl-sdk-03, 2026-11-28)\n"
        f"/work/sdk/toolchain\t{TC_REAL}\n{CONFIG_LINK}\t{CONFIG_REAL}\n"
        f"{TC_REAL}/bin/{TRIPLE}-cc\t{TRIPLE}-gcc\n")
    und5 = undeclared(b5)
    write_csv(TR / "build_symlinked_undeclared.csv", ["target", "path"], sorted((t, p) for t, ps in und5.items() for p in ps))

    # s6: ccache in front (3 hits, 2 misses): ccache's own reads of the source and headers are still inputs
    hits = {"adc", "crc", "i2c"}
    b6 = Build(random.Random(a.seed + 6), sources=["adc", "board", "crc", "i2c", "log"], jobs=2, ccache_hits=hits)
    emit(b6, "build_ccache")
    und6 = undeclared(b6)
    write_csv(TR / "build_ccache_undeclared.csv", ["target", "path"], sorted((t, p) for t, ps in und6.items() for p in ps))
    cache = {}
    for r in b6.sim.reads:
        if r["target"] and classify(r["real"]) == "cache":
            cache[r["target"]] = cache.get(r["target"], 0) + 1
    write_csv(TR / "build_ccache_cache_reads.csv", ["target", "cache_reads"], sorted(cache.items()))

    # s7: the same build on two runners: different workspace roots and TMPDIR; on runner A the defaults file is absent
    bA = Build(random.Random(a.seed + 7), root="/builds/sdk-7f3a", tmp="/tmp/runner-a", sources=SOURCES[:6], jobs=2,
               config_exists=False)
    bB = Build(random.Random(a.seed + 8), root="/builds/sdk-91c2", tmp="/tmp/ci-b", sources=SOURCES[:6], jobs=3)
    emit(bA, "runnerA_build", files=True)
    emit(bB, "runnerB_build", files=True)

    def normset(b):
        out = set()
        uw = undeclared(b)
        for t, ps in uw.items():
            for p in ps:
                out.add((t, p.replace(b.root, "$ROOT")))
        return out
    sa, sb = normset(bA), normset(bB)
    rows = [(t, p, "B") for t, p in sorted(sb - sa)] + [(t, p, "A") for t, p in sorted(sa - sb)]
    write_csv(TR / "runner_diff.csv", ["target", "path", "only_in"], sorted(rows))

    # s8: CI killed strace: cut at 70 % of the bytes (mid-line)
    b8 = Build(random.Random(a.seed + 9), sources=SOURCES[:8], jobs=2)
    full = b8.run()
    inv = {v: k for k, v in b8.pmap.items()}
    frac = 0.70
    while True:                                       # cut mid-line, inside a wave (two targets running)
        cut = full[: int(len(full) * frac)]
        seen_exit, seen = set(), {}
        for line in cut.splitlines():
            parts = line.split(" ", 2)
            if len(parts) < 3 or not parts[0].isdigit():
                continue
            pid = inv[int(parts[0])]
            seen[pid] = True
            if parts[2].startswith("+++ exited"):
                seen_exit.add(pid)
        partial = sorted({b8.sim.procs[p]["target"] for p in seen if p not in seen_exit and b8.sim.procs.get(p, {}).get("target")})
        if len(partial) == 2 and not cut.endswith("\n"):
            break
        frac += 0.003
    (S / "build_truncated.strace").write_text(cut)
    write_build_files(S / "build_truncated_build", b8, "build_truncated")
    complete = sorted(t for t in b8.declared if t not in partial and any(
        b8.sim.procs[p]["target"] == t for p in seen_exit if p in b8.sim.procs))
    T["s8"] = {"partial": partial, "complete": complete,
               "not_started": sorted(t for t in b8.declared if t not in partial and t not in complete)}

    # s10: the chain for the defaults read in one target of build_small
    tgt = "CMakeFiles/sensord.dir/src/crc.c.o"
    rd = next(r for r in b2.sim.reads if r["target"] == tgt and r["real"].endswith("defaults.ini"))
    chain, p = [], rd["pid"]
    while p is not None:
        chain.append({"pid": b2.pmap[p], "images": b2.sim.procs[p].get("images", ["ninja"])})
        p = b2.sim.procs[p]["parent"]
    T["s10"] = {"target": tgt, "path": rd["real"], "chain_from_ninja": list(reversed(chain)), "command": b2.commands[tgt],
                "read_by_image": f"{TC_REAL}/bin/vcc"}

    # hidden: a -j4 build of other sources with heavier interleaving (s2/s3 checks)
    bh = Build(random.Random(a.seed + 11), sources=SOURCES[16:22], jobs=4)
    emit(bh, "hidden_j4", folder=CI)
    undh = undeclared(bh)
    write_csv(TR / "hidden_j4_undeclared.csv", ["target", "path"], sorted((t, p) for t, ps in undh.items() for p in ps))

    # s9: big trace at staging: the whole SDK (24 sources x 50 variants = 1,200 objects + links), ~250 MB
    if a.big:
        big = S / "big"
        big.mkdir(exist_ok=True)
        with open(big / "sdk_full.strace", "w") as fh, open(big / "sdk_full.ninja_commands.txt", "w") as cf:
            undb = {}
            for v in range(NBIG):
                srcs = [f"{s}_{v:02d}" for s in SOURCES]
                t0 = 10 * 3600 + v * 9
                bb = Build(random.Random(a.seed * 100 + v), sources=srcs, jobs=4, link_name=f"sensord_v{v:03d}",
                           start=f"{t0 // 3600:02d}:{t0 // 60 % 60:02d}:{t0 % 60:02d}.000000")
                bb.sim.pid = 100000 + v * 3000
                fh.write(bb.run())
                for t in sorted(bb.commands):
                    cf.write(bb.commands[t] + "\n")
                for t, ps in undeclared(bb).items():
                    undb[t] = sorted(ps)
        T["s9"] = {"targets": len(undb)}
    # the queried targets' reads are known without --big (same seeds)
    q = ["CMakeFiles/sensord.dir/src/adc_00.c.o", "CMakeFiles/sensord.dir/src/watchdog_317.c.o", "sensord_v639"]
    rows = set()
    for v in (0, 317, 639):
        srcs = [f"{s}_{v:02d}" for s in SOURCES]
        t0 = 10 * 3600 + v * 9
        bb = Build(random.Random(a.seed * 100 + v), sources=srcs, jobs=4, link_name=f"sensord_v{v:03d}",
                   start=f"{t0 // 3600:02d}:{t0 // 60 % 60:02d}:{t0 % 60:02d}.000000")
        bb.sim.pid = 100000 + v * 3000
        bb.run()
        rows |= {(r["target"], r["real"]) for r in bb.sim.reads if r["target"] in q}
    write_csv(TR / "big_reads_sample.csv", ["target", "path"], sorted(rows))
    T["s9_queried"] = q

    (S / "README_leakcheck.txt").write_text(
        "How the traces were taken and what counts (Aditi)\n\n"
        "strace 6.8: strace -f -tt -e trace=%file,%process -o <name>.strace ninja   (from the build dir)\n"
        "Every <name>_build/ folder has what ninja knew: <name>.build.ninja (excerpt), <name>.ninja_commands.txt\n"
        "(ninja -t commands), <name>.ninja_log and the depfiles gcc wrote (-MD).\n\n"
        "A READ is a successful open/openat for reading (not O_WRONLY/O_RDWR+O_CREAT, not O_DIRECTORY) or a successful\n"
        "execve (the binary is read). Failed opens (ENOENT) are probes, not reads.\n"
        "A target owns every process ninja spawned for it, and their children. Relative paths resolve against the\n"
        "process's cwd (inherited from the parent, changed by chdir).\n"
        "DECLARED for a target: its explicit and implicit inputs in build.ninja plus everything in its depfile.\n"
        "Not inputs: anything under /bin /usr/bin /lib /lib64 /usr/lib /proc /sys /dev, /etc/ld.so.cache (system),\n"
        f"anything under {TC_REAL} (the pinned toolchain), and files the same target wrote before reading them\n"
        "(cc1's .s in TMPDIR read back by as).\n"
        "UNDECLARED = read, real path not declared and not in those classes. Report real paths (resolve symlinks with\n"
        "the runner's symlink list when there is one).\n", encoding="utf-8")
    (TR / "checks.json").write_text(json.dumps(T, indent=1, sort_keys=True))
    print("ok")


if __name__ == "__main__":
    main()
