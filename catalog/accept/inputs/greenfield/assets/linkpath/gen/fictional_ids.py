"""Replace the real identifiers left in the stripped FCC ULS cut with fictional ones (pure functions, no table).

Personal fields are already blanked by uls_strip.py; this pass removes the remaining real handles, so no record
can be looked up in the live ULS:
  call signs (field 5 of every record, EN field 8 = entity name, PA field 17 = receiver call sign),
  unique system identifiers (field 2) and ULS file numbers (field 3).
Call signs keep the ULS shapes but move into blocks the FCC has not issued:
  W + N/P/Q/R/S + 2 letters + 3 digits (sequential microwave signs)  ->  W + U/V/W/X/Y + 2 letters + 3 digits
      (the block letter keeps its age order: WN->WU ... WS->WY; the tail is permuted)
  K/W + 2 letters + 3 digits (old W-signs)  ->  same first letter + Z + letter + 3 digits
  K/W + 2 letters + 2 digits (old K-signs)  ->  same first letter + Z + letter + 2 digits
Numbers keep their digit count. Sequential signs and numbers use affine permutations
(bijective); the few old signs use a salted hash that is collision-free on this cut. Joins between record types still work and
the same input always gives the same output (the weekly cut, the dailies and the QA-made daily agree).
"""
import hashlib
import re

A = 104729          # prime, coprime to every space size below
B = 31337
OLD_SALT = "linkpath-0-"
BLOCK = {"N": "U", "P": "V", "Q": "W", "R": "X", "S": "Y"}
L = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SEQ = re.compile(r"^W([NPQRS])([A-Z]{2})(\d{3})$")
OLD3 = re.compile(r"^([KW])([A-Z]{2})(\d{3})$")
OLD2 = re.compile(r"^([KW])([A-Z]{2})(\d{2})$")
CALLSIGN = re.compile(r"^(W[A-Z]{3}\d{3}|[KW][A-Z]{2}\d{2,3})$")
TOKEN = re.compile(r"(?<![A-Z0-9])(W[NPQRS][A-Z]{2}\d{3}|[KW][A-Z]{2}\d{2,3})(?![A-Z0-9])")


def _perm(i, n):
    return (A * i + B) % n


def callsign(cs):
    m = SEQ.match(cs)
    if m:
        i = (L.index(m.group(2)[0]) * 26 + L.index(m.group(2)[1])) * 1000 + int(m.group(3))
        j = _perm(i, 676000)
        return "W" + BLOCK[m.group(1)] + L[j // 26000] + L[(j // 1000) % 26] + "%03d" % (j % 1000)
    for rx, nd in ((OLD3, 3), (OLD2, 2)):
        m = rx.match(cs)
        if m:
            space = 10 ** nd   # old signs shrink into a smaller block: a salted hash, checked collision-free on the cut
            j = int(hashlib.sha256((OLD_SALT + cs).encode()).hexdigest(), 16) % (26 * space)
            return m.group(1) + "Z" + L[j // space] + ("%0*d" % (nd, j % space))
    return cs


def in_text(s):
    """every call-sign token inside a free-text field"""
    return TOKEN.sub(lambda m: callsign(m.group(1)), s)


def number(s, keep_width=False):
    """USI (no leading zeros, digit count kept) or ULS file number (fixed width with zeros)."""
    if not s.isdigit():
        return s
    d = len(s)
    if keep_width:
        return "%0*d" % (d, _perm(int(s), 10 ** d))
    lo = 10 ** (d - 1) if d > 1 else 0
    return str(lo + _perm(int(s) - lo, 10 ** d - lo))


def record(r):
    """r = one ULS record split on '|' (any of HD EN LO AN FR PA EM); returns a new list."""
    r = list(r)
    if len(r) > 1:
        r[1] = number(r[1])
    if len(r) > 2 and r[2]:
        r[2] = number(r[2], keep_width=True)
    if len(r) > 4:
        r[4] = callsign(r[4])
    if r[0] == "EN" and len(r) > 7:
        r[7] = in_text(r[7])
    if r[0] == "PA" and len(r) > 16:
        r[16] = in_text(r[16])       # receiver call sign, sometimes typed with stray characters
    return r
