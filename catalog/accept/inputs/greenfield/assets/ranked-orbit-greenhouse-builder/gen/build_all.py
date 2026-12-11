#!/usr/bin/env python3
"""Build every ringfarm fixture (samples/) and truth file (truth/). Python stdlib only.

python3 -I gen/build_all.py
Levels, crops and orbits are hand-authored RON text in gen/data.py; layouts, Kasia's light sheet, the disruption
model, review cases and the replay format note are written here; truth comes from check_inputs/ringsim.py (exact
fractions). The s9 success rate is exact (enumeration over every disruption state), not sampled.
"""
import sys
sys.dont_write_bytecode = True
import itertools, json, math, shutil
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "check_inputs")]
import data            # noqa: E402
import ronlite         # noqa: E402
import ringsim as R    # noqa: E402

S, T = ROOT / "samples", ROOT / "truth"
r2 = lambda x: round(float(x), 2)
r3 = lambda x: round(float(x), 3)

LAY_K = {0: "lettuce", 1: "tomato", 2: "basil", 4: "potato", 5: "tomato"}
LAY_A = {0: "tomato", 1: "basil", 2: "dwarf_wheat", 3: "basil", 4: "strawberry", 5: "potato", 6: "potato", 7: "lettuce"}
LAY_B = {0: "basil", 1: "dwarf_wheat", 2: "lettuce", 3: "lettuce", 4: "tomato", 5: "strawberry", 6: "basil", 7: "strawberry"}
DIS = {"junction_closed_p": Fr(8, 100), "aged_pipe_halved_p": Fr(15, 100), "supply_drop_p": Fr(10, 100), "supply_drop_factor": Fr(7, 10)}
CASES = [("quiet orbit", [], [], False), ("J3 valve service", ["J3"], [], False), ("J4 loop closed", ["J4"], [], False),
         ("both loops aged", [], ["a3", "b3", "b4", "x1"], False), ("tank pump at 70%", [], [], True),
         ("J1 closed", ["J1"], [], False), ("J4 closed, pump at 70%", ["J4"], [], True), ("cross-link aged", [], ["x1"], False)]


def layout_ron(level, title, lay):
    rows = "\n".join('        (socket: %d, crop: "%s"),' % (k, v) for k, v in sorted(lay.items()))
    return "// %s\n(\n    level: \"%s\",\n    placements: [\n%s\n    ],\n)\n" % (title, level, rows)


def check_boundaries(level, orbit):
    per, tick, es, ee, phase, shadows = R.orbit_params(orbit)
    shadows = shadows + [ronlite.fields(s) for s in ronlite.fields(level).get("shadows", [])]
    for k in range(int(per / tick)):
        phi = (phase + 360 * k * tick / per) % 360
        for s in ronlite.fields(level)["sockets"]:
            assert abs(math.cos(math.radians(float(phi) - ronlite.fields(s)["angle_deg"]))) > 1e-6, (k, s)
        for sh in shadows:
            assert phi not in (R.F(sh["sun_from_deg"]), R.F(sh["sun_to_deg"]))


def main():
    for d in ("levels", "balance", "orbits", "sheets", "layouts", "disruptions", "notes"):
        shutil.rmtree(S / d, ignore_errors=True)
        (S / d).mkdir(parents=True)
    files = {"levels/l03.ron": data.L03, "levels/l07.ron": data.L07, "balance/crops.ron": data.CROPS,
             "orbits/orbit_leo.ron": data.ORBIT_LEO, "orbits/orbit_heo.ron": data.ORBIT_HEO,
             "layouts/l03_kasia.ron": layout_ron("l03", "Kasia's current l03 layout (playtest build 0.9.3)", LAY_K),
             "layouts/l07_a.ron": layout_ron("l07", "l07 option A (Kasia): heavy croppers on the sunny side", LAY_A),
             "layouts/l07_b.ron": layout_ron("l07", "l07 option B (Kasia): light drinkers, keeps a water margin", LAY_B)}
    for rel, text in files.items():
        (S / rel).write_text(text)
    crops = R.crops_table(ronlite.loads(data.CROPS))
    l03, l07 = ronlite.loads(data.L03), ronlite.loads(data.L07)
    leo, heo = ronlite.loads(data.ORBIT_LEO), ronlite.loads(data.ORBIT_HEO)
    for lv in (l03, l07):
        for o in (leo, heo):
            check_boundaries(lv, o)
    t = {}
    # s1 neighbours by angle
    socks = sorted((ronlite.fields(s) for s in ronlite.fields(l03)["sockets"]), key=lambda s: s["angle_deg"])
    ids = [s["id"] for s in socks]
    t["s1"] = {"ring_order": ids, "neighbours": {str(i): sorted([ids[(k - 1) % len(ids)], ids[(k + 1) % len(ids)]]) for k, i in enumerate(ids)},
               "hatch": [s["id"] for s in socks if s["kind"] == "Hatch"], "file_order": [ronlite.fields(s)["id"] for s in ronlite.fields(l03)["sockets"]]}
    # s2 placement
    two = {2: "lettuce", 5: "tomato"}
    t["s2"] = {"water_lph": r2(sum(R.F(crops[c]["water_lph"]) for c in two.values())),
               "light_need_h": r2(sum(R.F(crops[c]["light_need_h"]) for c in two.values())),
               "cost": R.cost(crops, two), "yield_kg": r2(sum(R.F(crops[c]["yield_kg"]) for c in two.values()))}
    # s3 light
    lh = R.light_hours(l03, leo)
    t["s3"] = {"light_h": {str(k): r2(v) for k, v in sorted(lh.items())}}
    with open(S / "sheets/light_check.csv", "w", newline="") as f:
        f.write("socket,angle_deg,light_h_per_day,notes\n")
        for s in socks:
            if s["kind"] == "Hatch":
                continue
            note = "spine shadow" if s["id"] in (4, 5) else ""
            f.write("%d,%.0f,%.2f,%s\n" % (s["id"], s["angle_deg"], float(lh[s["id"]]), note))
    # s4 water
    dk, sup = R.water(l03, crops, LAY_K)
    t["s4"] = {"delivered": {str(k): r2(v) for k, v in sorted(dk.items())}, "supply": r2(sup),
               "total_delivered": r2(sum(dk.values())), "demand": r2(sum(R.F(crops[c]["water_lph"]) for c in LAY_K.values())),
               "unmet": {str(k): r2(R.F(crops[LAY_K[k]]["water_lph"]) - v) for k, v in sorted(dk.items()) if R.F(crops[LAY_K[k]]["water_lph"]) > v}}
    # s5 editor script result
    ed = dict(LAY_K)
    ed[2] = "soy"
    de, _ = R.water(l03, crops, ed)
    t["s5"] = {"script": ["drag soy 2", "drag basil 3"], "layout": {str(k): v for k, v in sorted(ed.items())},
               "water_demand": r2(sum(R.F(crops[c]["water_lph"]) for c in ed.values())), "delivered_total": r2(sum(de.values())),
               "delivered": {str(k): r2(v) for k, v in sorted(de.items())}}
    # s6 closed J2
    dc, _ = R.water(l03, crops, LAY_K, closed=("J2",))
    loss = {str(k): r2(dk[k] - dc[k]) for k in sorted(dk) if dk[k] - dc[k] > 0}
    t["s6"] = {"delivered": {str(k): r2(v) for k, v in sorted(dc.items())}, "loss": loss,
               "loss_by_crop": {c: r2(sum(dk[k] - dc[k] for k in dk if LAY_K[k] == c)) for c in sorted(set(LAY_K.values())) if any(dk[k] - dc[k] > 0 for k in dk if LAY_K[k] == c)},
               "untouched": [k for k in sorted(dk) if dk[k] == dc[k]]}
    # s7 compare on l07 LEO
    def sc(lay, o):
        r = R.score(l07, crops, lay, o)
        return {"score": r3(r["score"]), "yield_kg": r2(r["yield_kg"]), "margin_lph": r2(r["margin_lph"]), "pass": r["pass"],
                "delivered": {str(k): r2(v) for k, v in sorted(r["delivered"].items())}, "score_exact": str(r["score"])}
    t["s7"] = {"A": sc(LAY_A, leo), "B": sc(LAY_B, leo), "cost_A": R.cost(crops, LAY_A), "cost_B": R.cost(crops, LAY_B)}
    assert t["s7"]["cost_A"] == t["s7"]["cost_B"]
    assert t["s7"]["A"]["yield_kg"] > t["s7"]["B"]["yield_kg"] and t["s7"]["B"]["score"] > t["s7"]["A"]["score"]
    # s8 HEO
    t["s8"] = {"light_h_l07": {str(k): r2(v) for k, v in sorted(R.light_hours(l07, heo).items())},
               "light_h_l07_leo": {str(k): r2(v) for k, v in sorted(R.light_hours(l07, leo).items())},
               "A": sc(LAY_A, heo), "B": sc(LAY_B, heo)}
    assert t["s8"]["A"]["score"] > t["s8"]["B"]["score"]
    # s9 disruptions: exact probability for layout B on LEO
    js = ["J1", "J2", "J3", "J4"]
    aged = [ronlite.fields(p)["id"] for p in ronlite.fields(l07)["pipes"] if ronlite.fields(p).get("aged")]
    p_ok = Fr(0)
    for jc in itertools.product((0, 1), repeat=len(js)):
        for ah in itertools.product((0, 1), repeat=len(aged)):
            for sd in (0, 1):
                pr = Fr(1)
                for b in jc:
                    pr *= DIS["junction_closed_p"] if b else 1 - DIS["junction_closed_p"]
                for b in ah:
                    pr *= DIS["aged_pipe_halved_p"] if b else 1 - DIS["aged_pipe_halved_p"]
                pr *= DIS["supply_drop_p"] if sd else 1 - DIS["supply_drop_p"]
                r = R.score(l07, crops, LAY_B, leo, closed=tuple(j for j, b in zip(js, jc) if b),
                            halved=tuple(a for a, b in zip(aged, ah) if b), supply_factor=DIS["supply_drop_factor"] if sd else 1)
                if r["pass"]:
                    p_ok += pr
    sd500 = math.sqrt(float(p_ok) * (1 - float(p_ok)) / 500)
    cases = {}
    for name, closed, halved, drop in CASES:
        r = R.score(l07, crops, LAY_B, leo, closed=tuple(closed), halved=tuple(halved), supply_factor=DIS["supply_drop_factor"] if drop else 1)
        cases[name] = {"pass": r["pass"], "score": r3(r["score"])}
    t["s9"] = {"p_success": r3(p_ok), "p_exact": str(p_ok), "sd_500": round(sd500, 4), "aged": aged, "cases": cases}
    (S / "disruptions/disruptions.ron").write_text(
        "// Disruption model for resilience runs (balance sheet tab \"events\"). Each scenario draws every item\n"
        "// independently: each junction closed for repair, each aged pipe at half capacity, the tank pump down to\n"
        "// supply_drop_factor of the level's supply.\n(\n    junction_closed_p: 0.08,\n    aged_pipe_halved_p: 0.15,\n"
        "    supply_drop_p: 0.10,\n    supply_drop_factor: 0.7,\n)\n")
    rows = []
    for name, closed, halved, drop in CASES:
        rows.append('        (name: "%s", closed: [%s], halved: [%s], supply_drop: %s),' % (
            name, ", ".join('"%s"' % j for j in closed), ", ".join('"%s"' % h for h in halved), "true" if drop else "false"))
    (S / "disruptions/review_cases.ron").write_text("// Scenarios the producer asked about after the l07 playtest.\n(\n    level: \"l07\",\n"
                                                    "    layout: \"layouts/l07_b.ron\",\n    orbit: \"leo\",\n    cases: [\n" + "\n".join(rows) + "\n    ],\n)\n")
    # s10 replay
    (S / "notes/replay_format.txt").write_text(REPLAY_NOTE)
    t["s10"] = {"layout": "B", "orbit": "leo", "level": "l07", "expect": sc(LAY_B, leo)}
    T.mkdir(parents=True, exist_ok=True)
    (T / "ringfarm.json").write_text(json.dumps(t, indent=1, sort_keys=True) + "\n")
    print("ok")


REPLAY_NOTE = """Replay files for challenge levels -- from Ola (gameplay programmer), pinned in #greenhouse

The game's challenge loader reads one RON file per challenge and re-simulates it on load; if the numbers do not
match, the challenge is rejected. Shape:

Replay(
    level: "l07",                 // level id, must match the level file
    orbit: "leo",                 // orbit schedule name
    placements: [                 // the reference solution, one entry per planted socket
        (socket: 0, crop: "basil"),
    ],
    expect: (
        score: 0.704,             // 3 decimals
        yield_kg: 16.43,          // 2 decimals
        delivered_lph: {0: 2.5},  // per planted socket, 2 decimals
        goal_met: true,
    ),
)

Rules the loader applies: every socket exists and is a Planter, no socket twice, crops from crops.ron, and the
re-simulated score, yield and deliveries equal the expect block within the last printed decimal. Struct names
(Replay, Placement) are optional, as with serde's ron.
"""

if __name__ == "__main__":
    main()
