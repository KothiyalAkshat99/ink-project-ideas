#!/usr/bin/env python3
"""simbench - the line's offline test bench: a bench supply, a DMM and the fixture controller on pseudo-terminals.

Written by the test engineering team so station software can be developed away from the line. Python 3 stdlib only.

  python3 simbench.py --profile boards.csv --queue serials.txt [--dmm A|B] [--links DIR] [--log FILE] -- CMD ARGS...

Creates three pty pairs and symlinks their device paths as DIR/psu, DIR/dmm and DIR/fixture (default ./bench-links),
runs CMD with the links in place, answers the instruments until CMD exits, then removes the links and exits with
CMD's exit code. Every line each side sends is appended to --log if given.

Instruments (lines end in \\n; \\r is ignored):
  PSU      *IDN?  VOLT <v>  CURR <a>  OUTP ON|OFF  OUTP?  MEAS:VOLT?  MEAS:CURR?
  fixture  *IDN?  FIX:CLAMP  FIX:RELEASE  SN?  TP <n>  TP?
           FIX:CLAMP loads the next board from the queue file (one serial a line; a serial may repeat - the operator
           put the same board back in). SN? answers the board's serial from its EEPROM, NONE if nothing is clamped.
  DMM A    *IDN?  MEAS:VOLT:DC?  MEAS:RES?  CONF:VOLT:DC  CONF:RES  READ?  SYST:ERR?      reply format 5.001230
  DMM B    *IDN?  CONF:VOLT:DC  CONF:RES  READ?  SYST:ERR?   (no MEAS: queries: an error is queued, no reply)
           reply format +5.00123E+00
  An overload or open input reads 9.9E37 (A) / +9.90000E+37 (B).

Board profile (CSV): serial,product,tp,func,mode,values
  tp 0 with func curr is the supply current; other tps are routed by TP <n>; func volt or res.
  mode const  values = reading
  mode seq    values = r1;r2;...  (k-th measurement of this tp on this board reads r_k; the last repeats; counts
              persist while the bench runs, so a board put back in continues the sequence)
  mode settle values = final;tau    (volts: final * (1 - exp(-t/tau)), t = seconds since OUTP ON)
  mode drift  values = final;rate   (before 1 s: as settle with tau 0.2; after: final + rate * (t - 1), never settles)
"""
import math, os, pty, select, subprocess, sys, time, tty


def load_profile(path):
    prof = {}
    with open(path) as f:
        head = f.readline().strip().split(",")
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            row = dict(zip(head, line.strip().split(",")))
            prof.setdefault(row["serial"], {})[int(row["tp"])] = (row["func"], row["mode"],
                                                                  [float(v) for v in row["values"].split(";")])
    return prof


class Bench:
    def __init__(self, profile, queue, family, log):
        self.prof, self.queue, self.family, self.log = profile, queue, family, log
        self.board, self.tp, self.out_on, self.t_on, self.volt, self.curr = None, 0, False, 0.0, 0.0, 0.0
        self.count, self.conf, self.errors = {}, None, []

    def reading(self, func):
        if self.board is None or self.board not in self.prof:
            return 9.9e37
        tp = 0 if func == "curr" else self.tp
        spec = self.prof[self.board].get(tp)
        if spec is None or spec[0] != func or (func != "curr" and not self.out_on and func == "volt"):
            return 0.0 if func == "volt" else 9.9e37
        f, mode, vals = spec
        k = self.count.get((self.board, tp), 0)
        self.count[(self.board, tp)] = k + 1
        t = time.monotonic() - self.t_on
        if mode == "const":
            return vals[0]
        if mode == "seq":
            return vals[min(k, len(vals) - 1)]
        if mode == "settle":
            return vals[0] * (1 - math.exp(-t / vals[1]))
        if mode == "drift":
            if t < 1.0:
                return vals[0] * (1 - math.exp(-t / 0.2))
            return vals[0] + vals[1] * (t - 1.0)
        return 9.9e37

    def fmt(self, v):
        if self.family == "B":
            return f"{v:+.5E}"
        return "9.9E37" if v >= 9.9e37 else f"{v:.6f}"

    def psu(self, cmd):
        c = cmd.upper()
        if c == "*IDN?":
            return "BENCHCO,PSU-3303,PS0117,1.04"
        if c.startswith("VOLT "):
            self.volt = float(cmd.split()[1])
        elif c.startswith("CURR "):
            self.curr = float(cmd.split()[1])
        elif c in ("OUTP ON", "OUTP 1"):
            if not self.out_on:
                self.t_on = time.monotonic()
            self.out_on = True
        elif c in ("OUTP OFF", "OUTP 0"):
            self.out_on = False
        elif c == "OUTP?":
            return "1" if self.out_on else "0"
        elif c == "MEAS:VOLT?":
            return f"{self.volt if self.out_on else 0.0:.3f}"
        elif c == "MEAS:CURR?":
            return f"{self.reading('curr') if self.out_on else 0.0:.4f}"
        return None

    def fixture(self, cmd):
        c = cmd.upper()
        if c == "*IDN?":
            return "MLT-FIXCTL,F07,FX07,2.1"
        if c == "FIX:CLAMP":
            self.board = self.queue.pop(0) if self.queue else None
            self.tp = 0
            return "OK" if self.board else "EMPTY"
        if c == "FIX:RELEASE":
            self.board, self.out_on = None, False
            return "OK"
        if c == "SN?":
            return self.board or "NONE"
        if c.startswith("TP "):
            self.tp = int(cmd.split()[1])
            return None
        if c == "TP?":
            return str(self.tp)
        return None

    def dmm(self, cmd):
        c = cmd.upper()
        if c == "*IDN?":
            return "KEYSTONE,34461X,MY5500123,A.02" if self.family == "A" else "VOLTRIX,VX-6500,VX190044,3.10"
        if c == "SYST:ERR?":
            return self.errors.pop(0) if self.errors else '+0,"No error"'
        if c in ("CONF:VOLT:DC", "CONF:VOLT"):
            self.conf = "volt"
            return None
        if c in ("CONF:RES",):
            self.conf = "res"
            return None
        if c == "READ?":
            return self.fmt(self.reading(self.conf)) if self.conf else self.fmt(9.9e37)
        if c.startswith("MEAS:") and self.family == "A":
            return self.fmt(self.reading("volt" if "VOLT" in c else "res"))
        self.errors.append('-113,"Undefined header"')
        return None


def main(argv):
    if "--" not in argv:
        print(__doc__)
        return 2
    i = argv.index("--")
    opts, cmd = argv[:i], argv[i + 1:]
    o = {"--dmm": "A", "--links": "bench-links", "--log": None, "--profile": None, "--queue": None}
    for k, v in zip(opts[::2], opts[1::2]):
        o[k] = v
    queue = [s.strip() for s in open(o["--queue"]) if s.strip() and not s.startswith("#")] if o["--queue"] else []
    bench = Bench(load_profile(o["--profile"]), queue, o["--dmm"], open(o["--log"], "a") if o["--log"] else None)
    os.makedirs(o["--links"], exist_ok=True)
    masters = {}
    for name, handler in (("psu", bench.psu), ("dmm", bench.dmm), ("fixture", bench.fixture)):
        m, s = pty.openpty()
        tty.setraw(s)
        link = os.path.join(o["--links"], name)
        if os.path.lexists(link):
            os.unlink(link)
        os.symlink(os.ttyname(s), link)
        masters[m] = (name, handler, s, bytearray())
    child = subprocess.Popen(cmd)
    try:
        while child.poll() is None:
            r, _, _ = select.select(list(masters), [], [], 0.02)
            for m in r:
                name, handler, s, buf = masters[m]
                try:
                    buf += os.read(m, 4096)
                except OSError:
                    continue
                while b"\n" in buf:
                    line, _, rest = bytes(buf).partition(b"\n")
                    buf[:] = rest
                    cmdline = line.decode("ascii", "replace").strip()
                    if not cmdline:
                        continue
                    resp = handler(cmdline)
                    if bench.log:
                        bench.log.write(f"{name} > {cmdline}\n" + (f"{name} < {resp}\n" if resp is not None else ""))
                    if resp is not None:
                        os.write(m, (resp + "\n").encode())
    finally:
        for m, (name, h, s, b) in masters.items():
            try:
                os.unlink(os.path.join(o["--links"], name))
            except OSError:
                pass
    return child.wait()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
