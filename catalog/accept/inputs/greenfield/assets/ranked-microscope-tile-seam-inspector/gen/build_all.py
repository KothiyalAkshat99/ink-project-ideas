#!/usr/bin/env python3
"""Build every seamcheck fixture (samples/) and truth file (truth/). numpy + stdlib, deterministic.

python3 -I gen/build_all.py      (run from the asset folder or anywhere)
Seeds: 101 (s1), 202 (s2), 404 (s4), 505 (s5), 606 (s6), 808 (s8). Tiles 256x256, 32 px nominal overlap, 0.65 um/px.
"""
import sys
sys.dont_write_bytecode = True
import hashlib, json, shutil
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tiles as tl   # noqa: E402

ROOT = HERE.parent
S, T = ROOT / "samples", ROOT / "truth"
TILE, OVL, STEP, PX = tl.TILE, tl.OVL, tl.STEP, tl.PX_UM
STAGE0 = (12450.00, 8830.00)    # stage X, Y of the first tile centre-free origin, um (stage Y points up)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def grid_names(rows, cols, prefix, snake=False):
    names, k = {}, 1
    for r in range(rows):
        cs = range(cols) if not (snake and r % 2) else range(cols - 1, -1, -1)
        for c in cs:
            names[(r, c)] = "%s_s%03d.tif" % (prefix, k)
            k += 1
    return names


def positions_csv(path, names, rows, cols):
    """Nominal positions as the microscope software exports them (stage um, Y up), in acquisition order."""
    lines = ["Index,Name,X [µm],Y [µm],Z [µm]"]
    order = sorted(names.items(), key=lambda kv: kv[1])
    for i, ((r, c), n) in enumerate(order):
        x = STAGE0[0] + c * STEP * PX
        y = STAGE0[1] - r * STEP * PX
        lines.append("%d,%s,%.2f,%.2f,%.2f" % (i + 1, n[:-4], x, y, 1502.40 + 0.35 * ((r + c) % 3)))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_set(folder, rows, cols, prefix, seed, err=None, gains=None, vig=None, grid=None, snake=False, skip=(),
             noise=40.0):
    rng = np.random.default_rng(seed)
    err = err or {}
    gains = gains or {}
    H = rows * STEP + OVL + 40
    W = cols * STEP + OVL + 40
    base = tl.tissue(H, W, rng, grid=grid)
    names = grid_names(rows, cols, prefix, snake)
    d = S / folder
    d.mkdir(parents=True, exist_ok=True)
    pos = {}
    for r in range(rows):
        for c in range(cols):
            ex, ey = err.get((r, c), (0, 0))
            x, y = 12 + c * STEP + ex, 12 + r * STEP + ey
            pos[(r, c)] = (x, y)
            t = tl.cut(base, x, y, rng, gain=gains.get((r, c), 1.0), vig=vig, noise=noise)
            if (r, c) in skip:
                continue
            tl.write_tiff(d / names[(r, c)], t, desc="seamcheck test tile %s r%d c%d" % (names[(r, c)], r, c))
    positions_csv(d / "positions.csv", names, rows, cols)
    x0, y0 = pos[(0, 0)]
    rel = {names[k]: [v[0] - x0, v[1] - y0] for k, v in pos.items()}
    return names, pos, rel, base


def seams(names, pos, rows, cols):
    out = []
    for r in range(rows):
        for c in range(cols):
            for dr, dc in ((0, 1), (1, 0)):
                if r + dr < rows and c + dc < cols:
                    a, b = (r, c), (r + dr, c + dc)
                    dev = [pos[b][0] - pos[a][0] - dc * STEP, pos[b][1] - pos[a][1] - dr * STEP]
                    out.append({"a": names[a][:-4], "b": names[b][:-4], "dir": "h" if dc else "v", "dev_px": dev})
    return out


def ref_ratios(folder, names, rows, cols, pos=None):
    """Reference measurement for every seam (tiles read back from disk); asserts it recovers the true deviation."""
    def rd(n):
        b = (S / folder / n).read_bytes()
        return np.frombuffer(b[-TILE * TILE * 2:], dtype="<u2").reshape(TILE, TILE)
    res = {}
    for r in range(rows):
        for c in range(cols):
            for dr, dc in ((0, 1), (1, 0)):
                if r + dr < rows and c + dc < cols:
                    try:
                        a, b = rd(names[(r, c)]), rd(names[(r + dr, c + dc)])
                    except FileNotFoundError:
                        continue
                    dx, dy, best, ratio = tl.ncc_search(a, b, dc * STEP, dr * STEP)
                    k = "%s|%s" % (names[(r, c)][:-4], names[(r + dr, c + dc)][:-4])
                    res[k] = {"dx": dx, "dy": dy, "ncc": best, "ratio": ratio}
                    if pos is not None:
                        res[k]["true"] = [pos[(r + dr, c + dc)][0] - pos[(r, c)][0] - dc * STEP,
                                          pos[(r + dr, c + dc)][1] - pos[(r, c)][1] - dr * STEP]
    return res


def main():
    for d in ("s1", "s2", "s4", "s5", "s6", "s7", "s8", "s10"):
        shutil.rmtree(S / "scans" / d, ignore_errors=True)
    for d in ("scans", "notes", "fiji"):
        (S / d).mkdir(parents=True, exist_ok=True)
    truth = {"tile": TILE, "overlap": OVL, "step": STEP, "px_um": PX}

    # s1: 2x2, nominal
    n1, p1, rel1, _ = make_set("scans/s1", 2, 2, "kidney_10x", 101)
    (S / "scans/s1/README_positions.txt").write_text(
        "Positions exported from the microscope software (ND acquisition > Export positions), one row per tile in\n"
        "acquisition order. X and Y are stage coordinates in micrometres at the tile's top-left corner; stage Y\n"
        "increases towards the top of the image. Camera 2048 x 2048 binned to 256 x 256 for these test scans,\n"
        "10x objective: 0.65 um per pixel. Tiles are 16-bit greyscale TIFF.\n")
    truth["s1"] = {"tiles": 4, "width": TILE, "height": TILE, "bits": 16,
                   "positions_px": {n[:-4]: [c * STEP, r * STEP] for (r, c), n in n1.items()},
                   "s004_um": [STAGE0[0] + STEP * PX, STAGE0[1] - STEP * PX], "step_um": round(STEP * PX, 2)}

    # s2: 2x2 with s002 off by (+2, +1) px
    n2, p2, rel2, _ = make_set("scans/s2", 2, 2, "liver_10x", 202, err={(0, 1): (2, 1)})
    truth["s2"] = {"seams": seams(n2, p2, 2, 2), "off_tile": "liver_10x_s002", "ref": ref_ratios("scans/s2", n2, 2, 2, p2)}

    # s4: 2x2 with vignetting and gains, plus a flat-field image
    vig = tl.vignette()
    g4 = {(0, 0): 1.00, (0, 1): 1.00, (1, 0): 1.15, (1, 1): 0.92}
    n4, p4, rel4, base4 = make_set("scans/s4", 2, 2, "lung_20x", 404, gains=g4, vig=vig)
    rng = np.random.default_rng(4040)
    flat = np.clip(np.rint(30000 * vig + rng.normal(0, 25, vig.shape)), 0, 65535).astype(np.uint16)
    tl.write_tiff(S / "scans/s4/flatfield_10x.tif", flat, desc="flat field, fluorescent slide, 10x, 50 frames averaged")
    def ratio(a, b, ff):
        ta = np.frombuffer((S / "scans/s4" / n4[a]).read_bytes()[-TILE * TILE * 2:], "<u2").reshape(TILE, TILE).astype(float)
        tb = np.frombuffer((S / "scans/s4" / n4[b]).read_bytes()[-TILE * TILE * 2:], "<u2").reshape(TILE, TILE).astype(float)
        if ff:
            ta, tb = ta / vig, tb / vig
        if a[0] == b[0]:
            sa, sb = ta[:, STEP:], tb[:, :OVL]
        else:
            sa, sb = ta[STEP:, :], tb[:OVL, :]
        return float(np.median(sb / sa))
    truth["s4"] = {"gains": {n4[k][:-4]: v for k, v in g4.items()},
                   "seam_ratio_true": {"%s|%s" % (n4[a][:-4], n4[b][:-4]): round(g4[b] / g4[a], 4)
                                       for a, b in (((0, 0), (0, 1)), ((0, 0), (1, 0)), ((0, 1), (1, 1)), ((1, 0), (1, 1)))},
                   "seam_ratio_flat_median": {"%s|%s" % (n4[a][:-4], n4[b][:-4]): round(ratio(a, b, True), 4)
                                              for a, b in (((0, 0), (0, 1)), ((0, 0), (1, 0)), ((0, 1), (1, 1)), ((1, 0), (1, 1)))},
                   "seam_ratio_no_flat_median": {"%s|%s" % (n4[a][:-4], n4[b][:-4]): round(ratio(a, b, False), 4)
                                                 for a, b in (((0, 0), (0, 1)), ((0, 0), (1, 0)), ((0, 1), (1, 1)), ((1, 0), (1, 1)))}}

    # s5: 4x4 snake, row 2 slipped +6 px in x
    err5 = {(2, c): (6, 0) for c in range(4)}
    n5, p5, rel5, _ = make_set("scans/s5", 4, 4, "brain_10x", 505, err=err5, snake=True)
    sm5 = seams(n5, p5, 4, 4)
    truth["s5"] = {"positions_px": {k[:-4] if k.endswith(".tif") else k: v for k, v in rel5.items()},
                   "bad_seams": sorted("%s|%s" % (s["a"], s["b"]) for s in sm5 if s["dev_px"] != [0, 0]),
                   "n_bad": sum(1 for s in sm5 if s["dev_px"] != [0, 0]), "n_seams": len(sm5),
                   "ref": ref_ratios("scans/s5", n5, 4, 4, p5)}

    # s6: 3x3 with a calibration-grid patch over the r1c1|r1c2 seam; r1c2 off by (+3, -2)
    grid = (12 + 2 * STEP - 20, 12 + 2 * STEP + OVL + 20, 12 + STEP + OVL + 6, 12 + 2 * STEP - 6, 8)
    n6, p6, rel6, _ = make_set("scans/s6", 3, 3, "grid_10x", 606, err={(1, 2): (3, -2)}, grid=grid)
    ref6 = ref_ratios("scans/s6", n6, 3, 3, p6)
    amb = sorted(k for k, v in ref6.items() if v["ratio"] >= 0.7)
    truth["s6"] = {"positions_px": {k[:-4]: v for k, v in rel6.items()}, "ambiguous": amb, "ref": ref6,
                   "max_other_ratio": max(v["ratio"] for k, v in ref6.items() if k not in amb)}

    # s7: two flat tiles for the blend profile (A 1000, B 3000), exact nominal overlap, no noise
    d7 = S / "scans/s7"
    d7.mkdir(parents=True, exist_ok=True)
    tl.write_tiff(d7 / "blendtest_s001.tif", np.full((TILE, TILE), 1000, np.uint16), desc="flat 1000")
    tl.write_tiff(d7 / "blendtest_s002.tif", np.full((TILE, TILE), 3000, np.uint16), desc="flat 3000")
    (d7 / "positions.csv").write_text("Index,Name,X [µm],Y [µm],Z [µm]\n1,blendtest_s001,%.2f,%.2f,1500.00\n2,blendtest_s002,%.2f,%.2f,1500.00\n"
                                      % (STAGE0[0], STAGE0[1], STAGE0[0] + STEP * PX, STAGE0[1]), encoding="utf-8")
    q = 8   # 8 px into the 32 px overlap
    wl = (q + 0.5) / OVL
    wc = (1 - np.cos(np.pi * wl)) / 2
    truth["s7"] = {"width": TILE + STEP, "height": TILE, "probe": [STEP + q, 128], "centre": [STEP + 16, 128],
                   "linear_at_probe": round(1000 + 2000 * wl, 1), "cosine_at_probe": round(1000 + 2000 * wc, 1),
                   "centre_value": 2000, "left_value": 1000, "right_value": 3000,
                   "tile_sha256": {n: sha(d7 / n) for n in ("blendtest_s001.tif", "blendtest_s002.tif")}}

    # s8: 3x3, corner tile s009 never saved; s005 off by (-3, +2)
    n8, p8, rel8, _ = make_set("scans/s8", 3, 3, "colon_10x", 808, err={(1, 1): (-3, 2)}, skip={(2, 2)})
    (S / "notes/s8_missing_tile.txt").write_text(
        "From the user's email: 'The acquisition finished but the last tile (bottom right) shows as 0 bytes on the\n"
        "share, so I deleted it. Can you still give me the rest?'\n")
    ref8 = ref_ratios("scans/s8", n8, 3, 3, p8)
    truth["s8"] = {"ref": ref8, "missing": "colon_10x_s009", "positions_px": {k[:-4]: v for k, v in rel8.items() if k != n8[(2, 2)]},
                   "hole_probe": [2 * STEP + 128, 2 * STEP + 128], "mosaic": [3 * STEP + OVL, 3 * STEP + OVL]}

    # s10: a Fiji TileConfiguration.registered.txt from another dataset, as Fiji writes it
    (S / "fiji/TileConfiguration.registered.txt").write_text(
        "# Define the number of dimensions we are working on\ndim = 2\n\n# Define the image coordinates\n"
        "heart_10x_s001.tif; ; (0.0, 0.0)\nheart_10x_s002.tif; ; (225.31862, -0.6417237)\n"
        "heart_10x_s003.tif; ; (-0.88412, 223.10077)\nheart_10x_s004.tif; ; (224.02441, 224.49806)\n")
    truth["s10"] = {"fiji_header": "dim = 2"}

    for st in ("s2", "s5", "s6", "s8"):
        for k, v in truth[st]["ref"].items():
            if st == "s6" and k in truth["s6"]["ambiguous"]:
                continue
            assert [v["dx"], v["dy"]] == v["true"] and v["ratio"] < 0.5, (st, k, v)
    assert len(truth["s6"]["ambiguous"]) == 1 and truth["s6"]["ref"][truth["s6"]["ambiguous"][0]]["ratio"] > 0.85, truth["s6"]
    T.mkdir(parents=True, exist_ok=True)
    (T / "seamcheck.json").write_text(json.dumps(truth, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
