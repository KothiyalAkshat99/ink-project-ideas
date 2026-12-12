"""Truth for the linkpath checks, from the QA reference (linkref.py, screen_ref.py). Offline, deterministic.
Usage (from the assets dir, after make_samples.py): python3 -I gen/make_truth.py --out .
Writes truth/checks.json (keyed values the specs read) and truth/*.csv tables (for reviewers)."""
import json, math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import linkref as L  # noqa: E402
import plan_data as P  # noqa: E402
import screen_ref as SR  # noqa: E402

FR = {6: 6.175, 11: 11.2, 18: 18.7}


def r(x, n=3):
    return round(x, n)


def main():
    root = Path(sys.argv[sys.argv.index("--out") + 1]).resolve()
    S = root / "samples" / "paths"
    T = {}
    sites = P.sites()
    clean = {t: L.read_hgt(root / "_sources" / "srtm3" / f"{t}.hgt.gz") for t in ("N43W091", "N43W092", "N44W091", "N44W092")}
    t1 = L.Terrain(folder=S / "srtm", tiles={"N43W091": L.read_hgt(S / "srtm" / "N43W091.hgt")})
    terr = L.Terrain(folder=S / "srtm")              # Maren's tiles incl. voids, QA fill
    terr_clean = L.Terrain(tiles=clean)
    pos = lambda n: (sites[n]["lat"], sites[n]["lon"])

    # ---------------- s1: points, lengths, azimuths, profiles (sphere, 30 m)
    T["s1.elev_westby"] = r(t1.elev(*pos("WESTBY-RIDGE"))[0], 2)
    T["s1.elev_seam"] = r(t1.elev(43.7, -91.0)[0], 2)
    for lk, a, b, band, ha, hb, _ in P.GRANT:
        A, B = pos(a), pos(b)
        pr = L.profile(t1, A, B, 30)
        zs = [s[3] for s in pr["samples"]]
        imax = max(range(len(zs)), key=lambda i: zs[i])
        T[f"s1.{lk}.km"] = r(pr["D"] / 1000, 3)
        T[f"s1.{lk}.az_ab"] = r(L.sph_bearing(*A, *B), 2)
        T[f"s1.{lk}.az_ba"] = r(L.sph_bearing(*B, *A), 2)
        T[f"s1.{lk}.ground_a"] = r(zs[0], 1)
        T[f"s1.{lk}.ground_b"] = r(zs[-1], 1)
        T[f"s1.{lk}.n_samples"] = len(zs)
        T[f"s1.{lk}.max_elev"] = r(zs[imax], 1)
        T[f"s1.{lk}.max_at_km"] = r(pr["samples"][imax][0] / 1000, 2)
        T[f"s1.{lk}.ell_km"] = r(L.vincenty_inverse(*A, *B)[0] / 1000, 3)
        if lk == "L10":
            # the profile table itself for reviewers
            (root / "truth").mkdir(exist_ok=True)
            (root / "truth" / "s1_L10_profile.csv").write_text(
                "d_km,lat,lon,elev_m\n" + "".join(f"{s[0] / 1000:.3f},{s[1]:.6f},{s[2]:.6f},{s[3]:.1f}\n" for s in pr["samples"]))
        T[f"s1.{lk}.mid_elev"] = r(pr["samples"][len(zs) // 2][3], 1)
        T[f"s1.{lk}.mid_km"] = r(pr["samples"][len(zs) // 2][0] / 1000, 3)

    # ---------------- s2: clearance (k 4/3, 0.6 F1, clutter 15) with proposed heights
    rows = ["link,km,pass,worst_km,worst_ground,worst_clear_m,worst_pct_f1,f1_mid_m,bulge_mid_m"]
    for lk, a, b, band, ha, hb, _ in P.GRANT:
        A, B = pos(a), pos(b)
        res = {}
        for step in (30, 10, 90):
            pr = L.profile(t1, A, B, step)
            gA, gB = pr["samples"][0][3], pr["samples"][-1][3]
            res[step] = L.clearance(pr, gA, gB, ha, hb, FR[band], k=4 / 3, clutter=15.0)
        w = res[30]["worst"]
        D = L.hav_dist(*A, *B)
        f1_mid = math.sqrt(L.C / (FR[band] * 1e9) * (D / 2) ** 2 / D)
        bulge_mid = (D / 2) ** 2 / (2 * 4 / 3 * L.R_SPH)
        T[f"s2.{lk}.pass"] = w["ratio"] >= 0.6
        T[f"s2.{lk}.worst_km"] = r(w["d_m"] / 1000, 2)
        T[f"s2.{lk}.worst_clear_m"] = r(w["clear"], 1)
        T[f"s2.{lk}.worst_pct_f1"] = r(100 * w["ratio"], 1)
        T[f"s2.{lk}.worst_pct_f1_10m"] = r(100 * res[10]["worst"]["ratio"], 1)
        T[f"s2.{lk}.worst_pct_f1_90m"] = r(100 * res[90]["worst"]["ratio"], 1)
        T[f"s2.{lk}.worst_pct_f1_noclutter"] = r(100 * L.clearance(L.profile(t1, A, B, 30), *[L.profile(t1, A, B, 30)["samples"][i][3] for i in (0, -1)], ha, hb, FR[band], 4 / 3, 0.0)["worst"]["ratio"], 1)
        T[f"s2.{lk}.f1_mid_m"] = r(f1_mid, 2)
        T[f"s2.{lk}.bulge_mid_m"] = r(bulge_mid, 2)
        rows.append(f"{lk},{D / 1000:.3f},{w['ratio'] >= 0.6},{w['d_m'] / 1000:.2f},{w['ground']:.1f},{w['clear']:.1f},"
                    f"{100 * w['ratio']:.1f},{f1_mid:.2f},{bulge_mid:.2f}")
    (root / "truth" / "s2_clearance.csv").write_text("\n".join(rows) + "\n")

    # ---------------- s3: west batch across tiles, voids
    for lk, a, b, band, ha, hb, _ in P.WEST:
        A, B = pos(a), pos(b)
        try:
            pr = L.profile(terr, A, B, 30)
        except FileNotFoundError as e:
            T[f"s3.{lk}.error"] = str(e)
            continue
        prc = L.profile(terr_clean, A, B, 30)
        tiles = []
        for s in pr["samples"]:
            tn = L.tile_name(s[1], s[2])
            if not tiles or tiles[-1] != tn:
                tiles.append(tn)
        void_samples = sum(1 for s in pr["samples"] if s[4])
        # longest stretch (m) of samples touching void posts
        run = best = 0
        for s in pr["samples"]:
            run = run + 1 if s[4] else 0
            best = max(best, run)
        gA, gB = pr["samples"][0][3], pr["samples"][-1][3]
        w = L.clearance(pr, gA, gB, ha, hb, FR[band], 4 / 3, 15.0)["worst"]
        wc = L.clearance(prc, prc["samples"][0][3], prc["samples"][-1][3], ha, hb, FR[band], 4 / 3, 15.0)["worst"]
        T[f"s3.{lk}.tiles"] = tiles
        T[f"s3.{lk}.km"] = r(pr["D"] / 1000, 3)
        T[f"s3.{lk}.void_samples"] = void_samples
        T[f"s3.{lk}.void_run_m"] = round(best * pr["D"] / (len(pr["samples"]) - 1))
        T[f"s3.{lk}.worst_pct_f1"] = r(100 * w["ratio"], 1)
        T[f"s3.{lk}.worst_pct_f1_clean"] = r(100 * wc["ratio"], 1)
        T[f"s3.{lk}.pass"] = w["ratio"] >= 0.6
        T[f"s3.{lk}.pass_clean"] = wc["ratio"] >= 0.6
        T[f"s3.{lk}.ground_a"] = r(gA, 1)
        T[f"s3.{lk}.ground_b"] = r(gB, 1)
        T[f"s3.{lk}.max_elev"] = r(max(s[3] for s in pr["samples"]), 1)
    # a point inside the small W01 hole: clean (true) value vs what a fill gives
    la, lo = 44 - 327 / 1200, -92 + 1187.5 / 1200
    T["s3.void_point"] = [r(la, 6), r(lo, 6)]
    T["s3.void_point_true"] = r(terr_clean.elev(la, lo)[0], 1)
    T["s3.void_point_fill"] = r(terr.elev(la, lo)[0], 1)
    ring = [terr.post("N43W092", rr, cc) for rr in range(325, 330) for cc in range(1185, 1191)
            if terr.post("N43W092", rr, cc) != L.VOID]
    T["s3.void_ring_min"] = min(ring); T["s3.void_ring_max"] = max(ring)
    T["s3.void_ring_mid"] = (min(ring) + max(ring)) / 2
    T["s3.sparta_ground"] = r(terr.elev(*pos("SPARTA-NORTH"))[0], 1)
    T["s3.sparta_ground_from_south_tile"] = r(L.Terrain(tiles={"N43W091": clean["N43W091"]}).elev(44.0 - 1e-12, pos("SPARTA-NORTH")[1])[0], 1)
    T["s3.bangor_ground"] = r(terr.elev(*pos("BANGOR-TANK"))[0], 1)

    # ---------------- s4: minimum heights, dual criterion, mount limits
    import csv
    tw = {x["site"]: x for x in csv.DictReader(open(S / "towers.csv"))}
    crit = [(4 / 3, 0.6), (2 / 3, 0.3)]
    rows = ["link,equal_m,equal_10m,equal_90m,governs,fixA_m,fixA_hB_m,minsum_a,minsum_b,minsum_ok,max_b"]
    for lk, a, b, band, ha, hb, _ in P.GRANT + P.WEST:
        if lk == "W07":
            continue
        A, B = pos(a), pos(b)
        pr = L.profile(terr, A, B, 30)
        gA, gB = pr["samples"][0][3], pr["samples"][-1][3]
        f = FR[band]
        eq = L.min_heights(pr, gA, gB, f, crit, 15.0, "equal")
        e10 = L.min_heights(L.profile(terr, A, B, 10), gA, gB, f, crit, 15.0, "equal")
        e90 = L.min_heights(L.profile(terr, A, B, 90), gA, gB, f, crit, 15.0, "equal")
        c1 = L.min_heights(pr, gA, gB, f, crit[:1], 15.0, "equal")
        c2 = L.min_heights(pr, gA, gB, f, crit[1:], 15.0, "equal")
        fa = L.min_heights(pr, gA, gB, f, crit, 15.0, "fixA", fixed=ha)
        fa10 = L.min_heights(L.profile(terr, A, B, 10), gA, gB, f, crit, 15.0, "fixA", fixed=ha)
        bA = (float(tw[a]["lowest_free_mount_m"]), float(tw[a]["highest_mount_m"]))
        bB = (float(tw[b]["lowest_free_mount_m"]), float(tw[b]["highest_mount_m"]))
        msA, msB, ok = L.min_heights(pr, gA, gB, f, crit, 15.0, "minsum", bounds=(bA, bB))
        # feasibility: lowest B needed with A at its highest mount
        needB_at_maxA = L.min_heights(pr, gA, gB, f, crit, 15.0, "fixA", fixed=bA[1])
        feasible = needB_at_maxA <= bB[1] + 1e-9
        gov = "sub-refraction" if c2 > c1 else "normal"
        T[f"s4.{lk}.equal_m"] = r(eq, 1)
        T[f"s4.{lk}.equal_spread"] = r(max(eq, e10, e90) - min(eq, e10, e90), 1)
        T[f"s4.{lk}.normal_only_m"] = r(c1, 1)
        T[f"s4.{lk}.governs"] = gov
        T[f"s4.{lk}.fixA_hB_m"] = r(fa, 1)
        T[f"s4.{lk}.fixA_spread"] = r(abs(fa - fa10), 1)
        T[f"s4.{lk}.feasible"] = feasible
        T[f"s4.{lk}.needB_at_maxA"] = r(needB_at_maxA, 1)
        if feasible:
            T[f"s4.{lk}.minsum_sum"] = r(msA + msB, 1)
        rows.append(f"{lk},{eq:.1f},{e10:.1f},{e90:.1f},{gov},{ha},{fa:.1f},{msA:.1f},{msB:.1f},{feasible},{bB[1]}")
    (root / "truth" / "s4_heights.csv").write_text("\n".join(rows) + "\n")

    # ---------------- s5: the area ULS cut
    U = L.load_uls(S / "uls" / "swwi_2026-12-06")
    Ps = L.uls_paths(U)
    T["s5.licences"] = len(U)
    T["s5.paths"] = len(Ps)
    for site, R in (("RICHLAND-RIDGE", 10000), ("ONTARIO-RIDGE", 10000), ("VIROQUA-WT", 5000)):
        s0 = pos(site)
        near = sorted({(p["cs"], p["path"]) for p in Ps if min(L.hav_dist(*s0, *p["tx"]), L.hav_dist(*s0, *p["rx"])) <= R})
        T[f"s5.{site}.{R // 1000}km.paths"] = len(near)
        T[f"s5.{site}.{R // 1000}km.callsigns"] = sorted({c for c, _ in near})
        dd = sorted(min(L.hav_dist(*s0, *p["tx"]), L.hav_dist(*s0, *p["rx"])) for p in Ps)
        T[f"s5.{site}.{R // 1000}km.margin_m"] = r(min(abs(d - R) for d in dd), 0)
        outside = sorted({p["cs"] for p in Ps if R < min(L.hav_dist(*s0, *p["tx"]), L.hav_dist(*s0, *p["rx"])) <= R + 3000}
                         - {c for c, _ in near})
        T[f"s5.{site}.{R // 1000}km.just_outside"] = outside[:5]
    colo = {}
    for n in [x[0] for x in P._S1]:
        s0 = pos(n)
        cs = sorted({p["cs"] for p in Ps if min(L.hav_dist(*s0, *p["tx"]), L.hav_dist(*s0, *p["rx"])) <= 500})
        if cs:
            colo[n] = cs
    T["s5.colocated_500m"] = colo
    lic = next(v for v in U.values() if v["cs"] == "WXQW168")
    T["s5.WXQW168.loc1"] = [r(lic["locs"]["1"]["lat"], 6), r(lic["locs"]["1"]["lon"], 6)]
    T["s5.WXQW168.ground1"] = lic["locs"]["1"]["ground"]
    T["s5.WXQW168.paths"] = len(lic["paths"])
    T["s5.WXQW168.freqs"] = sorted({c[0] for p in Ps if p["cs"] == "WXQW168" for c in p["chans"]})

    # ---------------- s6: screening (sphere bearings as of s6) + the C/I estimate
    EQ = {b: (pw, g, bw) for b, _r, pw, _a, g, bw in P.EQUIP}
    BWP = {6: 30.0, 11: 80.0, 18: 50.0}
    allh = []
    for lk, a, b, band, ha, hb, _ in P.GRANT + P.WEST:
        if lk not in P.CHANNELS:
            continue
        fab, fba = P.CHANNELS[lk]
        pw, g, beam = EQ[band]
        H = SR.screen_link(lk, pos(a), pos(b), fab, fba, BWP[band], beam, pw + g, g, P.SCREEN_RADIUS_KM[band] * 1000, Ps)
        allh += H
        T[f"s6.{lk}.hits"] = len(H)
        T[f"s6.{lk}.co"] = sorted({h["cs"] for h in H if h["rel"] == "co"})
        T[f"s6.{lk}.adj"] = sorted({h["cs"] for h in H if h["rel"] == "adj"})
        wide = SR.screen_link(lk, pos(a), pos(b), fab, fba, BWP[band], 360, pw + g, g, P.SCREEN_RADIUS_KM[band] * 1000, Ps)
        hitset = {(h["cs"], h["path"]) for h in H}
        T[f"s6.{lk}.decoys"] = sorted({h["cs"] for h in wide if h["rel"] == "co" and (h["cs"], h["path"]) not in hitset
                                      and h["off_pl"] > 15 and h["off_ex"] > 15} - {h["cs"] for h in H})
        far = SR.screen_link(lk, pos(a), pos(b), fab, fba, BWP[band], beam, pw + g, g, 90000, Ps)
        T[f"s6.{lk}.beyond_radius"] = sorted({h["cs"] for h in far if h["km"] > P.SCREEN_RADIUS_KM[band] + 5}
                                            - {h["cs"] for h in H})
        for h in H:
            if h["ci_db"] is not None:
                T[f"s6.{lk}.ci.{h['cs']}_{h['path']}_{h['dir'].replace('>', '')}_{h['role']}"] = h["ci_db"]
    (root / "truth" / "s6_hits.csv").write_text("link,dir,role,call_sign,path,relation,km,off_axis_theirs,off_axis_ours,same_site,ci_db\n" + "".join(
        f"{h['link']},{h['dir']},{h['role']},{h['cs']},{h['path']},{h['rel']},{h['km']},{h['off_ex']},{h['off_pl']},{h['same_site']},{'' if h['ci_db'] is None else h['ci_db']}\n" for h in allh))

    # ---------------- s7: ellipsoid + tower company list
    for line in (S / "coordinator" / "pcn_reply_2027-02-11.txt").read_text().splitlines():
        pass
    for lk in P.coordinator_links():
        _, a, b, *_x = next(x for x in P.GRANT if x[0] == lk)
        dA = L.dms(sites[a]["lat"], "N", "S"), L.dms(sites[a]["lon"], "E", "W")
        dB = L.dms(sites[b]["lat"], "N", "S"), L.dms(sites[b]["lon"], "E", "W")
        A2 = (L.parse_dms(*dA[0]), L.parse_dms(*dA[1])); B2 = (L.parse_dms(*dB[0]), L.parse_dms(*dB[1]))
        s_, az1, az2 = L.vincenty_inverse(*A2, *B2)
        T[f"s7.{lk}.km"] = r(s_ / 1000, 3)
        T[f"s7.{lk}.az_ab"] = r(az1, 2)
        T[f"s7.{lk}.az_ba"] = r((az2 + 180) % 360, 2)
        s0, a0, _ = L.vincenty_inverse(*pos(a), *pos(b))
        T[f"s7.{lk}.km_sitescsv"] = r(s0 / 1000, 3)
        T[f"s7.{lk}.az_ab_sitescsv"] = r(a0, 2)
        T[f"s7.{lk}.km_sphere"] = r(L.hav_dist(*pos(a), *pos(b)) / 1000, 3)
        T[f"s7.{lk}.az_sphere"] = r(L.sph_bearing(*pos(a), *pos(b)), 2)
    tc = {}
    for sid, name, la, lo, gft, hft in P.towerco_rows():
        tc[name] = {"id": sid, "ground_m": r(gft * 0.3048, 1), "height_m": r(hft * 0.3048, 1)}
        # decimal of the DMS string (QA parse)
    import re
    def qa_parse(sx):
        sx = sx.strip()
        m = re.match(r"^(-?\d+(?:\.\d+)?)$", sx)
        if m:
            return float(m.group(1))
        nums = re.findall(r"\d+(?:\.\d+)?", sx)
        hemi = re.findall(r"[NSEW]", sx)[-1]
        return L.parse_dms(nums[0], nums[1], nums[2], hemi)
    for sid, name, la, lo, gft, hft in P.towerco_rows():
        tc[name]["lat"] = r(qa_parse(la), 6); tc[name]["lon"] = r(qa_parse(lo), 6)
        tc[name]["moved_m"] = r(L.vincenty_inverse(tc[name]["lat"], tc[name]["lon"], *pos(name))[0], 1)
    T["s7.towerco"] = tc
    # a geodesic test value (long, so sphere vs ellipsoid differ clearly): Westby to Galesville
    s_, a1, a2 = L.vincenty_inverse(*pos("WESTBY-RIDGE"), *pos("GALESVILLE-BLUFF"))
    T["s7.westby_galesville_km"] = r(s_ / 1000, 3)
    T["s7.westby_galesville_az"] = r(a1, 2)
    la, lo = L.vincenty_direct(*pos("WESTBY-RIDGE"), 300.0, 25000.0)
    T["s7.direct_westby_300deg_25km"] = [r(la, 6), r(lo, 6)]

    # ---------------- s8: the 3-year plan against the state cut (ellipsoidal from s7 on)
    def ell_d(a1, o1, a2, o2):
        return L.vincenty_inverse(a1, o1, a2, o2)[0]

    def ell_b(a1, o1, a2, o2):
        return L.vincenty_inverse(a1, o1, a2, o2)[1]

    allS, plan = P.build_plan()
    W = L.load_uls(S / "uls" / "wi_2026-12-06")

    def screen_plan(uls):
        paths = L.uls_paths(uls)
        res = {}
        for lk, a, b, band, ha, hb, fab, fba, em in plan:
            A = (allS[a]["lat"], allS[a]["lon"]); B = (allS[b]["lat"], allS[b]["lon"])
            R = P.SCREEN_RADIUS_KM[band] * 1000
            cand = [p for p in paths if min(L.hav_dist(*A, *p["tx"]), L.hav_dist(*A, *p["rx"]),
                                            L.hav_dist(*B, *p["tx"]), L.hav_dist(*B, *p["rx"])) <= R + 2000]
            pw, g, beam = EQ[band]
            res[lk] = SR.screen_link(lk, A, B, fab, fba, L.emission_bw_mhz(em), beam, pw + g, g, R, cand,
                                     dist=ell_d, brg=ell_b)
        return res

    base = screen_plan(W)
    tot = sum(len(v) for v in base.values())
    T["s8.links"] = len(plan)
    T["s8.total_hits"] = tot
    T["s8.links_with_hits"] = sum(1 for v in base.values() if v)
    T["s8.links_with_co"] = sum(1 for v in base.values() if any(h["rel"] == "co" for h in v))
    for lk in ("P001", "P050", "P123", "P200", "P287"):
        T[f"s8.{lk}.hits"] = len(base[lk])
        T[f"s8.{lk}.co"] = sorted({h["cs"] for h in base[lk] if h["rel"] == "co"})
    (root / "truth" / "s8_hits.csv").write_text("link,dir,role,call_sign,path,relation,km\n" + "".join(
        f"{h['link']},{h['dir']},{h['role']},{h['cs']},{h['path']},{h['rel']},{h['km']}\n" for v in base.values() for h in v))

    # ---------------- s9: the week's daily files applied to the state cut; re-screen only links near changes
    grant_rows = []
    for lk, a, b, band, ha, hb, _n in P.GRANT:
        fab, fba = P.CHANNELS[lk]
        grant_rows.append((lk, a, b, band, ha, hb, fab, fba, P.EMISSION[band]))
    allS2 = dict(allS); allS2.update(sites)
    every = grant_rows + list(plan)

    def screen_rows(uls, rows):
        paths = L.uls_paths(uls)
        res = {}
        for lk, a, b, band, ha, hb, fab, fba, em in rows:
            A = (allS2[a]["lat"], allS2[a]["lon"]); B = (allS2[b]["lat"], allS2[b]["lon"])
            R = P.SCREEN_RADIUS_KM[band] * 1000
            cand = [p for p in paths if min(L.hav_dist(*A, *p["tx"]), L.hav_dist(*A, *p["rx"]),
                                            L.hav_dist(*B, *p["tx"]), L.hav_dist(*B, *p["rx"])) <= R + 2000]
            pw, g, beam = EQ[band]
            res[lk] = SR.screen_link(lk, A, B, fab, fba, L.emission_bw_mhz(em), beam, pw + g, g, R, cand,
                                     dist=ell_d, brg=ell_b)
        return res

    def near_changes(rows, lics):
        out = set()
        for lk, a, b, band, *_r in rows:
            A = (allS2[a]["lat"], allS2[a]["lon"]); B = (allS2[b]["lat"], allS2[b]["lon"])
            R = P.SCREEN_RADIUS_KM[band] * 1000
            for u in lics:
                if any(min(L.hav_dist(*A, lo["lat"], lo["lon"]), L.hav_dist(*B, lo["lat"], lo["lon"])) <= R
                       for lo in u["locs"].values()):
                    out.add(lk)
        return out

    key = lambda h: (h["dir"], h["role"], h["cs"], h["path"], h["rel"])

    def affected_of(b0, b1):
        out = {}
        for lk in b0:
            k0 = {key(h) for h in b0[lk]}; k1 = {key(h) for h in b1[lk]}
            if k0 != k1:
                out[lk] = {"gone": sorted("/".join(x) for x in k0 - k1), "new": sorted("/".join(x) for x in k1 - k0)}
        return out

    days = sorted((S / "uls" / "daily").iterdir())
    new, changes = SR.apply_dailies(W, days)
    T["s9.daily_files"] = len(days)
    T["s9.changes"] = [list(c) for c in changes]
    T["s9.technical"] = sorted({c[1] for c in changes if c[2] == "technical"})
    T["s9.administrative_count"] = len({c[1] for c in changes if c[2] == "administrative"})
    T["s9.administrative_sample"] = sorted({c[1] for c in changes if c[2] == "administrative"})[:6]
    T["s9.cancelled"] = sorted({c[1] for c in changes if c[2].startswith("cancelled")})
    T["s9.new"] = sorted({c[1] for c in changes if c[2] == "new"})
    T["s9.licences_after"] = len(new)
    changed = {c[1] for c in changes if c[2] != "administrative"}
    lics = [u for u in list(W.values()) + list(new.values()) if u["cs"] in changed]
    rescreen = near_changes(every, lics)
    T["s9.rescreen_count"] = len(rescreen)
    T["s9.rescreen"] = sorted(rescreen)
    T["s9.not_rescreened_sample"] = sorted(set(r[0] for r in every) - rescreen)[:8]
    sub = [r for r in every if r[0] in rescreen]
    b0 = screen_rows(W, sub); b1 = screen_rows(new, sub)
    T["s9.affected_real_week"] = affected_of(b0, b1)
    # the QA-made later daily (check_inputs/daily_extra): WYVH156 path 9 toward Hillsboro on 11325
    extra = sorted((root / "check_inputs" / "daily_extra").iterdir())
    new2, changes2 = SR.apply_dailies(new, extra)
    lics2 = [u for u in list(new.values()) + list(new2.values()) if u["cs"] in {c[1] for c in changes2 if c[2] != "administrative"}]
    resc2 = near_changes(every, lics2)
    sub2 = [r for r in every if r[0] in resc2]
    T["s9.extra_changes"] = [list(c) for c in changes2]
    T["s9.extra_rescreen_count"] = len(resc2)
    T["s9.extra_affected"] = affected_of(screen_rows(new, sub2), screen_rows(new2, sub2))
    T["s9.grant_L05_hits_base"] = len(screen_rows(W, [r for r in every if r[0] == "L05"])["L05"])

    # ---------------- s10: the PCN sheet for L05 (values the coordinator asks for)
    lk, a, b, band, ha, hb, _n = next(x for x in P.GRANT if x[0] == "L05")
    pw, g, beam = EQ[band]
    s_, az1, az2 = L.vincenty_inverse(*pos(a), *pos(b))
    fmt = lambda d: f"{d[0]}-{d[1]:02d}-{d[2]:04.1f} {d[3]}"
    T["s10.L05"] = {"km": r(s_ / 1000, 3), "az_ab": r(az1, 2), "az_ba": r((az2 + 180) % 360, 2),
                    "a_lat_dms": fmt(L.dms(pos(a)[0], "N", "S")), "a_lon_dms": fmt(L.dms(pos(a)[1], "E", "W")),
                    "b_lat_dms": fmt(L.dms(pos(b)[0], "N", "S")), "b_lon_dms": fmt(L.dms(pos(b)[1], "E", "W")),
                    "eirp_dbm": r(pw + g, 1), "f_ab": P.CHANNELS["L05"][0], "f_ba": P.CHANNELS["L05"][1],
                    "emission": P.EMISSION[band], "ground_a": T["s1.L05.ground_a"], "ground_b": T["s1.L05.ground_b"]}

    nested = {}
    for k, v in T.items():
        parts = k.split(".")
        d = nested
        for part in parts[:-1]:
            d = d.setdefault(part, {})
        assert parts[-1] not in d, k
        d[parts[-1]] = v
    (root / "truth" / "checks.json").write_text(json.dumps(nested, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
