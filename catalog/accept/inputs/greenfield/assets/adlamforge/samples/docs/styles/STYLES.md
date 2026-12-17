# One hand, several pens

    # styles/bold.txt
    style Bold
    weight 700
    thick 1.5

`forge build DRAWINGS --style styles/bold.txt --out BailoPular-Bold.ttf`. A style says what the pen is; a drawing says where it goes.

- `thick`: every pen of the drawing, of its parts, of font.txt and of the joining strokes is that many times as thick. Nothing else moves.
- The name of the family stays, the name of the style is that one, and `weight` goes into OS/2. Without `--style`: Regular, 400, 1.
- `forge outline` and `forge sheet` know `--style` too.

## All at once

`forge family DRAWINGS --styles styles --out-dir out`: one font for each file in the folder of styles and the Regular, named `BailoPular-Bold.ttf`, the family and the style without blanks.
