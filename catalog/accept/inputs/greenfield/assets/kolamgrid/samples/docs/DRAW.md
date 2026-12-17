# For the wall and for the printer

`kolamgrid draw KOLAM --out FILE.svg`

My nephew Senthil has a machine that cuts stencils. It reads SVG, and it is simple-minded: every closed line is one `<path class="line">` whose `d` has only `M`, `L`, `C` and `Z`, absolute
coordinates, one `M` and one `Z`. Every dot is a `<circle class="pulli">`.

Dot 1,1 is at (40, 40), the next column 40 to the right, the next row 40 down. At a crossing the line goes through the middle of the place, twice. At a bar it stays at least 5 away from it.
The dots are never touched. Round, please; a kolam has no corners.

In a puzzle the places that are open have nothing, digits stand where the dots are (`<text class="number">`), and no line is drawn.

## The sheet

`kolamgrid sheet PUZZLES --out FILE.pdf [--per-page 1|2|4|6]` (2 if it is not said): A4, 595 x 842 points. The shop of Mr. Pandian prints it, and his machine swallows 40 points on every side: nothing
may be nearer to the edge than that. On every page at the bottom `page 1 of 3`; over each puzzle `No. 7` (its number in the file) and its title if it has one.

PDF 1.4, text in Helvetica as plain strings, streams **not** compressed: I want to be able to look into it with an editor, and so does Mr. Pandian.

`--answers` puts the solutions behind all the puzzles, smaller, 6 on a page, `answer 7` above each. Their pages count too.
