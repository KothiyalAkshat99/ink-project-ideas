# Show files, format 2

Jonas, September 2026 (notes/gallery-heads.txt). Format 2 is format 1 with these changes; everything not listed
is as in SHOW.md.

- The first line is `cuelite show 2`.
- A channel in a `type` line may be `NAME:16`: a 16-bit channel taking two slots, coarse then fine.
  `type SPOT16 dim:16 pan:16 tilt:16 r g b` is 9 slots.
- Levels are written `#N` (raw: 0-255 for 8-bit channels, 0-65535 for 16-bit) or `P%` with at most one decimal
  (0-100%), which means round(P/100 * max) rounded half up (50% of a 16-bit channel is 32768, 33.3% is 21823).
- `palette NAME CHANNEL LEVEL ...` (after the groups) names a set of channel levels; a level entry may use a palette
  name where a channel/level pair would go, and it expands to its pairs there.
- Crossfades work on the raw values (16-bit channels fade in 16 bits).
- Effects still see and write levels on the 0-255 scale. For a 16-bit channel, `out[i]` starts as the cue's raw
  level divided by 256 (rounded down), and a number x written back gives floor(x * 257 + 0.5); a non-number leaves
  the cue's raw level.
- In canonical form levels are written raw (`#N`), palettes are written with their levels as given, and a type's
  16-bit channels keep their `:16`.
- A show of format 3 or later is refused: `error: FILE:1: unsupported show version 3`, exit 2.

## Old shows

Every format 1 show keeps playing exactly as before, frame for frame; the engine reads both formats. The edit
console saves a show in the format it was read in. `cuelite upgrade OLD --out NEW` writes a format 1 show as
format 2: the same show (levels as `#N`), canonical form.
