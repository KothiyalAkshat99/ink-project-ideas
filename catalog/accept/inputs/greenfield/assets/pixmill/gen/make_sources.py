#!/usr/bin/env python3
"""Synthesise the source pictures every pixmill master is cut from (own work, no downloads, no network).

  python3 -I gen/make_sources.py --out samples/_sources [--seed 1885]

Writes (never staged into a project: `_sources/` is a private asset folder):
- scans/album_01.jpg .. album_12.jpg: 12 "album card" scans, ~3720x3000, an old sepia print mounted on a cream
  card with a thin rule and a caption line (stand-ins for a society's 1880s album cards);
- scans/vista_01.jpg .. vista_09.jpg: 9 sepia prints (river, bridge arches, houses on a slope, hills),
  847x655 .. 1600x1193; vista_05 is greyscale (L), like a scanned postcard;
- photos/foto_01.png .. foto_12.png: 12 colour photographs 768x512 (sky, hills, houses, river, boats);
  foto_11 and foto_12 have an almost white overcast sky (the s9 "full-bleed photo with a white sky" decoys).
Everything is drawn from numpy noise + Pillow shapes with a fixed seed per file: deterministic for a given
numpy/Pillow (checked with numpy 2.3.5, Pillow 12.1.1). Needs numpy + Pillow only.
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw

ALBUM_SIZES = [(3720, 3012), (3713, 2987), (3713, 3006), (3725, 2994), (3725, 2994), (3725, 2994), (3725, 2994),
               (3725, 2994), (3725, 2994), (3749, 2994), (3717, 2992), (3720, 2992)]
VISTA_SIZES = [(1326, 1081), (847, 655), (1325, 1029), (1600, 1193), (1547, 1000), (1327, 998), (1325, 1061),
               (1325, 1054), (1324, 1029)]


def noise(rng, h, w, cells, octaves=5, gain=0.5):
    """Fractal value noise in about [-1, 1], float32, made by bicubic upsampling of random grids."""
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for k in range(octaves):
        gh = max(2, int(cells * 2 ** k * h / max(h, w)) + 2)
        gw = max(2, int(cells * 2 ** k * w / max(h, w)) + 2)
        g = rng.standard_normal((gh, gw)).astype(np.float32)
        up = np.asarray(Image.fromarray(g, "F").resize((w, h), Image.BICUBIC), np.float32)
        out += amp * up
        tot += amp
        amp *= gain
    return out / tot


def ridge(rng, w, base, amp, cells=6):
    """1-D height profile (pixels) for a hill line."""
    n = noise(rng, 1, w, cells, octaves=5)[0]
    return base + amp * n


def scene(rng, w, h, white_sky=False):
    """A photo-like landscape: sky, clouds, two hill lines, houses, optional river with reflections and a bridge."""
    yy = np.arange(h, dtype=np.float32)[:, None]
    hor = h * rng.uniform(0.33, 0.52)
    img = np.zeros((h, w, 3), np.float32)
    # sky
    if white_sky:
        top, bot = np.array([236, 238, 240], np.float32), np.array([250, 250, 248], np.float32)
    else:
        top = np.array([rng.uniform(60, 110), rng.uniform(110, 150), rng.uniform(170, 215)], np.float32)
        bot = np.array([rng.uniform(190, 215), rng.uniform(205, 222), rng.uniform(220, 235)], np.float32)
    t = np.clip(yy / max(hor, 1), 0, 1)[..., None]
    img[:] = top * (1 - t) + bot * t
    cl = noise(rng, h, w, 4, octaves=6)
    cl = np.clip((cl - rng.uniform(0.0, 0.25)) * 2.5, 0, 1)[..., None] * (0.25 if white_sky else 0.8)
    img = img * (1 - cl) + 245 * cl
    xs = np.arange(w)
    # far hills
    far = ridge(rng, w, hor - h * 0.06, h * 0.07)
    farc = np.array([rng.uniform(110, 140), rng.uniform(125, 150), rng.uniform(135, 160)], np.float32)
    m = (yy >= far[None, :])
    img[m] = img[m] * 0.35 + farc * 0.65
    # near land with texture
    near = ridge(rng, w, hor + h * 0.02, h * 0.10, cells=4)
    land = np.array([rng.uniform(70, 120), rng.uniform(90, 130), rng.uniform(40, 80)], np.float32)
    tex = noise(rng, h, w, 40, octaves=4)[..., None]
    m2 = (yy >= near[None, :])
    lc = land * (1 + 0.25 * tex) + (yy / h)[..., None] * 20
    img = np.where(m2[..., None], lc, img)
    has_river = rng.uniform() < 0.7
    river_top = int(h * rng.uniform(0.68, 0.8)) if has_river else h
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    dr = ImageDraw.Draw(im)
    # houses on the slope
    nh = int(rng.integers(5, 16))
    for _ in range(nh):
        bw = int(w * rng.uniform(0.03, 0.08))
        bh = int(h * rng.uniform(0.06, 0.18))
        x0 = int(rng.uniform(0, w - bw))
        base = int(min(river_top - 2, near[min(w - 1, x0 + bw // 2)] + h * rng.uniform(0.02, 0.2)))
        y0 = base - bh
        col = tuple(int(c) for c in rng.uniform([150, 120, 90], [245, 230, 200]))
        dr.rectangle([x0, y0, x0 + bw, base], fill=col, outline=(60, 50, 45))
        roof = tuple(int(c) for c in rng.uniform([120, 50, 30], [180, 90, 60]))
        dr.polygon([(x0 - 3, y0), (x0 + bw + 3, y0), (x0 + bw // 2, y0 - int(bh * rng.uniform(0.2, 0.45)))], fill=roof)
        ww = max(2, bw // 7)
        for wy in range(y0 + bh // 6, base - bh // 5, max(4, bh // 4)):
            for wx in range(x0 + ww, x0 + bw - ww, max(4, 2 * ww)):
                dr.rectangle([wx, wy, wx + ww, wy + max(2, bh // 9)], fill=(45, 40, 40))
    arr = np.asarray(im, np.float32).copy()
    if has_river:
        rh = h - river_top
        src = arr[max(0, river_top - rh):river_top][::-1]
        if src.shape[0] < rh:
            src = np.concatenate([src, np.repeat(src[-1:], rh - src.shape[0], 0)], 0)
        shift = (noise(rng, rh, 1, 8, octaves=3)[:, 0] * w * 0.004).astype(np.int64)
        refl = np.stack([np.roll(src[i], int(shift[i]), axis=0) for i in range(rh)], 0)
        water = np.array([rng.uniform(50, 80), rng.uniform(80, 110), rng.uniform(100, 130)], np.float32)
        ripple = noise(rng, rh, w, 60, octaves=3)[..., None]
        arr[river_top:] = refl * 0.45 + water * 0.55 + ripple * 14
        imb = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
        dr = ImageDraw.Draw(imb)
        if rng.uniform() < 0.6:   # a bridge: deck + arches over the river
            deck = int(river_top - h * rng.uniform(0.05, 0.12))
            dc = (70, 62, 58)
            dr.rectangle([0, deck, w, deck + max(3, h // 80)], fill=dc)
            na = int(rng.integers(1, 4))
            for k in range(na):
                cx = w * (k + 0.5) / na
                rx = w / na * rng.uniform(0.35, 0.48)
                dr.arc([cx - rx, deck, cx + rx, river_top + (river_top - deck)], 180, 360, fill=dc,
                       width=max(3, h // 60))
                dr.rectangle([cx + rx - h // 70, deck, cx + rx + h // 70, river_top + 2], fill=dc)
        for _ in range(int(rng.integers(0, 4))):   # boats
            bx, by = int(rng.uniform(0, w * 0.9)), int(rng.uniform(river_top + 4, h - 10))
            bl = int(w * rng.uniform(0.03, 0.07))
            dr.polygon([(bx, by), (bx + bl, by), (bx + int(bl * 0.85), by + max(3, bl // 5)),
                        (bx + int(bl * 0.15), by + max(3, bl // 5))], fill=(90, 50, 35))
            dr.line([(bx + bl // 2, by), (bx + bl // 2, by - bl)], fill=(60, 45, 40), width=max(1, bl // 25))
        arr = np.asarray(imb, np.float32).copy()
    # light, grain
    vig = noise(rng, h, w, 2, octaves=2)[..., None]
    arr = arr * (1 + 0.06 * vig) + rng.normal(0, 2.5, arr.shape).astype(np.float32)
    return np.clip(arr, 0, 255)


def old_print(rng, rgb, strength=1.0):
    """Sepia, lower contrast, vignette, grain and a few specks: an 1880s albumen print scanned."""
    h, w = rgb.shape[:2]
    g = (rgb @ np.array([0.299, 0.587, 0.114], np.float32)) / 255.0
    g = 0.12 + 0.78 * g
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    g = g * (1 - 0.22 * strength * np.clip(r2 - 0.3, 0, 1))
    g = g + rng.normal(0, 0.018, g.shape).astype(np.float32)
    tone = np.array([1.07, 0.96, 0.78], np.float32)
    out = np.clip(g[..., None] * tone * 255, 0, 255)
    for _ in range(int(rng.integers(10, 40))):
        x, y, r = int(rng.uniform(0, w)), int(rng.uniform(0, h)), int(rng.uniform(1, max(2, w / 600)))
        out[max(0, y - r):y + r, max(0, x - r):x + r] = 40 if rng.uniform() < 0.5 else 235
    return out


def album_card(rng, w, h, k):
    card = np.empty((h, w, 3), np.float32)
    card[:] = np.array([228, 216, 188], np.float32)
    card *= (1 + 0.035 * noise(rng, h, w, 30, octaves=4))[..., None]
    mx, my = int(w * rng.uniform(0.09, 0.13)), int(h * rng.uniform(0.08, 0.11))
    pw, ph = w - 2 * mx, int((h - 2 * my) * 0.86)
    photo = old_print(rng, scene(rng, pw, ph))
    card[my:my + ph, mx:mx + pw] = photo
    im = Image.fromarray(card.astype(np.uint8), "RGB")
    dr = ImageDraw.Draw(im)
    dr.rectangle([mx - 14, my - 14, mx + pw + 14, my + ph + 14], outline=(120, 95, 70), width=4)
    ty = my + ph + int(h * 0.03)
    for i in range(int(rng.integers(14, 30))):   # handwritten caption: short ink strokes
        x = int(w * 0.3 + i * w * 0.014)
        dr.line([(x, ty + int(rng.uniform(0, 12))), (x + int(w * 0.01), ty + int(rng.uniform(0, 22)))],
                fill=(70, 55, 45), width=5)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=1885)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "scans"), exist_ok=True)
    os.makedirs(os.path.join(a.out, "photos"), exist_ok=True)
    for k, (w, h) in enumerate(ALBUM_SIZES, 1):
        rng = np.random.default_rng([a.seed, 1, k])
        album_card(rng, w, h, k).save(os.path.join(a.out, "scans", f"album_{k:02d}.jpg"), "JPEG", quality=90,
                                      dpi=(400, 400))
    for k, (w, h) in enumerate(VISTA_SIZES, 1):
        rng = np.random.default_rng([a.seed, 2, k])
        im = Image.fromarray(old_print(rng, scene(rng, w, h)).astype(np.uint8), "RGB")
        if k == 5:
            im = im.convert("L")
        im.save(os.path.join(a.out, "scans", f"vista_{k:02d}.jpg"), "JPEG", quality=92, dpi=(72, 72))
    for k in range(1, 13):
        rng = np.random.default_rng([a.seed, 3, k])
        arr = scene(rng, 768, 512, white_sky=k >= 11)
        Image.fromarray(arr.astype(np.uint8), "RGB").save(os.path.join(a.out, "photos", f"foto_{k:02d}.png"), "PNG")
    print("33 sources in", a.out)


if __name__ == "__main__":
    main()
