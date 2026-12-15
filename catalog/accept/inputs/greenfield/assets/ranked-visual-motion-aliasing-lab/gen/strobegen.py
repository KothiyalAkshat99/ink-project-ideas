#!/usr/bin/env python3
"""Generator for strobekit (ranked-visual-motion-aliasing-lab): Ines's motion/ folder + QA truth.

Stdlib only, deterministic (seed 4711 for the playback-log jitter). Usage:
    python3 -I gen/strobegen.py --out samples --truth truth --check-inputs check_inputs
All truth is closed form with exact rational frame rates (fractions.Fraction):
  frame k of rate R is at k/R seconds; a rotation of f rev/s seen through N-fold symmetry advances
  d = frac(f*N/R + 1/2) - 1/2 symmetry periods per sample; perceived rev/s = d*R/N.
The two check-time PNGs are rendered with an exact box-shutter coverage integral (no sampling noise).
"""
import argparse, hashlib, json, math, random, struct, zlib
from fractions import Fraction as F
from pathlib import Path

SEED = 4711

DELIVERIES = [  # name, rate (samples per second), scan, note
    ("23.976p", F(24000, 1001), "p", "US film-rate deliverable"),
    ("24p", F(24), "p", "cinema DCP"),
    ("25p", F(25), "p", "EU broadcast progressive"),
    ("29.97p", F(30000, 1001), "p", "US broadcast / streaming"),
    ("50i", F(50), "i", "EU broadcast interlaced: 50 fields/s, 25 frames/s, upper field first"),
    ("59.94p", F(60000, 1001), "p", "US high-frame-rate"),
    ("60p", F(60), "p", "LED wall processors (60 Hz)"),
]
RATE_TEXT = {"23.976p": "24000/1001", "24p": "24", "25p": "25", "29.97p": "30000/1001", "50i": "50",
             "59.94p": "60000/1001", "60p": "60"}

WHEEL = dict(name="wheel_a", spokes=8, rev_per_s=F(3), start_deg=0, radius=100, hub=12, spoke_w=6, canvas=256,
             duration=2)
IDENT = dict(name="star_ident", spokes=5, rev_per_s=F(49, 5), start_deg=0, radius=110, hub=20, spoke_w=10,
             canvas=256, duration=4)
LOGO = dict(name="logo_spin", rev_per_s=F(7, 10), start_deg=90, duration=10)   # one front orientation (0 deg)
LOGO_TOL_DEG = 4
TICKER = dict(name="sponsor_ticker", text_px=2400, speed=240, canvas_w=1920, canvas_h=1080, duration=10,
              centre_t=F(401, 100))   # strip start at x = 1920 - 240 t = 957.6 px
STANDSTILL = F(1, 20)     # |perceived| below 0.05 rev/s = standstill
AMBIG = F(9, 20)          # |d| >= 0.45 of a symmetry period = ambiguous (flicker, direction undefined)


def wrap(x):
    """x mod 1 into [-1/2, 1/2)."""
    y = x - math.floor(x + F(1, 2))
    return y


def perceived(f, n, rate):
    d = wrap(f * n / rate)
    p = d * rate / n
    if abs(d) >= AMBIG:
        verdict = "ambiguous"
    elif abs(p) < STANDSTILL:
        verdict = "standstill"
    elif (p > 0) != (f > 0):
        verdict = "reversed"
    elif p != f:
        verdict = "aliased"
    else:
        verdict = "true"
    return d, p, verdict


def frame_count(duration, rate):
    """frames with t < duration (frame 0 at t = 0)."""
    return math.ceil(F(duration) * rate)


# ----------------------------------------------------------------------------------------------- PNG
def png_gray(w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def wheel_png(el, angle_deg, smear_deg):
    """Exact box-shutter coverage: the spoke centre sweeps [angle, angle + smear]."""
    S, R, hub, w, n = el["canvas"], el["radius"], el["hub"], el["spoke_w"], el["spokes"]
    c = (S - 1) / 2
    rows = []
    for y in range(S):
        row = []
        for x in range(S):
            dx, dy = x - c, c - y
            r = math.hypot(dx, dy)
            if r <= hub:
                row.append(255); continue
            if r > R:
                row.append(0); continue
            phi = math.degrees(math.atan2(dy, dx))
            half = math.degrees(w / 2 / r)
            cov = 0.0
            for s in range(n):
                c0 = angle_deg + 360 * s / n
                # centre positions (sweep) that cover phi: |phi - centre| <= half
                lo, hi = c0, c0 + smear_deg
                for k in (-1, 0, 1):
                    a, b = phi - half + 360 * k, phi + half + 360 * k
                    if smear_deg == 0:
                        if a <= lo <= b:
                            cov = 1.0
                    else:
                        ov = max(0.0, min(hi, b) - max(lo, a))
                        cov += ov / smear_deg
            row.append(int(round(255 * min(1.0, cov))))
        rows.append(row)
    return png_gray(S, S, rows)


# ----------------------------------------------------------------------------------------------- text files
def wheel_yaml(el, title, extra=""):
    return f"""# {title}
# strobekit timeline. Angles in degrees, counter-clockwise, 0 = 3 o'clock. Pixels at 1:1.
loop_seconds: {el['duration']}
canvas: {{width: {el['canvas']}, height: {el['canvas']}, background: 0}}
elements:
  - id: {el['name']}
    type: spoked_wheel
    spokes: {el['spokes']}
    rev_per_s: {float(el['rev_per_s']):g}
    start_deg: {el['start_deg']}
    radius_px: {el['radius']}
    hub_px: {el['hub']}
    spoke_width_px: {el['spoke_w']}
    colour: 255
{extra}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    o = ap.parse_args()
    S, T, C = Path(o.out) / "motion", Path(o.truth), Path(o.check_inputs)
    for d in (S, T, C):
        d.mkdir(parents=True, exist_ok=True)
    truth = {}

    def tw(name, obj):
        (T / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")

    # ---- s1 spoked wheel
    (S / "wheel.yaml").write_text(wheel_yaml(WHEEL, "Test wheel for the Bahnhof ident pitch - Ines, 2027-02-03"))
    n25 = frame_count(WHEEL["duration"], F(25))
    angles = [float((WHEEL["start_deg"] + 360 * WHEEL["rev_per_s"] * F(k) / 25) % 360) for k in range(n25)]
    tw("s1_wheel.json", dict(frames_25=n25, angles_25=angles, angle_frame7=angles[7], angle_frame49=angles[49],
                             png_size=[WHEEL["canvas"], WHEEL["canvas"]]))
    (C / "wheel_badrate.yaml").write_text(wheel_yaml(WHEEL, "copied from a German delivery sheet").replace(
        "loop_seconds: 2", "loop_seconds: 2\nfps: 29,97"))
    (C / "wheel_hour.yaml").write_text(wheel_yaml(dict(WHEEL, duration=3600), "one-hour loop for the lobby screen"))

    # ---- s2 rates
    lines = ["name,rate,scan,note"] + [f"{n},{RATE_TEXT[n]},{s},{note}" for n, r, s, note in DELIVERIES]
    (S / "deliveries.csv").write_text("\n".join(lines) + "\n")
    s2 = {}
    for n, r, s, _ in DELIVERIES:
        cnt = frame_count(WHEEL["duration"], r)
        s2[n] = dict(samples_2s=cnt, last_time_2s=float((cnt - 1) / r), t_frame_10=float(F(10) / r))
    hour = {n: dict(samples=frame_count(3600, r), last_time=float((frame_count(3600, r) - 1) / r))
            for n, r, s, _ in DELIVERIES}
    tw("s2_rates.json", dict(per_rate=s2, hour=hour,
                             naive_2997_last_hour=(frame_count(3600, F(30000, 1001)) - 1) / 29.97))

    # ---- s3 perceived motion
    (S / "ident_50i.yaml").write_text(wheel_yaml(IDENT, "Star ident for the regional news opener (client spot ID RN-0417)"))
    (S / "client-note-ident.txt").write_text(CLIENT_NOTE)
    s3 = {}
    for el in (WHEEL, IDENT):
        per = {}
        for n, r, s, _ in DELIVERIES:
            d, p, v = perceived(el["rev_per_s"], el["spokes"], r)
            per[n] = dict(d=float(d), perceived=round(float(p), 6), verdict=v)
        s3[el["name"]] = per
    tw("s3_perceived.json", s3)

    # ---- s4 shutter
    (S / "shutter-notes.txt").write_text(SHUTTER_NOTE)
    s4 = {}
    for n, r, s, _ in DELIVERIES:
        for ang in (180, 360):
            exp = F(ang, 360) / r
            s4[f"{n}@{ang}"] = dict(exposure_s=float(exp), smear_deg=float(360 * WHEEL["rev_per_s"] * exp))
    (C / "smear30.png").write_bytes(wheel_png(WHEEL, 10.0, 30.0))
    (C / "smear0.png").write_bytes(wheel_png(WHEEL, 10.0, 0.0))
    tw("s4_shutter.json", dict(per=s4, check_png_smear={"smear30.png": 30.0, "smear0.png": 0.0}))

    # ---- s5 playback log (50 fps content on a 60 Hz output)
    rng = random.Random(SEED)
    V = 600
    exp_src = [v * 50 // 60 for v in range(V)]
    act = list(exp_src)
    # a hold at 241 (previous frame shown where a new one was due), clock catches up at 242
    act[241] = act[240]
    # a drop at 377: frame exp_src[377] never shown (the server shows the next one early)
    for v in range(377, V):
        pass
    act[377] = exp_src[377] + 1
    act[378] = exp_src[378] if exp_src[378] > act[377] else act[377]
    # a double drop at 452-453 (two frames skipped)
    act[452] = exp_src[452] + 2
    act[453] = max(exp_src[453], act[452])
    # a long hold 520-522 (frame stuck for three vsyncs, then skips)
    act[520] = act[519]; act[521] = act[519]; act[522] = act[519]
    rows = ["# media server frame log v2.3  output=OUT1  refresh=60.000Hz  layer=L2 clip=ident_loop_50p.mov (50.000 fps)",
            "# timestamp_us,vsync,layer,clip,source_frame,state"]
    t0 = 73_412_008_115
    for v in range(V):
        ts = t0 + round(v * 1_000_000 / 60) + rng.randint(-40, 40)
        rows.append(f"{ts},{1_204_330 + v},L2,ident_loop_50p.mov,{act[v]},PLAY")
    (S / "playback_log.csv").write_text("\n".join(rows) + "\n")
    (S / "playback-notes.txt").write_text(PLAYBACK_NOTE)
    shown = set(act)
    dropped = sorted(f for f in range(0, max(act) + 1) if f not in shown)
    held = [v for v in range(1, V) if act[v] == act[v - 1] and exp_src[v] != exp_src[v - 1]]
    natural = [v for v in range(1, V) if act[v] == act[v - 1] and exp_src[v] == exp_src[v - 1]]
    step = 360 * WHEEL["rev_per_s"] / 50
    jumps = []
    for v in range(1, V):
        k = act[v] - act[v - 1]
        if k >= 2:
            raw = float(step * k)
            jumps.append(dict(vsync=1_204_330 + v, frames=k, raw_deg=raw,
                              seen_deg=float(wrap(F(step * k) / 45) * 45)))
    tw("s5_playback.json", dict(dropped=dropped, dropped_count=len(dropped),
                                held_vsync=[1_204_330 + v for v in held], held_count=len(held),
                                natural_repeats=len(natural), jumps=jumps))

    # ---- s6 landmarks
    (S / "logo_spin.yaml").write_text(LOGO_YAML)
    (S / "landmarks.yaml").write_text(LANDMARKS_YAML)
    s6 = {}
    w = 360 * LOGO["rev_per_s"]          # deg per second
    lms = []
    t = F((360 - LOGO['start_deg']) % 360, 360) / LOGO['rev_per_s']   # first time the logo faces front
    while t < LOGO["duration"]:
        lms.append(t); t += 1 / LOGO["rev_per_s"]
    for n, r, s, _ in DELIVERIES:
        rows6, missed = [], []
        for i, tl in enumerate(lms):
            k = round(tl * r)
            err = abs(float((k / r - tl) * w))
            rows6.append(dict(landmark=i + 1, time=float(tl), frame=k, err_deg=round(err, 4)))
            if err > LOGO_TOL_DEG:
                missed.append(i + 1)
        tc = TICKER["centre_t"]
        kc = round(tc * r)
        s6[n] = dict(logo=rows6, logo_missed=missed, ticker_centre_frame=kc,
                     ticker_offset_px=round(abs(float((kc / r - tc) * TICKER["speed"])), 4))
    tw("s6_landmarks.json", dict(landmark_times=[float(x) for x in lms], per_rate=s6))

    # ---- s7 ticker
    (S / "ticker.yaml").write_text(TICKER_YAML)
    tw("s7_ticker.json", dict(frames_50_4s=frame_count(4, F(50)), png_size=[1920, 1080]))

    # ---- s8 safe choices
    (S / "ledwall-spec.txt").write_text(LEDWALL_NOTE)
    rates8 = [r for n, r, s, _ in DELIVERIES]
    safe = []
    f = F(1, 2)
    while f <= 4:
        ok = all(perceived(f, 8, r)[2] == "true" for r in rates8)
        if ok:
            safe.append(float(f))
        f += F(1, 20)
    tick = [v for v in range(120, 481, 10) if v % 50 == 0]
    tw("s8_safe.json", dict(wheel_safe=safe, wheel_max_safe=max(safe), wheel_min_safe=min(safe),
                            ticker_safe_px_s=tick, wall_cadence="5:6 (50 fps content on 60 Hz: every 5th frame shown twice)"))

    # ---- s9 loop length
    (S / "timeline-v2.yaml").write_text(TIMELINE_V2)
    s9 = {}
    for n, r, s, _ in DELIVERIES:
        exact = F(8) * r
        s9[n] = dict(samples=math.ceil(exact), loop_lands_on_frame=exact.denominator == 1)
    tw("s9_loop.json", dict(per_rate=s9, ticker_speed_px_s=2400 / 8,
                            not_seamless=[n for n, v in s9.items() if not v["loop_lands_on_frame"]],
                            wheel_revs=float(WHEEL["rev_per_s"] * 8), logo_revs=float(LOGO["rev_per_s"] * 8),
                            logo_seamless=(LOGO["rev_per_s"] * 8).denominator == 1))

    # ---- s10 pack
    (S / "delivery-checklist.txt").write_text(CHECKLIST)
    tw("s10_pack.json", dict(timeline_v2_sha256=hashlib.sha256((S / "timeline-v2.yaml").read_bytes()).hexdigest()))


CLIENT_NOTE = """From: playout QC (regional news)          Subject: RN-0417 opener - REJECTED
Spot RN-0417 (news opener with the rotating star), delivered 50i.
QC note: "star appears to rotate slowly backwards during the build, approx. 0:01-0:04.
Not acceptable for air. Please fix and redeliver by Thursday."

Ines: the star spins at 9.8 rev/s in the AE comp (5 points). In the RAM preview at 60 Hz on my
monitor it looked fast-forward-ish but jittery. Need the tool to tell me what each delivery rate
will look like BEFORE QC does.
"""

SHUTTER_NOTE = """Shutter conventions we use (from the camera dept cheat sheet)
- shutter angle 180 deg = exposure of half a frame interval (25p -> 1/50 s)
- 360 deg = whole frame interval; 0 = no blur
- for 50i the exposure is per FIELD (1/50 s interval), so 180 deg -> 1/100 s
- AE "shutter angle" + "shutter phase -90" = centred on the frame time; we want OPEN at the
  frame time (phase 0), like the Nuke ScanlineRender default we compare against.
- the blur in the render must be a box (equal weight over the open shutter), sub-frames
  accumulated in linear light.
"""

PLAYBACK_NOTE = """Event: product launch, hall 3, main LED wall (processor locked to 60 Hz).
Clip ident_loop_50p.mov is 50 fps. Operators reported 'a couple of stutters' in the second
run around 6-9 s. Log exported from the media server (output 1, layer 2).
50 on 60 always repeats one frame in six - that is normal cadence, not a fault.
"""

LOGO_YAML = """# Logo turn for the sponsor loop. The logo has ONE front orientation (0 deg = facing camera).
loop_seconds: 10
canvas: {width: 1920, height: 1080, background: 0}
elements:
  - id: logo_spin
    type: card_turn          # a flat logo card turning about its vertical axis
    rev_per_s: 0.7
    start_deg: 90
    width_px: 600
    height_px: 300
"""

LANDMARKS_YAML = """# moments the client must see on screen
landmarks:
  - id: logo_front
    element: logo_spin
    when: angle == 0         # logo facing camera
    tolerance_deg: 4         # brand team: 'clearly front-on'
  - id: sponsor_centred
    element: sponsor_ticker
    when: strip_x == 957.6   # left edge of the text strip; puts the sponsor name mid-wall
    tolerance_px: 2
"""

TICKER_YAML = """# Sponsor ticker for the LED wall loop (render test at HD first, 4K later)
loop_seconds: 10
canvas: {width: 1920, height: 1080, background: 0}
elements:
  - id: sponsor_ticker
    type: ticker
    text: "STADTWERKE NORD +++ FAHRRADHAUS LIND +++ BRAUEREI KAPPEL ++ "
    proxy_glyphs: true       # motion test: each character is a 40 px cell, letters drawn as 30 px blocks
    text_width_px: 2400      # one full cycle of the text strip (60 cells)
    height_px: 120
    y_px: 900
    speed_px_s: 240
    start_x_px: 1920
"""

LEDWALL_NOTE = """LED wall spec (hall 3 rental, from the AV supplier's sheet)
Processor refresh: 60 Hz (locked). Content: 50 fps (they will not change it).
Pixel pitch 3.9 mm, canvas 1920 x 1080.
Deliveries for the same motion design: 23.976p, 24p, 25p, 29.97p, 50i, 59.94p, 60p.
Brief: wheel speed anywhere from 0.5 to 4 rev/s (steps of 0.05), 8 spokes;
ticker 120-480 px/s (steps of 10).
'Safe' for the wheel = looks like its true speed and direction at EVERY delivery rate.
'Safe' for the ticker on the wall = a whole number of pixels per content frame (50 fps).
"""

TIMELINE_V2 = """# Sponsor loop v2 - client shortened the loop to 8 s (call 2027-03-02)
loop_seconds: 8
canvas: {width: 1920, height: 1080, background: 0}
elements:
  - id: wheel_a
    type: spoked_wheel
    spokes: 8
    rev_per_s: 3
    start_deg: 0
    radius_px: 100
    hub_px: 12
    spoke_width_px: 6
    colour: 255
  - id: logo_spin
    type: card_turn
    rev_per_s: 0.7
    start_deg: 90
    width_px: 600
    height_px: 300
  - id: sponsor_ticker
    type: ticker
    text: "STADTWERKE NORD +++ FAHRRADHAUS LIND +++ BRAUEREI KAPPEL ++ "
    proxy_glyphs: true
    text_width_px: 2400
    height_px: 120
    y_px: 900
    speed_px_s: auto         # one full text cycle per loop
    start_x_px: 1920
"""

CHECKLIST = """Client delivery checklist (sponsor loop v2)
[ ] render settings per delivery rate (fps, shutter, frame count)
[ ] timeline file exactly as rendered
[ ] analysis report (perceived motion, landmarks, warnings)
[ ] checksums for everything in the pack
[ ] a junior can re-run it and get the same report
"""

if __name__ == "__main__":
    main()
