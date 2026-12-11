#!/usr/bin/env python3
"""Synthetic deep-sky FITS frames for stackr (Jonas's sky/ folder).

Each night = a folder of FITS files named the way capture software names them, plus truth JSON (per-frame transform,
star list of the reference frame, planted defects).

  python -I gen/gen_sky.py --night s1 --out samples/sky --truth truth [--seed 11]
  python -I gen/gen_sky.py --night s6 --out samples/sky/2026-11-20_IC1805_newcam --truth truth   # 120 x 1024x680, ~168 MB

Needs numpy (assetvenv or any Python with numpy). FITS is written by hand (2880-byte blocks, big-endian).
"""
import argparse, json, math, os
import numpy as np

# ---------------------------------------------------------------- FITS writer

def card(key, value=None, comment=""):
    if value is None:
        s = f"{key:<8}" + (comment or "")
    else:
        if isinstance(value, bool):
            v = "T" if value else "F"
            v = f"{v:>20}"
        elif isinstance(value, (int, np.integer)):
            v = f"{int(value):>20}"
        elif isinstance(value, float):
            v = f"{value:.10G}"
            if "." not in v and "E" not in v:
                v += ".0"
            v = f"{v:>20}"
        else:
            v = "'" + str(value).replace("'", "''").ljust(8) + "'"
            v = f"{v:<20}"
        s = f"{key:<8}= {v}" + (f" / {comment}" if comment else "")
    return s[:80].ljust(80)


def long_string_cards(key, text):
    """OGIP CONTINUE convention for a long string."""
    chunks = [text[i:i + 60] for i in range(0, len(text), 60)]
    out = []
    for i, c in enumerate(chunks):
        tail = "&" if i < len(chunks) - 1 else ""
        q = "'" + c.replace("'", "''") + tail + "'"
        if i == 0:
            out.append(f"{key:<8}= {q}".ljust(80)[:80])
        else:
            out.append(f"CONTINUE  {q}".ljust(80)[:80])
    return out


def write_fits(path, data, header, bitpix=16, extra_cards=()):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = np.asarray(data)
    cards = [card("SIMPLE", True, "conforms to FITS standard"), card("BITPIX", bitpix)]
    shape = data.shape[::-1]  # FITS axis order
    cards.append(card("NAXIS", len(shape)))
    for i, n in enumerate(shape, 1):
        cards.append(card(f"NAXIS{i}", int(n)))
    if bitpix == 16:
        cards.append(card("BZERO", 32768, "offset data range to that of unsigned short"))
        cards.append(card("BSCALE", 1))
        raw = (np.clip(np.rint(data), 0, 65535).astype(np.int32) - 32768).astype(">i2")
    elif bitpix == -32:
        raw = data.astype(">f4")
    elif bitpix == -64:  # enrichment 2026-12-07 (s10)
        raw = data.astype(">f8")
    elif bitpix == 32:  # enrichment 2026-12-07 (s10): unsigned 32-bit via BZERO
        cards.append(card("BZERO", 2147483648, "offset data range to that of unsigned long"))
        cards.append(card("BSCALE", 1))
        raw = (np.clip(np.rint(data), 0, 4294967295).astype(np.int64) - 2147483648).astype(">i4")
    elif bitpix == 8:  # enrichment 2026-12-07 (s10): 8-bit preview export (to be refused)
        raw = np.clip(np.rint(data), 0, 255).astype(">u1")
    else:
        raise ValueError(bitpix)
    for k, v, c in header:
        cards.append(card(k, v, c))
    cards.extend(extra_cards)
    cards.append(card("END"))
    hdr = "".join(cards)
    hdr += " " * ((2880 - len(hdr) % 2880) % 2880)
    body = raw.tobytes()
    body += b"\0" * ((2880 - len(body) % 2880) % 2880)
    with open(path, "wb") as f:
        f.write(hdr.encode("ascii"))
        f.write(body)


# ---------------------------------------------------------------- sky model

class Field:
    def __init__(self, rng, w, h, nstars, margin=80, galaxy=True, galaxy_r=30.0):
        self.rng = rng
        # sky coordinates in a frame larger than the sensor so drift/rotation stays covered
        self.cx, self.cy = w / 2, h / 2
        r = max(w, h) * 0.8
        self.x = rng.uniform(self.cx - r, self.cx + r, nstars)
        self.y = rng.uniform(self.cy - r, self.cy + r, nstars)
        # power-law fluxes, a few saturating
        self.flux = 300 * (rng.pareto(1.3, nstars) + 1)
        self.flux = np.minimum(self.flux, 4e6)
        self.flux[:6] = rng.uniform(1.2e6, 3e6, 6)  # a few bright stars with flat (saturated) tops
        self.color = rng.uniform(0.6, 1.5, nstars)  # B-V like: >1 redder
        self.galaxy = galaxy
        self.galaxy_r = galaxy_r  # 2026-12-11 size cap: 30 px on the 512x384 frames (was 60 on 1024x768)

    def add_double(self, x, y, sep=4.0, flux=40000):
        self.x = np.append(self.x, [x, x + sep])
        self.y = np.append(self.y, [y, y])
        self.flux = np.append(self.flux, [flux, flux * 0.8])
        self.color = np.append(self.color, [1.0, 1.0])

    def render(self, w, h, transform, fwhm, sky, gain=1.0, elong=0.0, elong_ang=0.0, flux_scale=1.0,
               galaxy_scale=1.0, channel=None, saturate=65535.0, oversample_to=None):
        """transform: (dx, dy, rot_deg, mirror) mapping sky -> sensor."""
        dx, dy, rot, mirror = transform
        th = math.radians(rot)
        c, s = math.cos(th), math.sin(th)
        X = self.x - self.cx
        Y = self.y - self.cy
        if mirror:
            X = -X
        xs = c * X - s * Y + self.cx + dx
        ys = s * X + c * Y + self.cy + dy
        img = np.full((h, w), sky, dtype=np.float64)
        sig = fwhm / 2.3548
        sx = sig * (1 + elong)
        sy = sig
        ca, sa = math.cos(elong_ang), math.sin(elong_ang)
        rad = int(math.ceil(5 * sx)) + 2
        yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]
        for i in range(len(xs)):
            x0, y0 = xs[i], ys[i]
            if x0 < -rad or y0 < -rad or x0 > w + rad or y0 > h + rad:
                continue
            ix, iy = int(math.floor(x0)), int(math.floor(y0))
            fx, fy = x0 - ix, y0 - iy
            u = (xx - fx) * ca + (yy - fy) * sa
            v = -(xx - fx) * sa + (yy - fy) * ca
            g = np.exp(-0.5 * ((u / sx) ** 2 + (v / sy) ** 2))
            g *= self.flux[i] * flux_scale / g.sum()
            if channel is not None:
                g *= {"R": self.color[i], "G": 1.0, "B": 1.0 / self.color[i]}[channel]
            x1, y1 = ix - rad, iy - rad
            xa, ya = max(0, x1), max(0, y1)
            xb, yb = min(w, ix + rad + 1), min(h, iy + rad + 1)
            if xa >= xb or ya >= yb:
                continue
            img[ya:yb, xa:xb] += g[ya - y1:yb - y1, xa - x1:xb - x1]
        if self.galaxy:
            gx, gy = self.cx + dx, self.cy + dy
            Y2, X2 = np.mgrid[0:h, 0:w]
            u = (X2 - gx) * math.cos(0.6 + th) + (Y2 - gy) * math.sin(0.6 + th)
            v = -(X2 - gx) * math.sin(0.6 + th) + (Y2 - gy) * math.cos(0.6 + th)
            r = np.sqrt((u / 1.0) ** 2 + (v / 0.32) ** 2)
            img += 2600 * galaxy_scale * flux_scale * np.exp(-(r / self.galaxy_r) ** 0.6 * 3.0)
        return np.minimum(img, saturate)

    def truth_stars(self, transform, w, h):
        dx, dy, rot, mirror = transform
        th = math.radians(rot)
        X = self.x - self.cx
        Y = self.y - self.cy
        if mirror:
            X = -X
        xs = math.cos(th) * X - math.sin(th) * Y + self.cx + dx
        ys = math.sin(th) * X + math.cos(th) * Y + self.cy + dy
        out = []
        for i in range(len(xs)):
            if 8 <= xs[i] < w - 8 and 8 <= ys[i] < h - 8:
                out.append({"x": round(float(xs[i]), 4), "y": round(float(ys[i]), 4), "flux": round(float(self.flux[i]), 1)})
        return out


def noisy(rng, img, read=6.0, gain=1.0):
    lam = np.maximum(img * gain, 0)
    return rng.poisson(lam) / gain + rng.normal(0, read, img.shape)


def vignette(w, h, strength=0.35):
    Y, X = np.mgrid[0:h, 0:w]
    r2 = ((X - w / 2) ** 2 + (Y - h / 2) ** 2) / ((w / 2) ** 2 + (h / 2) ** 2)
    return 1 - strength * r2


def dust_donut(w, h, x, y, r_out=38, r_in=20, depth=0.12):
    Y, X = np.mgrid[0:h, 0:w]
    r = np.sqrt((X - x) ** 2 + (Y - y) ** 2)
    m = np.ones((h, w))
    ring = (r < r_out) & (r > r_in)
    m[ring] -= depth * np.cos((r[ring] - (r_in + r_out) / 2) / (r_out - r_in) * math.pi)
    return m


def hot_pixel_map(rng, w, h, n):
    ys = rng.integers(0, h, n)
    xs = rng.integers(0, w, n)
    amp = rng.uniform(800, 20000, n)
    return ys, xs, amp


def common_hdr(kind, exp, temp, date, obj="M31", binning=1, extra=()):
    h = [("IMAGETYP", kind, "Type of exposure"), ("EXPOSURE", float(exp), "[s] Exposure duration"),
         ("EXPTIME", float(exp), "[s] Exposure duration"), ("DATE-OBS", date, "Time of observation (UTC)"),
         ("XBINNING", binning, ""), ("YBINNING", binning, ""), ("GAIN", 120, "Sensor gain"),
         ("OFFSET", 30, "Sensor gain offset"), ("XPIXSZ", 3.76, "[um] Pixel X axis size"),
         ("CCD-TEMP", float(temp), "[degC] CCD temperature"), ("SET-TEMP", float(round(temp)), "[degC]"),
         ("INSTRUME", "ZWO ASI533MM Pro", "Imaging instrument name"), ("TELESCOP", "72mm f/6 refractor", ""),
         ("FOCALLEN", 430.0, "[mm] Focal length"), ("FILTER", "L", "Active filter name")]
    if kind == "LIGHT":
        h.append(("OBJECT", obj, "Name of the object of interest"))
    h.extend(extra)
    return h


def fname(date, kind, exp, temp, n, prefix=""):
    d = date.replace("T", "_").replace(":", "-")[:19]
    return f"{prefix}{d}_{kind}_{temp:.2f}_{exp:.2f}s_{n:04d}.fits"


def ts(base_min, i, step_s):
    t = base_min * 60 + i * step_s
    hh, mm, ss = (21 + t // 3600) % 24, (t // 60) % 60, t % 60
    day = 3 if 21 + t // 3600 < 24 else 4
    return f"2026-10-{day:02d}T{hh:02d}:{mm:02d}:{ss:02d}.000"


# ---------------------------------------------------------------- nights

# 2026-12-11 size cap: frames halved from 1024x768 to 512x384 (frame counts and every trap unchanged); star counts
# unchanged per night (so about the same number of stars in each frame), planted positions scaled. Whole set ~0.33 GB instead of 2.2 GB.
W1, H1 = 512, 384


def night_s1(out, truth, rng):
    f = Field(rng, W1, H1, 400)
    f.add_double(300.3, 200.6, 4.0)
    n = 30
    drift = np.cumsum(rng.normal(0, 1.0, (n, 2)), axis=0)
    drift = drift / np.abs(drift).max() * 38.6
    drift[0] = 0
    tr = []
    for i in range(n):
        t = (float(drift[i, 0]) + rng.uniform(-.5, .5) * (i > 0), float(drift[i, 1]), 0.0, False)
        img = noisy(rng, f.render(W1, H1, t, 3.2, 900))
        date = ts(0, i, 190)
        name = fname(date, "LIGHT", 180, -10, i + 1)
        if i == 7:
            # one frame exported as 32-bit float with a long CONTINUE comment, the way a processing tool re-saved it
            write_fits(f"{out}/{name}", img.astype(np.float32), common_hdr("LIGHT", 180, -10.0, date), bitpix=-32,
                       extra_cards=long_string_cards("HISTORY2", "Re-saved by a converter while checking focus; "
                                                     "original file kept on the capture laptop under D:/Astro/M31"))
        else:
            write_fits(f"{out}/{name}", img, common_hdr("LIGHT", 180, -10.0, date))
        tr.append({"file": name, "dx": round(t[0], 4), "dy": round(t[1], 4)})
    js = {"frames": tr, "ref_frame": tr[0]["file"], "ref_stars": f.truth_stars((0, 0, 0, False), W1, H1),
          "double_star": [[300.3, 200.6], [304.3, 200.6]], "fwhm_px": 3.2, "max_drift_px": 38.6,
          "notes": "frame 8 is BITPIX -32 with a CONTINUE card; others BITPIX 16 BZERO 32768; saturation at 65535"}
    json.dump(js, open(f"{truth}/s1.json", "w"), indent=1)
    if ENRICH:
        enrich_s1(truth, f, tr)


def night_s2(out, truth, rng, n_cal=10, n_light=15):
    f = Field(rng, W1, H1, 400)
    vig = vignette(W1, H1) * dust_donut(W1, H1, 350, 130, 19, 10) * dust_donut(W1, H1, 110, 300, 15, 8, 0.08)
    hy, hx, ha = hot_pixel_map(rng, W1, H1, 250)
    bias_level = 500.0

    def dark_current(exp):
        d = np.full((H1, W1), 0.02 * exp)
        d[hy, hx] += ha * exp / 300
        return d
    for i in range(n_cal):
        write_fits(f"{out}/Bias/" + fname(ts(300, i, 2), "BIAS", 0.0, -10, i + 1),
                   noisy(rng, np.full((H1, W1), bias_level), read=6), common_hdr("BIAS", 0.0, -10.0, ts(300, i, 2)))
    for i in range(n_cal):
        img = noisy(rng, bias_level + dark_current(300))
        if i == 3:
            img[200:203, 256:274] += 9000  # cosmic ray streak
        write_fits(f"{out}/Darks_300s/" + fname(ts(320, i, 305), "DARK", 300, -10, i + 1), img,
                   common_hdr("DARK", 300, -10.0, ts(320, i, 305)))
    for i in range(n_cal):
        write_fits(f"{out}/Flats/" + fname(ts(500, i, 3), "FLAT", 1.5, -10, i + 1),
                   noisy(rng, bias_level + dark_current(1.5) + 28000 * vig), common_hdr("FLAT", 1.5, -10.0, ts(500, i, 3)))
        write_fits(f"{out}/DarkFlats/" + fname(ts(520, i, 3), "DARKFLAT", 1.5, -10, i + 1),
                   noisy(rng, bias_level + dark_current(1.5)), common_hdr("DARKFLAT", 1.5, -10.0, ts(520, i, 3)))
    # wrong binning flat left in the folder
    write_fits(f"{out}/Flats/" + fname(ts(510, 0, 3), "FLAT", 1.5, -10, 99, "bin2_"),
               noisy(rng, np.full((H1 // 2, W1 // 2), 28000.0)), common_hdr("FLAT", 1.5, -10.0, ts(510, 0, 3), binning=2))
    tr = []
    for i in range(n_light):
        t = (rng.uniform(-6, 6), rng.uniform(-6, 6), 0.0, False)
        sky = f.render(W1, H1, t, 3.2, 900) * vig
        img = noisy(rng, bias_level + dark_current(180) + sky)
        date = ts(0, i, 190)
        name = fname(date, "LIGHT", 180, -5, i + 1)
        write_fits(f"{out}/Lights/{name}", img, common_hdr("LIGHT", 180, -5.0, date))
        tr.append({"file": name, "dx": round(t[0], 4), "dy": round(t[1], 4)})
    json.dump({"frames": tr, "bias_level": bias_level, "dark_scale_lights_over_darks": 0.6,
               "hot_pixels": len(hy), "donuts": [[350, 130, 19], [110, 300, 15]], "vignette_strength": 0.35,
               "temp_mismatch": {"darks": -10, "lights": -5}, "cosmic_ray_dark": 4,
               "wrong_binning_flat": "Flats/bin2_*.fits"}, open(f"{truth}/s2.json", "w"), indent=1)
    if ENRICH:
        enrich_s2(truth, bias_level, len(hy))


def night_s3(out, truth, rng, n=40):
    f = Field(rng, W1, H1, 400)
    trails = {5: "plane", 6: "plane", 7: "plane", 23: "satellite"}
    tr = []
    for i in range(n):
        t = (rng.uniform(-8, 8), rng.uniform(-8, 8), 0.0, False)
        sky = 900 * (1 + 0.3 * i / (n - 1))  # morning twilight
        img = f.render(W1, H1, t, 3.2, sky)
        if i in trails:
            Y, X = np.mgrid[0:H1, 0:W1]
            a, b = (0.35, 40 + 25 * (i - 5)) if trails[i] == "plane" else (-0.8, 350)
            d = np.abs(Y - (a * X + b)) / math.sqrt(1 + a * a)
            img += (1500 if trails[i] == "plane" else 900) * np.exp(-0.5 * (d / 1.2) ** 2)
        img = noisy(rng, img)
        name = fname(ts(0, i, 190), "LIGHT", 180, -10, i + 1)
        write_fits(f"{out}/{name}", img, common_hdr("LIGHT", 180, -10.0, ts(0, i, 190)))
        tr.append({"file": name, "dx": round(t[0], 4), "dy": round(t[1], 4), "sky": sky, "trail": trails.get(i)})
    json.dump({"frames": tr}, open(f"{truth}/s3.json", "w"), indent=1)
    if ENRICH:
        enrich_s3(truth, f, tr, trails)


def night_s4(out, truth, rng, n=60):
    f = Field(rng, W1, H1, 400)
    bad = {}
    for i in rng.choice(n, 8, replace=False):
        bad[int(i)] = None
    kinds = ["cloud"] * 4 + ["wind"] * 3 + ["trail"]
    for k, i in zip(kinds, sorted(bad)):
        bad[i] = k
    half = [i for i in range(n) if i not in bad][5]
    tr = []
    for i in range(n):
        t = (rng.uniform(-8, 8), rng.uniform(-8, 8), 0.0, False)
        kind = bad.get(i)
        fwhm, fs, sky, el = 3.2, 1.0, 900, 0.0
        if kind == "cloud":
            fs, sky = 0.35, 1500
        elif kind == "wind":
            fwhm = 5.5
        elif kind == "trail":
            el = 2.2
        img = f.render(W1, H1, t, fwhm, sky, elong=el, elong_ang=0.4, flux_scale=fs)
        if i == half:
            img[:, W1 // 2:] = img[:, W1 // 2:] * 0.4 + 600  # half the frame under cloud
        img = noisy(rng, img)
        name = fname(ts(0, i, 190), "LIGHT", 180, -10, i + 1)
        write_fits(f"{out}/{name}", img, common_hdr("LIGHT", 180, -10.0, ts(0, i, 190)))
        tr.append({"file": name, "bad": kind, "half_cloud": i == half})
    json.dump({"frames": tr}, open(f"{truth}/s4.json", "w"), indent=1)
    if ENRICH:
        enrich_s4(truth, tr)


def night_s5(out, truth, rng, n=50):
    f = Field(rng, W1, H1, 400, galaxy=False)
    tr = []
    for i in range(n):
        flip = i >= n // 2
        t = (rng.uniform(-6, 6), rng.uniform(-6, 6), 180.0 if flip else 0.0, False)
        img = noisy(rng, f.render(W1, H1, t, 3.2, 900))
        name = fname(ts(0, i, 190), "LIGHT", 180, -10, i + 1)
        hdr = common_hdr("LIGHT", 180, -10.0, ts(0, i, 190), obj="NGC 7000", extra=[("PIERSIDE", "WEST" if flip else "EAST", "")])
        write_fits(f"{out}/Jonas_flip/{name}", img, hdr)
        tr.append({"file": "Jonas_flip/" + name, "dx": t[0], "dy": t[1], "rot": t[2], "mirror": False})
    for i in range(30):
        rot = 3.1 * i / 29
        mirror = i == 29
        t = (rng.uniform(-5, 5), rng.uniform(-5, 5), rot, mirror)
        img = noisy(rng, f.render(W1, H1, t, 3.4, 950))
        name = f"Petra_altaz_{i + 1:03d}.fits"
        write_fits(f"{out}/Petra_altaz/{name}", img, common_hdr("LIGHT", 60, 0.0, ts(0, i, 70), obj="NGC 7000"))
        tr.append({"file": "Petra_altaz/" + name, "dx": t[0], "dy": t[1], "rot": rot, "mirror": mirror})
    json.dump({"frames": tr, "notes": "Petra_altaz_030 is mirrored (star diagonal)"}, open(f"{truth}/s5.json", "w"), indent=1)
    if ENRICH:
        enrich_s5(truth, f, tr)


def night_s6(out, truth, rng, n=120, w=1024, h=680):
    # 2026-12-11 size cap: 120 x 1024x680 (~168 MB; was 3096x2080, 1.55 GB); the f32 stack (~334 MB) still exceeds
    # the 128 MB RSS cap, so X2 (in-memory vs streaming) stays real
    f = Field(rng, w, h, 400, galaxy=False)
    tr = []
    for i in range(n):
        t = (rng.uniform(-12, 12), rng.uniform(-12, 12), 0.0, False)
        img = noisy(rng, f.render(w, h, t, 3.0, 700) + 200 * np.exp(-(((np.mgrid[0:h, 0:w][1] - w / 2) / 300.0) ** 2)))
        name = fname(ts(0, i, 125), "LIGHT", 120, -10, i + 1)
        write_fits(f"{out}/{name}", img, common_hdr("LIGHT", 120, -10.0, ts(0, i, 125), obj="IC 1805"))
        tr.append({"file": name, "dx": round(t[0], 4), "dy": round(t[1], 4)})
    json.dump({"frames": tr, "size": [w, h]}, open(f"{truth}/s6.json", "w"), indent=1)


def bayer_mosaic(rgb, pattern):
    h, w = rgb["G"].shape
    m = np.zeros((h, w))
    pos = {(0, 0): pattern[0], (0, 1): pattern[1], (1, 0): pattern[2], (1, 1): pattern[3]}
    for (dy, dx), ch in pos.items():
        m[dy::2, dx::2] = rgb[ch][dy::2, dx::2]
    return m


def night_s7(out, truth, rng, n=20, n2=8):
    f = Field(rng, W1, H1, 400)
    red_cast = {"R": 1.6, "G": 1.0, "B": 0.7}
    vig = vignette(W1, H1, 0.25)
    tr = []
    for i in range(n):
        t = (rng.uniform(-6, 6), rng.uniform(-6, 6), 0.0, False)
        rgb = {c: f.render(W1, H1, t, 3.4, 600, channel=c) * vig for c in "RGB"}
        # sensor is RGGB read top-down; file stored bottom-up (ROWORDER) -> stored array is flipped
        m = bayer_mosaic(rgb, "RGGB")
        img = noisy(rng, 300 + m)[::-1]
        name = fname(ts(0, i, 125), "LIGHT", 120, 0, i + 1)
        hdr = common_hdr("LIGHT", 120, 0.0, ts(0, i, 125), obj="M33",
                         extra=[("BAYERPAT", "RGGB", "Bayer color pattern"), ("ROWORDER", "BOTTOM-UP", "Order of the rows in image array"),
                                ("XBAYROFF", 0, ""), ("YBAYROFF", 0, "")])
        hdr = [(k, ("ZWO ASI585MC" if k == "INSTRUME" else v), c) for k, v, c in hdr if k != "FILTER"]
        write_fits(f"{out}/Petra_OSC_M33/Lights/{name}", img, hdr)
        tr.append({"file": "Petra_OSC_M33/Lights/" + name, "dx": t[0], "dy": t[1]})
    for i in range(6):
        flat = {c: 22000 * vig * red_cast[c] / 1.6 for c in "RGB"}
        img = noisy(rng, 300 + bayer_mosaic(flat, "RGGB"))[::-1]
        hdr = common_hdr("FLAT", 0.8, 0.0, ts(400, i, 3), extra=[("BAYERPAT", "RGGB", ""), ("ROWORDER", "BOTTOM-UP", "")])
        write_fits(f"{out}/Petra_OSC_M33/Flats/" + fname(ts(400, i, 3), "FLAT", 0.8, 0, i + 1), img, hdr)
    for i in range(n2):
        t = (rng.uniform(-6, 6), rng.uniform(-6, 6), 0.0, False)
        rgb = {c: f.render(W1, H1, t, 3.4, 600, channel=c) for c in "RGB"}
        img = noisy(rng, 300 + bayer_mosaic(rgb, "BGGR"))
        name = f"M33_{i + 1:03d}.fits"
        hdr = common_hdr("LIGHT", 120, 0.0, ts(0, i, 125), obj="M33", extra=[("BAYERPAT", "BGGR", "")])
        write_fits(f"{out}/Petra_OSC_M33_set2/{name}", img, hdr)
    stars = f.truth_stars((0, 0, 0, False), W1, H1)
    for s, c in zip(stars, f.color):
        s["r_over_g"], s["b_over_g"] = round(float(c), 4), round(float(1 / c), 4)
    json.dump({"frames": tr, "effective_pattern_top_down_read": "GBRG", "ref_stars": stars[:200]},
              open(f"{truth}/s7.json", "w"), indent=1)
    if ENRICH:
        enrich_s7(out, truth, f, tr)


def night_s8(out, truth, rng, n=24):
    f = Field(rng, W1, H1, 500, galaxy=False)
    hy, hx, ha = hot_pixel_map(rng, W1, H1, 400)
    cold = (rng.integers(0, H1, 60), rng.integers(0, W1, 60))
    tr = []
    for i in range(n):
        t = (rng.uniform(-10, 10), rng.uniform(-10, 10), 0.0, False)  # dithered
        img = f.render(W1, H1, t, 1.6, 600)  # undersampled stars
        img = noisy(rng, img + 300)
        img[hy, hx] += ha / 10
        img[cold] = 290
        if ENRICH:
            img[:, S8_BAD_COLUMN] += S8_BAD_COLUMN_OFFSET  # enrichment 2026-12-07: hot column in every frame, no RNG
        name = fname(ts(0, i, 125), "LIGHT", 120, -10, i + 1)
        write_fits(f"{out}/{name}", img, common_hdr("LIGHT", 120, -10.0, ts(0, i, 125), obj="M13"))
        tr.append({"file": name, "dx": t[0], "dy": t[1]})
    js = {"frames": tr, "hot_pixels": [[int(y), int(x)] for y, x in zip(hy, hx)],
          "cold_pixels": [[int(y), int(x)] for y, x in zip(*cold)], "fwhm_px": 1.6}
    if ENRICH:
        js["bad_columns"] = [S8_BAD_COLUMN]
    json.dump(js, open(f"{truth}/s8.json", "w"), indent=1)
    if ENRICH:
        enrich_s8(truth, f, tr, hy, hx, ha, cold)


# ---------------------------------------------------------------- enrichment 2026-12-07
# Everything below is additive: it only runs after a night's original outputs are written, never draws from a night's
# original RNG stream (new randomness uses its own seeded Generator), and writes NEW files (truth/sN_enrich.json and
# new sample folders). `--no-enrich` reproduces the pre-enrichment output byte for byte.

ENRICH = True
S8_BAD_COLUMN, S8_BAD_COLUMN_OFFSET = 305, 300.0
S7_NOBAYER_SEED = 7107  # new stream for the s7 stretch set without BAYERPAT
NIGHT_LIGHT_COUNTS = {"2026-10-03_M31": 30, "2026-10-11_M31_calibrated": 15, "2026-10-17_M31_planes": 40,
                      "2026-10-24_M31_windy": 60, "2026-11-02_NGC7000_flip": 80, "2026-11-20_IC1805_newcam": 120,
                      "2026-12-01_Petra_OSC": 28, "2027-01-09_M13_no_darks": 24}


def _dump(obj, path):
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1)


def read_fits(path):
    """Minimal reader for the files this generator writes: returns (header dict, physical data float64)."""
    with open(path, "rb") as fh:
        raw = fh.read()
    hdr, pos = {}, 0
    while True:
        block = raw[pos:pos + 2880].decode("ascii")
        pos += 2880
        done = False
        for k in range(36):
            c = block[80 * k:80 * k + 80]
            key = c[:8].strip()
            if key == "END":
                done = True
                break
            if c[8:10] == "= ":
                v = c[10:].split("/")[0].strip() if not c[10:].strip().startswith("'") else c[10:].strip().split("'")[1]
                hdr[key] = v
        if done:
            break
    bitpix = int(hdr["BITPIX"])
    shape = tuple(int(hdr[f"NAXIS{i}"]) for i in range(int(hdr["NAXIS"]), 0, -1))
    dt = {16: ">i2", 32: ">i4", -32: ">f4", -64: ">f8", 8: ">u1"}[bitpix]
    n = int(np.prod(shape))
    data = np.frombuffer(raw, dtype=dt, count=n, offset=pos).astype(np.float64).reshape(shape)
    return hdr, data * float(hdr.get("BSCALE", 1)) + float(hdr.get("BZERO", 0))


def _isolated(f, idx, radius, frac):
    d = np.hypot(f.x - f.x[idx], f.y - f.y[idx])
    near = (d < radius) & (d > 0) & (f.flux > frac * f.flux[idx])
    return not near.any()


def enrich_s1(truth, f, tr):
    n = len(tr)
    exps = [180.0] * n  # every s1 light is 180 s (common_hdr("LIGHT", 180, ...) in night_s1)
    dx = np.array([fr["dx"] for fr in tr])
    dy = np.array([fr["dy"] for fr in tr])
    span_x, span_y = float(dx.max() - dx.min()), float(dy.max() - dy.min())
    ref = f.render(W1, H1, (0, 0, 0, False), 3.2, 900)  # noise-free frame 1 (frame 1 has dx = dy = 0)
    keep = [i for i in range(n) if i + 1 not in (8, 12)]
    _dump({
        "info_frame8": {"file": tr[7]["file"], "NAXIS1": W1, "NAXIS2": H1, "BITPIX": -32, "EXPTIME": 180.0,
                        "DATE-OBS": ts(0, 7, 190), "long_string_key": "HISTORY2",
                        "long_string_full": "Re-saved by a converter while checking focus; original file kept on the "
                                            "capture laptop under D:/Astro/M31"},
        "stack_header": {"NCOMBINE": n, "EXPTIME_sum_s": float(sum(exps))},
        "exclude_8_12": {"frames_left": [tr[i]["file"] for i in keep], "NCOMBINE": len(keep),
                         "EXPTIME_sum_s": float(sum(exps[i] for i in keep))},
        "preview": {"ref_frame": tr[0]["file"], "m31_core_px_0based": [int(round(f.cx)), int(round(f.cy))],
                    "noise_free_core_value_adu": round(float(ref[int(round(f.cy)), int(round(f.cx))]), 2),
                    "noise_free_background_median_adu": round(float(np.median(ref)), 2),
                    "size": [W1, H1]},
        "crop_common_area": {"drift_span_px": [round(span_x, 4), round(span_y, 4)],
                             "size_float": [round(W1 - span_x, 4), round(H1 - span_y, 4)],
                             "size_int_accept": [[int(math.floor(W1 - span_x)) - 1, int(math.ceil(W1 - span_x))],
                                                 [int(math.floor(H1 - span_y)) - 1, int(math.ceil(H1 - span_y))]],
                             "note": "'max drift' = per-axis span max(d)-min(d) of truth shifts (frame 1 is 0,0); "
                                     "±1 px for edge/interpolation convention"},
        "median_vs_mean_noise_ratio_theory": round(math.sqrt(math.pi / 2), 4),
        "ds9": "circle(x+1, y+1, r) per star-CSV row (FITS 1-based = 0-based CSV + 1)",
    }, f"{truth}/s1_enrich.json")


def enrich_s2(truth, bias_level, n_hot):
    rate = 0.02  # ADU/s pedestal dark current in dark_current(): np.full(..., 0.02 * exp)
    _dump({
        "bias_level_adu": bias_level, "dark_current_adu_per_s": rate,
        "dark_current_300s_adu": round(rate * 300, 6), "dark_current_180s_adu": round(rate * 180, 6),
        "hot_pixels": n_hot, "hot_pixel_rate": "amp/300 ADU per s, amp 800-20000 (excluded from the pedestal rate)",
        "dark_scale_lights_over_darks": 0.6, "fitted_dark_factor_accept": [0.57, 0.63],
        "master_headers": {
            "bias": {"IMAGETYP": "MASTER BIAS (any naming)", "NCOMBINE": 10, "EXPTIME": 0.0, "CCD-TEMP": -10.0},
            "dark": {"NCOMBINE": 10, "EXPTIME": 300.0, "CCD-TEMP": -10.0},
            "flat": {"NCOMBINE": 10, "EXPTIME": 1.5, "CCD-TEMP": -10.0, "note": "bin2 flat excluded -> 10, not 11"},
            "darkflat": {"NCOMBINE": 10, "EXPTIME": 1.5, "CCD-TEMP": -10.0}},
        "masters_library": [
            {"kind": "bias", "exposure_s": 0.0, "temp_c": -10.0, "binning": 1},
            {"kind": "dark", "exposure_s": 300.0, "temp_c": -10.0, "binning": 1},
            {"kind": "flat", "exposure_s": 1.5, "temp_c": -10.0, "binning": 1},
            {"kind": "darkflat", "exposure_s": 1.5, "temp_c": -10.0, "binning": 1}],
        "flat_without_darkflat": "bias-only flat calibration leaves 0.02*1.5 = 0.03 ADU of 28000 -> residual << 1 %",
        "calibrate_light1": "(L - mbias - (mdark - mbias)*0.6) / (mflat_cal / median(mflat_cal)); compare <= 1e-5 rel",
    }, f"{truth}/s2_enrich.json")


def enrich_s3(truth, f, tr, trails):
    Y, X = np.mgrid[0:H1, 0:W1]
    d1x, d1y = tr[0]["dx"], tr[0]["dy"]
    out = []
    for i, kind in sorted(trails.items()):
        fr = tr[i]
        a, b = (0.35, 40 + 25 * (i - 5)) if kind == "plane" else (-0.8, 350)
        amp = 1500 if kind == "plane" else 900
        sig_bg = math.sqrt(fr["sky"] + 36.0)  # Poisson(sky) + read 6 ADU
        dmax = 1.2 * math.sqrt(2 * math.log(amp / (3 * sig_bg)))
        d = np.abs(Y - (a * X + b)) / math.sqrt(1 + a * a)
        n_frame = int((d <= dmax).sum())
        # same line in frame-1 coordinates: p_ref = p_frame - d_i + d_1
        ox, oy = fr["dx"] - d1x, fr["dy"] - d1y
        b_ref = b + a * ox - oy
        dr = np.abs(Y - (a * X + b_ref)) / math.sqrt(1 + a * a)
        cov = (X + ox >= 0) & (X + ox <= W1 - 1) & (Y + oy >= 0) & (Y + oy <= H1 - 1)
        out.append({"frame": i + 1, "file": fr["file"], "kind": kind, "amp_adu": amp, "sigma_px": 1.2,
                    "line_frame": {"a": a, "b": b, "form": "y = a*x + b (0-based pixel centres)"},
                    "line_frame1_coords": {"a": a, "b": round(b_ref, 4)},
                    "bg_sigma_adu": round(sig_bg, 3), "trail_halfwidth_px_3sigma": round(dmax, 4),
                    "trail_pixels_3sigma_frame": n_frame,
                    "trail_pixels_3sigma_frame1_grid": int(((dr <= dmax) & cov).sum())})
    ref = f.render(W1, H1, (0, 0, 0, False), 3.2, 0)
    patches = []
    for y0 in range(16, H1 - 48, 16):  # 2026-12-11 size cap: 32 px patches on the 512x384 frames (was 64 on 1024x768)
        for x0 in range(16, W1 - 48, 16):
            if ref[max(0, y0 - 12):y0 + 44, max(0, x0 - 12):x0 + 44].max() < 0.5:
                patches.append([x0, y0, 32, 32])
    _dump({"trails": out, "trail_pixel_definition": "trail adds >= 3 x background sigma (Poisson sky + 6 ADU read)",
           "star_free_patches_xywh_sky": patches[:10],
           "patch_note": "sky coords (zero transform); add a frame's dx,dy for its own pixels; 12 px margin covers |d|<=8",
           "normal_frames": [fr["file"] for fr in tr if not fr["trail"]]}, f"{truth}/s3_enrich.json")


def enrich_s4(truth, tr):
    bad = [fr for fr in tr if fr["bad"]]
    half = [fr["file"] for fr in tr if fr["half_cloud"]]
    by = {k: [fr["file"] for fr in tr if fr["bad"] == k] for k in ("cloud", "wind", "trail")}
    f41 = tr[40]
    good = [i for i, fr in enumerate(tr) if not fr["bad"] and not fr["half_cloud"]]
    drop = next(i for i in good if i > 40)
    _dump({
        "night": "2026-10-24_M31_windy", "total": len(tr),
        "nights_row": {"half_cloud_kept": [len(tr), len(tr) - len(bad), len(bad)],
                       "half_cloud_rejected": [len(tr), len(tr) - len(bad) - 1, len(bad) + 1]},
        "bad_by_kind": by, "half_cloud": half,
        "frame41": {"file": f41["file"], "truth_bad": f41["bad"], "half_cloud": f41["half_cloud"]},
        "manual_drop_suggestion": {"frame": drop + 1, "file": tr[drop]["file"], "truth": "good frame"},
        "frame41_note": "frame 41 is a GOOD frame, so a manual keep on it changes nothing in the used set; a keep on "
                        "a truth-bad frame (manual_keep_bad_suggestion) is the stronger test",
        "manual_keep_bad_suggestion": next({"frame": i + 1, "file": fr["file"], "truth_bad": fr["bad"]}
                                           for i, fr in enumerate(tr) if fr["bad"] and i >= 40),
        "date_obs_order": "DATE-OBS = 2026-10-03T21:00:00 + i*190 s (generator quirk: date part is 2026-10-03/04 on "
                          "every night); strictly increasing with frame number",
        "max_reject": {"20%_of_60": 12, "warns_at_20%": False, "note": "8-9 rejections never exceed 20 %; "
                       "use --max-reject 10% (6) to trigger the warning"},
        "integration_time_s": {"half_cloud_kept": (len(tr) - len(bad)) * 180.0,
                               "half_cloud_rejected": (len(tr) - len(bad) - 1) * 180.0},
        "night_light_counts": NIGHT_LIGHT_COUNTS,
    }, f"{truth}/s4_enrich.json")


def _frame_corners_in_sky(t, w, h):
    dx, dy, rot, mirror = t
    th = math.radians(rot)
    c, s = math.cos(th), math.sin(th)
    pts = []
    for sx, sy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        u, v = sx - w / 2 - dx, sy - h / 2 - dy
        X, Y = c * u + s * v, -s * u + c * v  # R^T
        if mirror:
            X = -X
        pts.append((X + w / 2, Y + h / 2))
    return pts


def enrich_s5(truth, f, tr):
    def union(frames):
        pts = [p for fr in frames for p in _frame_corners_in_sky((fr["dx"], fr["dy"], fr["rot"], fr["mirror"]), W1, H1)]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        return {"bbox_sky_pixel_centres": [round(x0, 4), round(y0, 4), round(x1, 4), round(y1, 4)],
                "size_int": [int(math.ceil(x1) - math.floor(x0) + 1), int(math.ceil(y1) - math.floor(y0) + 1)],
                "size_float": [round(x1 - x0 + 1, 4), round(y1 - y0 + 1, 4)]}
    jonas = [fr for fr in tr if fr["file"].startswith("Jonas_flip/")]
    petra = [fr for fr in tr if fr["file"].startswith("Petra_altaz/")]
    inside = np.ones(len(f.x), bool)
    for fr in tr:
        dx, dy, rot, mirror = fr["dx"], fr["dy"], fr["rot"], fr["mirror"]
        th = math.radians(rot)
        X, Y = f.x - f.cx, f.y - f.cy
        if mirror:
            X = -X
        xs = math.cos(th) * X - math.sin(th) * Y + f.cx + dx
        ys = math.sin(th) * X + math.cos(th) * Y + f.cy + dy
        inside &= (xs >= 10) & (xs < W1 - 10) & (ys >= 10) & (ys < H1 - 10)  # 2026-12-11: 10/8 px (were 20/15 on 1024x768)
    cand = [i for i in range(len(f.x)) if inside[i] and 800 <= f.flux[i] <= 3e5 and _isolated(f, i, 8, 0.01)]
    cand.sort(key=lambda i: -f.flux[i])
    stars = [{"x": round(float(f.x[i]), 4), "y": round(float(f.y[i]), 4), "flux": round(float(f.flux[i]), 1)}
             for i in cand[:20]]
    _dump({
        "pierside_counts": {"EAST": sum(1 for fr in jonas if fr["rot"] == 0.0),
                            "WEST": sum(1 for fr in jonas if fr["rot"] == 180.0)},
        "rot_note": "flip frames rot 180 (= -180); compare modulo 360, tolerance 0.02 deg",
        "mirrored": [fr["file"] for fr in tr if fr["mirror"]],
        "canvas_union": {"jonas_flip": union(jonas), "petra_altaz_without_mirrored": union([fr for fr in petra if not fr["mirror"]]),
                         "note": "sky coords = zero transform; size is translation-invariant (±1 px rounding)"},
        "flux_stars_sky": stars,
        "flux_stars_note": "up to 20 brightest isolated (no star >1 % within 8 px), unsaturated (flux 800-3e5) stars that are >= 10 px "
                             "inside all 80 frames",
    }, f"{truth}/s5_enrich.json")


def enrich_s7(out, truth, f, tr):
    # correct per-star colours: s7.json zips the in-frame star list against f.color from index 0, which misaligns
    # the colours whenever a star outside the frame precedes it (most of them). These are the true ones.
    stars, white, cref = [], [], []
    for i in range(len(f.x)):
        if 8 <= f.x[i] < W1 - 8 and 8 <= f.y[i] < H1 - 8:
            c = float(f.color[i])
            s = {"x": round(float(f.x[i]), 4), "y": round(float(f.y[i]), 4), "flux": round(float(f.flux[i]), 1),
                 "r_over_g": round(c, 4), "b_over_g": round(1 / c, 4)}
            stars.append(s)
            if (2e3 <= f.flux[i] <= 3e5 and 10 <= f.x[i] < W1 - 10 and 10 <= f.y[i] < H1 - 10
                    and _isolated(f, i, 8, 0.02)):
                cref.append(s)
                if abs(c - 1) <= 0.05:
                    white.append(s)
    # stretch: 6 OSC frames whose driver wrote no BAYERPAT/ROWORDER; true pattern GRBG read top-down
    rng = np.random.default_rng(S7_NOBAYER_SEED)
    nb = []
    for i in range(6):
        t = (rng.uniform(-6, 6), rng.uniform(-6, 6), 0.0, False)
        rgb = {c: f.render(W1, H1, t, 3.4, 600, channel=c) for c in "RGB"}
        img = noisy(rng, 300 + bayer_mosaic(rgb, "GRBG"))
        name = f"M33_nb_{i + 1:03d}.fits"
        hdr = [(k, ("OSC camera (generic driver)" if k == "INSTRUME" else v), c)
               for k, v, c in common_hdr("LIGHT", 120, 0.0, ts(0, i, 125), obj="M33") if k != "FILTER"]
        write_fits(f"{out}/Petra_OSC_M33_nobayer/{name}", img, hdr)
        nb.append({"file": "Petra_OSC_M33_nobayer/" + name, "dx": t[0], "dy": t[1]})
    _dump({"ref_stars_true_colour": stars, "colour_reference_stars": cref, "white_reference_stars": white,
           "colour_check": "bright isolated unsaturated stars (flux 2e3-3e5): after balancing, median over these stars "
                           "of measured(R/G) / true(R/G) and measured(B/G) / true(B/G) = 1.00 +- 0.03; the field has "
                           "only the listed near-white star(s) bright enough for a direct 1.00 test",
           "white_def": "|R/G-1| <= 0.05, flux 2e3-3e5, isolated 8 px, >= 10 px from edges; expect R/G, B/G = listed "
                        "values (all within 1.00 +- 0.05) after correct balancing",
           "s7_json_colour_bug": "truth/s7.json r_over_g/b_over_g are misaligned with positions; use this file",
           "coords": "top-down sky coordinates, zero transform (as s7.json)",
           "nobayer_set": {"frames": nb, "true_pattern": "GRBG", "header": "no BAYERPAT, no ROWORDER, no flats",
                           "seed": S7_NOBAYER_SEED},
           "superpixel": f"half-res output {W1 // 2}x{H1 // 2}; per-channel flux of a star = its full-res flux within 0.5 %"},
          f"{truth}/s7_enrich.json")


def enrich_s8(truth, f, tr, hy, hx, ha, cold):
    cold_set = {(int(y), int(x)) for y, x in zip(*cold)}
    hot = {}
    for y, x, a in zip(hy, hx, ha):
        hot[(int(y), int(x))] = float(a) / 10  # duplicate positions: last write wins (numpy fancy +=)
    hot_only = sorted(k for k in hot if k not in cold_set)
    stars = [{"x": round(float(f.x[i]), 4), "y": round(float(f.y[i]), 4), "flux": round(float(f.flux[i]), 1)}
             for i in range(len(f.x)) if -12 <= f.x[i] < W1 + 12 and -12 <= f.y[i] < H1 + 12 and f.flux[i] >= 2000]
    _dump({
        "bad_column": {"x": S8_BAD_COLUMN, "offset_adu": S8_BAD_COLUMN_OFFSET, "rows": "all", "frames": "all 24",
                       "background_sigma_adu": round(math.sqrt(600 + 300 + 36), 2)},
        "hot_pixels_unique_xy": [[x, y] for y, x in hot_only],
        "hot_amp_adu_min": round(min(hot[k] for k in hot_only), 1),
        "cold_pixels_unique_xy": sorted([x, y] for y, x in cold_set),
        "hot_on_bad_column": sum(1 for y, x in hot_only if x == S8_BAD_COLUMN),
        "counts": {"hot_unique": len(hot_only), "cold_unique": len(cold_set),
                   "hot_drawn": len(hy), "cold_drawn": len(cold[0])},
        "star_cores_sky": stars,
        "star_core_note": "sky coords; a star's core in frame i is at (x+dx_i, y+dy_i) from s8.json; listed hot/cold "
                          "pixels within 2 px of a core of a star with flux >= 2000 count as star-core false positives",
        "drizzle_weight_sum": {"frames_x_input_pixels": len(tr) * W1 * H1, "tolerance": 0.005,
                               "convention": "each input pixel deposits total weight 1 (area-normalised)"},
    }, f"{truth}/s8_enrich.json")


def ts_club(i, step_s):
    t = i * step_s
    return f"2027-03-06T{20 + t // 3600:02d}:{(t // 60) % 60:02d}:{t % 60:02d}.000"


def night_s10(out, truth, rng, s1_dir):
    """Club members' folders (session-time). New stream: default_rng(seed + 10)."""
    import unicodedata
    f = Field(rng, W1, H1, 300, galaxy=False)

    def hdr(kind, exp, i, step, gain=120, offset=30, obj="M13", binning=1):
        h = common_hdr(kind, exp, -10.0, ts_club(i, step), obj=obj, binning=binning)
        return [(k, gain if k == "GAIN" else offset if k == "OFFSET" else v, c) for k, v, c in h]

    def light(pedestal=500.0, w=W1, h=H1):
        t = (rng.uniform(-6, 6), rng.uniform(-6, 6), 0.0, False)
        return noisy(rng, pedestal + f.render(w, h, t, 3.2, 800))

    issues = {}
    nfd_dir = unicodedata.normalize("NFD", "Sternhaufen M13 – Mai")
    names = []
    for i in range(8):
        nm = unicodedata.normalize("NFD", f"M13_Hütte_{i + 1:03d}.fits")
        write_fits(f"{out}/{nfd_dir}/{nm}", light(), hdr("LIGHT", 120, i, 125))
        names.append(nm)
    issues["nfd"] = {"folder": nfd_dir, "files": names, "issue": "NFD-decomposed folder and file names (u + U+0308)"}
    names = []
    for i in range(6):
        nm = f"Sabine_M13_{i + 1:03d}.fits"
        write_fits(f"{out}/Sabine_int32/{nm}", light(), hdr("LIGHT", 120, i, 125), bitpix=32)
        names.append(nm)
    write_fits(f"{out}/Sabine_8bit/Sabine_M13_preview.fits", light() / 256.0, hdr("LIGHT", 120, 0, 125), bitpix=8)
    issues["int32"] = {"folder": "Sabine_int32", "files": names, "bitpix": 32, "bzero": 2147483648,
                       "values": "ADU (same scale as the 16-bit frames)"}
    issues["bitpix8"] = {"folder": "Sabine_8bit", "files": ["Sabine_M13_preview.fits"], "expect": "refused, clear message"}
    write_fits(f"{out}/Uwe_one_frame/Uwe_M13_001.fits", light(), hdr("LIGHT", 120, 0, 125))
    issues["one_frame"] = {"folder": "Uwe_one_frame", "files": ["Uwe_M13_001.fits"], "issue": "one frame only"}
    lights, darks = [], []
    for i in range(6):
        nm = f"Petra_M13_{i + 1:03d}.fits"
        write_fits(f"{out}/Petra_gain/Lights/{nm}", light(500.0 + 0.02 * 120), hdr("LIGHT", 120, i, 125))
        lights.append(nm)
    for i in range(5):
        nm = f"Petra_dark_120s_g200_{i + 1:03d}.fits"
        write_fits(f"{out}/Petra_gain/Darks/{nm}", noisy(rng, np.full((H1, W1), 800.0 + 0.05 * 120)),
                   hdr("DARK", 120, 100 + i, 125, gain=200, offset=50))
        darks.append(nm)
    issues["gain_mismatch"] = {"folder": "Petra_gain", "lights": lights, "lights_gain_offset": [120, 30],
                               "darks": darks, "darks_gain_offset": [200, 50]}
    names = []
    for i in range(6):
        nm = f"Mixed_M13_{i + 1:03d}.fits"
        if i == 3:
            full = light()
            img = full.reshape(H1 // 2, 2, W1 // 2, 2).mean(axis=(1, 3))
            write_fits(f"{out}/Mixed_sizes/{nm}", img, hdr("LIGHT", 120, i, 125, binning=2))
            odd = nm
        else:
            write_fits(f"{out}/Mixed_sizes/{nm}", light(), hdr("LIGHT", 120, i, 125))
        names.append(nm)
    issues["mixed_sizes"] = {"folder": "Mixed_sizes", "files": names, "odd_one": odd, "odd_size": [W1 // 2, H1 // 2],
                             "night_size": [W1, H1]}
    s1 = sorted(fn for fn in os.listdir(s1_dir) if fn.endswith(".fits"))[:5]
    cube = []
    for i, fn in enumerate(s1):
        h, data = read_fits(os.path.join(s1_dir, fn))
        assert int(h["BITPIX"]) == 16, fn
        hh = common_hdr("LIGHT", 180, -10.0, ts(0, i, 190))
        write_fits(f"{out}/Klaus_float64/{fn}", data, hh, bitpix=-64)
        write_fits(f"{out}/Klaus_float32_copies/{fn}", data, hh, bitpix=-32)
        cube.append(data)
    write_fits(f"{out}/Cube_M31/M31_cube_frames1-5.fits", np.stack(cube), common_hdr("LIGHT", 180, -10.0, ts(0, 0, 190)))
    issues["float64"] = {"folder": "Klaus_float64", "copies_folder": "Klaus_float32_copies", "files": s1,
                         "source": "s1 frames 1-5 (BITPIX 16 integers, so -64 and -32 hold identical values)",
                         "max_rel_diff": 0.0}
    issues["cube"] = {"file": "Cube_M31/M31_cube_frames1-5.fits", "NAXIS3": 5, "frames_in_order": s1,
                      "expect": "split == the 5 single s1 frames exactly; stack equals stack of those 5"}
    issues["doctor_expect"] = {"Petra_gain": "gain/offset mismatch naming files", "Uwe_one_frame": "one frame only",
                               "Mixed_sizes": "mixed sizes naming " + odd, "2026-10-24_M31_windy": "no problems",
                               "exit_codes_suggested": {"clean": 0, "warnings": 1, "errors": 2}}
    os.makedirs(truth, exist_ok=True)
    _dump(issues, f"{truth}/s10.json")


NIGHTS = {"s1": "2026-10-03_M31", "s2": "2026-10-11_M31_calibrated", "s3": "2026-10-17_M31_planes",
          "s4": "2026-10-24_M31_windy", "s5": "2026-11-02_NGC7000_flip", "s6": "2026-11-20_IC1805_newcam",
          "s7": "2026-12-01_Petra_OSC", "s8": "2027-01-09_M13_no_darks", "s10": "2027-03-06_club_night"}
FUNCS = {"s1": night_s1, "s2": night_s2, "s3": night_s3, "s4": night_s4, "s5": night_s5, "s6": night_s6,
         "s7": night_s7, "s8": night_s8, "s10": None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--night", required=True, choices=sorted(NIGHTS))
    ap.add_argument("--out", required=True, help="parent sky/ folder (a dated subfolder is created) or exact dir for s6")
    ap.add_argument("--truth", required=True)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--no-enrich", action="store_true",
                    help="reproduce the pre-2026-12-07 output exactly (no *_enrich.json, no new fixture files, no s8 bad column)")
    ap.add_argument("--s1-dir", default=None, help="s10 only: folder with the s1 frames (default <out>/2026-10-03_M31)")
    a = ap.parse_args()
    global ENRICH
    ENRICH = not a.no_enrich
    if a.night == "s10":
        if not ENRICH:
            ap.error("s10 exists only in the enriched generator")
        night_s10(os.path.join(a.out, NIGHTS["s10"]), a.truth, np.random.default_rng(a.seed + 10),
                  a.s1_dir or os.path.join(a.out, NIGHTS["s1"]))
        return
    folder, fn = NIGHTS[a.night], FUNCS[a.night]
    rng = np.random.default_rng(a.seed + int(a.night[1:]))
    os.makedirs(a.truth, exist_ok=True)
    out = a.out if a.night == "s6" else os.path.join(a.out, folder)
    fn(out, a.truth, rng)


if __name__ == "__main__":
    main()
