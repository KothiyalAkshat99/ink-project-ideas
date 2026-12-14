# Runtime formats, part 2: materials and levels (engine team, Mathieu Roy)

## Material (.mtl) from .mat
.mat is key = value lines (# comments). shader = <name> is required. A value ending in .png is a texture slot
(path relative to the content root); any other key is a parameter of 1 to 4 numbers (float32).
Layout: "MAT1", u8 platform, u8 texture count, u8 parameter count, u8 0, string shader,
texture slots sorted by slot name: string slot + 8-byte id of the cooked texture (same platform),
parameters sorted by name: string name + 4 x f32 (missing values 0).

## Level (.lvl) from .level
key = value lines: name = <text>, then instance = <mesh.obj> <material.mat> x y z yaw_deg scale, in order.
Layout: "LVL1", u8 platform, 3 x u8 0, string name, u32 instance count, per instance: 8-byte mesh id, 8-byte material
id, 12 x f32 matrix 3 x 4 row-major: r = yaw_deg * 3.14159265358979323846 / 180 in double, c = cos r, s = sin r,
rows [c*scale, 0, s*scale, x], [0, scale, 0, y], [-s*scale, 0, c*scale, z], each product in double, then float32.

## Platforms
Every asset is cooked for pc and handheld (cookhouse.ini lists them).
