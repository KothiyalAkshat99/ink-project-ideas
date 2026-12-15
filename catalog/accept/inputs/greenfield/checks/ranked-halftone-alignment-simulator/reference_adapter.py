# Reference CLI adapter for screenlab, hand-written 2026-12-11 against the idea file's "Test surface"
# (`screenlab render|overlay|moire|gain|register|compare|proof`). No build exists yet: a worked example for the
# check_adapter LLM; every flag is a GUESS. Rendered TIFFs are re-read here (stdlib) to measure coverage and dpi.
import csv
import glob
import io
import json
import os
import shutil
import struct
import zlib

BUILD = "cargo build --release --offline"
EXE = "./target/release/screenlab"
ENV = {"CARGO_NET_OFFLINE": "true"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _j(ctx, args, timeout=300):
    r = ctx.run([EXE] + args + ["--json"], env=ENV, timeout=timeout)
    try:
        return r, json.loads(r.get("out") or "null")
    except ValueError:
        return r, None


def _csv(header, rows):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return b.getvalue()


def _tiff(path):
    """(width, height, samples, bits, pixels bytes, dpi) for baseline uncompressed or Deflate TIFFs (little endian)."""
    b = open(path, "rb").read()
    le = b[:2] == b"II"
    e = "<" if le else ">"
    off, = struct.unpack(e + "I", b[4:8])
    n, = struct.unpack(e + "H", b[off:off + 2])
    t = {}
    for i in range(n):
        code, typ, cnt = struct.unpack(e + "HHI", b[off + 2 + 12 * i:off + 10 + 12 * i])
        raw = b[off + 10 + 12 * i:off + 14 + 12 * i]
        size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8}.get(typ, 1) * cnt
        data = raw if size <= 4 else b[struct.unpack(e + "I", raw)[0]:][:size]
        if typ == 3:
            v = list(struct.unpack(e + f"{cnt}H", data[:2 * cnt]))
        elif typ == 4:
            v = list(struct.unpack(e + f"{cnt}I", data[:4 * cnt]))
        elif typ == 5:
            v = [struct.unpack(e + "2I", data[8 * k:8 * k + 8]) for k in range(cnt)]
        else:
            v = data
        t[code] = v
    w, h = t[256][0], t[257][0]
    bits = t.get(258, [8])[0]
    spp = t.get(277, [1])[0]
    comp = t.get(259, [1])[0]
    px = b"".join((zlib.decompress(b[o:o + c]) if comp in (8, 32946) else b[o:o + c]) for o, c in zip(t[273], t[279]))
    dpi = None
    if 282 in t:
        num, den = t[282][0]
        dpi = num / den * (2.54 if t.get(296, [2])[0] == 3 else 1)
    return w, h, spp, bits, px, dpi, t.get(262, [1])[0]


def _render(ctx, ruling, angle, shape, tint, dpi):
    out = os.path.join(ctx.out, "patch.tif")
    r, j = _j(ctx, ["render", "--ruling", str(ruling), "--angle", str(angle), "--dot", shape, "--tint", str(tint),
                    "--dpi", str(dpi), "--compression", "none", "-o", out])
    return r, j, out


def act_render_spacing(ctx, ruling, angle, shape, tint, dpi):
    r, j, _ = _render(ctx, ruling, angle, shape, tint, dpi)
    r["result"] = str((j or {}).get("spacing_mm", ""))
    return r


def act_render_coverage(ctx, ruling, angle, shape, tint, dpi):
    r, j, out = _render(ctx, ruling, angle, shape, tint, dpi)
    try:
        w, h, spp, bits, px, _, photometric = _tiff(out)
        if bits == 16:
            vals = struct.unpack(f"<{len(px) // 2}H", px)
            mx = 65535
        else:
            vals = px
            mx = 255
        mean = sum(vals) / len(vals) / mx
        ink = mean if photometric == 0 else 1 - mean           # 0 = WhiteIsZero (ink = value), else ink = dark
        if photometric == 5:                                     # separated (CMYK): ink is the value
            ink = mean
        r["result"] = "%.2f" % (ink * 100)
    except (OSError, KeyError, ValueError, zlib.error, struct.error):
        r["result"] = "UNREADABLE"
    return r


def act_render_dpi(ctx, ruling, angle, shape, tint, dpi):
    r, j, out = _render(ctx, ruling, angle, shape, tint, dpi)
    try:
        r["result"] = "%.2f" % _tiff(out)[5]
    except (OSError, KeyError, TypeError, ValueError, zlib.error, struct.error):
        r["result"] = "NO TAG"
    return r


def act_overlay_shift(ctx, shift_mm):
    a, b = os.path.join(ctx.out, "ov_a.tif"), os.path.join(ctx.out, "ov_b.tif")
    common = ["overlay", "--screen", "C:150:15", "--screen", "M:150:75", "--tint", "50", "--dpi", "2400"]
    ctx.run([EXE] + common + ["-o", a], env=ENV)
    ctx.run([EXE] + common + ["--shift", f"M:{shift_mm}:0", "-o", b], env=ENV)
    r, j = _j(ctx, ["measure-shift", a, b, "--channel", "M"])
    r["result"] = str((j or {}).get("shift_mm", ""))
    return r


def act_moire(ctx, pairs):
    rows, r = [], None
    for name, l1, a1, l2, a2 in pairs:
        r, j = _j(ctx, ["moire", "--screen", f"{l1}:{a1}", "--screen", f"{l2}:{a2}"])
        rows.append((name, (j or {}).get("period_mm", "")))
    r["result"] = _csv(["pair", "period_mm"], rows)
    return r


def act_moire_measured(ctx, pair):
    name, l1, a1, l2, a2 = pair
    r, j = _j(ctx, ["moire", "--screen", f"{l1}:{a1}", "--screen", f"{l2}:{a2}", "--measure"], timeout=600)
    r["result"] = str((j or {}).get("measured_mm", ""))
    return r


def act_gain(ctx, curve, tints):
    r, j = _j(ctx, ["gain", "--curve", curve] + [x for t in tints for x in ("--tint", str(t))])
    r["result"] = _csv(["tint", "after"], [(x["tint"], x["after"]) for x in (j or [])])
    return r


def act_register(ctx, scan, layout):
    r, j = _j(ctx, ["register", scan, "--layout", layout], timeout=120)
    rows = [(x["colour"][0].upper(), x["dx_mm"], x["dy_mm"], x["rot_deg"], x["status"]) for x in ((j or {}).get("colours") or [])]
    r["result"] = _csv(["colour", "dx_mm", "dy_mm", "rot_deg", "status"], sorted(rows))
    return r


def act_scan_rotation(ctx, scan, layout):
    r, j = _j(ctx, ["register", scan, "--layout", layout])
    r["result"] = str((j or {}).get("scan", {}).get("rotation_deg", ""))
    return r


def act_uncertain(ctx, scan, layout):
    r, j = _j(ctx, ["register", scan, "--layout", layout])
    r["result"] = _csv(["target", "colour"], sorted((u["target"], u["colour"][0].upper()) for u in ((j or {}).get("uncertain") or [])))
    return r


def act_compare_settings(ctx, settings, plate_min_dot_um, dpi):
    args = ["compare", "--dpi", str(dpi), "--min-dot-um", str(plate_min_dot_um)]
    for name, lpi, shape in settings:
        args += ["--setting", f"{name}={lpi}:{shape}"]
    r, j = _j(ctx, args)
    r["result"] = _csv(["setting", "grey_levels", "min_dot_um_at_1pct", "smallest_tint_held"],
                       [(x["name"], x["grey_levels"], x["min_dot_um_at_1pct"], x["smallest_tint_held"]) for x in (j or [])])
    return r


def _proof(ctx, settings):
    work = os.path.join(ctx.out, "work")
    if os.path.exists(work):
        shutil.rmtree(work)
    return ctx.run([EXE, "proof", settings, "--out", ctx.out], env=ENV)


def act_proof(ctx, settings):
    return _proof(ctx, settings)


def act_proof_csv(ctx, settings):
    r = _proof(ctx, settings)
    c = sorted(glob.glob(os.path.join(ctx.out, "**", "*.csv"), recursive=True))
    r["result"] = open(c[0]).read() if c else ""
    return r


def act_help(ctx):
    r = ctx.run([EXE, "--help"], env=ENV)
    text = r.get("out", "")
    for sub in ("render", "overlay", "moire", "gain", "register", "compare", "proof"):
        text += ctx.run([EXE, sub, "--help"], env=ENV).get("out", "")
    r["result"] = text
    return r


def act_run_tests(ctx):
    return ctx.run(["cargo", "test", "--offline"], env=ENV, timeout=900)
