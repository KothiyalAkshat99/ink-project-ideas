#!/usr/bin/env python3
"""popcheck assets: Ilse's rigs/ and shots/ folder + truth + check-time inputs. Seeded, deterministic.
Run from anywhere: python3 -I gen/make_assets.py --out <assets dir>. Needs numpy (QA side)."""
import argparse, csv, io, json, math, os, sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import rigref as R

ap = argparse.ArgumentParser()
ap.add_argument("--out", default=".")
args = ap.parse_args()
OUT = Path(args.out)
S, T, C = OUT / "samples", OUT / "truth", OUT / "check_inputs"
for d in (S, T, C):
    d.mkdir(parents=True, exist_ok=True)
TRUTH = {}


def w(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def r6(v):
    return [round(float(x), 6) for x in v]


def frame_from(head, tail):
    y = np.array(tail, float) - np.array(head, float)
    y /= np.linalg.norm(y)
    ref = np.array([0.0, -1.0, 0.0])
    if abs(np.dot(ref, y)) > 0.95:
        ref = np.array([0.0, 0.0, 1.0])
    z = ref - np.dot(ref, y) * y
    z /= np.linalg.norm(z)
    x = np.cross(y, z)
    m = np.eye(4)
    m[:3, :3] = np.column_stack([x, y, z])
    m[:3, 3] = head
    return m


# ------------------------------------------------------------------ Pip's skeleton (metres, Z up, faces -Y)
BONES = [  # name, parent, head, tail, deform
    ("root", None, (0, 0, 0), (0, 0.25, 0), False),
    ("spine", "root", (0, 0, 0.55), (0, 0.005, 0.72), True),
    ("chest", "spine", (0, 0.005, 0.72), (0, 0.0, 0.88), True),
    ("neck", "chest", (0, 0.0, 0.88), (0, -0.005, 0.95), True),
    ("head", "neck", (0, -0.005, 0.95), (0, -0.01, 1.15), True),
    ("ear.L", "head", (0.07, -0.01, 1.08), (0.12, -0.005, 1.12), True),
    ("ear.R", "head", (-0.07, -0.01, 1.08), (-0.12, -0.005, 1.12), True),
    ("shoulder.L", "chest", (0.03, 0.0, 0.85), (0.13, 0.01, 0.85), True),
    ("upperarm.L", "shoulder.L", (0.13, 0.01, 0.85), (0.30, 0.0, 0.72), True),
    ("forearm.L", "upperarm.L", (0.30, 0.0, 0.72), (0.45, -0.02, 0.60), True),
    ("hand.L", "forearm.L", (0.45, -0.02, 0.60), (0.52, -0.03, 0.55), True),
    ("shoulder.R", "chest", (-0.03, 0.0, 0.85), (-0.13, 0.01, 0.85), True),
    ("upperarm.R", "shoulder.R", (-0.13, 0.01, 0.85), (-0.30, 0.0, 0.72), True),
    ("forearm.R", "upperarm.R", (-0.30, 0.0, 0.72), (-0.45, -0.02, 0.60), True),
    ("hand.R", "forearm.R", (-0.45, -0.02, 0.60), (-0.52, -0.03, 0.55), True),
    ("cup.prop", "root", (-0.52, -0.03, 0.55), (-0.52, -0.03, 0.63), True),
    ("ctrl_hand.L", "root", (0.45, -0.02, 0.60), (0.45, -0.10, 0.60), False),
    ("ctrl_look", "root", (0.0, -0.9, 1.0), (0.0, -0.95, 1.0), False),
]
LEGS = [
    ("thigh.L", "spine", (0.07, 0.0, 0.55), (0.08, -0.06, 0.30), True),
    ("shin.L", "thigh.L", (0.08, -0.06, 0.30), (0.08, 0.0, 0.05), True),
    ("foot.L", "shin.L", (0.08, 0.0, 0.05), (0.08, -0.10, 0.01), True),
    ("thigh.R", "spine", (-0.07, 0.0, 0.55), (-0.08, -0.06, 0.30), True),
    ("shin.R", "thigh.R", (-0.08, -0.06, 0.30), (-0.08, 0.0, 0.05), True),
    ("foot.R", "shin.R", (-0.08, 0.0, 0.05), (-0.08, -0.10, 0.01), True),
    ("ctrl_foot.L", "root", (0.08, 0.0, 0.05), (0.08, -0.08, 0.05), False),
    ("ctrl_foot.R", "root", (-0.08, 0.0, 0.05), (-0.08, -0.08, 0.05), False),
    ("pole_knee.L", "root", (0.08, -0.45, 0.30), (0.08, -0.50, 0.30), False),
    ("pole_knee.R", "root", (-0.08, -0.45, 0.30), (-0.08, -0.50, 0.30), False),
]
BVH_NAMES = {  # BVH joint name (mocap cleanup naming) -> bone
    "root": "root", "Hips": "spine", "Chest": "chest", "Neck": "neck", "Head": "head",
    "LeftShoulder": "shoulder.L", "LeftArm": "upperarm.L", "LeftForeArm": "forearm.L", "LeftHand": "hand.L",
    "RightShoulder": "shoulder.R", "RightArm": "upperarm.R", "RightForeArm": "forearm.R", "RightHand": "hand.R",
    "CtrlHandL": "ctrl_hand.L", "CtrlLook": "ctrl_look",
    "LeftUpLeg": "thigh.L", "LeftLeg": "shin.L", "LeftFoot": "foot.L",
    "RightUpLeg": "thigh.R", "RightLeg": "shin.R", "RightFoot": "foot.R",
    "CtrlFootL": "ctrl_foot.L", "CtrlFootR": "ctrl_foot.R",
}
BONE_TO_BVH = {v: k for k, v in BVH_NAMES.items()}
CHANNELS = {"hand.L": "Xrotation Yrotation Zrotation", "hand.R": "Xrotation Yrotation Zrotation"}


def rest_of(bones):
    return {n: frame_from(h, t) for n, p, h, t, d in bones}


def bone_json(bones, sort_by_name):
    rest = rest_of(bones)
    out = []
    for n, p, h, t, d in bones:
        out.append({"name": n, "parent": p, "deform": d,
                    "length": round(float(np.linalg.norm(np.array(t) - np.array(h))), 6),
                    "head": r6(h), "tail": r6(t),
                    "rest_matrix": [r6(row) for row in rest[n]]})
    if sort_by_name:
        out.sort(key=lambda b: b["name"])
    return out


def inv_list(m):
    return [r6(row) for row in np.linalg.inv(m)]


def upper_constraints(rest):
    return {
        "spine": [{"type": "LIMIT_ROTATION", "name": "Limit Rotation", "influence": 1.0, "owner_space": "LOCAL",
                   "euler_order": "XYZ", "use_limit_x": True, "min_x": -30.0, "max_x": 30.0}],
        "chest": [{"type": "LIMIT_ROTATION", "name": "Limit Rotation", "influence": 1.0, "owner_space": "LOCAL",
                   "euler_order": "XYZ", "use_limit_x": True, "min_x": -25.0, "max_x": 25.0,
                   "use_limit_z": True, "min_z": -20.0, "max_z": 20.0},
                  {"type": "COPY_ROTATION", "name": "Copy Rotation", "target": "spine", "influence": 0.4,
                   "owner_space": "LOCAL", "target_space": "LOCAL", "mix": "REPLACE"}],
        "neck": [{"type": "LIMIT_ROTATION", "name": "Limit Rotation", "influence": 1.0, "owner_space": "LOCAL",
                  "euler_order": "XYZ", "use_limit_x": True, "min_x": -35.0, "max_x": 35.0}],
        "head": [{"type": "DAMPED_TRACK", "name": "Damped Track", "target": "ctrl_look", "influence": 1.0,
                  "track_axis": "TRACK_Y"},
                 {"type": "LIMIT_ROTATION", "name": "Limit Rotation.001", "influence": 0.0, "owner_space": "LOCAL",
                  "euler_order": "XYZ", "use_limit_x": True, "min_x": -40.0, "max_x": 40.0}],
        "shoulder.L": [{"type": "COPY_ROTATION", "name": "Copy Rotation", "target": "chest", "influence": 0.2,
                        "owner_space": "LOCAL", "target_space": "LOCAL", "mix": "REPLACE"}],
        "upperarm.L": [{"type": "LIMIT_ROTATION", "name": "Limit Rotation", "influence": 1.0, "owner_space": "LOCAL",
                        "euler_order": "XYZ", "use_limit_y": True, "min_y": -80.0, "max_y": 80.0}],
        "forearm.L": [{"type": "LIMIT_ROTATION", "name": "Limit Rotation.002", "influence": 1.0,
                       "owner_space": "LOCAL", "euler_order": "XYZ", "use_limit_z": True, "min_z": -30.0,
                       "max_z": 30.0}],
        "hand.L": [{"type": "COPY_ROTATION", "name": "Copy Rotation", "target": "ctrl_hand.L", "influence": 0.5,
                    "owner_space": "WORLD", "target_space": "WORLD", "mix": "REPLACE"}],
        "upperarm.R": [{"type": "LIMIT_ROTATION", "name": "Limit Rotation", "influence": 1.0,
                        "owner_space": "LOCAL", "euler_order": "XYZ", "use_limit_y": True, "min_y": -80.0,
                        "max_y": 80.0}],
        "forearm.R": [{"type": "LIMIT_ROTATION", "name": "Limit Rotation.002", "influence": 1.0,
                       "owner_space": "LOCAL", "euler_order": "XYZ", "use_limit_z": True, "min_z": -30.0,
                       "max_z": 30.0}],
        "hand.R": [{"type": "COPY_ROTATION", "name": "Copy Rotation", "target": "ctrl_hand.L", "influence": 0.5,
                    "owner_space": "WORLD", "target_space": "WORLD", "mix": "REPLACE", "mute": True}],
        "cup.prop": [{"type": "CHILD_OF", "name": "Child Of", "target": "hand.R", "influence": 1.0,
                      "inverse_matrix": inv_list(rest["hand.R"])}],
        "ear.L": [{"type": "COPY_ROTATION", "name": "Copy Rotation", "target": "head", "influence": 0.0,
                   "owner_space": "WORLD", "target_space": "WORLD", "mix": "REPLACE"}],
    }


def leg_constraints(pole_angle=0.0):
    c = {}
    for s in ("L", "R"):
        c["shin." + s] = [{"type": "IK", "name": "IK", "target": "ctrl_foot." + s, "pole_target": "pole_knee." + s,
                           "pole_angle": pole_angle, "chain_count": 2, "influence": 1.0}]
        c["foot." + s] = [{"type": "COPY_ROTATION", "name": "Copy Rotation", "target": "ctrl_foot." + s,
                           "influence": 1.0, "owner_space": "WORLD", "target_space": "WORLD", "mix": "REPLACE"}]
    return c


def rig_doc(name, bones, cons, version, exporter, sort_by_name, blend):
    joints = {BONE_TO_BVH[n]: n for n, *_ in bones if n in BONE_TO_BVH}
    return {"rigdump": exporter, "blender": "4.2.3 LTS", "source": blend, "armature": "PIP_rig", "rig_version": version,
            "units": "m", "up": "Z", "front": "-Y",
            "matrix_convention": "4x4 row-major lists, column vectors (Blender Matrix), armature space",
            "bones": bone_json(bones, sort_by_name), "constraints": cons,
            "bvh": {"units": "cm", "joints": dict(sorted(joints.items()))}}


def save_rig(path, doc):
    w(path, json.dumps(doc, indent=1) + "\n")


# ------------------------------------------------------------------ BVH writer
def write_bvh(path, bones, curves, nframes, fps=24, comment=None):
    """curves: bone -> function(f) -> dict channel->value (degrees / cm). Bones without curve get zeros."""
    names = [n for n, *_ in bones if n in BONE_TO_BVH]
    parent = {n: p for n, p, *_ in bones}
    head = {n: np.array(h) for n, p, h, *_ in bones}
    kids = {n: [m for m in names if parent[m] == n or (parent[m] not in names and n == "root" and m != "root")]
            for n in names}
    # BVH tree: joints whose rig parent is not a BVH joint hang under root
    lines = [] if comment is None else []
    lines.append("HIERARCHY")
    order = []

    def emit(n, depth):
        ind = "  " * depth
        kw = "ROOT" if depth == 0 else "JOINT"
        lines.append(f"{ind}{kw} {BONE_TO_BVH[n]}")
        lines.append(f"{ind}{{")
        p = parent[n] if parent[n] in names else ("root" if n != "root" else None)
        off = (head[n] - (head[p] if p else 0)) * 100.0
        lines.append(f"{ind}  OFFSET {off[0]:.4f} {off[1]:.4f} {off[2]:.4f}")
        rot = CHANNELS.get(n, "Zrotation Xrotation Yrotation")
        if depth == 0 or n.startswith("ctrl_"):
            lines.append(f"{ind}  CHANNELS 6 Xposition Yposition Zposition {rot}")
            order.append((n, ["Xposition", "Yposition", "Zposition"] + rot.split()))
        else:
            lines.append(f"{ind}  CHANNELS 3 {rot}")
            order.append((n, rot.split()))
        ch = kids[n]
        if not ch:
            lines.append(f"{ind}  End Site")
            lines.append(f"{ind}  {{")
            lines.append(f"{ind}    OFFSET 0.0000 5.0000 0.0000")
            lines.append(f"{ind}  }}")
        for m in ch:
            emit(m, depth + 1)
        lines.append(f"{ind}}}")
    emit("root", 0)
    lines.append("MOTION")
    lines.append(f"Frames: {nframes}")
    lines.append(f"Frame Time: {1.0 / fps:.7f}")
    for f in range(nframes):
        row = []
        for n, chs in order:
            vals = curves.get(n, lambda f: {})(f)
            for c in chs:
                row.append(f"{vals.get(c[0] + ('p' if c.endswith('position') else 'r'), 0.0):.4f}")
        lines.append(" ".join(row))
    w(path, "\n".join(lines) + "\n")


def sm(f, a, b, fa, fb):
    """smoothstep from a (at frame fa) to b (at frame fb)"""
    t = min(1.0, max(0.0, (f - fa) / (fb - fa)))
    t = t * t * (3 - 2 * t)
    return a + (b - a) * t


SIN = lambda f, amp, per, ph=0.0: amp * math.sin(2 * math.pi * f / per + ph)

w(S / "rigs/RIGDUMP_FORMAT.md", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "RIGDUMP_FORMAT.md"),
                                      encoding="utf-8").read())

# ------------------------------------------------------------------ s1: pip_arm (rigdump 1.2, parent-first)
ARM = [b for b in BONES if b[0] in ("root", "upperarm.L", "forearm.L", "hand.L")]
ARM = [("root", None, (0, 0, 0), (0, 0.25, 0), False)] + [
    (n, ("root" if n == "upperarm.L" else p), h, t, d) for n, p, h, t, d in BONES if n in ("upperarm.L", "forearm.L", "hand.L")]
arm_doc = rig_doc("pip_arm", ARM, {}, "v12-arm", "rigdump 1.2", False, "pip_arm_test.blend")
arm_doc["bvh"]["joints"] = {"root": "root", "LeftArm": "upperarm.L", "LeftForeArm": "forearm.L", "LeftHand": "hand.L"}
save_rig(S / "rigs/pip_arm.rig.json", arm_doc)

wave = {
    "root": lambda f: {"Xp": 0.0, "Yp": sm(f, 0, -12.0, 0, 119), "Zp": 0.0, "Zr": sm(f, 0, 15, 0, 119)},
    "upperarm.L": lambda f: {"Zr": 10 + SIN(f, 8, 60), "Xr": -70 + sm(f, 0, 20, 10, 40), "Yr": 5.0},
    "forearm.L": lambda f: {"Zr": SIN(f, 35, 24), "Xr": -20 + SIN(f, 10, 48, 1.0), "Yr": 0.0},
    "hand.L": lambda f: {"Xr": SIN(f, 20, 24, 0.5), "Yr": 0.0, "Zr": -5.0},
}
write_bvh(S / "shots/sh012_wave.bvh", ARM, wave, 120)

# ------------------------------------------------------------------ s2: upper body v12 (rigdump 1.3: sorted names)
UPPER = BONES
up_rest = rest_of(UPPER)
up_doc = rig_doc("pip_upper", UPPER, upper_constraints(up_rest), "v12", "rigdump 1.3", True, "pip_rig_v12.blend")
save_rig(S / "rigs/pip_upper_v12.rig.json", up_doc)


def upper_base(f, seed):
    rs = np.random.RandomState(seed)
    ph = rs.uniform(0, 6.28, 40)
    return {
        "root": lambda f: {"Xp": SIN(f, 3, 96, ph[0]), "Yp": -0.05 * f, "Zp": 0.0, "Zr": SIN(f, 6, 120, ph[1])},
        "spine": lambda f: {"Xr": SIN(f, 12, 80, ph[2]), "Zr": SIN(f, 8, 100, ph[3]), "Yr": SIN(f, 5, 70, ph[4])},
        "chest": lambda f: {"Xr": SIN(f, 18, 64, ph[5]), "Zr": SIN(f, 12, 90, ph[6]), "Yr": SIN(f, 6, 50, ph[7])},
        "neck": lambda f: {"Xr": SIN(f, 20, 72, ph[8]), "Zr": SIN(f, 10, 60, ph[9])},
        "head": lambda f: {"Xr": SIN(f, 10, 40, ph[10]), "Zr": SIN(f, 10, 52, ph[11])},
        "shoulder.L": lambda f: {"Zr": SIN(f, 6, 80, ph[12])},
        "upperarm.L": lambda f: {"Zr": 15 + SIN(f, 20, 70, ph[13]), "Xr": -40 + SIN(f, 25, 90, ph[14]), "Yr": SIN(f, 30, 77, ph[15])},
        "forearm.L": lambda f: {"Zr": SIN(f, 20, 55, ph[16]), "Xr": -30 + SIN(f, 15, 44, ph[17]), "Yr": SIN(f, 20, 66, ph[18])},
        "hand.L": lambda f: {"Xr": SIN(f, 25, 30, ph[19]), "Yr": SIN(f, 10, 45, ph[20]), "Zr": SIN(f, 15, 35, ph[21])},
        "shoulder.R": lambda f: {"Zr": SIN(f, 6, 80, ph[22])},
        "upperarm.R": lambda f: {"Zr": -15 + SIN(f, 20, 70, ph[23]), "Xr": -40 + SIN(f, 25, 90, ph[24]), "Yr": SIN(f, 30, 77, ph[25])},
        "forearm.R": lambda f: {"Zr": SIN(f, 20, 55, ph[26]), "Xr": -30 + SIN(f, 15, 44, ph[27]), "Yr": SIN(f, 20, 66, ph[28])},
        "hand.R": lambda f: {"Xr": SIN(f, 25, 30, ph[29]), "Yr": SIN(f, 10, 45, ph[30]), "Zr": SIN(f, 15, 35, ph[31])},
        "ctrl_hand.L": lambda f: {"Xp": SIN(f, 4, 60, ph[32]), "Yp": SIN(f, 4, 50, ph[33]), "Zp": SIN(f, 3, 40, ph[34]),
                                  "Xr": SIN(f, 30, 60, ph[35]), "Zr": SIN(f, 20, 80, ph[36])},
        "ctrl_look": lambda f: {"Xp": SIN(f, 30, 120, ph[37]), "Yp": 0.0, "Zp": SIN(f, 10, 90, ph[38])},
    }


# root and ctrl_* joints carry 6 channels: location in cm in the bone's own rest axes (Blender matrix_basis).
reach = upper_base(0, 2012)
write_bvh(S / "shots/sh020_reach.bvh", UPPER, reach, 96)

# s3/s4 shot sh040: cup grab, Limit Rotation flip on forearm.L at frame 212 (index 211)
sh040 = upper_base(0, 2040)
POP_F = 211


def forearm040(f):
    return {"Zr": 0.0, "Xr": -0.2, "Yr": sm(f, 60, 120, 150, 271)}


sh040["forearm.L"] = forearm040
# decoy: a fast but smooth right-arm wave around frames 95-115
_ua = sh040["upperarm.R"]
sh040["upperarm.R"] = lambda f, _u=_ua: dict(_u(f), Xr=_u(f)["Xr"] + sm(f, 0, -70, 95, 105) + sm(f, 0, 70, 105, 115))
write_bvh(S / "shots/sh040_cupgrab.bvh", UPPER, sh040, 260)

# s4: sh051 look-down gag: ctrl_look passes under the head -> Damped Track spin, ears pop
sh051 = upper_base(0, 2051)
for _b in ("root", "spine", "chest", "neck", "head"):   # Pip stands still and looks down between his feet
    sh051[_b] = lambda f: {}
# ctrl_look rest head (0,-0.9,1.0), rest axes: local X = -world X, local Y = -world Y, Z = Z
def look051(f):
    wy = sm(f, -0.75, 0.75, 100, 166) + 0.01125
    wz = sm(f, 1.0, 0.30, 70, 100) if f < 120 else sm(f, 0.30, 1.0, 166, 196)
    wx = 0.002
    return {"Xp": -(wx - 0.0) * 100, "Yp": -(wy - -0.9) * 100, "Zp": (wz - 1.0) * 100}


sh051["ctrl_look"] = look051
write_bvh(S / "shots/sh051_lookdown.bvh", UPPER, sh051, 220)

# ------------------------------------------------------------------ s5: full rig v12 with legs + IK, run with a kick
FULL = BONES + LEGS
full_rest = rest_of(FULL)


def full_cons(pole_angle=0.0, v13=False):
    c = upper_constraints(full_rest)
    c.update(leg_constraints(pole_angle))
    if v13:
        for s in ("L", "R"):
            c["forearm." + s][0].update({"min_z": -180.0, "max_z": 180.0})
    return c


full_doc = rig_doc("pip_full", FULL, full_cons(), "v12", "rigdump 1.3", True, "pip_rig_v12.blend")
save_rig(S / "rigs/pip_full_v12.rig.json", full_doc)

FULL13 = [b if b[0] != "pole_knee.L" else ("pole_knee.L", "root", (0.08, -0.40, 0.22), (0.08, -0.45, 0.22), False)
          for b in FULL]
FULL13 = [b if b[0] != "pole_knee.R" else ("pole_knee.R", "root", (-0.08, -0.40, 0.22), (-0.08, -0.45, 0.22), False)
          for b in FULL13]
full13_rest = rest_of(FULL13)
c13 = full_cons(v13=True)
c13["cup.prop"][0]["inverse_matrix"] = inv_list(full13_rest["hand.R"])
full13_doc = rig_doc("pip_full", FULL13, c13, "v13", "rigdump 1.3", True, "pip_rig_v13.blend")
save_rig(S / "rigs/pip_full_v13.rig.json", full13_doc)


def foot_local(wx, wy, wz, rest_head):
    """world offset target -> ctrl_foot local location in cm (rest axes: X=-x, Y=-y, Z=z)"""
    return {"Xp": -(wx - rest_head[0]) * 100, "Yp": -(wy - rest_head[1]) * 100, "Zp": (wz - rest_head[2]) * 100}


def run_cycle(seed, n, kick=None, speed=0.9):
    rs = np.random.RandomState(seed)
    base = upper_base(0, seed)
    per = 16 + int(rs.randint(0, 6))
    ph = rs.uniform(0, 6.28)
    base["root"] = lambda f: {"Xp": 0.0, "Yp": -speed * f, "Zp": 1.0 + SIN(f, 1.0, per / 2, ph),
                              "Zr": SIN(f, 3, 120, ph)}
    for s, sgn, off in (("L", 1, 0.0), ("R", -1, math.pi)):
        rh = (0.08 * sgn, 0.0, 0.05)

        def foot(f, rh=rh, off=off, s=s):
            a = 2 * math.pi * f / per + ph + off
            wy = -0.10 * math.sin(a)
            wz = 0.12 + 0.03 * (1 + math.cos(a))
            if kick and s == "L" and kick[0] <= f <= kick[2]:
                u = sm(f, 0, 1, kick[0], kick[1]) if f <= kick[1] else sm(f, 1, 0, kick[1], kick[2])
                wy = wy * (1 - u) + (-0.40) * u
                wz = wz * (1 - u) + 0.40 * u
            return dict(foot_local(rh[0], wy, wz, rh), Xr=SIN(f, 15, per, a))
        base["ctrl_foot." + s] = foot
    return base


sh063 = run_cycle(2063, 200, kick=(120, 132, 150))
write_bvh(S / "shots/sh063_run_kick.bvh", FULL, sh063, 200)

# ------------------------------------------------------------------ s6: junior TD's rigs
def jl_rig(mut, name):
    d = json.loads(json.dumps(up_doc))
    d["source"] = "pip_rig_v12_jl.blend"
    d["rig_version"] = "v12-jl"
    mut(d)
    save_rig(S / f"rigs/junior/{name}.rig.json", d)
    return d


def m_childof_loop(d):
    d["constraints"]["hand.R"] = d["constraints"]["hand.R"] + [
        {"type": "CHILD_OF", "name": "Child Of", "target": "cup.prop", "influence": 1.0,
         "inverse_matrix": inv_list(up_rest["cup.prop"])}]


def m_missing(d):
    d["constraints"]["head"][0]["target"] = "ctrl_look.001"


def m_parent_loop(d):
    for b in d["bones"]:
        if b["name"] == "shoulder.L":
            b["parent"] = "hand.L"


def m_ok(d):
    d["constraints"]["neck"][0]["max_x"] = 30.0


jl_rig(m_childof_loop, "pip_upper_jl_cupswap")
jl_rig(m_missing, "pip_upper_jl_lookfix")
jl_rig(m_parent_loop, "pip_upper_jl_shoulder")
jl_rig(m_ok, "pip_upper_jl_neck")


# check-time: a three-bone loop through constraint targets (never staged)
def m_three(d):
    d["constraints"]["ctrl_hand.L"] = [{"type": "COPY_ROTATION", "name": "Copy Rotation", "target": "hand.L",
                                       "influence": 1.0, "owner_space": "WORLD", "target_space": "WORLD", "mix": "REPLACE"}]
d3 = json.loads(json.dumps(up_doc))
m_three(d3)
save_rig(C / "pip_upper_three_loop.rig.json", d3)

# ------------------------------------------------------------------ s4: sh044 cup toss, right forearm twist flip
_seed = 2044
while True:   # first seed whose shot has no bone-frame near the threshold
    sh044 = upper_base(0, _seed)
    sh044["forearm.R"] = lambda f: {"Zr": 0.0, "Xr": -0.2, "Yr": sm(f, 60, 120, 40, 161)}
    write_bvh(S / "shots/sh044_cuptoss.bvh", UPPER, sh044, 180)
    _rg = R.Rig(S / "rigs/pip_upper_v12.rig.json")
    _fp = R.shot_positions(_rg, R.Bvh(S / "shots/sh044_cuptoss.bvh"))
    if not R.margins(_rg, _fp) and R.find_pops(_rg, _fp, window=6):
        break
    _seed += 1

# ------------------------------------------------------------------ s9: animation revision of sh040 (keyframe glitch)
sh040v2 = dict(sh040)
_u2 = sh040["upperarm.R"]
sh040v2["upperarm.R"] = lambda f, _u=_u2: dict(_u(f), Zr=_u(f)["Zr"] + (38.0 if f == 149 else 0.0))
write_bvh(S / "shots/sh040_cupgrab_v2.bvh", UPPER, sh040v2, 260)

# ------------------------------------------------------------------ s7/s8: episode 7 (63 shots, Kitsu frame numbers)
EP = []
rs = np.random.RandomState(7007)
kinds = (["clean_run"] * 22 + ["clean_idle"] * 19 + ["flip"] * 9 + ["look"] * 6 + ["kick"] * 7)
rs.shuffle(kinds)
kinds[2] = "flip"   # sq010_sh0030 is the s7 example
FULL_RIG = None


def make_shot(name, kind, seed):
    rs = np.random.RandomState(seed)
    n = int(rs.randint(180, 420)) if kind in ("look", "flip", "kick") else int(rs.randint(96, 420))
    if kind in ("clean_run", "kick"):
        cur = run_cycle(seed, n, kick=(int(n * 0.45), int(n * 0.45) + 12, int(n * 0.45) + 30) if kind == "kick" else None,
                        speed=float(rs.uniform(0.5, 1.2)))
    else:
        cur = upper_base(0, seed)
    if kind == "flip":
        mid = int(rs.randint(70, n - 70))
        side = "L" if rs.rand() < 0.6 else "R"
        lo, hi = mid - 60, mid + 61
        cur["forearm." + side] = lambda f, lo=lo, hi=hi: {"Zr": 0.0, "Xr": -0.2, "Yr": sm(f, 60, 120, lo, hi)}
    if kind == "look":
        for _b in ("root", "spine", "chest", "neck", "head"):
            cur[_b] = lambda f: {}
        c0 = int(rs.randint(70, n - 70))

        def lk(f, c0=c0):
            wy = sm(f, -0.75, 0.75, c0 - 33, c0 + 33) + 0.01125
            wz = sm(f, 1.0, 0.30, c0 - 63, c0 - 33) if f < c0 else sm(f, 0.30, 1.0, c0 + 33, c0 + 63)
            return {"Xp": -0.2, "Yp": -(wy + 0.9) * 100, "Zp": (wz - 1.0) * 100}
        cur["ctrl_look"] = lk
    path = S / f"shots/ep07/{name}.bvh"
    write_bvh(path, FULL, cur, n)
    fp = R.shot_positions(FULL_RIG, R.Bvh(path))
    pops = R.find_pops(FULL_RIG, fp, window=6)
    ok = not R.margins(FULL_RIG, fp) and ((len(pops) == 0) == kind.startswith("clean"))
    return n, ok


seq = 10
for i, kind in enumerate(kinds):
    if i and i % 9 == 0:
        seq += 10
    name = f"e07_sq{seq:03d}_sh{(i % 9 + 1) * 10:04d}"
    seed = 7100 + i
    if FULL_RIG is None:
        FULL_RIG = R.Rig(S / "rigs/pip_full_v12.rig.json")
    while True:
        n, ok = make_shot(name, kind, seed)
        if ok:
            break
        seed += 1000
    EP.append((name, kind, n))

kitsu = io.StringIO()
kw = csv.writer(kitsu, lineterminator="\n")
kw.writerow(["Project", "Episode", "Sequence", "Name", "Description", "Nb Frames", "Frame In", "Frame Out", "FPS",
             "Layout", "Animation", "Rigging check"])
DESC = {"clean_run": "Pip runs across the yard", "clean_idle": "Pip talks to Moss", "flip": "Pip grabs the cup",
        "look": "Pip looks between his feet", "kick": "Pip kicks the ball"}
for name, kind, n in EP:
    sq = name.split("_")[1].upper()
    kw.writerow(["Pip and Moss S2", "E07", sq, name.split("_")[2].upper(), DESC[kind], n, 1001, 1000 + n, 24,
                 "Done", "WFA", "Todo"])
kw.writerow(["Pip and Moss S2", "E07", "SQ070", "SH0100", "Pip waves goodbye (omitted in cut v3)", 120, 1001, 1120,
             24, "Done", "Retake", "Todo"])
w(S / "shotlists/ep07_kitsu_export.csv", kitsu.getvalue())

# s9 review list
review = [("sh040_cupgrab", "shots/sh040_cupgrab.bvh", "shots/sh040_cupgrab_v2.bvh"),
          ("sh051_lookdown", "shots/sh051_lookdown.bvh", "shots/sh051_lookdown.bvh"),
          ("sh063_run_kick", "shots/sh063_run_kick.bvh", "shots/sh063_run_kick.bvh"),
          ("sh020_reach", "shots/sh020_reach.bvh", "shots/sh020_reach.bvh")]
for want in ("flip", "kick", "look", "flip"):
    for name, kind, n in EP:
        if kind == want and name not in [r[0] for r in review]:
            review.append((name, f"shots/ep07/{name}.bvh", f"shots/ep07/{name}.bvh"))
            break
rv = io.StringIO()
rw = csv.writer(rv, lineterminator="\n")
rw.writerow(["shot", "bvh_before", "bvh_after", "frame_in"])
for r in review:
    rw.writerow(list(r) + [1001 if r[0].startswith("e07") else 1])
w(S / "shotlists/rig_v13_review.csv", rv.getvalue())

# ------------------------------------------------------------------ notes from animators
w(S / "notes/sh040_note.txt", """From: Bram (anim)
Shot: sh040_cupgrab   (ep06, frames 1-260)
Pip's left hand pops at 212 when he grabs the cup. Looks like the wrist snaps round
and comes back. Was fine on the blocking pass. Can you look before Friday's review?
Also the right arm wave around 100 is meant to be snappy, that one's on purpose :)
""")
w(S / "notes/sh051_note.txt", """From: Sanne (anim)
Shot: sh051_lookdown   (ep06, frames 1-220)
When Pip looks down between his feet his ears flick round for a frame or two,
somewhere in the 130s. ctrl_look is just a straight move, no keys there.
""")
w(S / "notes/sh063_note.txt", """From: Bram (anim)
Shot: sh063_run_kick   (ep06, frames 1-200)
Left knee flips backwards during the kick and flips back a few frames later.
IK target is a clean arc, I checked the curves. Pole is where you left it.
""")


# ------------------------------------------------------------------ truth
def pose_csv(rig, bvh, fi, legacy=False, digits=6):
    pos = R.positions(rig, R.evaluate(rig, R.bone_basis(rig, bvh, fi), legacy=legacy))
    b = io.StringIO()
    cw = csv.writer(b, lineterminator="\n")
    cw.writerow(["bone", "head_x", "head_y", "head_z", "tail_x", "tail_y", "tail_z"])
    for n in sorted(pos):
        h, t = pos[n]
        cw.writerow([n] + [f"{v:.{digits}f}" for v in list(h) + list(t)])
    return b.getvalue()


def rows_csv(header, rows):
    b = io.StringIO()
    cw = csv.writer(b, lineterminator="\n")
    cw.writerow(header)
    for r in rows:
        cw.writerow(r)
    return b.getvalue()


def load(rig, shot):
    return R.Rig(S / f"rigs/{rig}.rig.json"), R.Bvh(S / shot)


arm, b012 = load("pip_arm", "shots/sh012_wave.bvh")
for f in (1, 60, 120):
    w(T / f"s1_pose_sh012_f{f:04d}.csv", pose_csv(arm, b012, f - 1))
# check-time BVH: same arm, other channel orders + location on root, never staged
ARM_CH = dict(CHANNELS)
CHANNELS.update({"upperarm.L": "Yrotation Xrotation Zrotation", "forearm.L": "Xrotation Zrotation Yrotation",
                 "hand.L": "Zrotation Yrotation Xrotation"})
write_bvh(C / "sh012_wave_reordered.bvh", ARM, wave, 120)
CHANNELS.clear()
CHANNELS.update(ARM_CH)
b012r = R.Bvh(C / "sh012_wave_reordered.bvh")
w(T / "s1_pose_reordered_f0045.csv", pose_csv(arm, b012r, 44))

up, b020 = load("pip_upper_v12", "shots/sh020_reach.bvh")
for f in (12, 41, 77):
    w(T / f"s2_pose_sh020_f{f:04d}.csv", pose_csv(up, b020, f - 1))
w(T / "s2_legacy_sh020_f0041.csv", pose_csv(up, b020, 40, legacy=True))
w(S / "reference/blender_pose_sh020_f0041.csv", pose_csv(up, b020, 40, digits=5))
w(S / "reference/prototype_pose_sh020_f0041.csv", pose_csv(up, b020, 40, legacy=True, digits=5))

POPS = {}
for rig, shot, key in (("pip_upper_v12", "shots/sh040_cupgrab.bvh", "sh040"),
                       ("pip_upper_v12", "shots/sh044_cuptoss.bvh", "sh044"),
                       ("pip_upper_v12", "shots/sh051_lookdown.bvh", "sh051"),
                       ("pip_full_v12", "shots/sh063_run_kick.bvh", "sh063")):
    rg, bv = load(rig, shot)
    fp = R.shot_positions(rg, bv)
    pops = R.find_pops(rg, fp, window=6)
    assert not R.margins(rg, fp), (key, R.margins(rg, fp))
    glob = R.find_pops(rg, fp, window=None)
    bl = R.blame(rg, bv, fp, pops)
    POPS[key] = (rg, bv, fp, pops, bl)
    w(T / f"pops_{key}.csv", rows_csv(["frame", "bone"], [(f, n) for f, n, v in pops]))
    w(T / f"pops_{key}_shot_median.csv", rows_csv(["frame", "bone"], [(f, n) for f, n, v in glob]))
    w(T / f"blame_{key}.csv", rows_csv(["frame", "bone", "owner", "constraint"],
                                       [(f, n, c[0], c[1]) for f, n, c, sp in bl]))
    TRUTH[f"pops_{key}"] = [[f, n, round(v, 4)] for f, n, v in pops]
    TRUTH[f"blame_{key}"] = [[f, n] + (list(c) if c else [None, None]) for f, n, c, sp in bl]

full, b063 = POPS["sh063"][0], POPS["sh063"][1]
for f in (60, 131):
    w(T / f"s5_pose_sh063_f{f:04d}.csv", pose_csv(full, b063, f - 1))


# s7 paths: sh040 hand.L frames 200-224 as-is and with the culprit muted
def path_rows(rg, bv, bone, f0, f1, start, mute=()):
    rows = []
    for fi in range(f0 - start, f1 - start + 1):
        h, t = R.positions(rg, R.evaluate(rg, R.bone_basis(rg, bv, fi), set(mute)))[bone]
        rows.append([start + fi] + [f"{v:.6f}" for v in h])
    return rows


rg, bv = POPS["sh040"][0], POPS["sh040"][1]
w(T / "s7_path_sh040_handL.csv", rows_csv(["frame", "x", "y", "z"], path_rows(rg, bv, "hand.L", 200, 224, 1)))
w(T / "s7_path_sh040_handL_muted.csv", rows_csv(["frame", "x", "y", "z"],
                                                path_rows(rg, bv, "hand.L", 200, 224, 1, {("forearm.L", "Limit Rotation.002")})))

# episode 7 summary (Kitsu frame numbers)
full = R.Rig(S / "rigs/pip_full_v12.rig.json")
summary = []
ep_pops = {}
for name, kind, n in EP:
    bv = R.Bvh(S / f"shots/ep07/{name}.bvh")
    fp = R.shot_positions(full, bv)
    pops = R.find_pops(full, fp, window=6, start=1001)
    bl = R.blame(full, bv, fp, pops, start=1001)
    ep_pops[name] = pops
    for f, b, c, sp in bl:
        summary.append([name, f, b, c[0] if c else "", c[1] if c else ""])
    TRUTH.setdefault("ep07_kinds", {})[name] = [kind, n, len(pops)]
w(T / "s8_ep07_summary.csv", rows_csv(["shot", "frame", "bone", "owner", "constraint"], summary))
ex = EP[2][0]
TRUTH["s7_example_shot"] = ex
exp = ep_pops[ex]
bv = R.Bvh(S / f"shots/ep07/{ex}.bvh")
f_pop, b_pop = [(f, b) for f, b, v in exp if b.startswith("hand")][0]
w(T / "s7_pops_ep07_example.csv", rows_csv(["frame", "bone"], [(f, b) for f, b, v in exp]))
w(T / "s7_path_ep07_example.csv", rows_csv(["frame", "x", "y", "z"], path_rows(full, bv, b_pop, f_pop - 12, f_pop + 12, 1001)))
TRUTH["s7_example_pop"] = [f_pop, b_pop]

# s9 revision classes
v13 = R.Rig(S / "rigs/pip_full_v13.rig.json")
classes = []
for shot, before, after, *_ in review:
    bb, ba = R.Bvh(S / before), R.Bvh(S / after)
    start = 1001 if shot.startswith("e07") else 1
    p_old = {(f, b) for f, b, v in R.find_pops(full, R.shot_positions(full, bb), window=6, start=start)}
    p_rig = {(f, b) for f, b, v in R.find_pops(v13, R.shot_positions(v13, bb), window=6, start=start)}
    p_new = {(f, b) for f, b, v in R.find_pops(v13, R.shot_positions(v13, ba), window=6, start=start)}
    rig_c, anim_c = p_old != p_rig, p_rig != p_new
    cls = "both" if rig_c and anim_c else "rig" if rig_c else "animation" if anim_c else "unchanged"
    classes.append([shot, cls])
    TRUTH.setdefault("s9_pops", {})[shot] = {"v12": sorted(p_old), "v13": sorted(p_rig), "v13_new_anim": sorted(p_new)}
w(T / "s9_revision_classes.csv", rows_csv(["shot", "change"], classes))


def rig_diff(a, b):
    out = []
    ba, bb = {x["name"]: x for x in a["bones"]}, {x["name"]: x for x in b["bones"]}
    for n in sorted(set(ba) | set(bb)):
        if n not in bb:
            out.append([n, "bone", "removed"])
        elif n not in ba:
            out.append([n, "bone", "added"])
        else:
            if ba[n]["parent"] != bb[n]["parent"]:
                out.append([n, "parent", f"{ba[n]['parent']} -> {bb[n]['parent']}"])
            if ba[n]["head"] != bb[n]["head"] or ba[n]["tail"] != bb[n]["tail"]:
                out.append([n, "rest", "moved"])
    ca, cb = a["constraints"], b["constraints"]
    for n in sorted(set(ca) | set(cb)):
        la = {c["name"]: c for c in ca.get(n, [])}
        lb = {c["name"]: c for c in cb.get(n, [])}
        for cn in sorted(set(la) | set(lb)):
            if cn not in lb:
                out.append([n, cn, "removed"])
            elif cn not in la:
                out.append([n, cn, "added"])
            else:
                ch = [f"{k}: {la[cn].get(k)} -> {lb[cn].get(k)}" for k in sorted(set(la[cn]) | set(lb[cn]))
                      if k != "inverse_matrix" and la[cn].get(k) != lb[cn].get(k)]
                if ch:
                    out.append([n, cn, "; ".join(ch)])
    return out


TRUTH["s9_rig_diff"] = rig_diff(full_doc, full13_doc)
w(T / "s9_rig_diff.csv", rows_csv(["bone", "item", "change"], TRUTH["s9_rig_diff"]))
TRUTH["ep07_shots"] = len(EP)
w(T / "truth.json", json.dumps(TRUTH, indent=1, sort_keys=True) + "\n")
