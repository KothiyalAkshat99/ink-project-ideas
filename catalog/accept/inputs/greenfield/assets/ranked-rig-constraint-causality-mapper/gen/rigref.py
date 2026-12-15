"""Reference rig evaluator for popcheck truth (QA side only, numpy).

Implements exactly the conventions written in samples/rigs/RIGDUMP_FORMAT.md (Ilse's exporter notes):
column-vector 4x4 matrices, armature space, Z up, metres; BVH rotations in degrees composed in the listed channel
order (R = R_c1 @ R_c2 @ R_c3), root location in centimetres in armature axes; constraints evaluated per bone in
dependency order, each blended into the running matrix by influence (lerp location/scale, slerp rotation).
"""
import json
import math
import numpy as np

EPS = 1e-12


def rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


AX = {"X": rx, "Y": ry, "Z": rz}


def m4(r=None, t=None):
    m = np.eye(4)
    if r is not None:
        m[:3, :3] = r
    if t is not None:
        m[:3, 3] = t
    return m


def decompose(m):
    t = m[:3, 3].copy()
    s = np.linalg.norm(m[:3, :3], axis=0)
    r = m[:3, :3] / s
    if np.linalg.det(r) < 0:
        s[0] = -s[0]
        r[:, 0] = -r[:, 0]
    return t, r, s


def compose(t, r, s):
    m = np.eye(4)
    m[:3, :3] = r * s
    m[:3, 3] = t
    return m


def mat_to_quat(r):
    tr = r[0, 0] + r[1, 1] + r[2, 2]
    if tr > 0:
        S = math.sqrt(tr + 1.0) * 2
        w = 0.25 * S
        x = (r[2, 1] - r[1, 2]) / S
        y = (r[0, 2] - r[2, 0]) / S
        z = (r[1, 0] - r[0, 1]) / S
    elif r[0, 0] > r[1, 1] and r[0, 0] > r[2, 2]:
        S = math.sqrt(1.0 + r[0, 0] - r[1, 1] - r[2, 2]) * 2
        w = (r[2, 1] - r[1, 2]) / S
        x = 0.25 * S
        y = (r[0, 1] + r[1, 0]) / S
        z = (r[0, 2] + r[2, 0]) / S
    elif r[1, 1] > r[2, 2]:
        S = math.sqrt(1.0 + r[1, 1] - r[0, 0] - r[2, 2]) * 2
        w = (r[0, 2] - r[2, 0]) / S
        x = (r[0, 1] + r[1, 0]) / S
        y = 0.25 * S
        z = (r[1, 2] + r[2, 1]) / S
    else:
        S = math.sqrt(1.0 + r[2, 2] - r[0, 0] - r[1, 1]) * 2
        w = (r[1, 0] - r[0, 1]) / S
        x = (r[0, 2] + r[2, 0]) / S
        y = (r[1, 2] + r[2, 1]) / S
        z = 0.25 * S
    q = np.array([w, x, y, z])
    return q / np.linalg.norm(q)


def quat_to_mat(q):
    w, x, y, z = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def slerp(q0, q1, t):
    d = float(np.dot(q0, q1))
    if d < 0:
        q1, d = -q1, -d
    if d > 0.9995:
        q = q0 + t * (q1 - q0)
        return q / np.linalg.norm(q)
    th = math.acos(min(1.0, d))
    return (math.sin((1 - t) * th) * q0 + math.sin(t * th) * q1) / math.sin(th)


def blend(a, b, w):
    if w >= 1.0:
        return b
    if w <= 0.0:
        return a
    ta, ra, sa = decompose(a)
    tb, rb, sb = decompose(b)
    q = slerp(mat_to_quat(ra), mat_to_quat(rb), w)
    return compose(ta + (tb - ta) * w, quat_to_mat(q), sa + (sb - sa) * w)


def euler_from(r, order):
    """Decompose rotation r for an euler order string like 'XYZ' (X applied first: R = R3 @ R2 @ R1).
    Middle angle in [-90, 90] (single-solution branch). Returns dict axis -> radians."""
    if order == "XYZ":   # R = Rz Ry Rx
        y = math.atan2(-r[2, 0], math.hypot(r[0, 0], r[1, 0]))
        if math.hypot(r[0, 0], r[1, 0]) > 1e-9:
            x = math.atan2(r[2, 1], r[2, 2])
            z = math.atan2(r[1, 0], r[0, 0])
        else:
            x = math.atan2(-r[1, 2], r[1, 1])
            z = 0.0
        return {"X": x, "Y": y, "Z": z}
    raise ValueError(order)


def euler_to(e, order):
    r = np.eye(3)
    for ax in order:          # X first, then Y, then Z: R = Rz @ Ry @ Rx
        r = AX[ax](e[ax]) @ r
    return r


def rodrigues(axis, ang):
    a = axis / np.linalg.norm(axis)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K


def min_rot(u, v):
    u = u / np.linalg.norm(u)
    v = v / np.linalg.norm(v)
    c = np.cross(u, v)
    sn = np.linalg.norm(c)
    d = float(np.dot(u, v))
    if sn < 1e-12:
        return np.eye(3)
    return rodrigues(c, math.atan2(sn, d))


# ---------------------------------------------------------------- loading

class Rig:
    def __init__(self, path):
        d = json.load(open(path, encoding="utf-8"))
        self.data = d
        self.bones = {b["name"]: b for b in d["bones"]}
        self.order_file = [b["name"] for b in d["bones"]]
        self.rest = {n: np.array(b["rest_matrix"], float) for n, b in self.bones.items()}
        self.parent = {n: b.get("parent") for n, b in self.bones.items()}
        self.length = {n: float(b["length"]) for n, b in self.bones.items()}
        self.deform = {n: bool(b.get("deform", True)) for n, b in self.bones.items()}
        self.cons = {n: d.get("constraints", {}).get(n, []) for n in self.bones}
        bvh = d.get("bvh", {})
        self.bvh_units = bvh.get("units", "cm")
        self.joint_map = bvh.get("joints", {})
        self.local_rest = {}
        for n in self.bones:
            p = self.parent[n]
            self.local_rest[n] = self.rest[n] if p is None else np.linalg.inv(self.rest[p]) @ self.rest[n]

    def deps(self, n):
        out = []
        if self.parent[n]:
            out.append(self.parent[n])
        for c in self.cons[n]:
            if c.get("mute"):
                continue
            for k in ("target", "pole_target"):
                if c.get(k):
                    out.append(c[k])
        return out

    def order(self):
        """Dependency order (parents and constraint targets first); ties broken by file order. Raises on cycles."""
        indeg_deps = {n: set(self.deps(n)) for n in self.bones}
        for n, ds in indeg_deps.items():
            for d in ds:
                if d not in self.bones:
                    raise ValueError(f"missing target {d} for {n}")
        # IK: bones depending on the chain root (other than the tip chain) go after the IK owner
        extra = {}
        for n in self.bones:
            for c in self.cons[n]:
                if c["type"] == "IK" and not c.get("mute"):
                    chain = self.chain(n, c.get("chain_count", 2))
                    for m in self.bones:
                        if m != n and self.parent[m] in chain[:-1] and m not in chain:
                            extra.setdefault(m, set()).add(n)
        for m, s in extra.items():
            indeg_deps[m] |= s
        done, out = set(), []
        while len(out) < len(self.bones):
            progressed = False
            for n in self.order_file:
                if n in done:
                    continue
                if indeg_deps[n] <= done:
                    done.add(n)
                    out.append(n)
                    progressed = True
                    break
            if not progressed:
                rest = [n for n in self.order_file if n not in done]
                raise ValueError("dependency cycle among: " + ", ".join(rest))
        return out

    def chain(self, tip, count):
        ch = [tip]
        while len(ch) < count:
            ch.append(self.parent[ch[-1]])
        return list(reversed(ch))   # root .. tip


class Bvh:
    def __init__(self, path):
        lines = open(path, encoding="utf-8").read().splitlines()
        self.joints = []   # (name, channels)
        i = 0
        while not lines[i].strip().startswith("MOTION"):
            s = lines[i].split()
            if s and s[0] in ("ROOT", "JOINT"):
                name = s[1]
                j = i + 1
                while not lines[j].split()[0] == "CHANNELS":
                    j += 1
                ch = lines[j].split()[2:]
                self.joints.append((name, ch))
            i += 1
        self.nframes = int(lines[i + 1].split(":")[1])
        self.frame_time = float(lines[i + 2].split(":")[1])
        self.frames = [list(map(float, l.split())) for l in lines[i + 3:i + 3 + self.nframes]]

    def basis(self, fi, units_scale):
        row = self.frames[fi]
        k = 0
        out = {}
        for name, ch in self.joints:
            r = np.eye(3)
            t = np.zeros(3)
            for c in ch:
                v = row[k]
                k += 1
                if c.endswith("position"):
                    t["XYZ".index(c[0])] = v * units_scale
                else:
                    r = r @ AX[c[0]](math.radians(v))
            out[name] = m4(r, t)
        return out


# ---------------------------------------------------------------- evaluation

def evaluate(rig, basis_by_bone, mute=(), legacy=False):
    """Return dict bone -> final 4x4 armature-space matrix for one frame. mute = set of (bone, constraint name)."""
    final = {}
    pre_parent = {}
    order = rig.order_file if legacy else rig.order()
    for n in order:
        p = rig.parent[n]
        pm = (final.get(p, rig.rest[p]) if p else np.eye(4))
        if p and legacy and p not in final:
            pm = rig.rest[p]
        base = pm @ rig.local_rest[n]
        m = base @ basis_by_bone.get(n, np.eye(4))
        for c in rig.cons[n]:
            if c.get("mute") or (n, c["name"]) in mute:
                continue
            w = float(c.get("influence", 1.0))
            tname = c.get("target")
            tm = final.get(tname, rig.rest.get(tname)) if tname else None
            typ = c["type"]
            if typ == "COPY_ROTATION":
                t, r, s = decompose(m)
                if c.get("target_space", "WORLD") == "WORLD":
                    _, rt, _ = decompose(tm)
                    mc = compose(t, rt, s)
                else:
                    tp = rig.parent[tname]
                    tbase = (final.get(tp, rig.rest.get(tp)) if tp else np.eye(4)) @ rig.local_rest[tname]
                    _, rtl, _ = decompose(np.linalg.inv(tbase) @ tm)
                    loc = np.linalg.inv(base) @ m
                    lt, lr, ls = decompose(loc)
                    mc = base @ compose(lt, rtl, ls)
            elif typ == "LIMIT_ROTATION":
                loc = np.linalg.inv(base) @ m
                lt, lr, ls = decompose(loc)
                e = euler_from(lr, c.get("euler_order", "XYZ"))
                for ax in "XYZ":
                    if c.get("use_limit_" + ax.lower()):
                        lo = math.radians(c["min_" + ax.lower()])
                        hi = math.radians(c["max_" + ax.lower()])
                        e[ax] = min(max(e[ax], lo), hi)
                mc = base @ compose(lt, euler_to(e, c.get("euler_order", "XYZ")), ls)
            elif typ == "DAMPED_TRACK":
                t, r, s = decompose(m)
                q = tm[:3, 3] - t
                mc = compose(t, min_rot(r[:, 1], q) @ r, s) if np.linalg.norm(q) > 1e-12 else m
            elif typ == "CHILD_OF":
                inv = np.array(c["inverse_matrix"], float)
                mc = tm @ inv @ m
            elif typ == "IK":
                mc = None
                ch = rig.chain(n, c.get("chain_count", 2))
                root, tip = ch[0], ch[1]
                if len(ch) != 2:
                    raise ValueError("only two-bone IK")
                rootm = final[root]
                pole = final[c["pole_target"]][:3, 3]
                newroot, newtip = solve_ik(rootm, m, rig.length[root], rig.length[tip], tm[:3, 3], pole,
                                           math.radians(c.get("pole_angle", 0.0)))
                final[root] = blend(rootm, newroot, w)
                # tip: rebuild its FK matrix from the re-posed root, then blend with the solved one
                pre_parent[n] = final[root]
                fk = final[root] @ rig.local_rest[n] @ basis_by_bone.get(n, np.eye(4))
                m = blend(fk, newtip, w)
                base = final[root] @ rig.local_rest[n]
                continue
            else:
                raise ValueError(typ)
            m = blend(m, mc, w)
        final[n] = m
    return final


def solve_ik(rootm, tipm, l1, l2, target, pole, pole_angle):
    a = rootm[:3, 3]
    _, _, s1 = decompose(rootm)
    _, _, s2 = decompose(tipm)
    dv = target - a
    dist = np.linalg.norm(dv)
    dh = dv / dist
    dist = min(max(dist, abs(l1 - l2) + 1e-6), l1 + l2)
    pp = pole - a
    nv = pp - np.dot(pp, dh) * dh
    nh = nv / np.linalg.norm(nv)
    if pole_angle:
        nh = rodrigues(dh, pole_angle) @ nh
    ca = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    ca = max(-1.0, min(1.0, ca))
    sa = math.sqrt(1 - ca * ca)
    e = a + l1 * (ca * dh + sa * nh)
    tclamp = a + dist * dh

    def frame(head, toward):
        y = (toward - head) / np.linalg.norm(toward - head)
        z = nh - np.dot(nh, y) * y
        z /= np.linalg.norm(z)
        x = np.cross(y, z)
        return np.column_stack([x, y, z])
    return compose(a, frame(a, e), s1), compose(e, frame(e, tclamp), s2)


def positions(rig, final):
    out = {}
    for n, m in final.items():
        head = m[:3, 3]
        tail = (m @ np.array([0, rig.length[n], 0, 1.0]))[:3]
        out[n] = (head, tail)
    return out


def bone_basis(rig, bvh, fi):
    scale = {"cm": 0.01, "m": 1.0, "mm": 0.001}[rig.bvh_units]
    b = bvh.basis(fi, scale)
    out = {}
    for joint, m in b.items():
        bone = rig.joint_map.get(joint, joint)
        if bone in rig.bones:
            out[bone] = m
    return out


def shot_positions(rig, bvh, mute=(), legacy=False):
    return [positions(rig, evaluate(rig, bone_basis(rig, bvh, fi), mute, legacy)) for fi in range(bvh.nframes)]


def find_pops(rig, frames_pos, factor=4.0, floor=0.01, start=1, which="head", window=None):
    """Flagged (frame_number, bone, speed) for deform bones. speed_f = |p_f - p_(f-1)| (m/frame) of the bone head;
    usual = median speed of that bone over the shot; flag when speed > factor*usual and speed > floor."""
    k = 0 if which == "head" else 1
    out = []
    for n in rig.order_file:
        if not rig.deform[n]:
            continue
        sp = [float(np.linalg.norm(frames_pos[i][n][k] - frames_pos[i - 1][n][k])) for i in range(1, len(frames_pos))]
        med = float(np.median(sp))
        for i, v in enumerate(sp, start=1):
            if window:
                j = i - 1
                nb = sp[max(0, j - window):j] + sp[j + 1:j + 1 + window]
                ref = float(np.median(nb))
            else:
                ref = med
            if v > factor * ref and v > floor:
                out.append((start + i, n, v))
    out.sort(key=lambda x: (x[0], x[1]))
    return out


def usual(sp, i, window):
    """reference speed for speed index j=i-1 (frame step i): local median of the window, else whole-shot median"""
    if not window:
        return float(np.median(sp))
    j = i - 1
    return float(np.median(sp[max(0, j - window):j] + sp[j + 1:j + 1 + window]))


def blame(rig, bvh, frames_pos, pops, factor=4.0, floor=0.01, start=1, window=6):
    """For each pop: mute each active constraint in turn and re-measure that bone's speed at that frame. The culprit is
    the FIRST constraint in evaluation order (owner bone's place in the dependency order, then stack position) whose
    muting brings the speed back under the flag threshold; None if no single constraint does."""
    order = rig.order()
    allc = [(n, c["name"]) for n in order for c in rig.cons[n] if not c.get("mute")]
    cache = {}
    res = []
    for f, bone, v in pops:
        fi = f - start
        sps = [float(np.linalg.norm(frames_pos[i][bone][0] - frames_pos[i - 1][bone][0])) for i in range(1, len(frames_pos))]
        ref = usual(sps, fi, window)
        found = None
        for key in allc:
            c = cache.setdefault(key, {})
            for j in (fi - 1, fi):
                if j not in c:
                    c[j] = positions(rig, evaluate(rig, bone_basis(rig, bvh, j), {key}))
            sp = float(np.linalg.norm(c[fi][bone][0] - c[fi - 1][bone][0]))
            if not (sp > factor * ref and sp > floor):
                found = (key, sp)
                break
        res.append((f, bone, found[0] if found else None, found[1] if found else None))
    return res


def margins(rig, frames_pos, factor=4.0, floor=0.01, window=6):
    """smallest distance (as a ratio) of any bone-frame to the flag threshold: values in (0.8, 1.25) are ambiguous"""
    worst = []
    for n in rig.order_file:
        if not rig.deform[n]:
            continue
        sp = [float(np.linalg.norm(frames_pos[i][n][0] - frames_pos[i - 1][n][0])) for i in range(1, len(frames_pos))]
        for i in range(1, len(sp) + 1):
            thr = max(factor * usual(sp, i, window), floor)
            r = sp[i - 1] / thr
            if 0.8 < r < 1.25:
                worst.append((i, n, round(r, 3)))
    return worst
