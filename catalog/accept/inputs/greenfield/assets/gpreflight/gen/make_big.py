"""Generated (not committed) s10 material: the 1.2M-line surfacing program and the DNC outgoing folder.

python3 -I gen/make_big.py --out .        (from the assets dir; stdlib only, deterministic: only + - * / on
                                           floats and random.Random(seed), so the bytes are identical everywhere)
"""
import argparse
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post import Post, fmt  # noqa: E402
from make_samples import haas_header, haas_tool, haas_end_tool, haas_footer, fanuc_header, fanuc_tool, \
    fanuc_end_tool, fanuc_footer, setup_toml  # noqa: E402


def surface_z(x, y):
    """Mould insert core: a smooth dome plus a saddle, polynomial only (bit-exact everywhere)."""
    u = x / 6.0
    v = y / 4.0
    dome = 16.0 * u * (1.0 - u) * v * (1.0 - v)
    saddle = (u - 0.5) * (u - 0.5) - (v - 0.5) * (v - 0.5)
    return -0.45 + 0.35 * dome + 0.08 * saddle


def surfacing(path):
    nx, ny = 1200, 1000           # 0.005 in along X, 0.004 in step-over
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = f.write
        w("%\nO07710 (7710-01 INSERT CORE - 3D PARALLEL FINISH - T13 1/4 BALL)\n")
        w("(T13 D=0.25 CR=0.125 - ZMIN=-0.47 - BALL END MILL)\n")
        w("N10 G90 G94 G17 G40 G49 G80\nN15 G20\nN20 G53 G0 Z0.\n\n(PARALLEL1)\n")
        w("N25 T13 M6\nN30 S8000 M3\nN35 G54\nN40 M8\nN45 G0 X0. Y0.\nN50 G43 Z0.6 H13\nN55 G0 Z0.1\n")
        n = 60
        w("N%d G1 Z%s F60.\n" % (n, fmt(surface_z(0.0, 0.0))))
        for j in range(ny + 1):
            y = j * 0.004
            if j:
                x0 = 6.0 if j % 2 else 0.0
                w("Y%s Z%s\n" % (fmt(y), fmt(surface_z(x0, y))))
            for k in range(1, nx + 1):
                i = (nx - k) if j % 2 else k
                x = i * 0.005
                w("X%s Z%s\n" % (fmt(x), fmt(surface_z(x, y))))
        w("G0 Z0.6\nM9\nG53 G0 Z0.\nM5\nG53 G0 Y0.\nM30\n%\n")


DNC_MACHINES = [("haas_vf2_m03", "inch", "haas"), ("haas_vf4_m05", "inch", "haas"),
                ("doosan_dnm4500_m08", "mm", "fanuc")]
FAULTS = ["overtravel_y", "unknown_tool", "rpm", "wcs", "h_mismatch", "tap_feed", "r_small", "m88", "clamp"]


def dnc(out):
    rng = random.Random(77100)
    base = os.path.join(out, "samples/shop/dnc/outgoing")
    plan = []
    for mi, (mname, units, fam) in enumerate(DNC_MACHINES):
        for k in range(100):
            plan.append((mname, units, fam, "J%04d_op%d" % (4000 + mi * 1000 + k, 1 + k % 2)))
    fault_at = {}
    idx = list(range(len(plan)))
    rng.shuffle(idx)
    fi = 0
    for i in idx[:27]:
        mname, units, fam, name = plan[i]
        f = FAULTS[fi % len(FAULTS)]
        fi += 1
        if f in ("m88",) and mname != "haas_vf2_m03":
            continue
        if f == "overtravel_y" and mname == "doosan_dnm4500_m08":
            f = "rpm"
        fault_at[i] = f
    for i, (mname, units, fam, name) in enumerate(plan):
        inch = units == "inch"
        s = 1.0 if inch else 25.0
        p = Post(units)
        fault = fault_at.get(i)
        tools = [1, 4, 5, 6] if inch else [11, 12, 17, 18]
        if fam == "haas":
            haas_header(p, 5000 + i, "%s - DNC" % name, ["T%d" % t for t in tools])
        else:
            fanuc_header(p, 5000 + i, "%s - DNC" % name, ["T%d" % t for t in tools])
        W = round(rng.uniform(2.0, 6.0), 1) * s
        H = round(rng.uniform(1.5, 4.0), 1) * s
        if fault == "overtravel_y":
            H = 17.0 * s
        dep = round(rng.uniform(0.1, 0.4), 2) * s
        mill, drill, tap = tools[1], tools[2], tools[3]
        clear = 0.6 * s
        rpm = 8000 if not fault == "rpm" else 9500
        rough = tools[0]
        tool_seq = [(rough, 7000 if inch else 5000, "FACE"), (mill, rpm, "CONTOUR"), (drill, 3500, "DRILL"), (tap, 500, "TAP")]
        wcs2 = fault == "wcs"
        for t, sp, op in tool_seq:
            if fault == "unknown_tool" and op == "CONTOUR":
                t = 21 if inch else 25
            cool = "M88" if (fault == "m88" and op == "DRILL") else "M8"
            if fam == "haas":
                h = t
                if fault == "h_mismatch" and op == "CONTOUR":
                    h = drill
                haas_tool(p, t, sp, op, -0.4 * s, -0.4 * s, clear, h=h, coolant=cool)
            else:
                fanuc_tool(p, t, sp, op, -0.4 * s, -0.4 * s, clear, coolant=cool)
            p.b("G0 Z%s" % p.f(0.1 * s))
            if op == "FACE":
                p.b("G1 Z0. F%s" % fmt(20.0 * s if inch else 500.0, 1))
                yy = 0.0
                while yy <= H + 1e-9:
                    p.b("G1 X%s Y%s F%s" % (p.f(W + 0.4 * s), p.f(yy), fmt(60.0 if inch else 1500.0, 1)))
                    yy += 0.35 * s
                    p.b("G1 X%s Y%s" % (p.f(-0.4 * s), p.f(min(yy, H))))
                    yy += 0.35 * s
            elif op == "CONTOUR":
                r = 0.25 * s if inch else 5.0
                p.b("G1 Z%s F%s" % (p.f(-dep), fmt(15.0 if inch else 300.0, 1)))
                p.b("G1 X%s Y%s F%s" % (p.f(-r), p.f(0.0), fmt(40.0 if inch else 900.0, 1)))
                p.b("G1 Y%s" % p.f(H))
                p.b("G2 X%s Y%s I%s J0." % (p.f(0.0), p.f(H + r), p.f(r)))
                p.b("G1 X%s" % p.f(W))
                if fault == "r_small":
                    p.b("G2 X%s Y%s R%s" % (p.f(W + r), p.f(H), p.f(r * 0.6)))
                else:
                    p.b("G2 X%s Y%s R%s" % (p.f(W + r), p.f(H), p.f(r)))
                p.b("G1 Y%s" % p.f(0.0))
                p.b("G2 X%s Y%s I%s J0." % (p.f(W), p.f(-r), p.f(-r)))
                p.b("G1 X%s" % p.f(0.0))
                if wcs2:
                    p.b("G0 Z%s" % p.f(clear))
                    p.b("G55")
                    p.b("G0 X%s Y%s" % (p.f(0.5 * s), p.f(0.5 * s)))
                    p.b("G1 Z%s F%s" % (p.f(-dep), fmt(15.0 if inch else 300.0, 1)))
                    p.b("G1 X%s" % p.f(1.0 * s))
                    p.b("G0 Z%s" % p.f(clear))
                    p.b("G54")
            elif op == "DRILL":
                hx = [round(W * f, 3) for f in (0.25, 0.75)]
                p.b("G0 X%s Y%s" % (p.f(hx[0]), p.f(H / 2)))
                ret = 98 if not fault == "clamp" else 99
                p.b("G%d G81 X%s Y%s Z%s R%s F%s" % (ret, p.f(hx[0]), p.f(H / 2), p.f(-dep - 0.25 * s),
                                                   p.f(0.1 * s), fmt(10.0 if inch else 250.0, 1)))
                p.b("X%s" % p.f(hx[1]))
                p.b("G80")
            else:
                pitch = 0.05 if inch else 1.25
                feed = sp * pitch * (0.9 if fault == "tap_feed" else 1.0)
                hx = [round(W * f, 3) for f in (0.25, 0.75)]
                p.b("G0 X%s Y%s" % (p.f(hx[0]), p.f(H / 2)))
                p.b("G98 G84 X%s Y%s Z%s R%s F%s" % (p.f(hx[0]), p.f(H / 2), p.f(-dep - 0.2 * s), p.f(0.2 * s),
                                                   fmt(feed, 2)))
                p.b("X%s" % p.f(hx[1]))
                p.b("G80")
            if fam == "haas":
                haas_end_tool(p, clear)
            else:
                fanuc_end_tool(p, clear)
        if fam == "haas":
            haas_footer(p)
        else:
            fanuc_footer(p)
        d = os.path.join(base, mname)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, name + ".nc"), "w", encoding="utf-8", newline="") as f:
            f.write(p.text())
        # setup sheet next to it
        if inch:
            off = {"G54": [-15.0 if mname == "haas_vf2_m03" else -25.0, -15.0 if mname == "haas_vf2_m03" else -18.0, -14.0]}
            lens = {t: (t, 3.0 + 0.25 * (t % 7)) for t in (1, 4, 5, 6)}
        else:
            off = {"G54": [-400.0, -300.0, -360.0]}
            lens = {t: (t, 90.0 + 2.0 * (t % 7)) for t in (11, 12, 17, 18)}
        clamps = None
        if fault == "clamp":
            hx = [W * 0.25, W * 0.75]
            mid = (hx[0] + hx[1]) / 2
            clamps = [("TOE-1", (mid - 0.15 * s, H / 2 - 0.5 * s, 0.0), (mid + 0.15 * s, H / 2 + 0.5 * s, 0.75 * s))]
        sv = setup_toml(name.split("_")[0], 1 + i % 2, mname.split("_")[-1].upper(), units, "DNC", "2026-12-01", off,
                        lens, stock=((-0.1 * s, -0.1 * s, -1.0 * s), (W + 0.1 * s, H + 0.1 * s, 0.0)),
                        clamps=clamps, clearance=0.1 * s if clamps else None)
        with open(os.path.join(d, name + ".setup.toml"), "w", encoding="utf-8", newline="") as f:
            f.write(sv)
    return fault_at, plan


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    d = os.path.join(a.out, "samples/shop/surfacing")
    os.makedirs(d, exist_ok=True)
    surfacing(os.path.join(d, "7710-01_insert_finish.nc"))
    fault_at, plan = dnc(a.out)
    print("surfacing + %d DNC programs (%d with a planted problem)" % (len(plan), len(fault_at)))
