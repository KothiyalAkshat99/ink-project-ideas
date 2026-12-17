# show

Our files are KiCad 7: `.kicad_pcb`, `.kicad_sch`. Brackets. git shows me four hundred changed lines when I moved one resistor.

## A board, one line per part

`kimerge show FILE`:

    board sunbox rev 3
    C1 | 470u 35V | CP_Radial_D8.0mm_P3.50mm | front | 72,60 | 0 | 1=N$1 2=GND
    R2 | 3.3k | R_0805_2012Metric | front | 104,74 | 90 | 1=VSENSE 2=GND

- First line: `board`, title and rev from the title block.
- Then the footprints, in the order people count: letters first, then the number as a number (R2 before R10).
- Reference, value, footprint without its library, side (`front` is F.Cu, `back` is B.Cu), position, rotation, pads in the
  order of the file with their net. A pad without a net: `3=`.
- Numbers as short as they go: `72`, not `72.0000`. No rotation in the file is 0.

## Nets

`kimerge show FILE --nets`, one line per net, by name (plain byte order), without the empty one:

    GND | 23 pads | 0 tracks 0 mm | 8 vias | zone B.Cu
    PV+ | 2 pads | 1 tracks 9.94 mm | 0 vias

Length: all `segment`s of the net added up, rounded to two decimals at the end (half away from zero), short again. `zone` and its layer, or
layers in the order of the file, only when the net has one.

## Schematic

`kimerge show` with a `.kicad_sch`, symbols in the same order:

    schematic sunbox rev 3
    R2 | 3.3k | Device:R | R_0805_2012Metric | 104,74 | 0

Reference, value, lib_id, footprint without its library, position, rotation.

## Map

For when I am on the phone with Halima. `kimerge show FILE --map`, always 80 characters wide:

- The outline is the box around all `gr_line`s on Edge.Cuts: x0, y0, x1, y1. One character is c = (x1 - x0) / 78 mm wide and 2c high.
- 78 columns, as many rows as (y1 - y0) / 2c, rounded up. Around it a frame: `+`, 78 `-`, `+`, and `|` at both ends of each row.
- Every footprint, in the order of `show`, writes its reference, starting in the cell where its position is: column (x - x0) / c, row (y - y0) / 2c, rounded down. Front in
  capitals, back in small letters. A character goes only into an empty cell inside the frame; the others are left out.
- Empty is a blank; no blanks at the end of a line cut off, the frame is closed.

What kimerge cannot use: one line on stderr, exit 2, nothing on stdout.
