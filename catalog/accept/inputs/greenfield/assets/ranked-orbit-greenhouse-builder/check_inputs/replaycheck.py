#!/usr/bin/env python3
"""QA measurer: re-simulate a ringfarm challenge replay the way the game's loader does (notes/replay_format.txt).

python3 -I replaycheck.py REPLAY.ron LEVEL.ron CROPS.ron ORBIT.ron
Prints one fact per line: parsed, level_match, orbit_match, placements, sockets_valid, crops_valid, score_ref,
score_stated, score_match, yield_match, delivered_match, goal_met_ref, goal_met_stated, verdict (accept|reject).
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ronlite        # noqa: E402
import ringsim as R   # noqa: E402


def main(rp, lp, cp, op):
    try:
        rep = ronlite.fields(ronlite.load(rp))
    except Exception as e:   # noqa: BLE001
        print("parsed no (%s)" % str(e)[:80])
        print("verdict reject")
        return
    print("parsed yes")
    level, crops, orbit = ronlite.load(lp), R.crops_table(ronlite.load(cp)), ronlite.load(op)
    lv = ronlite.fields(level)
    print("level_match", "yes" if rep.get("level") == lv["id"] else "no")
    print("orbit_match", "yes" if rep.get("orbit") == ronlite.fields(orbit)["name"] else "no")
    kinds = {ronlite.fields(s)["id"]: ronlite.fields(s)["kind"] for s in lv["sockets"]}
    lay, ok_s, ok_c = {}, True, True
    for p in rep.get("placements") or []:
        p = ronlite.fields(p)
        s, c = p.get("socket"), p.get("crop")
        if not isinstance(s, int) or kinds.get(s) != "Planter" or s in lay:
            ok_s = False
        if c not in crops:
            ok_c = False
        lay[s] = c
    print("placements", len(lay))
    print("sockets_valid", "yes" if ok_s else "no")
    print("crops_valid", "yes" if ok_c else "no")
    exp = ronlite.fields(rep.get("expect") or {})
    if not (ok_s and ok_c and lay):
        print("verdict reject")
        return
    r = R.score(level, crops, lay, orbit)
    sc = round(float(r["score"]), 3)
    print("score_ref %.3f" % sc)
    st = exp.get("score")
    print("score_stated", st)
    m1 = isinstance(st, (int, float)) and abs(st - sc) <= 0.0015
    m2 = isinstance(exp.get("yield_kg"), (int, float)) and abs(exp["yield_kg"] - float(r["yield_kg"])) <= 0.0051
    dl = exp.get("delivered_lph") or {}
    dl = {int(k): v for k, v in dl.items()} if isinstance(dl, dict) else {}
    m3 = set(dl) == set(r["delivered"]) and all(abs(float(dl[k]) - float(v)) <= 0.0051 for k, v in r["delivered"].items())
    print("score_match", "yes" if m1 else "no")
    print("yield_match", "yes" if m2 else "no")
    print("delivered_match", "yes" if m3 else "no")
    print("goal_met_ref", "yes" if r["pass"] else "no")
    print("goal_met_stated", {True: "yes", False: "no"}.get(exp.get("goal_met"), "missing"))
    ok = m1 and m2 and m3 and exp.get("goal_met") == r["pass"] and rep.get("level") == lv["id"]
    print("verdict", "accept" if ok else "reject")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
