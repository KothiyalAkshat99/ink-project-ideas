# Runtime formats the engine reads (engine team, Mathieu Roy; cooker must write exactly this)

General: little-endian. A string is u32 byte length + UTF-8 bytes. An asset id is the first 8 bytes of the SHA-256
of the cooked file; in text (manifests) it is written as 16 lowercase hex digits, in binary as those 8 raw bytes.
Platform byte: 0 = pc, 1 = handheld. Output path: out/<platform>/<source path> with the extension replaced
(.obj -> .msh, .png -> .tex, .mat -> .mtl, .level -> .lvl). out/<platform>/manifest.tsv lists path TAB id for every
cooked file, sorted by path.

## Mesh (.msh) from Wavefront OBJ
Reading: lines v x y z, vt u v, vn x y z, f with corners v, v/vt, v//vn or v/vt/vn (1-based; negative = relative
to the end of the list so far). Other lines and anything after # are ignored. Numbers are parsed to float32
(nearest). Faces with more than three corners are fanned: (c0, ci, ci+1). A vertex is one distinct corner triplet
(v, vt, vn indices) in order of first appearance over the faces in file order; a missing vt gives uv (0, 0), a
missing vn the normal (0, 0, 0).
Layout: "MSH1", u8 platform, u8 index size (2 when vertex count <= 65535, else 4), u16 0, u32 vertex count,
u32 index count, f32 min x y z, f32 max x y z (over the vertices' positions), vertices, indices (u16 or u32).
- pc vertex (32 bytes): f32 position x y z, f32 normal x y z, f32 u v.
- handheld vertex (18 bytes): u16 quantised position x y z, i8 normal x y z, u8 0, f32 u v.
  q = floor((p - min) / (max - min) * 65535.0 + 0.5) per axis in double (0 when max == min);
  n8 = clamp(floor(n * 127.0 + 0.5), -127, 127) in double.

## Texture (.tex) from PNG
Only 8-bit RGB or RGBA, non-interlaced; RGB gets alpha 255. Width and height must be powers of two; anything else
is an error naming the file. Mip chain from the source down to 1 x 1: next size max(1, w/2) x max(1, h/2); each
texel is the average of its 2 x 2 block (2 x 1 or 1 x 2 once a side is 1), per channel, (sum + n/2) / n in integers.
Layout: "TEX1", u8 platform, u8 mip count, u16 0, u32 width, u32 height (of the first stored mip), then the mips,
largest first, RGBA8 rows top to bottom. handheld stores the chain from the second level on (half size).
