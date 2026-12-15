# rigdump — what my Blender export add-on writes (notes for myself and whoever reads popcheck)

Ilse, rigging. Add-on lives in `pipeline/blender/addons/rigdump/` (Blender 4.2 LTS). Versions in use:
- **1.2**: bones written parent-first (walk from the root). Only the old test rigs (pip_arm) use it.
- **1.3** (since Oct): bones written **sorted by name** so `git diff` on the rig repo is stable. Everything else
  is the same. Do not assume a parent comes before its children.

## Rig file (`*.rig.json`)
- `units: "m"`, `up: "Z"`, `front: "-Y"` (Blender defaults; characters face -Y).
- `bones[]`: `name`, `parent` (null for the root), `deform` (true = skinned bone; false = controls, targets,
  root), `length` (m), `head`/`tail` (armature space, informational) and `rest_matrix`.
- `rest_matrix`: the bone's `matrix_local` from Blender: 4x4, written as 4 rows, **column vectors** (Blender's
  `Matrix`): columns 0-2 are the bone's X, Y, Z axes in armature space, column 3 is the head. The bone points
  along its own +Y; the tail is `rest_matrix @ (0, length, 0, 1)`.
- `constraints`: bone name -> list in **stack order** (top first). Every entry has `type`, `name` (Blender's
  name, so `Limit Rotation.002` etc.), `influence` (0..1), optional `mute: true` (skipped entirely).
- `bvh.units` (the BVH files are in **centimetres**) and `bvh.joints`: BVH joint name -> bone name. BVH joints not
  in the map are ignored; bones with no BVH joint keep their rest pose (identity basis).

## Shot files (`*.bvh`)
Written by the mocap cleanup step / my BVH export preset. The HIERARCHY offsets are informational only (the rig
file is the truth for rest positions). Per joint:
- rotation channels in **degrees**, applied in the order listed: `CHANNELS 3 Zrotation Xrotation Yrotation`
  means `R = Rz @ Rx @ Ry`. The order differs per joint (hands are `X Y Z` because of an old preset). Read it.
- `Xposition Yposition Zposition` (root and `ctrl_*` joints): the bone's **location in its own rest axes**, in cm
  (= Blender `pose_bone.location`). For the root those axes are the armature axes.
- So a bone's `matrix_basis` = `Translation(location) @ R`.
- `Frames:` / `Frame Time:` as usual; frame 1 of the Blender scene is the first motion line, unless the shot list
  (Kitsu) says otherwise (episode 7 starts at 1001).

## How Blender poses it (what popcheck must reproduce)
For every frame, bones are evaluated **after their parent and after every constraint target** they use:
1. `pre = final(parent) @ inverse(rest(parent)) @ rest(bone) @ basis(bone)` (root: `rest(root) @ basis(root)`).
2. Then each constraint in stack order turns the running matrix `M` into `M'`, and the result is
   `blend(M, M', influence)`: location and scale linear, rotation spherical (quaternion slerp, shortest way).
3. `final(bone)` = the matrix after the last constraint. Children and constraint users read `final`.

The "local" space below is the bone's space before its own basis: `base = final(parent) @ inverse(rest(parent)) @
rest(bone)`; `local(M) = inverse(base) @ M`.

| type | fields we use | what it does to M |
|---|---|---|
| `COPY_ROTATION` | `target`, `owner_space`/`target_space` (`WORLD` or `LOCAL`, always equal), `mix: REPLACE` | WORLD: rotation of `final(target)`, own location + scale kept. LOCAL: the target's local rotation (relative to its own base) replaces the owner's local rotation |
| `LIMIT_ROTATION` | `euler_order` (`XYZ` = X first: `R = Rz @ Ry @ Rx`), `use_limit_x/y/z`, `min_*`/`max_*` (degrees) | local rotation → Euler XYZ (Blender's single-solution decomposition: middle angle Y in [-90°, 90°]) → clamp the enabled axes → back |
| `DAMPED_TRACK` | `target`, `track_axis: TRACK_Y` | shortest rotation that turns the bone's current Y axis toward the target's head (location of `final(target)`); location + scale kept |
| `CHILD_OF` | `target`, `inverse_matrix` (Set Inverse, 4x4 like rest_matrix) | `final(target) @ inverse_matrix @ M` |
| `IK` | on the chain tip; `target`, `pole_target`, `pole_angle` (deg), `chain_count: 2` | two-bone analytic solve, below |

**IK (two bones, ours are thigh+shin).** A = head of the chain root's final matrix (its parent already moved it),
L1/L2 = the two bone lengths, T = target head, P = pole head. d = unit(T − A); the reach |T − A| is clamped to
[|L1 − L2|, L1 + L2]. n = unit(component of (P − A) perpendicular to d), rotated about d by `pole_angle`. Knee
E = A + L1·(cos α·d + sin α·n) with cos α = (L1² + reach² − L2²) / (2·L1·reach). Each bone gets Y = unit(toward the
next joint), Z = unit(n made perpendicular to Y), X = Y × Z, its own scale; the root bone of the chain is replaced
by its solved matrix (blended by influence), the tip's FK is rebuilt from that, and the tip blends to its solved
matrix. Anything else that hangs off the chain root is evaluated after the IK owner.

Known gotchas (the reason popcheck exists): Limit Rotation decomposes to Euler, so a twist past 90° on Y flips X/Z
by 180° and the clamp then snaps; Damped Track spins when the target goes almost straight behind the tracked axis;
IK knees flip when the target crosses the line from the hip through the pole.
