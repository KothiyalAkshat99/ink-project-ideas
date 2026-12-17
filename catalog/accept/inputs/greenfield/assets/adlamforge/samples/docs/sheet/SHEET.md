# A sheet for people who have no font

`forge sheet DRAWINGS TEXT.txt --size 180 --out sheet.svg`: text in Adlam, drawn. A page A4, in tenths of a millimetre: `viewBox="0 0 2100 2970"`. Only paths in it, filled black, absolute commands, no transforms, no `<text>`: it must look the same on the school's tablet, on the printer in Labé and on WhatsApp as a picture.

- `--size` is the em: 1000 units of the drawing are that many tenths of a millimetre.
- Margin 150 on all sides. A line begins at x = 1950 and runs to the left.
- The first baseline is at y = 150 + size, each next one 1.5 x size lower. An empty line takes its room.
- Letters joined and marks placed as in JOINING.md. A blank is 300 units wide. A character nobody has drawn is the box of glyph 0.
- A sheet with more lines than fit: said on the error output, exit code 2, no file.

## Long lines

`--wrap`: a line that is longer than 1800 is broken at the last blank that lets the rest fit; that blank is gone. A single word that is too long stays one line.
