"""Tiny parametric 'post-processor' used by the sample generators: writes blocks the way the shop's posts do
(Fusion 360 Haas / Fanuc posts with N numbers in steps of 5, Sinumerik with N steps of 10, old library files
without N numbers). Deterministic, stdlib only."""
import math


def fmt(v, dec=4, force_dot=True):
    s = ("%." + str(dec) + "f") % v
    if "." in s:
        s = s.rstrip("0")
    if s in ("-0.", "-0"):
        s = "0."
    if s.startswith("-0.") and float(s) == 0:
        s = "0."
    return s


class Post:
    def __init__(self, units="inch", seq=True, start=10, inc=5, sin=False):
        self.lines = []
        self.n = start
        self.inc = inc
        self.seq = seq
        self.units = units
        self.dec = 4 if units == "inch" else 3
        self.sin = sin

    def raw(self, s):
        self.lines.append(s)

    def c(self, s):
        self.lines.append(("; " + s) if self.sin else "(" + s + ")")

    def b(self, s):
        if self.seq:
            self.lines.append("N%d %s" % (self.n, s))
            self.n += self.inc
        else:
            self.lines.append(s)

    def f(self, v):
        return fmt(v, self.dec)

    def xy(self, x=None, y=None, z=None, extra=""):
        parts = []
        if x is not None:
            parts.append("X" + self.f(x))
        if y is not None:
            parts.append("Y" + self.f(y))
        if z is not None:
            parts.append("Z" + self.f(z))
        return " ".join(parts) + ((" " + extra) if extra else "")

    def text(self, crlf=False):
        nl = "\r\n" if crlf else "\n"
        return nl.join(self.lines) + nl


def circle_pts(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
