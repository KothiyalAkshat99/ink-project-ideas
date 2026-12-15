"""ringfarm level data as RON text (hand-authored look). Imported by build_all.py."""

CROPS = """// Crop stats for the greenhouse ring (from the balance sheet, tab "crops", v14).
// water_lph: litres per hour while growing; light_need_h: light hours per day for full yield;
// yield_kg: kg per growth cycle at full light and water; priority: 1 = watered first; cost: build credits.
(
    crops: [
        (name: "lettuce",     water_lph: 4.0, light_need_h: 8.0, yield_kg: 3.2, priority: 2, cost: 40),
        (name: "tomato",      water_lph: 7.5, light_need_h: 11.0, yield_kg: 6.5, priority: 1, cost: 90),
        (name: "basil",       water_lph: 2.5, light_need_h: 8.0, yield_kg: 1.1, priority: 3, cost: 30),
        (name: "dwarf_wheat", water_lph: 6.0, light_need_h: 12.0, yield_kg: 4.8, priority: 2, cost: 70),
        (name: "potato",      water_lph: 5.5, light_need_h: 9.0, yield_kg: 7.0, priority: 2, cost: 60),
        (name: "strawberry",  water_lph: 5.0, light_need_h: 10.0, yield_kg: 2.4, priority: 3, cost: 80),
        (name: "soy",         water_lph: 6.5, light_need_h: 11.0, yield_kg: 5.2, priority: 1, cost: 75),
    ],
)
"""

L03 = """// Level 3 "Spin-up": the first greenhouse ring the player builds.
// Socket angles are measured on the ring, 0 = spinward docking side, counter-clockwise.
Level(
    id: "l03",
    name: "Spin-up",
    sockets: [
        Socket(id: 0, angle_deg: 0.0, kind: Planter),
        Socket(id: 1, angle_deg: 60.0, kind: Planter),
        Socket(id: 4, angle_deg: 240.0, kind: Planter),
        Socket(id: 5, angle_deg: 300.0, kind: Planter),
        Socket(id: 2, angle_deg: 120.0, kind: Planter),
        Socket(id: 3, angle_deg: 180.0, kind: Hatch), // airlock hatch, no planter
    ],
    supply_lph: 34.0,
    pipes: [
        Pipe(id: "p1", from: "TANK", to: "J1", cap_lph: 20.0),
        Pipe(id: "p2", from: "TANK", to: "J2", cap_lph: 16.0),
        Pipe(id: "p3", from: "J1", to: "J3", cap_lph: 3.0),
        Pipe(id: "p4", from: "J2", to: "J3", cap_lph: 3.0),
        Pipe(id: "p5", from: "J1", to: "S0", cap_lph: 8.0),
        Pipe(id: "p6", from: "J1", to: "S1", cap_lph: 8.0),
        Pipe(id: "p7", from: "J3", to: "S2", cap_lph: 6.0),
        Pipe(id: "p8", from: "J3", to: "S4", cap_lph: 6.0),
        Pipe(id: "p9", from: "J2", to: "S5", cap_lph: 10.0),
    ],
    goals: Goals(
        target_yield_kg: 20.0,
        target_margin_lph: 6.0,
        weights: (yield: 0.7, margin: 0.3),
        pass_score: 0.75,
    ),
)
"""

L07 = """// Level 7 "Twin spines": eight planters, two supply mains, the old J4 loop from the first refit.
Level(
    id: "l07",
    name: "Twin spines",
    sockets: [
        Socket(id: 0, angle_deg: 0.0, kind: Planter),
        Socket(id: 1, angle_deg: 45.0, kind: Planter),
        Socket(id: 2, angle_deg: 90.0, kind: Planter),
        Socket(id: 3, angle_deg: 135.0, kind: Planter),
        Socket(id: 4, angle_deg: 180.0, kind: Planter),
        Socket(id: 5, angle_deg: 225.0, kind: Planter),
        Socket(id: 6, angle_deg: 270.0, kind: Planter),
        Socket(id: 7, angle_deg: 315.0, kind: Planter),
    ],
    shadows: [
        Shadow(name: "solar wing", sun_from_deg: 80.0, sun_to_deg: 115.0, sockets: [1, 2]),
    ],
    supply_lph: 44.0,
    pipes: [
        Pipe(id: "m1", from: "TANK", to: "J1", cap_lph: 22.0),
        Pipe(id: "m2", from: "TANK", to: "J2", cap_lph: 22.0),
        Pipe(id: "a1", from: "J1", to: "S0", cap_lph: 7.5),
        Pipe(id: "a2", from: "J1", to: "S1", cap_lph: 7.5),
        Pipe(id: "a3", from: "J1", to: "J3", cap_lph: 9.0, aged: true),
        Pipe(id: "a4", from: "J3", to: "S2", cap_lph: 7.0),
        Pipe(id: "a5", from: "J3", to: "S3", cap_lph: 7.0),
        Pipe(id: "b1", from: "J2", to: "S4", cap_lph: 7.5),
        Pipe(id: "b2", from: "J2", to: "S5", cap_lph: 7.5),
        Pipe(id: "b3", from: "J2", to: "J4", cap_lph: 10.0, aged: true),
        Pipe(id: "b4", from: "J4", to: "S6", cap_lph: 7.0, aged: true),
        Pipe(id: "b5", from: "J4", to: "S7", cap_lph: 7.0),
        Pipe(id: "x1", from: "J3", to: "J4", cap_lph: 3.0, aged: true),
    ],
    goals: Goals(
        target_yield_kg: 30.0,
        target_margin_lph: 8.0,
        weights: (yield: 0.6, margin: 0.4),
        pass_score: 0.70,
    ),
)
"""

ORBIT_LEO = """// Low orbit illumination schedule used by levels 1-8.
Orbit(
    name: "leo",
    period_min: 92,
    tick_min: 1,
    sun_phase_deg: 0.5,
    eclipse: (start_min: 57, end_min: 92),
    shadows: [
        Shadow(name: "docking spine", sun_from_deg: 200.0, sun_to_deg: 250.0, sockets: [4, 5]),
    ],
)
"""

ORBIT_HEO = """// High orbit schedule for the late-game rings (schema 2: times in seconds).
Orbit(
    name: "heo",
    period_s: 43200,
    tick_s: 300,
    sun_phase_deg: 31.25,
    eclipse: (start_s: 39600, end_s: 43200),
    shadows: [
        Shadow(name: "docking spine", sun_from_deg: 200.0, sun_to_deg: 250.0, sockets: [4, 5]),
    ],
)
"""
