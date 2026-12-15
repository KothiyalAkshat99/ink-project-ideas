"""Texture, tile cutting, 16-bit TIFF writing and a reference phase correlation (numpy + stdlib only)."""
import struct
import numpy as np

TILE, OVL = 256, 32
STEP = TILE - OVL           # 224 px nominal grid step
PX_UM = 0.65                # 10x objective on a 6.5 um camera


def tissue(h, w, rng, grid=None):
    """Cell-like blobs, a few fibres and smooth background, float in counts (16-bit range)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    img = 900 + 300 * np.sin(xx / 97.0 + 0.7) * np.cos(yy / 131.0)
    n = int(h * w / 250)
    cx, cy = rng.uniform(0, w, n), rng.uniform(0, h, n)
    rad, amp = rng.uniform(2, 6, n), rng.uniform(1500, 9000, n)
    for x0, y0, r, a in zip(cx, cy, rad, amp):
        x1, x2, y1, y2 = int(max(0, x0 - 3 * r)), int(min(w, x0 + 3 * r + 1)), int(max(0, y0 - 3 * r)), int(min(h, y0 + 3 * r + 1))
        sub = (xx[y1:y2, x1:x2] - x0) ** 2 + (yy[y1:y2, x1:x2] - y0) ** 2
        img[y1:y2, x1:x2] += a * np.exp(-sub / (2 * r * r))
    for k in range(int(h * w / 60000) + 2):
        x0, y0, ang = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0, np.pi)
        d = np.abs((xx - x0) * np.sin(ang) - (yy - y0) * np.cos(ang))
        img += 2500 * np.exp(-d * d / 8.0)
    if grid is not None:   # a calibration-grid-like periodic patch replaces the tissue
        x1, x2, y1, y2, period = grid
        gx = (np.cos(2 * np.pi * xx[y1:y2, x1:x2] / period) > 0.6)
        gy = (np.cos(2 * np.pi * yy[y1:y2, x1:x2] / period) > 0.6)
        img[y1:y2, x1:x2] = 1200 + 14000 * (gx | gy)
    return img


def vignette(cx=0.42, cy=0.45, depth=0.35):
    yy, xx = np.mgrid[0:TILE, 0:TILE].astype(np.float64)
    r2 = ((xx - cx * TILE) ** 2 + (yy - cy * TILE) ** 2) / ((TILE / 2) ** 2 * 2)
    return 1.0 - depth * r2


def cut(base, x, y, rng, gain=1.0, vig=None, noise=40.0):
    t = base[y:y + TILE, x:x + TILE].astype(np.float64) * gain
    if vig is not None:
        t = t * vig
    if noise:
        t = t + rng.normal(0, noise, t.shape)
    return np.clip(np.rint(t), 0, 65535).astype(np.uint16)


def write_tiff(path, a, desc=None):
    """Baseline little-endian TIFF, 16-bit grey, uncompressed, one strip."""
    a = np.ascontiguousarray(a, dtype="<u2")
    h, w = a.shape
    data = a.tobytes()
    entries = [(256, 4, 1, w), (257, 4, 1, h), (258, 3, 1, 16), (259, 3, 1, 1), (262, 3, 1, 1),
               (273, 4, 1, 0), (277, 3, 1, 1), (278, 4, 1, h), (279, 4, 1, len(data)), (284, 3, 1, 1),
               (339, 3, 1, 1)]
    extra = b""
    if desc:
        extra = desc.encode("ascii") + b"\0"
        entries.append((270, 2, len(extra), 0))
    entries.sort()
    n = len(entries)
    ifd_off = 8
    after_ifd = ifd_off + 2 + 12 * n + 4
    desc_off = after_ifd
    data_off = desc_off + len(extra) + (len(extra) & 1)
    out = bytearray(b"II*\0" + struct.pack("<I", ifd_off) + struct.pack("<H", n))
    for tag, typ, cnt, val in entries:
        if tag == 273:
            val = data_off
        if tag == 270:
            val = desc_off
        if typ == 3 and cnt == 1:
            out += struct.pack("<HHIHH", tag, typ, cnt, val, 0)
        else:
            out += struct.pack("<HHII", tag, typ, cnt, val)
    out += struct.pack("<I", 0)
    out += extra + (b"\0" if len(extra) & 1 else b"")
    out += data
    with open(path, "wb") as fh:
        fh.write(out)


def highpass(x, k=4):
    """x minus its (2k+1)^2 box mean (edge-clamped): removes background and vignetting before matching."""
    x = x.astype(np.float64)
    p = np.pad(x, k + 1, mode="edge")
    c = p.cumsum(0).cumsum(1)
    n = 2 * k + 1
    box = (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n])[:x.shape[0], :x.shape[1]] / (n * n)
    return x - box


def ncc_search(a, b, ox, oy, rng=12):
    """Reference measurement: tile b sits at (ox+dx, oy+dy) in tile a's pixel frame; Pearson correlation of the true
    overlap for every integer (dx, dy) within +-rng. Returns (dx, dy, best, second/best) where second is the best
    local maximum more than 2 px (Chebyshev) from the best."""
    a, b = highpass(a), highpass(b)
    h, w = a.shape
    sc = np.full((2 * rng + 1, 2 * rng + 1), -np.inf)
    for j, dy in enumerate(range(-rng, rng + 1)):
        for i, dx in enumerate(range(-rng, rng + 1)):
            x0, y0 = ox + dx, oy + dy
            ax1, ax2, ay1, ay2 = max(0, x0), min(w, x0 + w), max(0, y0), min(h, y0 + h)
            if ax2 - ax1 < 8 or ay2 - ay1 < 8:
                continue
            pa = a[ay1:ay2, ax1:ax2].ravel()
            pb = b[ay1 - y0:ay2 - y0, ax1 - x0:ax2 - x0].ravel()
            pa = pa - pa.mean(); pb = pb - pb.mean()
            sc[j, i] = float(pa @ pb / (np.sqrt((pa @ pa) * (pb @ pb)) + 1e-12))
    j, i = np.unravel_index(np.argmax(sc), sc.shape)
    best = sc[j, i]
    second = -1.0
    for jj in range(1, sc.shape[0] - 1):
        for ii in range(1, sc.shape[1] - 1):
            if max(abs(jj - j), abs(ii - i)) <= 2:
                continue
            v = sc[jj, ii]
            if v > second and v >= sc[jj - 1:jj + 2, ii - 1:ii + 2].max():
                second = v
    return int(i - rng), int(j - rng), round(float(best), 4), round(float(max(second, 0.0) / best), 3)
