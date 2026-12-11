#!/usr/bin/env python3
"""gripbench asset generator (seeded, stdlib only). Run from the assets folder: python3 -I gen/make_all.py
Writes Wiktor's grasplab/ folder (scenes, gripper sheet, materials, STL scans, cell log, noise config, borderline
scenes, the planner team's header wish-list, the approved case list) and truth/ from the reference contact model
described in grasplab/MODEL.md (quasi-static, prescribed jaw motion, Coulomb friction)."""
import json, math, os, random, struct

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "grasplab")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
G = 9.81
F32 = lambda v: struct.unpack("<f", struct.pack("<f", v))[0]


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


MATERIALS = [  # pad, surface, mu, pad stiffness N/mm
    ("silicone", "cardboard", 0.85, 6.0), ("silicone", "pet_bottle", 0.62, 6.0), ("silicone", "pe_film", 0.48, 6.0),
    ("silicone", "glazed_ceramic", 0.55, 6.0), ("silicone", "wood", 0.80, 6.0),
    ("aluminium", "cardboard", 0.38, 60.0), ("aluminium", "pet_bottle", 0.21, 60.0), ("aluminium", "pe_film", 0.17, 60.0),
    ("aluminium", "glazed_ceramic", 0.16, 60.0), ("aluminium", "wood", 0.33, 60.0)]
MU = {(p, s): (m, k) for p, s, m, k in MATERIALS}
GRIPPER = {"model": "Robotiq 2F-85", "opening_mm": 85.0, "finger_speed_mm_s": 25.0, "force_limit_N": 20.0,
           "pad_width_mm": 22.0, "pad_height_mm": 37.0, "lift_accel_m_s2": 2.0, "contact_tolerance_mm": 0.5}


# ------------------------------------------------------------------ geometry
def rot(yaw, x, y):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return c * x - s * y, s * x + c * y


def world_pose(objs, oid):
    o = objs[oid]
    x, y, z, yaw = o["pose"]
    if o.get("parent"):
        px, py, pz, pyaw = world_pose(objs, o["parent"])
        dx, dy = rot(pyaw, x, y)
        return px + dx, py + dy, pz + z, (pyaw + yaw) % 360
    return x, y, z, yaw


def verts_of(o, mesh=None):
    """object vertices in the object frame (box/cylinder/sphere sampled conservatively by exact extents)"""
    if o["shape"] == "mesh":
        return mesh
    return None


def extents(o, wp, g, mesh=None):
    """[xmin, xmax], [ymin, ymax], [zmin, zmax] of the object in the GRIPPER frame (x = closing axis)"""
    gx, gy, gz, gyaw = g["pose"]
    ox, oy, oz, oyaw = wp
    cx, cy = rot(-gyaw, ox - gx, oy - gy)
    th = oyaw - gyaw
    if o["shape"] == "box":
        L, W, H = o["size"]
        hx = L / 2 * abs(math.cos(math.radians(th))) + W / 2 * abs(math.sin(math.radians(th)))
        hy = L / 2 * abs(math.sin(math.radians(th))) + W / 2 * abs(math.cos(math.radians(th)))
        return (cx - hx, cx + hx), (cy - hy, cy + hy), (oz - H / 2, oz + H / 2)
    if o["shape"] == "cylinder":
        r, h = o["radius"], o["height"]
        return (cx - r, cx + r), (cy - r, cy + r), (oz - h / 2, oz + h / 2)
    if o["shape"] == "sphere":
        r = o["radius"]
        return (cx - r, cx + r), (cy - r, cy + r), (oz - r, oz + r)
    xs, ys, zs = [], [], []
    for vx, vy, vz in mesh:
        a, b = rot(th, vx, vy)
        xs.append(cx + a); ys.append(cy + b); zs.append(oz + vz)
    return (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))


def simulate(scene, mesh=None, pad=None):
    g = scene["gripper"]
    objs = {o["id"]: o for o in scene["objects"]}
    tgt = objs[scene["target"]]
    wp = world_pose(objs, tgt["id"])
    (x0, x1), (y0, y1), (z0, z1) = extents(tgt, wp, g, mesh)
    o, v, flim = GRIPPER["opening_mm"], GRIPPER["finger_speed_mm_s"], GRIPPER["force_limit_N"]
    tol = GRIPPER["contact_tolerance_mm"]
    pw, ph = GRIPPER["pad_width_mm"] / 2, GRIPPER["pad_height_mm"]
    gz = g["pose"][2]
    ev = {"object": tgt["id"]}
    width = x1 - x0
    # borderline classification
    flags = []
    if width > o + tol:
        return dict(ev, result="no_grasp", reason="wider than opening")
    if width > o - tol:
        flags.append("width")
    ov_y = min(y1, pw) - max(y0, -pw)
    if ov_y < -tol:
        return dict(ev, result="miss", reason="outside pad width")
    if abs(ov_y) <= tol:
        flags.append("pad_edge")
    pad_lo = gz - ph
    ov_z = min(z1, gz) - max(z0, pad_lo)
    if ov_z < -tol:
        return dict(ev, result="miss", reason="outside pad height")
    if abs(ov_z) <= tol:
        flags.append("pad_height")
    if x0 < -o / 2 - tol or x1 > o / 2 + tol:
        return dict(ev, result="no_grasp", reason="item outside the open jaws")
    if x0 < -o / 2 + tol or x1 > o / 2 - tol:
        flags.append("jaw_start")
    tL = (o / 2 + x0) / v
    tR = (o / 2 - x1) / v
    first = "left" if tL < tR - 1e-12 else ("right" if tR < tL - 1e-12 else "both")
    t1 = min(tL, tR)
    t2 = (o / 2 - width / 2) / v          # the first finger carries the item until the other one arrives
    push = (t2 - t1) * v
    tL, tR = (t1, t2) if first == "left" else ((t2, t1) if first == "right" else (t1, t1))
    m = tgt["mass_kg"]
    padm = pad or g.get("pad", "silicone")
    mu, k = MU[(padm, tgt["surface"])]
    tF = t2 + flim / (k * v)
    a = GRIPPER["lift_accel_m_s2"]
    margin = 2 * mu * flim / (m * (G + a))
    ev.update(result="uncertain" if flags else "grasp", uncertain=flags, t_left=round(tL, 6), t_right=round(tR, 6),
              first=first, push_mm=round(push, 6), push_force_N=round(scene["table_friction"] * m * G, 6) if push > 0 else 0.0,
              t_force_limit=round(tF, 6), slip=margin < 1.0, lift_margin=round(margin, 6), pad=padm)
    return ev


# ------------------------------------------------------------------ scenes as YAML text
def yfloat(v):
    return ("%.3f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def scene_yaml(sc, comment):
    g = sc["gripper"]
    lines = ["# " + c for c in comment.split("\n")] + ["units: mm", "table:", "  friction: %s   # table vs item (Coulomb)" % yfloat(sc["table_friction"]),
             "gripper:", "  spec: ../gripper_2f85.yaml", "  pad: %s" % g.get("pad", "silicone"),
             "  pose: {x: %s, y: %s, z: %s, yaw_deg: %s}   # TCP = pad tips; jaws close along the gripper x axis" % tuple(yfloat(float(x)) for x in g["pose"]),
             "target: %s" % sc["target"], "objects:"]
    for o in sc["objects"]:
        lines.append("  - id: %s" % o["id"])
        lines.append("    shape: %s" % o["shape"])
        if o["shape"] == "box":
            lines.append("    size: [%s]   # L x W x H" % ", ".join(yfloat(float(x)) for x in o["size"]))
        if o["shape"] in ("cylinder",):
            lines.append("    radius: %s\n    height: %s" % (yfloat(float(o["radius"])), yfloat(float(o["height"]))))
        if o["shape"] == "sphere":
            lines.append("    radius: %s" % yfloat(float(o["radius"])))
        if o["shape"] == "mesh":
            lines.append("    mesh: %s" % o["mesh"])
        if o.get("parent"):
            lines.append("    parent: %s" % o["parent"])
        lines.append("    pose: {x: %s, y: %s, z: %s, yaw_deg: %s}" % tuple(yfloat(float(x)) for x in o["pose"]))
        if "mass_kg" in o:
            lines.append("    mass_kg: %s\n    surface: %s" % (yfloat(float(o["mass_kg"])), o["surface"]))
    return "\n".join(lines) + "\n"


def cube_scene(cx=0.0, cy=0.0, yaw=0.0, size=40.0, gz=40.0, mass=0.12, surface="cardboard", gyaw=0.0):
    return {"table_friction": 0.35, "gripper": {"pose": [300.0, -50.0, gz, gyaw], "pad": "silicone"}, "target": "cube40",
            "objects": [{"id": "cube40", "shape": "box", "size": [size, size, size],
                         "pose": [300.0 + cx, -50.0 + cy, size / 2, yaw], "mass_kg": mass, "surface": surface}]}


# ------------------------------------------------------------------ STL
def stl_binary(path, tris, name):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(("binary STL %s (onboarding rig export)" % name).encode().ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        for t in tris:
            f.write(struct.pack("<3f", *normal(t)))
            for p in t:
                f.write(struct.pack("<3f", *p))
            f.write(b"\0\0")


def stl_ascii(path, tris, name):
    out = ["solid %s" % name]
    for t in tris:
        n = normal(t)
        out.append("  facet normal %.6e %.6e %.6e" % n)
        out.append("    outer loop")
        for p in t:
            out.append("      vertex %.6e %.6e %.6e" % p)
        out.append("    endloop")
        out.append("  endfacet")
    out.append("endsolid %s" % name)
    w(path, "\n".join(out) + "\n")


def normal(t):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
    ux, uy, uz, vx, vy, vz = bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az
    n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
    L = math.sqrt(sum(c * c for c in n)) or 1.0
    return tuple(c / L for c in n)


def rings_to_tris(rings, cap_bottom=True, cap_top=True):
    tris = []
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            tris.append((a[i], a[j], b[j])); tris.append((a[i], b[j], b[i]))
    for ring, up in ((rings[0], False), (rings[-1], True)):
        c = (sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n, ring[0][2])
        for i in range(n):
            j = (i + 1) % n
            tris.append((c, ring[j], ring[i]) if not up else (c, ring[i], ring[j]))
    return [tuple(tuple(F32(x) for x in p) for p in t) for t in tris]


def bottle():
    rings = []
    for z, sc in [(0, 0.96), (4, 1.0), (150, 1.0), (165, 0.82), (175, 0.5), (178, 0.38), (196, 0.38)]:
        ring = []
        for i in range(48):
            a = 2 * math.pi * i / 48
            c, s = math.cos(a), math.sin(a)
            r = (abs(c) ** 4 + abs(s) ** 4) ** -0.25
            ring.append((32 * sc * r * c if sc > 0.4 else 12 * c, 22 * sc * r * s if sc > 0.4 else 12 * s, float(z)))
        rings.append(ring)
    return rings_to_tris(rings)


def phonebox():
    L, W, H = 168.0, 84.0, 52.0
    v = [(x, y, z) for z in (0.0, H) for y in (-W / 2, W / 2) for x in (-L / 2, L / 2)]
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return [tuple(tuple(F32(c) for c in v[i]) for i in t) for t in f]


def pouch():
    a, b, nx, ny = 65.0, 40.0, 14, 10
    def zf(x, y):
        return 16.0 * (1 - (x / a) ** 2) * (1 - (y / b) ** 2)
    grid = [[(a * (2 * i / nx - 1), b * (2 * j / ny - 1)) for j in range(ny + 1)] for i in range(nx + 1)]
    tris = []
    for sign in (1, -1):
        for i in range(nx):
            for j in range(ny):
                p = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                q = [(x, y, 16.0 + sign * zf(x, y)) for x, y in p]
                if sign > 0:
                    tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
                else:
                    tris += [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
    return [tuple(tuple(F32(c) for c in p) for p in t) for t in tris]


def mug():
    rings = [[(41 * math.cos(2 * math.pi * i / 40), 41 * math.sin(2 * math.pi * i / 40), float(z)) for i in range(40)] for z in (0, 95)]
    tris = rings_to_tris(rings)
    # handle: a bent square tube from (39,0,25) out to x=62 and back to (39,0,78)
    pts = [(39 + 23 * math.sin(math.pi * k / 10), 0.0, 25 + 53 * k / 10) for k in range(11)]
    sq = []
    for (x, y, z) in pts:
        sq.append([(x - 5, -6, z - 5), (x + 5, -6, z - 5), (x + 5, 6, z - 5), (x - 5, 6, z - 5)])
    for a, b in zip(sq, sq[1:]):
        for i in range(4):
            j = (i + 1) % 4
            tris.append((a[i], a[j], b[j])); tris.append((a[i], b[j], b[i]))
    return [tuple(tuple(F32(c) for c in p) for p in t) for t in tris]


def uniq(tris):
    return sorted({p for t in tris for p in t})


def hull_volume(pts):
    """incremental 3-D convex hull, returns (volume mm^3, hull vertex count)"""
    pts = list(pts)
    def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
    # initial tetrahedron
    p0 = pts[0]
    p1 = max(pts, key=lambda p: dot(sub(p, p0), sub(p, p0)))
    p2 = max(pts, key=lambda p: dot(cross(sub(p1, p0), sub(p, p0)), cross(sub(p1, p0), sub(p, p0))))
    nrm = cross(sub(p1, p0), sub(p2, p0))
    p3 = max(pts, key=lambda p: abs(dot(nrm, sub(p, p0))))
    faces = [(p0, p1, p2), (p0, p3, p1), (p1, p3, p2), (p2, p3, p0)]
    cen = tuple(sum(c) / 4 for c in zip(p0, p1, p2, p3))
    def orient(f):
        n = cross(sub(f[1], f[0]), sub(f[2], f[0]))
        return f if dot(n, sub(f[0], cen)) > 0 else (f[0], f[2], f[1])
    faces = [orient(f) for f in faces]
    eps = 1e-7
    for p in pts:
        vis = [f for f in faces if dot(cross(sub(f[1], f[0]), sub(f[2], f[0])), sub(p, f[0])) > eps]
        if not vis:
            continue
        edges = {}
        for f in vis:
            for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
                edges[e] = edges.get(e, 0) + 1
        horizon = [e for e in edges if (e[1], e[0]) not in edges]
        faces = [f for f in faces if f not in vis] + [(e[0], e[1], p) for e in horizon]
    vol = sum(dot(f[0], cross(f[1], f[2])) for f in faces) / 6.0
    return abs(vol), len({p for f in faces for p in f})


def main():
    truth = {}
    rnd = random.Random(8521)
    w(os.path.join(S, "gripper_2f85.yaml"), """\
# Robotiq 2F-85 as configured on cell 3 (values from the datasheet and our own measurements, 2025-11)
model: Robotiq 2F-85
opening_mm: 85            # full stroke, fingers start fully open
finger_speed_mm_s: 25     # each finger moves at this speed toward the centre (we run it at 50 mm/s closing)
force_limit_N: 20         # grip force setting used for picking (2F-85 minimum; protects soft items)
pad_width_mm: 22          # along the gripper y axis, centred
pad_height_mm: 37         # pads reach from the TCP (pad tips) up 37 mm
lift_accel_m_s2: 2.0      # UR5e lift profile after closing
contact_tolerance_mm: 0.5 # anything closer than this to a decision edge is not a yes/no
""")
    w(os.path.join(S, "MODEL.md"), """\
# What the bench should compute (my notes, so we agree on the numbers)

Quasi-static, no dynamics engine. Millimetres, seconds, newtons, kilograms; g = 9.81 m/s^2.
- Both fingers start at +/- opening/2 on the gripper x axis and move inward at finger_speed. A finger touches the
  item when it reaches the item's extent along gripper x (box: rotated footprint; cylinder/sphere: radius; mesh: the
  scan's vertices, i.e. its convex hull). The item does not rotate.
- If one finger touches first, it pushes the item along x at finger speed until the other finger touches. Push
  force = table friction x m x g.
- After both touch, each finger squeezes on: force = pad stiffness (N/mm, materials.csv) x squeeze travel, until the
  force limit.
- Lift: it slips when 2 x mu(pad, surface) x force limit < m x (g + lift_accel). Report the margin
  2 mu F / (m (g + a)).
- The item only counts if it overlaps the pads: |y| within pad_width/2 and z between the pad tips and pad_height
  above them.
""")
    w(os.path.join(S, "materials.csv"), "pad,surface,mu,pad_stiffness_N_per_mm\n" + "".join("%s,%s,%.2f,%.1f\n" % m for m in MATERIALS))
    # s1 tabletop scene with a tray and parented items
    top = {"table_friction": 0.35, "gripper": {"pose": [0.0, 0.0, 250.0, 0.0], "pad": "silicone"}, "target": "box_a",
           "objects": [{"id": "tray", "shape": "box", "size": [400.0, 300.0, 12.0], "pose": [450.0, -120.0, 6.0, 30.0]},
                       {"id": "box_a", "shape": "box", "size": [60.0, 40.0, 30.0], "pose": [80.0, -50.0, 21.0, 15.0], "parent": "tray", "mass_kg": 0.2, "surface": "cardboard"},
                       {"id": "can_b", "shape": "cylinder", "radius": 33.0, "height": 115.0, "pose": [-90.0, 60.0, 63.5, 0.0], "parent": "tray", "mass_kg": 0.38, "surface": "pet_bottle"},
                       {"id": "ball_c", "shape": "sphere", "radius": 35.0, "pose": [620.0, 210.0, 35.0, 0.0], "mass_kg": 0.06, "surface": "pe_film"}]}
    w(os.path.join(S, "scenes", "tabletop3.yaml"), scene_yaml(top, "tabletop3 -- tray on the left bench, two items on the tray, a ball beside it\nposes of items with a parent are relative to the parent"))
    objs = {o["id"]: o for o in top["objects"]}
    truth["s1"] = {k: [round(c, 4) for c in world_pose(objs, k)] for k in objs}
    # s2/s3
    sc2 = cube_scene()
    w(os.path.join(S, "scenes", "cube_centered.yaml"), scene_yaml(sc2, "40 mm calibration cube, centred under the gripper"))
    truth["s2"] = simulate(sc2)
    sc3 = cube_scene(cx=-8.0)
    w(os.path.join(S, "scenes", "cube_offset.yaml"), scene_yaml(sc3, "same cube, 8 mm to the gripper's left (camera offset reproduced)"))
    truth["s3"] = simulate(sc3)
    sc3b = cube_scene(cx=6.0, yaw=20.0)
    w(os.path.join(S, "scenes", "cube_offset_yaw20.yaml"), scene_yaml(sc3b, "cube 6 mm right and turned 20 degrees"))
    truth["s3_yaw20"] = simulate(sc3b)
    w(os.path.join(S, "notes", "incident_2025-11-18.txt"), """\
Cell 3 incident 2025-11-18, shift B (Marta K.)
Order 88213-4, item SKU 4006 391 (boxed phone accessory). Camera pose was ~8 mm off to the left of the real
box. Left finger hit first and shoved the box towards the tote wall before the right finger arrived; box ended
wedged. Third time this week with small boxes. Wiktor: can the bench show who touches first and how far it pushes?
""")
    # s4 lift scenes
    items = [("shampoo_refill_1l", "pet_bottle", 0.95, [62.0, 44.0, 190.0]), ("phone_box", "cardboard", 0.31, [84.0, 52.0, 168.0]),
             ("stoneware_mug", "glazed_ceramic", 0.62, [82.0, 82.0, 95.0]), ("coffee_beans_1kg", "pe_film", 1.0, [80.0, 40.0, 200.0])]
    truth["s4"] = {}
    for name, surf, m, (L, W, H) in items:
        sc = {"table_friction": 0.35, "gripper": {"pose": [300.0, -50.0, H * 0.75, 0.0], "pad": "silicone"}, "target": name,
              "objects": [{"id": name, "shape": "box", "size": [L if L < 85 else W, W if L < 85 else L, H], "pose": [300.0, -50.0, H / 2, 0.0],
                           "mass_kg": m, "surface": surf}]}
        if sc["objects"][0]["size"][0] >= 85:
            sc["objects"][0]["size"][0] = 60.0
        w(os.path.join(S, "scenes", "lift_%s.yaml" % name), scene_yaml(sc, "lift test: %s, %.2f kg (scale reading), %s" % (name, m, surf)))
        truth["s4"][name] = {p: simulate(sc, pad=p) for p in ("silicone", "aluminium")}
    w(os.path.join(S, "items.csv"), "sku,item,mass_kg,surface\n" + "".join("%s,%s,%.2f,%s\n" % (4006391000 + i * 1173, n, m, s) for i, (n, s, m, _) in enumerate(items)))
    # s5 STL scans
    meshes = {"SKU-4006391_shampoo_refill_1l.stl": ("bin", bottle(), "pet_bottle", 0.95),
              "SKU-4006392_phone_case_box.stl": ("ascii", phonebox(), "cardboard", 0.31),
              "SKU-4006395_coffee_beans_1kg.stl": ("bin", pouch(), "pe_film", 1.0),
              "SKU-4006394_stoneware_mug.stl": ("ascii", mug(), "glazed_ceramic", 0.62)}
    truth["s5"] = {}
    SCAN_OFF = {"SKU-4006391_shampoo_refill_1l.stl": 3.0, "SKU-4006392_phone_case_box.stl": 0.0,
                "SKU-4006395_coffee_beans_1kg.stl": 1.0, "SKU-4006394_stoneware_mug.stl": 0.5}
    for fn, (kind, tris, surf, m) in meshes.items():
        p = os.path.join(S, "scans", fn)
        (stl_binary if kind == "bin" else stl_ascii)(p, tris, fn[:-4])
        pts = uniq(tris)
        vol, nv = hull_volume(pts)
        # grasp: mesh standing on the table, yaw 90 (long side across the jaws where needed)
        zmin = min(q[2] for q in pts)
        mesh = [(x, y, z - zmin) for x, y, z in pts]
        span_x = max(q[0] for q in mesh) - min(q[0] for q in mesh)
        yaw = 90.0 if span_x > 85 else 0.0
        H = max(q[2] for q in mesh)
        sc = {"table_friction": 0.35, "gripper": {"pose": [300.0, -50.0, min(H, 120.0) * 0.8, 0.0], "pad": "silicone"},
              "target": fn[:-4].split("_", 1)[1], "objects": [{"id": fn[:-4].split("_", 1)[1], "shape": "mesh", "mesh": "../scans/" + fn,
                                                               "pose": [300.0 + SCAN_OFF[fn], -50.0, 0.0, yaw], "mass_kg": m, "surface": surf}]}
        w(os.path.join(S, "scenes", "scan_%s.yaml" % fn.split("_", 1)[1][:-4]), scene_yaml(sc, "scan %s on the table (z = 0 at the scan's lowest point)" % fn))
        ev = simulate(sc, mesh=[(x, y, z) for x, y, z in mesh])
        truth["s5"][fn] = {"hull_volume_cm3": round(vol / 1000.0, 3), "hull_vertices": nv, "mesh_vertices": len(pts),
                           "triangles": len(tris), "event": ev}
    # s6 cell log of failed grasps
    rows = ["timestamp,cell,order,sku,item_x_mm,item_y_mm,item_yaw_deg,tcp_x_mm,tcp_y_mm,tcp_z_mm,tcp_yaw_deg,pads,outcome_logged"]
    truth["s6"] = []
    for i in range(12):
        name, surf, m, (L, W, H) = items[i % 4]
        ix, iy, iyaw = 300 + rnd.uniform(-60, 60), -50 + rnd.uniform(-40, 40), rnd.choice([0.0, 0.0, 5.0, -10.0, 90.0])
        off = rnd.choice([-11.5, -7.0, -3.5, 4.0, 9.5, 12.0])
        tx, ty = ix - off, iy + rnd.uniform(-3, 3)
        tz = round(H * 0.7, 1)
        tyaw = 0.0
        size = [min(L, 60.0), W, H] if L < 85 else [60.0, L, H]
        padm = "aluminium" if i < 6 else "silicone"
        sc = {"table_friction": 0.35, "gripper": {"pose": [round(tx, 1), round(ty, 1), tz, tyaw], "pad": padm}, "target": name,
              "objects": [{"id": name, "shape": "box", "size": size, "pose": [round(ix, 1), round(iy, 1), H / 2, iyaw], "mass_kg": m, "surface": surf}]}
        ev = simulate(sc)
        outcome = "shoved" if ev.get("push_mm", 0) > 5 else "dropped"
        rows.append("2025-11-%02dT%02d:%02d:%02d,cell3,%d,%d,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%s,%s" % (
            10 + i // 2, 8 + i, rnd.randrange(60), rnd.randrange(60), 88200 + i * 7, 4006391000 + (i % 4) * 1173,
            round(ix, 1), round(iy, 1), iyaw, round(tx, 1), round(ty, 1), tz, tyaw, padm, outcome))
        truth["s6"].append(dict(ev, row=i + 1))
    w(os.path.join(S, "logs", "failed_grasps_2025-w47.csv"), "\n".join(rows) + "\n")
    # s7 noise
    w(os.path.join(S, "noise.yaml"), """\
# pose noise of the camera pipeline (measured on 400 picks, Nov 2025)
case: ../scenes/cube_offset_2mm.yaml
trials: 10000
seed: 4711
sigma_x_mm: 3.0     # along the jaw axis
sigma_y_mm: 2.0
sigma_yaw_deg: 0.0
success: push_mm <= 5.0 and no slip
""")
    sc7 = cube_scene(cx=-2.0)
    w(os.path.join(S, "scenes", "cube_offset_2mm.yaml"), scene_yaml(sc7, "cube 2 mm left: the camera's mean bias after the November recalibration"))
    phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
    truth["s7"] = {"success_rate": round(phi((5 + 2) / 3) - phi((-5 + 2) / 3), 4), "trials": 10000}
    # s8 borderline scenes
    bl = {"wide_box": cube_scene(size=85.3), "too_wide_box": cube_scene(size=86.5), "pad_edge": cube_scene(cy=30.8),
          "pad_height": cube_scene(gz=77.3), "clear_grasp": cube_scene(cx=1.0), "near_edge_ok": cube_scene(cy=29.0)}
    truth["s8"] = {}
    for k, sc in bl.items():
        w(os.path.join(S, "scenes", "borderline", "case_%s.yaml" % ["a", "b", "c", "d", "e", "f"][list(bl).index(k)]),
          scene_yaml(sc, "borderline case %s from the review list" % ["a", "b", "c", "d", "e", "f"][list(bl).index(k)]))
        truth["s8"]["case_%s" % ["a", "b", "c", "d", "e", "f"][list(bl).index(k)]] = simulate(sc)
    # s9 planner wish-list + example
    w(os.path.join(S, "planner", "WISHLIST.md"), """\
# What the grasp-planner team needs from gripbench (Dominik, 2025-12-02)
- Link the contact model into our C++ tests without the CLI: one CMake target `gripbench::core`, headers under
  `include/gripbench/`.
- `gripbench/scene.hpp`: `gripbench::Scene gripbench::load_scene(const std::string& path);`
- `gripbench/simulate.hpp`: `gripbench::Result gripbench::simulate(const gripbench::Scene&);`
  with `result.first_contact_time()` (seconds), `result.push_mm()`, `result.slips()`.
- No exceptions escaping for a bad file: `load_scene` may throw `gripbench::SceneError` with the line number.
- Our example (planner_example.cpp) should build against it unchanged.
""")
    w(os.path.join(S, "planner", "planner_example.cpp"), """\
// planner team's smoke example: must build against gripbench::core unchanged
#include <gripbench/scene.hpp>
#include <gripbench/simulate.hpp>
#include <cstdio>

int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "usage: planner_example SCENE\\n"); return 2; }
    gripbench::Scene s = gripbench::load_scene(argv[1]);
    gripbench::Result r = gripbench::simulate(s);
    std::printf("first_contact_s=%.4f push_mm=%.3f slips=%d\\n", r.first_contact_time(), r.push_mm(), r.slips() ? 1 : 0);
    return 0;
}
""")
    # s10 approved case list
    w(os.path.join(S, "benchmark", "approved_cases.csv"), "case,scene,status,approved_by\n"
      "B01,scenes/cube_centered.yaml,approved,WZ\nB02,scenes/cube_offset.yaml,approved,WZ\nB03,scenes/cube_offset_yaw20.yaml,approved,WZ\n"
      "B04,scenes/lift_shampoo_refill_1l.yaml,approved,DK\nB05,scenes/lift_coffee_beans_1kg.yaml,approved,DK\n"
      "B06,scenes/scan_shampoo_refill_1l.yaml,approved,WZ\nB07,scenes/scan_stoneware_mug.yaml,withheld (controls team re-measures the handle),WZ\n"
      "B08,scenes/borderline/case_a.yaml,approved,WZ\n")
    truth["s10"] = {"approved_cases": 7}
    os.makedirs(T, exist_ok=True)
    json.dump(truth, open(os.path.join(T, "truth.json"), "w"), indent=1, sort_keys=True)

    def san(v):
        if isinstance(v, dict):
            return {k.replace(".", "_"): san(x) for k, x in v.items()}
        if isinstance(v, list):
            return {str(i): san(x) for i, x in enumerate(v)} if v and isinstance(v[0], dict) else v
        return v
    json.dump(san(truth), open(os.path.join(T, "checks.json"), "w"), indent=1, sort_keys=True)
    # check input: a tampered pack is made by the check adapter from the product's own pack? no: a scene with a typo
    w(os.path.join(CI, "scene_bad_key.yaml"), scene_yaml(sc2, "cube with a typo").replace("  pad: silicone", "  pad: silicone\n  finger_sped_mm_s: 30"))


if __name__ == "__main__":
    main()
