"""Reference rules for the voicebank card (hand-written 2026-12-14, next50, w3): consent and licence per clip, splits,
lineage, fingerprint matching, duplicate groups, payouts, transcript normalisation. build_all.py computes truth with
these functions from the very files it writes."""
import csv, hashlib, struct, unicodedata
from datetime import datetime

RATE = {"twi": 3, "ga": 4, "ewe": 4, "dagbani": 5}      # pesewas per second of accepted audio
PER_CLIP = 20                                         # pesewas per accepted clip
SPLIT_SALT = "voicebank-v1"


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def wav_frames(path):
    b = open(path, "rb").read()
    if len(b) < 44 or b[:4] != b"RIFF":
        return None, None
    rate = struct.unpack_from("<I", b, 24)[0]
    claimed = struct.unpack_from("<I", b, 40)[0]
    actual = len(b) - 44
    return rate, min(claimed, actual) // 2


def load_consent(path):
    reg = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        reg.setdefault(r["contributor"], []).append(r)
    return reg


def consent_for(reg, contributor, recorded_at):
    """-> (form row or None, reason or None). Latest version signed at or before the recording applies."""
    rows = reg.get(contributor)
    if not rows:
        return None, "no_consent"
    t = ts(recorded_at)
    ok = [r for r in rows if ts(r["signed_at"]) <= t]
    if not ok:
        return None, "consent_after_recording"
    r = max(ok, key=lambda r: (int(r["version"]), r["signed_at"]))
    if r["withdrawn_at"] and ts(r["withdrawn_at"]) <= t:
        return None, "consent_withdrawn"
    return r, None


def norm_text(s, app_version):
    if app_version_lt(app_version, "2.4"):
        s = s.replace("3", "ɛ").replace(")", "ɔ")
    return unicodedata.normalize("NFC", s)


def app_version_lt(a, b):
    return tuple(int(x) for x in a.split(".")) < tuple(int(x) for x in b.split("."))


def split_of(contributor):
    b = int(hashlib.sha256(f"{SPLIT_SALT}:{contributor}".encode()).hexdigest()[:8], 16) % 100
    return "test" if b < 10 else ("dev" if b < 20 else "train")


def fp_match(a, b):
    """Duplicate rule: some offset o in [-16, 16] aligning a[i] with b[i+o] over at least 32 frames with
    5 * differing_bits <= 32 * overlap (bit error rate at most 0.2)."""
    for o in range(-16, 17):
        lo, hi = max(0, -o), min(len(a), len(b) - o)
        L = hi - lo
        if L < 32:
            continue
        d = 0
        for i in range(lo, hi):
            d += (a[i] ^ b[i + o]).bit_count()
        if 5 * d <= 32 * L:
            return True
    return False


def groups(ids, pairs, order_key):
    par = {i: i for i in ids}
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for a, b in pairs:
        par[f(a)] = f(b)
    g = {}
    for i in ids:
        g.setdefault(f(i), []).append(i)
    dup_of = {}
    for mem in g.values():
        if len(mem) > 1:
            first = min(mem, key=order_key)
            for m in mem:
                if m != first:
                    dup_of[m] = first
    return dup_of


def round_half_up(num, den):
    return (2 * num + den) // (2 * den)
