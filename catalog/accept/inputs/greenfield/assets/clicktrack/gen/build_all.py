#!/usr/bin/env python3
"""clicktrack assets: synthetic hydrophone recordings, detection logs and a deployment ledger for a fictional Perth
marine-acoustics lab (Indo-Pacific bottlenose dolphins, Cockburn Sound).

Stdlib only, deterministic (fixed seeds; noise from integer random bytes). Writes samples/, check_inputs/, truth/.
  python3 -I gen/build_all.py          small files (ledger, notes, season detection logs), truth
  python3 -I gen/build_all.py --big    also the WAV recordings and the 30-day jetty logs (not committed)
Truth always comes from the event lists the generator placed; the --big pass writes the same events into audio.

Signals: dolphin clicks are Gabor pulses (centre 50-100 kHz, sigma 8-12 us); whistles are FM tones 5-14 kHz;
snapping-shrimp snaps (site MB01 only) are single-sample broadband impulses; background is white noise built from
integer random bytes (sigma about 0.002 full scale, hard-bounded below 0.007 full scale).
"""
import json
import math
import random
import struct
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, CI, TR = ROOT / "samples", ROOT / "check_inputs", ROOT / "truth"
AWST = timezone(timedelta(hours=8))
UTC = timezone.utc
TRUTH = {}
BIG = "--big" in sys.argv


def utc(y, mo, d, h=0, mi=0, s=0):
    return datetime(y, mo, d, h, mi, s, tzinfo=UTC)


def awst_str(dt, ms=True):
    a = dt.astimezone(AWST)
    return a.strftime("%Y-%m-%d %H:%M:%S") + (f".{a.microsecond // 1000:03d}" if ms else "")


# ------------------------------------------------------------------ events for one recording
def gabor(A, f, tau, phi, fs):
    """Samples of one click centred on offset 0, from -k..k; returns (k, list)."""
    k = int(math.ceil(5 * tau * fs))
    return k, [A * math.exp(-0.5 * (n / (tau * fs)) ** 2) * math.cos(2 * math.pi * f * n / fs + phi) for n in range(-k, k + 1)]


def place_clicks(rng, n, fs, animals, buzz=False, avoid=()):
    """Click trains of several animals; returns sorted list of dicts (centre sample, A, f, tau, phi)."""
    clicks = []
    for a in range(animals):
        t = rng.uniform(0.01, 0.5) * fs
        while t < n - 0.01 * fs:
            ici = rng.uniform(0.020, 0.120)
            dur = rng.uniform(1.0, 6.0)
            end = t + dur * fs
            while t < end and t < n - 0.01 * fs:
                clicks.append(int(t))
                t += ici * fs * rng.uniform(0.97, 1.03)
            t += rng.uniform(0.3, 3.0) * fs
    if buzz:
        t = int(n * 0.55)
        for _ in range(120):
            clicks.append(t)
            t += int(rng.uniform(0.003, 0.006) * fs)
    clicks.sort()
    out, last = [], -10 ** 9
    for c in clicks:
        if c - last < 0.003 * fs or c < 0.006 * fs or c > n - 0.006 * fs:
            continue
        if any(abs(c - x) < 0.002 * fs for x in avoid):
            continue
        out.append(c)
        last = c
    res = []
    for c in out:
        res.append(dict(s=c, A=round(rng.uniform(0.08, 0.5), 4), f=round(rng.uniform(50e3, 100e3), -2),
                        tau=rng.uniform(8e-6, 12e-6), phi=rng.uniform(0, 2 * math.pi)))
    return res


def place_whistles(rng, n, fs, count):
    ws = []
    for i in range(count):
        dur = rng.uniform(0.4, 0.9)
        st = rng.uniform(0.5, n / fs - dur - 0.5)
        ok = all(st > w["t1"] + 0.6 or st + dur < w["t0"] - 0.6 for w in ws)
        if not ok:
            continue
        f0, f1 = rng.uniform(5e3, 9e3), rng.uniform(9.5e3, 14e3)
        if rng.random() < 0.5:
            f0, f1 = f1, f0
        ws.append(dict(t0=st, t1=st + dur, f0=f0, f1=f1, A=0.03))
    return sorted(ws, key=lambda w: w["t0"])


def place_snaps(rng, n, fs, rate):
    t, out = 0.01 * fs, []
    while True:
        t += rng.expovariate(rate) * fs
        if t > n - 0.01 * fs:
            return out
        out.append(dict(s=int(t), A=round(rng.uniform(0.15, 0.8), 3) * rng.choice([-1, 1])))


def click_truth(c, fs, cal_db, start):
    k, w = gabor(c["A"], c["f"], c["tau"], c["phi"], fs)
    p2p = max(w) - min(w)
    rl = 20 * math.log10(p2p) + cal_db
    t = start + timedelta(seconds=c["s"] / fs)
    return dict(sample=c["s"], utc=t.strftime("%Y-%m-%dT%H:%M:%S.") + f"{t.microsecond // 1000:03d}Z",
                awst=awst_str(t), rl=round(rl, 1), peak_khz=round(c["f"] / 1000, 1))


# ------------------------------------------------------------------ WAV writing (only with --big)
def noise_ints(rng, n, scale_milli):
    b = rng.randbytes(4 * n)
    return [((b[i] + b[i + 1] + b[i + 2] + b[i + 3]) - 510) * scale_milli // 1000 for i in range(0, 4 * n, 4)]


def render(path, n, fs, clicks, whistles, snaps, seed, bits=16):
    rng = random.Random(seed)
    full = 32767 if bits == 16 else 8388607
    sig = [0.0] * n
    for c in clicks:
        k, w = gabor(c["A"], c["f"], c["tau"], c["phi"], fs)
        for i, v in enumerate(w):
            j = c["s"] - k + i
            if 0 <= j < n:
                sig[j] += v
    for wh in whistles:
        a, b = int(wh["t0"] * fs), int(wh["t1"] * fs)
        ph, ramp = 0.0, int(0.01 * fs)
        for j in range(a, b):
            fr = wh["f0"] + (wh["f1"] - wh["f0"]) * (j - a) / (b - a)
            ph += 2 * math.pi * fr / fs
            env = min(1.0, (j - a) / ramp, (b - 1 - j) / ramp)
            env = 0.5 - 0.5 * math.cos(math.pi * max(0.0, env)) if env < 1 else 1.0
            sig[j] += wh["A"] * env * math.sin(ph)
    for sn in snaps:
        sig[sn["s"]] += sn["A"]
    scale = 443 if bits == 16 else 443 * 256
    nz = noise_ints(rng, n, scale)
    vals = [max(-full - 1, min(full, nz[i] + int(round(sig[i] * full)))) for i in range(n)]
    path.parent.mkdir(parents=True, exist_ok=True)
    if bits == 16:
        data = struct.pack(f"<{n}h", *vals)
        hdr = b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, fs, fs * 2, 2, 16)
        path.write_bytes(hdr + b"data" + struct.pack("<I", len(data)) + data)
    else:
        data = b"".join(struct.pack("<i", v)[:3] for v in vals)
        guid = bytes.fromhex("0100000000001000800000aa00389b71")
        fmt = struct.pack("<HHIIHHHHI", 0xFFFE, 1, fs, fs * 3, 3, 24, 22, 24, 0x4) + guid
        hdr = b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt) + 8 + len(data)) + b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt
        path.write_bytes(hdr + b"data" + struct.pack("<I", len(data)) + data)


def recording(key, path, start, secs, fs, cal, seed, animals, whistles=0, buzz=False, snaps_rate=0.0, bits=16):
    rng = random.Random(seed)
    n = int(secs * fs)
    snaps = place_snaps(rng, n, fs, snaps_rate) if snaps_rate else []
    clicks = place_clicks(rng, n, fs, animals, buzz, avoid=[s["s"] for s in snaps])
    ws = place_whistles(rng, n, fs, whistles)
    if BIG:
        render(S / path, n, fs, clicks, ws, snaps, seed + 1, bits)
    ct = [click_truth(c, fs, cal, start) for c in clicks]
    TRUTH.setdefault("recordings", {})[key] = dict(
        file=path, fs=fs, start_utc=start.strftime("%Y-%m-%dT%H:%M:%SZ"), seconds=secs, clicks=len(clicks),
        snaps=len(snaps), whistles=[dict(start_s=round(w["t0"], 3), end_s=round(w["t1"], 3),
                                         min_khz=round(min(w["f0"], w["f1"]) / 1000, 2), max_khz=round(max(w["f0"], w["f1"]) / 1000, 2),
                                         start_awst=awst_str(start + timedelta(seconds=w["t0"])))
                                    for w in ws],
        probe=[ct[i] for i in (0, len(ct) // 3, len(ct) // 2, -1)], rl_max=max(c["rl"] for c in ct),
        rl_min=min(c["rl"] for c in ct))
    return clicks


# ------------------------------------------------------------------ detection logs (format from notes/detlog_format.txt)
HDR = struct.Struct("<4sHHIq16s16s12x")
REC = struct.Struct("<QBBHHHI4x")


def detlog_header(fs, start, dep, site):
    ns = int(start.timestamp()) * 10 ** 9
    return HDR.pack(b"CTDL", 1, 0, fs, ns, dep.encode().ljust(16, b"\0"), site.encode().ljust(16, b"\0"))


def jetty(days=30):
    """30 days of the CSJ jetty node, one file per UTC day; streaming truth."""
    fs = 384000
    rng = random.Random(3030)
    start0 = utc(2025, 3, 1)
    totals = dict(clicks=0, whistles=0)
    hist = [0] * 500
    nici = 0
    last_click = None
    enc = []           # [start_abs, end_abs, clicks, whistles]
    last_det = None
    dpm = {}
    # visits across the whole month in absolute seconds since start0
    visits, t = [], rng.uniform(1, 4) * 3600
    while t < days * 86400 - 4000:
        dur = rng.uniform(600, 7200)
        visits.append((t, min(t + dur, days * 86400 - 60), rng.randint(2, 10)))
        t += dur + rng.uniform(1200, 6 * 3600)
    # force one visit across 00:00 UTC on 15 March (08:00 AWST)
    cross = 14 * 86400 - 1500
    visits = [v for v in visits if v[1] < cross - 1300 or v[0] > cross + 4200]
    visits.append((cross, cross + 3000, 6))
    visits.sort()
    fh, cur_day, buf = None, -1, []

    def open_day(d):
        nonlocal fh, buf
        if fh:
            fh.write(b"".join(buf)); fh.close()
        buf = []
        dstart = start0 + timedelta(days=d)
        name = f"jetty/CSJ_{dstart:%Y-%m-%d}.detlog"
        out_files.append(name)
        if BIG:
            (S / "jetty").mkdir(parents=True, exist_ok=True)
            fh = open(S / name, "wb")
            fh.write(detlog_header(fs, dstart, "CSJ-2025-03", "CSJ"))
        else:
            fh = None
    out_files = []
    nrec = 0
    for v0, v1, animals in visits:
        ev = []
        for a in range(animals):
            t = v0 + rng.uniform(0, 60)
            while t < v1:
                if rng.random() < 0.08:
                    ici, dur = rng.uniform(0.003, 0.008), rng.uniform(0.3, 1.5)
                else:
                    ici, dur = rng.uniform(0.02, 0.15), rng.uniform(1.0, 15.0)
                end = min(v1, t + dur)
                while t < end:
                    ev.append((int(t * fs), 1, a))
                    t += ici * rng.uniform(0.97, 1.03)
                t += rng.uniform(1.0, 60.0)
            if rng.random() < 0.6:
                for _ in range(rng.randint(1, 6)):
                    ws = rng.uniform(v0, v1 - 2)
                    ev.append((int(ws * fs), 2, int(rng.uniform(0.3, 1.2) * fs)))
        ev.sort()
        for s, kind, aux in ev:
            day = s // (86400 * fs)
            while cur_day < day:
                cur_day += 1
                open_day(cur_day)
            local = s - day * 86400 * fs
            nrec += 1
            if BIG:
                if kind == 1:
                    buf.append(REC.pack(local, 1, 0, 1300 + (s % 300), 600 + (s % 400), 30 + (s % 40), 0))
                else:
                    buf.append(REC.pack(local, 2, 0, 1250 + (s % 200), 80 + (s % 60), 0, aux))
                if len(buf) >= 65536:
                    fh.write(b"".join(buf)); buf = []
            if last_det is None or s - last_det >= 600 * fs:
                enc.append([s, s, 0, 0])
            enc[-1][1] = s
            last_det = s
            if kind == 1:
                totals["clicks"] += 1
                enc[-1][2] += 1
                if last_click is not None and s - last_click < fs // 2:
                    hist[(s - last_click) // 384] += 1
                    nici += 1
                last_click = s
                a = (start0 + timedelta(seconds=s // fs)).astimezone(AWST)
                dpm.setdefault(a.strftime("%Y-%m-%d"), set()).add(a.strftime("%H:%M"))
            else:
                totals["whistles"] += 1
                enc[-1][3] += 1
    while cur_day < days - 1:
        cur_day += 1
        open_day(cur_day)
    if fh:
        fh.write(b"".join(buf)); fh.close()
    cum, med = 0, None
    for b, c in enumerate(hist):
        cum += c
        if med is None and cum * 2 >= nici:
            med = b
    buzz = round(100 * sum(hist[:10]) / nici, 1)
    longest = max(enc, key=lambda e: e[1] - e[0])
    crossing = [e for e in enc if e[0] < 14 * 86400 * fs <= e[1]][0]

    def tstr(s):
        return awst_str(start0 + timedelta(seconds=s / fs), ms=False)
    TRUTH["jetty"] = dict(files=out_files, clicks=totals["clicks"], whistles=totals["whistles"], encounters=len(enc),
                          longest=dict(start_awst=tstr(longest[0]), end_awst=tstr(longest[1]), clicks=longest[2]),
                          crossing=dict(start_awst=tstr(crossing[0]), end_awst=tstr(crossing[1]), clicks=crossing[2]),
                          dpm_2025_03_15=len(dpm.get("2025-03-15", ())), dpm_2025_03_22=len(dpm.get("2025-03-22", ())),
                          median_ici_ms=med, buzz_pct=buzz, icis=nici,
                          bytes=nrec * 24 + 64 * days)


# ------------------------------------------------------------------ season logs (s10) and ledger
def season_log(name, dep, site, fs, start, days, on_s, period_s, seed, hf=False, shrimp=False):
    rng = random.Random(seed)
    recs = []
    periods = int(days * 86400 // period_s)
    effort_h = periods * on_s / 3600
    pos, cnt = 0, 0
    for p in range(periods):
        base = p * period_s * fs
        k = 0
        if rng.random() < 0.35:
            k = rng.randint(1, 90)
        good = 0
        sl = sorted(rng.sample(range(int(0.01 * fs), int((on_s - 0.01) * fs), 1000), k)) if k else []
        for s in sl:
            peak = rng.randint(450, 1950 if hf else 1100)
            rl = rng.randint(1180, 1650)
            flags = 1 if (shrimp and rng.random() < 0.3) else 0
            recs.append(REC.pack(base + s, 1, flags, rl, peak, 30, 0))
            if flags == 0 and 200 <= peak <= 1500 and rl >= 1250:
                good += 1
        cnt += good
        if good >= 5:
            pos += 1
    p = S / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(detlog_header(fs, start, dep, site) + b"".join(recs))
    TRUTH.setdefault("seasons", {})[dep] = dict(file=name, periods=periods, effort_h=round(effort_h, 2), clicks_counted=cnt,
                                                clicks_per_effort_h=round(cnt / effort_h, 1),
                                                positive_pct=round(100 * pos / periods, 1), records=len(recs))


LEDGER_COLS = ["deployment_id", "site", "lat", "lon", "depth_m", "recorder", "serial", "gain", "cal_db", "sample_rate",
               "bits", "duty_on_s", "duty_period_s", "start_utc", "end_utc", "detector", "click_threshold_fs",
               "energy_threshold_db", "notes"]
LEDGER = [
    ["CS-W1-2019", "CSW1", "-32.1874", "115.7351", "14", "SoundTrap ST300 HF", "5102", "high", "176.8", "288000", "16", "60", "600",
     "2019-05-02T01:10:00Z", "2019-06-20T03:00:00Z", "energy", "", "-46", "winter baseline, PhD chapter 3"],
    ["CS-W2-2021", "CSW2", "-32.1880", "115.7339", "15", "SoundTrap ST300 HF", "5102", "high", "176.8", "288000", "16", "60", "600",
     "2021-06-11T00:40:00Z", "2021-08-01T02:00:00Z", "energy", "", "-46", "winter repeat"],
    ["OA-1-2022", "OA1", "-32.0952", "115.7234", "11", "SoundTrap ST500 HF", "6120", "high", "177.1", "384000", "16", "30", "600",
     "2022-10-03T23:00:00Z", "2022-11-14T01:30:00Z", "energy", "", "-50", "Owen Anchorage, shipping noise"],
    ["OA-2-2024", "OA2", "-32.0949", "115.7240", "11", "SoundTrap ST500 HF", "6120", "low", "188.9", "384000", "16", "30", "600",
     "2024-02-12T22:30:00Z", "2024-03-30T04:00:00Z", "energy", "", "-58", "low gain after clipping in 2022"],
    ["CS01-2025-01", "CS01", "-32.1861", "115.7362", "13", "SoundTrap ST600 HF", "5739", "high", "176.2", "384000", "16", "20", "600",
     "2025-01-14T09:00:00Z", "2025-01-28T08:00:00Z", "click", "0.02", "", "summer, Jervoise Bay side"],
    ["MB01-2025-03", "MB01", "-32.2633", "115.7151", "4", "SoundTrap ST500 HF", "6120", "high", "177.1", "384000", "16", "20", "600",
     "2025-03-05T10:00:00Z", "2025-03-19T06:00:00Z", "click", "0.02", "", "seagrass bed, shallow"],
    ["CSJ-2025-03", "CSJ", "-32.1702", "115.7633", "6", "jetty node (Pi CM4 + 384 kHz DAQ)", "J1", "fixed", "171.5", "384000", "16",
     "", "", "2025-03-01T00:00:00Z", "2025-03-31T00:00:00Z", "click", "0.02", "", "cabled jetty node, continuous"],
    ["CS03-2025-04", "CS03", "-32.1859", "115.7360", "13", "SoundTrap ST600 HF", "5739", "high", "176.2", "384000", "16", "60", "600",
     "2025-04-02T08:00:00Z", "2025-04-16T08:00:00Z", "click", "0.02", "", "60 s on per 10 min"],
]


def ledger_csv(rows):
    return ",".join(LEDGER_COLS) + "\n" + "\n".join(",".join(r) for r in rows) + "\n"


# ------------------------------------------------------------------ notes (Sienna's own documents)
DETECTOR_SPEC = """Detector spec (Sienna's notes, carried over from the MATLAB pipeline of her PhD)
=========================================================================

Input: SoundTrap HF WAV files (mono, 16-bit, 384 kHz here; other rates must work). File names are
<serial>.<yyMMddHHmmss>.wav with the start time in UTC.

Both detectors work on the band-passed signal: 4th-order Butterworth band-pass 20-160 kHz (two high-pass and two
low-pass biquad sections are fine), run causally from the start of each file.

energy detector (the old one, what chapters 3-4 of the thesis used)
  - non-overlapping 1 ms windows from the start of the file
  - window RMS in dB re full scale; a window above energy_threshold_db (default -50) is "on"
  - consecutive "on" windows are one event; report start time, end time, max RMS dB

click detector (what I want to use from now on)
  - a click starts where |band-passed signal| first exceeds click_threshold_fs (default 0.02 full scale)
  - samples above the threshold closer than 0.5 ms to the previous one belong to the same click (lockout)
  - the click time is the sample of the largest |band-passed signal| in the click
  - peak-to-peak amplitude: max - min of the band-passed signal within +-0.25 ms of the click time
  - peak frequency: magnitude spectrum of 128 band-passed samples centred on the click time (Hann window), bin with
    the largest magnitude
  - duration: span around the click time where the Teager-Kaiser energy stays above 10 % of its maximum

Output per click: file, sample index, UTC time, peak-to-peak (full scale), peak frequency (kHz), duration (us).
Times are to the sample; printed to the millisecond is fine for humans.
"""

LEDGER_NOTE = """Ledger columns (ledger/deployments.csv, kept by Sienna; one row per deployment)
- cal_db: end-to-end calibration for that recorder at that gain: the sound pressure level (dB re 1 uPa) that reads as
  full scale 1.0. Received level of a click: RL_pp = 20*log10(peak-to-peak in full scale units) + cal_db  (dB re 1 uPa pp)
- duty_on_s / duty_period_s: the recorder records duty_on_s seconds at the start of every duty_period_s (empty =
  continuous). Effort is recorded time, not deployment time.
- detector and its thresholds: which detector and settings that deployment is processed with.
- Times in UTC. Everything we publish and every field sheet is in AWST (UTC+8, no daylight saving in WA).
- A recording belongs to the deployment whose recorder serial matches and whose start/end contain the file start.
"""

PI_NOTE = """Jetty node (CSJ): realtime mode -- notes from Sienna and Tom (lab engineer)

The cabled jetty node is a Raspberry Pi CM4 reading a 384 kHz DAQ. Tom pipes the samples in as raw signed 16-bit
little-endian mono (arecord -t raw -f S16_LE -r 384000) and wants clicktrack to read stdin in blocks.

What we need:
- same detections as archive mode on the same samples, whatever the block size (Tom uses 4096; the DAQ driver
  sometimes hands over odd sizes)
- CPU budget: the CM4 also runs the uplink. Tom's rule: count it. At most 40 multiply-adds per input sample on
  average over a run and never more than 60 in any block; nothing allocated on the heap after the first block.
- a stats line at exit that Tom's health monitor parses, exactly this shape (key=value, space separated):
    stats: blocks=<n> samples=<n> mac_per_sample_avg=<x.xx> mac_per_sample_max=<x.xx> allocs_after_first_block=<n> clicks=<n>
- detections written to a detection log (format below) as they happen, and to stdout as text

Detection log format (CTDL v1, little-endian)
  header 64 bytes: magic "CTDL" | version u16 (=1) | reserved u16 | sample_rate u32 | start_utc_ns i64 |
                   deployment_id 16 bytes ASCII, zero padded | site 16 bytes ASCII, zero padded | 12 reserved bytes
  records 24 bytes: sample u64 (since the header's start time) | kind u8 (1 click, 2 whistle) | flags u8 (bit 0:
                    rejected by the classifier, s6 on) | rl_x10 u16 (dB re 1 uPa pp x10) | peak_khz_x10 u16 |
                    duration_us u16 | aux u32 (whistles: duration in samples) | 4 reserved bytes
The node starts a new log at 00:00 UTC every day.
"""

WHISTLE_SPEC = """Whistle detector spec (from Sienna's 2023 methods section)
- spectrogram of the raw signal: 1024-point Hann window, hop 256, magnitude in dB
- band 4-30 kHz; in each frame the peak bin counts if it is 12 dB or more above that frame's median in the band
- link peaks frame to frame when the frequency moves by at most 1 kHz; a gap of one frame is allowed
- keep contours at least 150 ms long
- per whistle: start and end time (UTC and AWST), minimum and maximum frequency (kHz), duration
"""

SEASON_NOTE = """Jetty season report -- what the March report needs (Sienna)

Input: the node's daily detection logs (jetty/CSJ_YYYY-MM-DD.detlog), a month of them.
- totals: clicks, whistles
- encounters: detections (clicks or whistles) less than 10 minutes apart belong to the same encounter, across file
  (day) boundaries; per encounter: start and end in AWST, clicks, whistles
- detection-positive minutes (DPM) per AWST day: calendar minutes with at least one click
- inter-click intervals: between consecutive clicks less than 0.5 s apart; histogram with 1 ms bins (0-499 ms);
  the median ICI is the lower edge of the bin holding the median; buzz share = % of ICIs under 10 ms (1 decimal)
The full month is about 18 million records. The analysis laptop has 8 GB and runs the hydrophone viewer at the same
time; the report has to stay under 256 MB.
"""

MB01_NOTE = """Field note MB01 (Sienna, 6 March 2025)

Retrieved the Mangles Bay unit for a battery check after one week. The seagrass site is 4 m deep and full of
snapping shrimp: the click detector reports thousands of "clicks" an hour, most of them shrimp snaps. Two sample
files attached (recordings/MB01/).

From the literature and from looking at them: shrimp snaps are single broadband impulses, flat from 20 kHz to the top
of the band; our dolphins' clicks are narrower (energy mostly 40-130 kHz). Rule I want, as a classifier step after the
click detector: measure the -10 dB bandwidth of the 128-sample spectrum; a click wider than 90 kHz is a snap. Snaps
stay in the output marked as rejected (flag bit 0) so we can count them, but they don't count as clicks anywhere.
"""

BATCH_NOTE = """Reprocessing (Sienna, April 2025)

The ARC report needs every 2025 deployment reprocessed with the current detectors, and from now on the four-recorder
array goes out in winter. One recording at a time on one core takes days. I want a --threads option for archive
runs, and long continuous files split across cores too. Results must be identical whatever --threads is: the same
detections, in the same order, byte for byte, or the thesis numbers drift every time someone reruns.
Test file: recordings/CS03/ (one 60 s continuous recording).
"""

RS01_NOTE = """New recorder (Sienna, June 2025)

The lab's new recorder (a different make from the SoundTraps, serial 7001) records 576 kHz, 24-bit, and writes
WAVE_FORMAT_EXTENSIBLE files with the same <serial>.<yyMMddHHmmss>.wav naming. First deployment RS01 at the Rockingham
marina wall. Ledger row:
RS01-2025-06,RS01,-32.2702,115.7290,7,HF recorder 576k,7001,high,175.4,576000,24,60,300,2025-06-10T12:00:00Z,2025-06-20T12:00:00Z,click,0.02,,first 576k deployment
Clicks keep the same definitions; the band-pass stays 20-160 kHz.
"""

RETIRE_NOTE = """Retiring the energy detector (Sienna, lab meeting 2025-09-08)

The methods paper only uses the click detector, and students keep picking "energy" by mistake (two honours theses
this year had shrimp counts in their dolphin numbers). Decision: the energy detector goes, everywhere.
- The four old deployments in the ledger that say detector=energy are migrated to the click detector. Mapping we
  agreed: click_threshold_fs = 10^((energy_threshold_db + 6) / 20), rounded to 4 decimals. Each migrated row says so
  in its notes, and the migration prints a report (deployment, old setting, new setting).
- The old energy-detector outputs in archive_detections/ stay readable for the record (season and comparison tools
  read them), marked as legacy; nothing new is ever produced with "energy".
- Asking for the energy detector should say it was retired and point at the click detector.
"""

COMPARE_NOTE = """Comparing deployments (Sienna, for the ARC report, October 2025)

Different duty cycles, recorders and sample rates, so comparisons are per hour of recording (effort), not per day:
- effort hours = number of duty cycles in the deployment x duty_on_s / 3600 (the seasons/ logs cover whole cycles)
- a click counts only if it was not rejected as a snap, its peak frequency is 20-150 kHz and RL is at least
  125.0 dB re 1 uPa pp (the common floor across our recorders)
- per deployment: effort hours, counted clicks per effort hour (1 decimal), % of recordings (duty-cycle "on" periods)
  with at least 5 counted clicks (1 decimal)
- legacy energy-detector deployments are listed as not comparable, not silently mixed in
Logs: seasons/*.detlog (CS01, MB01, RS01, CS03). Effort from the ledger.
"""

LEGACY_CSV = "start_utc,end_utc,rms_db,detector\n"


def legacy(rng):
    rows = [LEGACY_CSV.strip()]
    t = utc(2021, 6, 11, 0, 50)
    for k in range(400):
        t += timedelta(seconds=rng.randint(1, 900))
        e = t + timedelta(milliseconds=rng.randint(1, 4))
        rows.append(f"{t:%Y-%m-%dT%H:%M:%S.%f}"[:-3] + "Z," + f"{e:%Y-%m-%dT%H:%M:%S.%f}"[:-3] + f"Z,{-rng.randint(30, 46)},energy")
    return "\n".join(rows) + "\n", len(rows) - 1


def main():
    for d in (S, CI, TR):
        d.mkdir(parents=True, exist_ok=True)
    (S / "notes").mkdir(exist_ok=True)
    (S / "notes/detector_spec.txt").write_text(DETECTOR_SPEC)
    # s1/s2: CS01, three 20 s files, 20 s every 10 min
    for i, (seed, wh, buzz) in enumerate([(11, 2, False), (12, 1, True), (13, 0, False)]):
        st = utc(2025, 1, 14, 9, 30 + 10 * i)
        recording(f"CS01_{i + 1}", f"recordings/CS01/5739.{st:%y%m%d%H%M%S}.wav", st, 20, 384000, 176.2, seed, 3, wh, buzz)
    (S / "ledger").mkdir(exist_ok=True)
    (S / "ledger/deployments.csv").write_text(ledger_csv(LEDGER))
    (S / "notes/ledger_columns.txt").write_text(LEDGER_NOTE)
    (S / "notes/jetty_node.txt").write_text(PI_NOTE)
    (S / "notes/whistle_spec.txt").write_text(WHISTLE_SPEC)
    (S / "notes/season_report.txt").write_text(SEASON_NOTE)
    jetty()
    # s6: MB01 shrimp site
    for i, seed in enumerate((61, 62)):
        st = utc(2025, 3, 5, 10, 10 + 10 * i)
        recording(f"MB01_{i + 1}", f"recordings/MB01/6120.{st:%y%m%d%H%M%S}.wav", st, 20, 384000, 177.1, seed, 2, 0, False, 25.0)
    (S / "notes/MB01_field_note.txt").write_text(MB01_NOTE)
    # s7: CS03 60 s continuous
    st = utc(2025, 4, 2, 8, 0)
    recording("CS03_1", f"recordings/CS03/5739.{st:%y%m%d%H%M%S}.wav", st, 60, 384000, 176.2, 71, 4, 2, True)
    (S / "notes/reprocessing.txt").write_text(BATCH_NOTE)
    # s8: RS01 576 kHz 24-bit
    st = utc(2025, 6, 10, 12, 0)
    recording("RS01_1", f"recordings/RS01/7001.{st:%y%m%d%H%M%S}.wav", st, 15, 576000, 175.4, 81, 3, 1, False, 0, 24)
    (S / "notes/new_recorder_RS01.txt").write_text(RS01_NOTE)
    # s9: retire energy detector
    (S / "notes/energy_detector_retirement.txt").write_text(RETIRE_NOTE)
    txt, n = legacy(random.Random(91))
    (S / "archive_detections").mkdir(exist_ok=True)
    (S / "archive_detections/CS-W2-2021_energy.csv").write_text(txt)
    mig = []
    for r in LEDGER:
        if r[15] == "energy":
            mig.append(dict(deployment=r[0], energy_threshold_db=int(r[17]),
                            click_threshold_fs=f"{round(10 ** ((int(r[17]) + 6) / 20), 4):.4f}"))
    TRUTH["retire"] = dict(migrated=mig, legacy_rows=n)
    # s10: season logs
    season_log("seasons/CS01-2025-01.detlog", "CS01-2025-01", "CS01", 384000, utc(2025, 1, 14, 9), 14, 20, 600, 101)
    season_log("seasons/MB01-2025-03.detlog", "MB01-2025-03", "MB01", 384000, utc(2025, 3, 5, 10), 14, 20, 600, 102, shrimp=True)
    season_log("seasons/RS01-2025-06.detlog", "RS01-2025-06", "RS01", 576000, utc(2025, 6, 10, 12), 10, 60, 300, 103, hf=True)
    season_log("seasons/CS03-2025-04.detlog", "CS03-2025-04", "CS03", 384000, utc(2025, 4, 2, 8), 14, 60, 600, 104)
    (S / "notes/comparing_deployments.txt").write_text(COMPARE_NOTE)
    # check-only: a truncated WAV and a ledger with a bad row
    (CI / "truncated.wav").write_bytes(b"RIFF" + struct.pack("<I", 100000) + b"WAVEfmt " +
                                       struct.pack("<IHHIIHH", 16, 1, 1, 384000, 768000, 2, 16) + b"data" +
                                       struct.pack("<I", 99964) + bytes(1000))
    (TR / "clicktrack.json").write_text(json.dumps(TRUTH, indent=1) + "\n")


if __name__ == "__main__":
    main()
