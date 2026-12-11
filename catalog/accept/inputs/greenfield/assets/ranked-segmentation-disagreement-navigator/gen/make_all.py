#!/usr/bin/env python3
"""labelrecon asset generator (seeded, stdlib only). Run from the assets folder:
    python3 -I gen/make_all.py          # fields, rules, decisions, truth (committed)
    python3 -I gen/make_all.py --slide  # also the 40000 x 30000 tiled label pair for s9 (~60 MB, gitignored)
Writes Saoirse's review/ folder: synthetic fluorescence fields (OME-TIFF), two students' 16-bit label TIFFs per field
(ImageJ-style calibration on one, none on the other), a relabelled export, her reconcile rules, tiny hand-check masks,
a hand-started decisions CSV, and truth/ computed by applying the written rules to the label images."""
import array, json, math, os, random, struct, sys, zlib, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tiffw import write_strip, write_tiled

ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "review")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 3407
PX = 0.1625
RES = (6153846, 1000000)    # pixels per micron, ImageJ style (1 / 0.1625)


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def ellipse(cx, cy, a, b, th, W, H):
    out = set()
    c, s = math.cos(th), math.sin(th)
    R = int(max(a, b)) + 2
    for y in range(max(0, int(cy) - R), min(H, int(cy) + R + 1)):
        for x in range(max(0, int(cx) - R), min(W, int(cx) + R + 1)):
            u, v = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c
            if (u / a) ** 2 + (v / b) ** 2 <= 1.0:
                out.add(y * W + x)
    return out


def ij_desc(n_labels):
    return "ImageJ=1.54f\nunit=micron\nmin=0.0\nmax=%d.0\n" % n_labels


def ome_desc(W, H):
    return ('<?xml version="1.0" encoding="UTF-8"?><OME xmlns="http://www.openmicroscopy.org/Schemas/OME/2016-06">'
            '<Image ID="Image:0" Name="field"><Pixels ID="Pixels:0" DimensionOrder="XYZCT" Type="uint16" SizeX="%d" SizeY="%d" '
            'SizeZ="1" SizeC="1" SizeT="1" PhysicalSizeX="%.4f" PhysicalSizeXUnit="µm" PhysicalSizeY="%.4f" PhysicalSizeYUnit="µm">'
            '<Channel ID="Channel:0:0" Name="Hoechst" SamplesPerPixel="1"/><TiffData IFD="0" PlaneCount="1"/></Pixels></Image></OME>' % (W, H, PX, PX))


def make_field(rng, W, H, plan):
    """plan: dict kind -> count. Returns objects (design) list."""
    objs = []
    centres = []

    def place(r):
        for _ in range(5000):
            cx, cy = rng.uniform(r + 4, W - r - 4), rng.uniform(r + 4, H - r - 4)
            if all(math.hypot(cx - x, cy - y) > r + rr + 7 for x, y, rr in centres):
                centres.append((cx, cy, r))
                return cx, cy
        raise RuntimeError("no room")
    for kind, n in plan.items():
        for _ in range(n):
            if kind in ("split", "merge"):
                r = rng.uniform(9, 11)
                cx, cy = place(2.0 * r)
                th = rng.uniform(0, math.pi)
                d = r * 0.85
                c1 = (cx - d * math.cos(th), cy - d * math.sin(th))
                c2 = (cx + d * math.cos(th), cy + d * math.sin(th))
                e1 = ellipse(c1[0], c1[1], r, r * 0.9, th, W, H)
                e2 = ellipse(c2[0], c2[1], r, r * 0.9, th, W, H)
                blob = e1 | e2
                h1 = {p for p in blob if math.hypot(p % W - c1[0], p // W - c1[1]) <= math.hypot(p % W - c2[0], p // W - c2[1])}
                h2 = blob - h1
                one, two = [blob], [h1, h2]
                objs.append({"kind": kind, "ana": one if kind == "split" else two, "tomas": two if kind == "split" else one,
                             "nuclei": [(c1, r), (c2, r)], "dim": False})
                continue
            r = rng.uniform(8, 14)
            cx, cy = place(r)
            a, b, th = r, r * rng.uniform(0.75, 0.95), rng.uniform(0, math.pi)
            base = ellipse(cx, cy, a, b, th, W, H)
            if kind == "agree":
                d = rng.uniform(-0.25, 0.25)
                other = ellipse(cx, cy, a + d, b + d, th, W, H)
                o = {"ana": [base], "tomas": [other]}
            elif kind == "boundary":
                ang = rng.uniform(0, 2 * math.pi)
                sh = rng.uniform(2.2, 3.2)
                other = ellipse(cx + sh * math.cos(ang), cy + sh * math.sin(ang), a + 0.8, b + 0.8, th, W, H)
                o = {"ana": [base], "tomas": [other]}
            elif kind == "missed_t":
                o = {"ana": [base], "tomas": []}
            elif kind == "missed_a":
                o = {"ana": [], "tomas": [base]}
            o.update({"kind": kind, "nuclei": [((cx, cy), r)], "dim": kind in ("missed_t", "missed_a")})
            objs.append(o)
    return objs


def label_image(W, H, pieces, ids):
    img = array.array("H", bytes(2 * W * H))
    for px, i in zip(pieces, ids):
        for p in px:
            img[p] = i
    return img


def raw_image(rng, W, H, objs):
    img = array.array("H", [0] * (W * H))
    acc = [0.0] * (W * H)
    for o in objs:
        amp = 420.0 if o["dim"] else 1900.0
        for (cx, cy), r in o["nuclei"]:
            R = int(r * 1.6) + 2
            for y in range(max(0, int(cy) - R), min(H, int(cy) + R + 1)):
                for x in range(max(0, int(cx) - R), min(W, int(cx) + R + 1)):
                    d = math.hypot(x - cx, y - cy) / r
                    if d < 1.6:
                        acc[y * W + x] += amp / (1 + math.exp((d - 1.0) * 9))
    for i in range(W * H):
        v = 380 + acc[i] + rng.gauss(0, 25 + 0.02 * acc[i])
        img[i] = max(0, min(65535, int(v)))
    return img


def objects_of(img):
    d = {}
    for p, v in enumerate(img):
        if v:
            d.setdefault(v, set()).add(p)
    return d


def boundary(px, W):
    return {p for p in px if (p - 1 not in px) or (p + 1 not in px) or (p - W not in px) or (p + W not in px) or p % W == 0 or p % W == W - 1}


def mbd(pa, pb, W, scale=PX):
    ba, bb = boundary(pa, W), boundary(pb, W)
    A_ = [(p % W, p // W) for p in ba]
    B_ = [(p % W, p // W) for p in bb]
    da = [min(math.hypot(x - u, y - v) for u, v in B_) for x, y in A_]
    db = [min(math.hypot(x - u, y - v) for u, v in A_) for x, y in B_]
    return (sum(da) + sum(db)) / (len(da) + len(db)) * scale


def classify(A, B, W):
    """the rules in reconcile_rules.md, applied to two label images (dict id -> pixel set)."""
    ov = {}
    for a, pa in A.items():
        for b, pb in B.items():
            k = len(pa & pb)
            if k:
                ov[(a, b)] = k
    used_a, used_b = set(), set()
    res = {"split": [], "merge": [], "agree": [], "boundary": [], "only_ana": [], "only_tomas": [], "ambiguous": []}
    for a, pa in sorted(A.items()):
        parts = [b for b in B if ov.get((a, b), 0) >= 0.5 * len(B[b])]
        if len(parts) >= 2 and sum(ov[(a, b)] for b in parts) >= 0.7 * len(pa):
            res["split"].append((a, sorted(parts)))
            used_a.add(a); used_b.update(parts)
    for b, pb in sorted(B.items()):
        if b in used_b:
            continue
        parts = [a for a in A if a not in used_a and ov.get((a, b), 0) >= 0.5 * len(A[a])]
        if len(parts) >= 2 and sum(ov[(a, b)] for a in parts) >= 0.7 * len(pb):
            res["merge"].append((sorted(parts), b))
            used_b.add(b); used_a.update(parts)
    iou = {}
    for (a, b), k in ov.items():
        if a in used_a or b in used_b:
            continue
        u = k / (len(A[a]) + len(B[b]) - k)
        if u >= 0.5:
            iou[(a, b)] = u
    for (a, b), u in sorted(iou.items()):
        res["agree" if u >= 0.85 else "boundary"].append((a, b, round(u, 4)))
        used_a.add(a); used_b.add(b)
    for a, pa in sorted(A.items()):
        if a not in used_a:
            o = max([ov.get((a, b), 0) for b in B] + [0])
            res["only_ana" if o < 0.1 * len(pa) else "ambiguous"].append(a)
    for b, pb in sorted(B.items()):
        if b not in used_b:
            o = max([ov.get((a, b), 0) for a in A] + [0])
            res["only_tomas" if o < 0.1 * len(pb) else "ambiguous"].append(b)
    return res


def build(rng, name, W, H, plan, id_req=None):
    objs = make_field(rng, W, H, plan)
    a_pieces = [(o, p) for o in objs for p in o["ana"]]
    t_pieces = [(o, p) for o in objs for p in o["tomas"]]
    rng.shuffle(a_pieces)
    rng.shuffle(t_pieces)
    if id_req:
        # put boundary objects at Ana ids 41 and 42
        bidx = [i for i, (o, _) in enumerate(a_pieces) if o["kind"] == "boundary"]
        for want, i in zip((40, 41), bidx[:2]):
            a_pieces[want], a_pieces[i] = a_pieces[i], a_pieces[want]
    aimg = label_image(W, H, [p for _, p in a_pieces], range(1, len(a_pieces) + 1))
    timg = label_image(W, H, [p for _, p in t_pieces], range(1, len(t_pieces) + 1))
    raw = raw_image(rng, W, H, objs)
    return objs, aimg, timg, raw


def save_field(prefix, W, H, aimg, timg, raw, tomas_calibrated=False):
    write_strip(os.path.join(S, prefix + ".ome.tif"), W, H, 16, raw.tobytes(), ome_desc(W, H))
    write_strip(os.path.join(S, prefix + "_ana.tif"), W, H, 16, aimg.tobytes(), ij_desc(max(aimg)), RES)
    write_strip(os.path.join(S, prefix + "_tomas.tif"), W, H, 16, timg.tobytes(), ij_desc(max(timg)) if tomas_calibrated else None,
                RES if tomas_calibrated else None)


def reconcile(A_img, B, decisions, W):
    """rules 'Writing the reconciled image' in reconcile_rules.md"""
    img = array.array("H", A_img)
    A = objects_of(A_img)
    nxt = max(A) + 1
    for d in decisions:
        a_ids = [int(x) for x in d["ana_id"].split()] if d["ana_id"] else []
        t_ids = [int(x) for x in d["tomas_id"].split()] if d["tomas_id"] else []
        ch = d["choice"]
        if ch == "ana":
            continue
        for a in a_ids:
            for p in A[a]:
                img[p] = 0
        if ch == "none":
            continue
        if len(a_ids) == 1 and len(t_ids) == 1:
            new = [a_ids[0]]
        elif len(a_ids) >= 2 and len(t_ids) == 1:
            new = [min(a_ids)]
        else:
            new = list(range(nxt, nxt + len(t_ids)))
            nxt += len(t_ids)
        for t, i in zip(sorted(t_ids), new):
            for p in B[t]:
                if img[p] == 0:
                    img[p] = i
    return img


def main():
    rng = random.Random(SEED)
    truth = {}
    os.makedirs(S, exist_ok=True)
    # ---- field 03 (main) ----
    W = H = 512
    plan = {"agree": 44, "boundary": 6, "missed_t": 2, "missed_a": 1, "split": 2, "merge": 1}
    objs, aimg, timg, raw = build(rng, "field_03", W, H, plan, id_req=True)
    save_field("field_03", W, H, aimg, timg, raw)
    A, B = objects_of(aimg), objects_of(timg)
    res = classify(A, B, W)
    counts = {k: len(v) for k, v in res.items()}
    assert counts == {"split": 2, "merge": 1, "agree": 44, "boundary": 6, "only_ana": 2, "only_tomas": 1, "ambiguous": 0}, counts
    pairs = {a: b for a, b, _ in res["agree"] + res["boundary"]}
    ious = {a: u for a, b, u in res["agree"] + res["boundary"]}
    tp = len(pairs)
    f1 = 2 * tp / (len(A) + len(B))
    allm = [mbd(A[a], B[b], W) for a, b in pairs.items()]
    truth["s1"] = {"ana_objects": len(A), "tomas_objects": len(B), "pixel_um": PX, "width": W, "height": H}
    truth["s2"] = {"pairs": tp, "only_ana": res["only_ana"], "only_tomas": res["only_tomas"], "pair_41": pairs[41], "pair_42": pairs[42],
                   "n_only_ana": len(res["only_ana"]), "n_only_tomas": len(res["only_tomas"])}
    # relabelled export (QuPath re-export): Tomas ids permuted
    perm = list(range(1, len(B) + 1))
    rng.shuffle(perm)
    tv2 = array.array("H", (perm[v - 1] if v else 0 for v in timg))
    write_strip(os.path.join(S, "field_03_tomas_qupath.tif"), W, H, 16, tv2.tobytes(), None, None)
    truth["s2"]["pair_41_qupath"] = perm[pairs[41] - 1]
    truth["s5"] = {"iou_41": round(ious[41], 4), "iou_42": round(ious[42], 4), "f1": round(f1, 4), "mbd_41_um": round(mbd(A[41], B[pairs[41]], W), 4),
                   "mean_mbd_um": round(sum(allm) / len(allm), 4), "mean_iou": round(sum(ious.values()) / len(ious), 4)}
    truth["s4_field03"] = {"split": [[a, b] for a, b in res["split"]], "merge": [[a, b] for a, b in res["merge"]]}
    # ---- field 07 (s3): shifted boundaries + missed dim cells ----
    W7 = H7 = 256
    o7, a7, t7, r7 = build(rng, "field_07", W7, H7, {"agree": 12, "boundary": 3, "missed_t": 1, "missed_a": 1})
    save_field("field_07", W7, H7, a7, t7, r7)
    res7 = classify(objects_of(a7), objects_of(t7), W7)
    truth["s3"] = {"boundary": len(res7["boundary"]), "boundary_ana_ids": [a for a, _, _ in res7["boundary"]], "only_ana": res7["only_ana"],
                   "only_tomas": res7["only_tomas"], "agree": len(res7["agree"])}
    # ---- field 11 (s4): splits and merges ----
    o11, a11, t11, r11 = build(rng, "field_11", W7, H7, {"agree": 10, "split": 2, "merge": 1})
    save_field("field_11", W7, H7, a11, t11, r11)
    res11 = classify(objects_of(a11), objects_of(t11), W7)
    truth["s4"] = {"splits": [[a, b] for a, b in res11["split"]], "merges": [[a, b] for a, b in res11["merge"]], "n_split": len(res11["split"]),
                   "n_merge": len(res11["merge"]), "agree": len(res11["agree"])}
    # ---- rules ----
    w(os.path.join(S, "notes", "reconcile_rules.md"), """\
# How we reconcile two annotations (core facility SOP, Saoirse, v3)

Objects are the pixels sharing one label id (0 = background). A is the first annotator (Ana), B the second.

Pairing and kinds, in this order:
1. Split: an A object that contains two or more B objects (each B object has at least half of its own pixels inside
   it) which together cover at least 70 % of the A object. Merge: the same with A and B swapped (only among objects
   not already used by a split).
2. Pair: among the remaining objects, A and B objects whose IoU is at least 0.5. Agree if IoU >= 0.85, otherwise a
   boundary disagreement.
3. Missed: a remaining object whose largest overlap with any object of the other file is under 10 % of its own
   pixels (only one person drew it). Anything else left is ambiguous.

Numbers for the methods section:
- IoU per pair = |A and B| / |A or B| in pixels.
- F1 at IoU 0.5 = 2 x (pairs with IoU >= 0.5) / (objects in A + objects in B). Split and merge parts do not count as
  pairs.
- Boundary pixels: object pixels with at least one 4-neighbour outside the object (or on the image edge). Mean
  boundary distance of a pair: average, over the boundary pixels of both outlines, of the Euclidean distance between
  pixel centres to the nearest boundary pixel of the other outline, times the pixel size in microns.
- Pixel size comes from the raw OME-TIFF.

Writing the reconciled image:
- Start from A's label image. Choice "ana": nothing changes. Any other choice first clears the A object(s) involved.
- Choice "tomas" on a pair: B's object is painted with the A id, only on pixels that are 0 at that moment.
- Choice "tomas" on a merge: B's object gets the smallest A id. On a split or an object only B drew: the B objects get
  new ids (max A id + 1, + 2, ...) in increasing B id order, in decision order.
- Choice "none": the A object(s) are cleared and nothing is painted.
- Decisions are applied in file order. Flags (everything that is not "agree") are reviewed in increasing A id order,
  then objects only B drew in increasing B id order.
""")
    # tiny hand-check masks
    a5 = array.array("H", [0] * 25)
    b5 = array.array("H", [0] * 25)
    for y in range(1, 4):
        for x in range(1, 4):
            a5[y * 5 + x] = 1
            b5[y * 5 + x + (1 if x < 4 else 0)] = 0
    for y in range(1, 4):
        for x in range(2, 5):
            b5[y * 5 + x] = 1
    os.makedirs(os.path.join(S, "check_5x5"), exist_ok=True)
    write_strip(os.path.join(S, "check_5x5", "a.tif"), 5, 5, 16, a5.tobytes(), ij_desc(1), (2, 1))
    write_strip(os.path.join(S, "check_5x5", "b.tif"), 5, 5, 16, b5.tobytes(), ij_desc(1), (2, 1))
    A5, B5 = objects_of(a5), objects_of(b5)
    inter = len(A5[1] & B5[1])
    truth["s5"]["check5_iou"] = round(inter / (len(A5[1]) + len(B5[1]) - inter), 4)
    truth["s5"]["check5_mbd_um"] = round(mbd(A5[1], B5[1], 5, 0.5), 4)
    # ---- decisions started by hand (s7) ----
    bnd = [(a, b) for a, b, _ in res["boundary"] if a not in (41, 42)]
    sp = res["split"][0]
    oa = res["only_tomas"][0]
    rows = [{"ana_id": str(bnd[0][0]), "tomas_id": str(bnd[0][1]), "choice": "tomas", "note": "Tomas follows the membrane better"},
            {"ana_id": str(bnd[1][0]), "tomas_id": str(bnd[1][1]), "choice": "ana", "note": ""},
            {"ana_id": str(sp[0]), "tomas_id": " ".join(map(str, sp[1])), "choice": "tomas", "note": "two nuclei, mitosis"},
            {"ana_id": "", "tomas_id": str(oa), "choice": "tomas", "note": "dim cell, real"}]
    w(os.path.join(S, "decisions_field03_started.csv"), "ana_id,tomas_id,choice,note\n" + "".join("%s,%s,%s,%s\n" % (r["ana_id"], r["tomas_id"], r["choice"], r["note"]) for r in rows))
    full = rows + [{"ana_id": "41", "tomas_id": str(pairs[41]), "choice": "ana", "note": ""}, {"ana_id": "42", "tomas_id": str(pairs[42]), "choice": "tomas", "note": ""}]
    rec = reconcile(aimg, B, full, W)
    rec_minus = reconcile(aimg, B, full[:-1], W)
    os.makedirs(CI, exist_ok=True)
    write_strip(os.path.join(CI, "field03_reconciled_expected.tif"), W, H, 16, rec.tobytes(), ij_desc(max(rec)), RES)
    write_strip(os.path.join(CI, "field03_reconciled_without_42.tif"), W, H, 16, rec_minus.tobytes(), ij_desc(max(rec_minus)), RES)
    write_strip(os.path.join(CI, "field_03_ana_cropped.tif"), W, H - 12, 16, aimg[:W * (H - 12)].tobytes(), ij_desc(max(aimg)), RES)
    w(os.path.join(CI, "decisions_bad_id.csv"), "ana_id,tomas_id,choice,note\n999,%d,tomas,typo\n" % pairs[41])
    R_ = objects_of(rec)
    truth["s7"] = {"objects": len(R_), "changed_vs_ana": sorted(i for i in set(R_) | set(A) if R_.get(i) != A.get(i)), "pair_42": pairs[42],
                   "rec_sha256": hashlib.sha256(rec.tobytes()).hexdigest()}
    flags = sorted([a for a, _, _ in res["boundary"]] + [a for a, _ in res["split"]] + [min(a) for a, _ in res["merge"]] + res["only_ana"])
    truth["s6"] = {"flags": len(flags) + len(res["only_tomas"]), "first_flag": flags[0], "fourth_flag": flags[3]}
    os.makedirs(T, exist_ok=True)
    if "--slide" in sys.argv:
        truth["s9"] = make_slide(rng)
    elif os.path.exists(os.path.join(T, "truth.json")):
        old = json.load(open(os.path.join(T, "truth.json")))
        if "s9" in old:
            truth["s9"] = old["s9"]
    json.dump(truth, open(os.path.join(T, "truth.json"), "w"), indent=1, sort_keys=True)
    flat = {k: {kk: vv for kk, vv in v.items() if not isinstance(vv, list)} for k, v in truth.items()}
    json.dump(flat, open(os.path.join(T, "checks.json"), "w"), indent=1, sort_keys=True)


def make_slide(rng):
    """40000 x 30000 uint32 label pair, 512 px deflate tiles; tissue on an ellipse; one tile differs."""
    SW, SH, TL = 40000, 30000, 512
    nx, ny = (SW + TL - 1) // TL, (SH + TL - 1) // TL
    templates = []
    for k in range(10):
        tpl = bytearray(TL * TL)
        cs = []
        lid = 0
        for _ in range(2000):
            r = rng.uniform(7, 12)
            cx, cy = rng.uniform(r + 3, TL - r - 3), rng.uniform(r + 3, TL - r - 3)
            if all(math.hypot(cx - x, cy - y) > r + rr + 4 for x, y, rr in cs):
                cs.append((cx, cy, r))
                lid += 1
                for p in ellipse(cx, cy, r, r * 0.85, rng.uniform(0, math.pi), TL, TL):
                    tpl[p] = lid
            if lid == 250:
                break
        templates.append((bytes(tpl), cs))
    # Tomas's variant of template 3 in one tile: splits local object 17 in two (new local id 251), misses local 40
    base3, cs3 = templates[3]
    var = bytearray(base3)
    cx, cy, r = cs3[16]
    for p in range(TL * TL):
        if base3[p] == 17 and (p % TL) > cx:
            var[p] = 251
        if base3[p] == 40:
            var[p] = 0
    variant = bytes(var)

    def tile_bytes(tpl, seq):
        t0 = bytes([0] + [seq & 0xFF] * 255)
        t1 = bytes([0] + [(seq >> 8) & 0xFF] * 255)
        out = bytearray(4 * TL * TL)
        out[0::4] = tpl
        out[1::4] = tpl.translate(t0)
        out[2::4] = tpl.translate(t1)
        return zlib.compress(bytes(out), 6)
    empty = zlib.compress(bytes(4 * TL * TL), 6)
    ta, tb = [], []
    diff_tile = None
    seq = 0
    for j in range(ny):
        for i in range(nx):
            u, v = ((i + 0.5) * TL - SW / 2) / (SW * 0.42), ((j + 0.5) * TL - SH / 2) / (SH * 0.36)
            if u * u + v * v > 1:
                ta.append(empty); tb.append(empty)
                continue
            seq += 1
            k = (i * 7 + j * 3) % 10
            a = tile_bytes(templates[k][0], seq)
            ta.append(a)
            if diff_tile is None and k == 3 and j >= ny // 2 and i >= nx // 2:
                diff_tile = (j, i, seq)
                tb.append(tile_bytes(variant, seq))
            else:
                tb.append(a)
    AR = os.path.join(S, "slide")
    os.makedirs(AR, exist_ok=True)
    desc = "ImageJ=1.54f\nunit=micron\n"
    write_tiled(os.path.join(AR, "slide_ana.tif"), SW, SH, 32, TL, ta, desc, (2000000, 1000000))
    write_tiled(os.path.join(AR, "slide_tomas.tif"), SW, SH, 32, TL, tb, desc, (2000000, 1000000))
    j, i, sq = diff_tile
    return {"tile_row": j, "tile_col": i, "x0": i * TL, "y0": j * TL, "split_ana_id": sq * 256 + 17, "missed_ana_id": sq * 256 + 40,
            "new_tomas_id": sq * 256 + 251, "tissue_tiles": seq, "tiles": nx * ny}


if __name__ == "__main__":
    main()
