# How I write down a letter

One letter, one file, `drawings/letters/ba.pen`. The name of the file is the name of the letter. 1000 units are the height of a line; the baseline is y = 0, up is plus, x goes to the right (also in our script, only the order of the letters goes to the left).

    char 1E926                                 # its place in Unicode, hexadecimal
    advance 560                                # how much room it takes in a line
    pen 70                                     # thickness from here on
    stroke 450,240 450,700                     # the pen goes from point to point in straight lines
    curve 60,240 60,35 230,35 400,35 400,240   # point, bend, point, bend, point: quadratic curves. 3, 5, 7 ... points
    stroke 180,240                             # one point: a dot
    use bowl at 50,0                           # the drawing parts/bowl.pen, moved. Without `at`: where it is

- The pen is round. What it leaves is every place not farther than half its thickness from the line it went. So the ends are round, and the corners too.
- A file that says no `pen` has the one from `drawings/font.txt`. A part says nothing about the pen of the letter: it uses its own `pen` line or that of font.txt. A part can use parts. Only files in a folder `parts` are parts; the other folders are only there to keep order.
- `#` starts a comment. Decimals are allowed.
- `top`, `bottom`, `joint`, `in`, `mark`, `anchor` and `pair` are for later. Until then such a line is skipped.

## Looking at it

`forge outline DRAWINGS NAME --out NAME.svg` writes what the pen leaves, as an outline that is filled: an SVG as wide as the advance and 1000 high, `viewBox="0 0 560 1000"`, baseline at 800 from the top, one `<path>` or several, with absolute M, L, Q, C and Z, filled black by the usual nonzero rule, no transforms.

A file that cannot be understood: `PATH:LINE: what`, exit code 2, no SVG.

## All of them

`forge outline DRAWINGS --all --out-dir DIR`: one SVG for every letter in the folder, parts not. If one cannot be understood, its line, exit code 2, and none is written.
