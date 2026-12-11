#!/usr/bin/env python3
"""Generator for blindpanel (ranked-listening-panel-double-blind-tool): Nadia's panel/ folder + QA truth.

Stdlib only, deterministic (random.Random seeded). Usage, from the assets folder:
    python3 -I gen/panelgen.py --out samples --truth truth --check-inputs check_inputs
Writes the clips (24-bit stereo WAV, synthesised music-like material with candidate EQs), the panel config, the typed
listening sheets, the re-exported clip folder, and the truth the checks compare against:
  * blinded id = first 6 hex chars of HMAC-SHA256(panel_secret, whole file bytes)  (Nadia's s1 rule)
  * clips numbered by ascending blinded id; Williams rows: first row 0, 1, n-1, 2, n-2, ...; row i = first row + i
    (mod n); odd n: the n mirrored rows follow; listener k (1-based) gets row (k - 1 + seed) mod rows  (s2 rule)
  * integrated loudness per ITU-R BS.1770-4 with the K-weighting design pyloudnorm 0.1.1 uses (s6 truth)
"""
import argparse, csv, hashlib, hmac, io, json, math, random, struct
from pathlib import Path

FS = 48000
DUR = 4.0
PANEL_SECRET = "f3b1c07e5a9d4b2e8c61"
PANEL_SEED = 2027
TARGET = -23.0
HEADROOM_DBFS = -1.0
PASSPHRASE = "copper-kettle-41"

# ------------------------------------------------------------------------------------------------- DSP helpers
def biquad(x, b0, b1, b2, a0, a1, a2):
    b0, b1, b2, a1, a2 = b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0
    y = [0.0] * len(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, v in enumerate(x):
        o = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, v, y1, o
        y[i] = o
    return y


def shelf_coeffs(kind, fc, gain_db, q, fs=FS):
    A = 10 ** (gain_db / 40.0)
    w0 = 2 * math.pi * fc / fs
    c, s = math.cos(w0), math.sin(w0)
    al = s / (2 * q)
    sa = 2 * math.sqrt(A) * al
    if kind == "high_shelf":
        return (A * ((A + 1) + (A - 1) * c + sa), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sa),
                (A + 1) - (A - 1) * c + sa, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sa)
    if kind == "low_shelf":
        return (A * ((A + 1) - (A - 1) * c + sa), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - sa),
                (A + 1) + (A - 1) * c + sa, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - sa)
    if kind == "peak":
        return (1 + al * A, -2 * c, 1 - al * A, 1 + al / A, -2 * c, 1 - al / A)
    if kind == "high_pass":
        return ((1 + c) / 2, -(1 + c), (1 + c) / 2, 1 + al, -2 * c, 1 - al)
    if kind == "low_pass":
        return ((1 - c) / 2, 1 - c, (1 - c) / 2, 1 + al, -2 * c, 1 - al)
    raise ValueError(kind)


def loudness(chans, fs=FS):
    """Integrated loudness, BS.1770-4 gating, K-weighting as designed by pyloudnorm 0.1.1."""
    kw = []
    for x in chans:
        y = biquad(x, *shelf_coeffs("high_shelf", 1500.0, 4.0, 1 / math.sqrt(2), fs))
        y = biquad(y, *shelf_coeffs("high_pass", 38.0, 0.0, 0.5, fs))
        kw.append(y)
    n = len(chans[0])
    tg, step = 0.4, 0.25
    nblk = int(round((n - tg * fs) / (tg * step * fs))) + 1
    z = []
    for j in range(nblk):
        lo = int(tg * (j * step) * fs)
        hi = int(tg * (j * step + 1) * fs)
        z.append([sum(v * v for v in y[lo:hi]) / (tg * fs) for y in kw])
    lj = [-0.691 + 10 * math.log10(sum(zz)) if sum(zz) > 0 else -1e9 for zz in z]
    abs_g = [j for j in range(nblk) if lj[j] >= -70.0]
    zavg = [sum(z[j][c] for j in abs_g) / len(abs_g) for c in range(len(kw))]
    gamma_r = -0.691 + 10 * math.log10(sum(zavg)) - 10.0
    rel = [j for j in abs_g if lj[j] > gamma_r]
    zavg = [sum(z[j][c] for j in rel) / len(rel) for c in range(len(kw))]
    return -0.691 + 10 * math.log10(sum(zavg))


# ------------------------------------------------------------------------------------------------- material
def base_music(seed, dur=DUR, fs=FS, snare_peak=False):
    """Seeded music-like bed: bass line, chord pad, hi-hat noise, kick; stereo with a little width."""
    rng = random.Random(seed)
    n = int(dur * fs)
    L = [0.0] * n
    R = [0.0] * n
    bpm = 104
    beat = int(fs * 60 / bpm)
    roots = [55.0, 65.41, 49.0, 73.42]           # A1, C2, G1, D2
    for k in range(int(n / beat) + 1):
        f = roots[(k // 4) % 4]
        start = k * beat
        for i in range(start, min(n, start + beat)):
            t = (i - start) / fs
            env = math.exp(-t * 3.0)
            v = 0.22 * env * (math.sin(2 * math.pi * f * t) + 0.35 * math.sin(2 * math.pi * 2 * f * t))
            L[i] += v; R[i] += v
        # kick on every beat
        for i in range(start, min(n, start + int(0.12 * fs))):
            t = (i - start) / fs
            v = 0.35 * math.exp(-t * 28) * math.sin(2 * math.pi * (50 + 90 * math.exp(-t * 40)) * t)
            L[i] += v; R[i] += v
        # hi-hat noise on off-beats
        hs = start + beat // 2
        for i in range(hs, min(n, hs + int(0.05 * fs))):
            t = (i - hs) / fs
            e = 0.06 * math.exp(-t * 90)
            L[i] += e * (rng.random() * 2 - 1); R[i] += e * (rng.random() * 2 - 1)
        # snare transient on beats 2 and 4 (the hot one for clip C)
        if snare_peak and k % 2 == 1:
            for i in range(start, min(n, start + int(0.03 * fs))):
                t = (i - start) / fs
                e = 3.0 * math.exp(-t * 120)
                s = e * (rng.random() * 2 - 1)
                L[i] += s; R[i] += s * 0.9
    chord = [220.0, 277.18, 329.63, 440.0, 554.37]
    for i in range(n):
        t = i / fs
        pad = sum(math.sin(2 * math.pi * f * t + p) for f, p in zip(chord, (0, 1.1, 2.3, 0.4, 1.7))) * 0.035
        sw = 0.5 + 0.5 * math.sin(2 * math.pi * 0.25 * t)
        L[i] += pad * (0.8 + 0.4 * sw); R[i] += pad * (1.2 - 0.4 * sw)
    # 20 ms fades
    fl = int(0.02 * fs)
    for i in range(fl):
        g = i / fl
        L[i] *= g; R[i] *= g; L[n - 1 - i] *= g; R[n - 1 - i] *= g
    return [L, R]


def apply_eq(chans, eqs):
    out = []
    for x in chans:
        y = x
        for kind, fc, g, q in eqs:
            y = biquad(y, *shelf_coeffs(kind, fc, g, q))
        out.append(y)
    return out


def scale(chans, gain_db):
    g = 10 ** (gain_db / 20)
    return [[v * g for v in x] for x in chans]


def peak_db(chans, bits=24):
    full = 2 ** (bits - 1)
    m = max(max(abs(v) for v in x) for x in chans)
    q = round(m * full) / full
    return 20 * math.log10(q)


def wav_bytes(chans, fs=FS, bits=24, list_chunk=None):
    n = len(chans[0])
    nch = len(chans)
    full = 2 ** (bits - 1)
    body = bytearray()
    for i in range(n):
        for c in range(nch):
            v = int(round(chans[c][i] * full))
            v = max(-full, min(full - 1, v))
            if bits == 24:
                body += struct.pack("<i", v)[:3]
            else:
                body += struct.pack("<h", v)
    fmt = struct.pack("<HHIIHH", 1, nch, fs, fs * nch * bits // 8, nch * bits // 8, bits)
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt
    if list_chunk:
        info = b"INFO"
        for k, v in list_chunk:
            vb = v.encode("ascii") + b"\x00"
            if len(vb) % 2:
                vb += b"\x00"
            info += k + struct.pack("<I", len(vb)) + vb
        chunks += b"LIST" + struct.pack("<I", len(info)) + info
    chunks += b"data" + struct.pack("<I", len(body)) + bytes(body)
    return b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks


def read_back(b):
    """Decode our own 24-bit WAV bytes back to floats (so truth = what the file holds)."""
    nch = struct.unpack("<H", b[22:24])[0]
    bits = struct.unpack("<H", b[34:36])[0]
    i = b.index(b"data")
    size = struct.unpack("<I", b[i + 4:i + 8])[0]
    d = b[i + 8:i + 8 + size]
    w = bits // 8
    full = 2 ** (bits - 1)
    ch = [[] for _ in range(nch)]
    for k in range(0, len(d), w * nch):
        for c in range(nch):
            s = d[k + c * w:k + (c + 1) * w]
            v = int.from_bytes(s, "little", signed=True)
            ch[c].append(v / full)
    return ch


# ------------------------------------------------------------------------------------------------- panel design
def blind_id(b):
    return hmac.new(PANEL_SECRET.encode(), b, hashlib.sha256).hexdigest()[:6]


def williams(n):
    first = [0]
    lo, hi = 1, n - 1
    while len(first) < n:
        first.append(lo); lo += 1
        if len(first) < n:
            first.append(hi); hi -= 1
    rows = [[(v + i) % n for v in first] for i in range(n)]
    if n % 2:
        rows += [list(reversed(r)) for r in rows]
    return rows


def orders(ids, listeners, seed):
    """ids: blinded ids (any order); returns {listener_no: [ids in presentation order]}."""
    ids = sorted(ids)
    rows = williams(len(ids))
    return {k: [ids[v] for v in rows[(k - 1 + seed) % len(rows)]] for k in range(1, listeners + 1)}


def balance(rows_ids):
    n = len(next(iter(rows_ids.values())))
    pos, pair = {}, {}
    for r in rows_ids.values():
        for p, c in enumerate(r):
            pos[(c, p)] = pos.get((c, p), 0) + 1
        for a, b in zip(r, r[1:]):
            pair[(a, b)] = pair.get((a, b), 0) + 1
    return sorted(set(pos.values())), sorted(set(pair.values())), n


T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131}


def stats(vals):
    n = len(vals)
    m = sum(vals) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1)) if n > 1 else 0.0
    half = T975[n - 1] * sd / math.sqrt(n) if n > 1 else None
    z = 1.96 * sd / math.sqrt(n) if n > 1 else None
    return dict(n=n, mean=round(m, 2), sd=round(sd, 2), ci_low=round(m - half, 2), ci_high=round(m + half, 2),
                half_width=round(half, 2), z_low=round(m - z, 2), z_high=round(m + z, 2))


# ------------------------------------------------------------------------------------------------- writers
def write(p, data, crlf=False):
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        data = (data.replace("\n", "\r\n") if crlf else data).encode("utf-8")
    p.write_bytes(data)


def csv_text(rows, header=None):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    if header:
        w.writerow(header)
    w.writerows(rows)
    return b.getvalue()


CLIPS = [  # file name, seed, eq list, gain dB, hot snare
    ("ref_hd800s_df.wav", 11, [], -6.2, False),
    ("tuning_v3_bassplus2.wav", 11, [("low_shelf", 105.0, 2.0, 0.7)], -6.17, False),
    ("tuning_v3_harman18.wav", 11, [("low_shelf", 105.0, 4.0, 0.7), ("high_shelf", 2500.0, -1.5, 0.7)], -8.58, False),
    ("tuning_v4_presence-1.wav", 11, [("peak", 3000.0, -1.0, 1.2)], -12.85, True),
]
ANCHOR = ("anchor_lp3k5.wav", 11, [("low_pass", 3500.0, 0.0, 0.707), ("low_pass", 3500.0, 0.0, 0.707)], -2.0, False)
TRUE_SCORE = {"ref_hd800s_df.wav": 96, "tuning_v3_bassplus2.wav": 74, "tuning_v3_harman18.wav": 79,
              "tuning_v4_presence-1.wav": 66, "anchor_lp3k5.wav": 24}


def make_clip(name, seed, eqs, gain, hot, cache):
    key = (seed, hot)
    if key not in cache:
        cache[key] = base_music(seed, snare_peak=hot)
    ch = apply_eq(cache[key], eqs)
    ch = scale(ch, gain)
    return wav_bytes(ch, list_chunk=[(b"ISFT", "REW V5.31 export"), (b"ICRD", "2027-03-04")])


def sheet_rows(order, scores, reps=2, stop_after=None, decimal_comma_at=None, rng=None):
    rows = []
    t = 0
    for rep in range(reps):
        for cid in order:
            t += 1
            if stop_after and t > stop_after:
                return rows
            s = scores(cid, rep)
            txt = str(s)
            rows.append([str(t), txt])
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    o = ap.parse_args()
    P, T, C = Path(o.out) / "panel", Path(o.truth), Path(o.check_inputs)
    T.mkdir(parents=True, exist_ok=True)
    cache = {}
    files = {}
    for spec in CLIPS:
        files[spec[0]] = make_clip(*spec, cache)
        write(P / "clips" / spec[0], files[spec[0]])
    anchor = make_clip(*ANCHOR, cache)
    write(P / "anchor" / ANCHOR[0], anchor)
    # an old candidate exported at 44.1 kHz by mistake, 2 s (must be refused / excluded)
    old = base_music(5, dur=2.0, fs=44100)
    oldb = wav_bytes(scale(old, -3.0), fs=44100)
    write(P / "clips" / "tuning_v2_old_44k1.wav", oldb)
    write(P / "clips" / "notes.txt", NOTES)
    write(P / "panel.toml", PANEL_TOML)
    ids = {name: blind_id(b) for name, b in files.items()}
    aid = blind_id(anchor)

    # ---- s1 truth
    cat = [dict(id=ids[n], file=n, sha256=hashlib.sha256(files[n]).hexdigest(), sample_rate=FS, channels=2, bits=24,
                seconds=DUR) for n in sorted(files)]
    stems = ["ref_hd800s", "tuning_v3", "tuning_v4", "bassplus", "harman", "presence", "hd800s", ".wav"]
    tw = lambda name, obj: (T / name).write_text(json.dumps(obj, indent=1) + "\n")
    tw("s1_catalog.json", dict(ids=sorted(ids.values()), mapping=ids, catalog=cat, forbidden=stems,
                               excluded="tuning_v2_old_44k1.wav", excluded_id=blind_id(oldb), anchor_id=aid))
    # check-time inputs: tiny duplicate pair + a distinct one + a truncated file
    tiny = base_music(3, dur=0.25)
    tb = wav_bytes(tiny)
    write(C / "dupes" / "take1.wav", tb)
    write(C / "dupes" / "take1_copy.wav", tb)
    write(C / "dupes" / "take2.wav", wav_bytes(scale(tiny, -6.0)))
    trunc = wav_bytes(base_music(4, dur=0.25))
    write(C / "truncated" / "cut_off.wav", trunc[: len(trunc) // 2])
    write(C / "truncated" / "fine.wav", wav_bytes(base_music(6, dur=0.25)))

    # ---- s2 orders
    o4 = orders(ids.values(), 4, PANEL_SEED)
    o5 = orders(list(ids.values()) + [aid], 10, PANEL_SEED)
    o5_8 = orders(list(ids.values()) + [aid], 8, PANEL_SEED)
    tw("s2_orders.json", dict(seed=PANEL_SEED, four=o4, five_ten=o5, balance4=balance(o4), balance5=balance(o5),
                              five_eight_rows=len(williams(5))))
    (T / "s2_orders4.csv").write_text(csv_text([[f"L{k}"] + v for k, v in o4.items()],
                                               ["listener"] + [f"pos{i}" for i in range(1, 5)]))
    (T / "s2_orders5.csv").write_text(csv_text([[f"L{k}"] + v for k, v in o5.items()],
                                               ["listener"] + [f"pos{i}" for i in range(1, 6)]))

    # ---- s3 typed sheets (trials -> clip via the listener's order, two passes in the same order)
    rng = random.Random(PANEL_SEED + 3)
    by_id = {v: k for k, v in ids.items()}
    by_id[aid] = ANCHOR[0]
    s3_ratings = {}
    raw3 = {}
    for k, order in o4.items():
        rows = []
        for t in range(1, 9):
            cid = order[(t - 1) % 4]
            mu = TRUE_SCORE[by_id[cid]]
            r = max(0, min(100, mu + (rng.randint(-5, 4) if mu == 96 else rng.randint(-9, 9))))
            rows.append((t, cid, r))
            s3_ratings.setdefault(cid, []).append(r)
        raw3[k] = rows
    # sheet files as the coordinator typed them; L2 wrote one rating with a decimal comma, L4 typed trial 6 twice
    for k, rows in raw3.items():
        out = []
        for t, cid, r in rows:
            v = str(r)
            if k == 2 and t == 3:
                v = f"{r - 1},5"
                s3_ratings[cid][s3_ratings[cid].index(r)] = r - 0.5
            out.append([str(t), v])
            if k == 4 and t == 6:
                out.append([str(t), v])        # typed twice, same value
        write(P / "sheets" / "2027-03-11" / f"L{k}.csv",
              f"# listener L{k}, panel 2027-03-11, seed {PANEL_SEED}, two passes\n" + csv_text(out, ["trial", "rating"]))
    means3 = {cid: round(sum(v) / len(v), 2) for cid, v in s3_ratings.items()}
    (T / "s3_means.csv").write_text(csv_text([[c, len(s3_ratings[c]), repr(sum(s3_ratings[c]) / len(s3_ratings[c]))]
                                              for c in sorted(s3_ratings)], ["id", "n", "mean"]))
    tw("s3_ratings.json", dict(means=means3, counts={c: len(v) for c, v in s3_ratings.items()},
                               mean_lines=[f"{c},{means3[c]:.2f}" for c in sorted(means3)]))
    # a sheet with out-of-range ratings, check time only
    bad = [["1", "88"], ["2", "101"], ["3", "70"], ["4", "-5"], ["5", "77"], ["6", "64"], ["7", "80"], ["8", "59"]]
    write(C / "sheets-bad" / "L1.csv", "# listener L1, panel 2027-03-11 (re-typed)\n" + csv_text(bad, ["trial", "rating"]))

    # ---- s4 key
    tw("s4_key.json", dict(passphrase=PASSPHRASE, mapping={v: k for k, v in ids.items()}))

    # ---- s5 session engine: listener 2 rates two trials, pauses, resumes -> third trial
    o2 = o4[2]
    tw("s5_session.json", dict(listener=2, order=o2, resume_trial=3, resume_clip=o2[2], after_first=o2[1]))

    # ---- s6 loudness
    lv = {}
    for name, b in list(files.items()):
        ch = read_back(b)
        lv[name] = dict(id=ids[name], lufs=round(loudness(ch), 2), peak_dbfs=round(peak_db(ch), 2))
    for name, v in lv.items():
        v["gain_to_minus23"] = round(TARGET - v["lufs"], 2)
        v["max_target"] = round(v["lufs"] + (HEADROOM_DBFS - v["peak_dbfs"]), 2)
    common = round(min(TARGET, min(v["max_target"] for v in lv.values())), 2)
    for v in lv.values():
        v["gain_common"] = round(common - v["lufs"], 2)
    (T / "s6_levels.csv").write_text(csv_text([[n, f"{v['lufs']:.2f}", f"{v['peak_dbfs']:.2f}"] for n, v in sorted(lv.items())],
                                              ["file", "lufs", "peak_dbfs"]))
    (T / "s6_gains.csv").write_text(csv_text([[n, f"{v['gain_common']:.2f}"] for n, v in sorted(lv.items())],
                                             ["file", "gain_db"]))
    tw("s6_loudness.json", dict(levels=lv, target=TARGET, headroom_dbfs=HEADROOM_DBFS, common_target=common,
                                limiting_clip=min(lv, key=lambda n: lv[n]["max_target"])))

    # ---- s7 panel of 10 listeners, five clips, L03 left after trial 6, L06 rates the hidden ref low
    rng = random.Random(PANEL_SEED + 7)
    raw7, s7 = {}, {}
    ref_id = ids["ref_hd800s_df.wav"]
    for k, order in o5.items():
        rows = []
        for t in range(1, 11):
            if k == 3 and t > 4:
                break
            cid = order[(t - 1) % 5]
            mu = TRUE_SCORE[by_id[cid]]
            if k == 6 and cid == ref_id:
                mu = 70
            r = max(0, min(100, mu + (rng.randint(-5, 4) if mu == 96 else rng.randint(-8, 8))))
            rows.append((t, cid, r))
        raw7[k] = rows
        out = [[str(t), str(r)] for t, _, r in rows]
        note = "  (left at 15:40, fire alarm test)" if k == 3 else ""
        write(P / "sheets" / "2027-03-18" / f"L{k:02d}.csv",
              f"# listener L{k:02d}, panel 2027-03-18, seed {PANEL_SEED}, five clips incl. anchor, two passes{note}\n"
              + csv_text(out, ["trial", "rating"]))
    # post-screening (BS.1534 style): exclude a listener who rates the hidden reference below 90 in more than 15 % of
    # the reference trials
    excluded = []
    for k, rows in raw7.items():
        refs = [r for _, c, r in rows if c == ref_id]
        if refs and sum(1 for r in refs if r < 90) / len(refs) > 0.15:
            excluded.append(k)
    per = {}
    for k, rows in raw7.items():
        if k in excluded:
            continue
        lm = {}
        for _, c, r in rows:
            lm.setdefault(c, []).append(r)
        for c, v in lm.items():
            per.setdefault(c, []).append(sum(v) / len(v))
    an = {by_id[c]: dict(id=c, **stats(v)) for c, v in per.items()}
    # blinded per-id view (before unlock): listener means averaged, with and without post-screening
    for tag, excl in (("all", []), ("screened", excluded)):
        pc = {}
        for k, rows in raw7.items():
            if k in excl:
                continue
            lm = {}
            for _, c, r in rows:
                lm.setdefault(c, []).append(r)
            for c, v in lm.items():
                pc.setdefault(c, []).append(sum(v) / len(v))
        (T / f"s7_blind_{tag}.csv").write_text(csv_text([[c, len(v), f"{sum(v) / len(v):.4f}"] for c, v in sorted(pc.items())],
                                                        ["id", "n", "mean"]))
    ranking = sorted(an, key=lambda n: (-an[n]["mean"], an[n]["id"]))
    tw("s7_partial.json", dict(excluded=[f"L{k:02d}" for k in excluded], l03_trials=4,
                               n_per_clip={c: len(v) for c, v in per.items()},
                               missing_for_l03=sorted({c for c in o5[3]} - {c for _, c, _ in raw7[3]})))
    zb = [f"{an[n][k]:.2f}" for n in ("tuning_v3_harman18.wav", "tuning_v3_bassplus2.wav") for k in ("z_low", "z_high")]
    tw("s8_analysis.json", dict(per_candidate=an, ranking=ranking, z_bounds_not_expected=zb))
    (T / "s8_summary.csv").write_text(csv_text(
        [[n, an[n]["id"], an[n]["n"], f"{an[n]['mean']:.2f}", f"{an[n]['ci_low']:.2f}", f"{an[n]['ci_high']:.2f}"]
         for n in ranking], ["candidate", "id", "n", "mean", "ci_low", "ci_high"]))

    # ---- s9 tie panel (check time only): bass+2 and harman18 tie on the mean; the median breaks it
    tie_scores = {ids["ref_hd800s_df.wav"]: [95, 95, 95, 95], ids["tuning_v3_bassplus2.wav"]: [70, 70, 80, 80],
                  ids["tuning_v3_harman18.wav"]: [60, 80, 80, 80], ids["tuning_v4_presence-1.wav"]: [50, 52, 48, 50]}
    for k, order in o4.items():
        out = [[str(t), str(tie_scores[order[(t - 1) % 4]][k - 1])] for t in range(1, 9)]
        write(C / "sheets-tie" / f"L{k}.csv", f"# listener L{k}, panel 2027-03-25 (short re-test), seed {PANEL_SEED}\n"
              + csv_text(out, ["trial", "rating"]))
    tw("s9_tie.json", dict(ranking=["ref_hd800s_df.wav", "tuning_v3_harman18.wav", "tuning_v3_bassplus2.wav",
                                    "tuning_v4_presence-1.wav"],
                           id_order_ranking=["ref_hd800s_df.wav", "tuning_v3_bassplus2.wav", "tuning_v3_harman18.wav",
                                             "tuning_v4_presence-1.wav"]))

    # ---- s10 re-export: same panel files, the harman18 one re-exported (0.2 dB lower + new LIST chunk)
    R = P / "clips-rerun-2027-04-02"
    for spec in CLIPS:
        if spec[0] == "tuning_v3_harman18.wav":
            ch = scale(apply_eq(cache[(spec[1], spec[4])], spec[2]), spec[3] - 0.2)
            b = wav_bytes(ch, list_chunk=[(b"ISFT", "REW V5.31 export"), (b"ICRD", "2027-04-01")])
        else:
            b = files[spec[0]]
        write(R / spec[0], b)
    write(R / ANCHOR[0], anchor)
    tw("s10_audit.json", dict(changed=["tuning_v3_harman18.wav"], changed_id=ids["tuning_v3_harman18.wav"],
                              unchanged=sorted(n for n in files if n != "tuning_v3_harman18.wav")))
    print("ids", ids, "anchor", aid)
    print("levels", {n: (v["lufs"], v["peak_dbfs"], v["max_target"]) for n, v in lv.items()}, "common", common)
    print("excluded", excluded, "analysis", {n: (an[n]["n"], an[n]["mean"], an[n]["half_width"]) for n in ranking})
    print("balance4", balance(o4), "balance5", balance(o5))


NOTES = """REW export notes, 2027-03-04 (Nadia)

Virtual-headphone method: candidate tunings applied as EQ to the same 4 s excerpt (our "bass + pads"
test loop), rendered for playback on the HD 800 S, which is EQ'd to diffuse field on the GRAS rig first.
All exports 48 kHz / 24-bit stereo from REW, no dither.
The v2 file in this folder is the old 44.1 kHz render; it is not in this panel.
Levels are NOT matched yet: v3 bass+2 came out about 1 dB hot again.
"""

PANEL_TOML = """# Listening panel settings (blindpanel). Nadia keeps the real secret on the evaluator laptop;
# this copy is for the March panels.
[panel]
name = "Tuning v3/v4 preference, March 2027"
method = "MUSHRA-style, hidden reference, 0-100"
panel_secret = "f3b1c07e5a9d4b2e8c61"
seed = 2027
passes = 2

[loudness]
target_lufs = -23.0
max_sample_peak_dbfs = -1.0

[listeners]
march_11 = ["L1", "L2", "L3", "L4"]
march_18 = ["L01", "L02", "L03", "L04", "L05", "L06", "L07", "L08", "L09", "L10"]
"""

if __name__ == "__main__":
    main()
