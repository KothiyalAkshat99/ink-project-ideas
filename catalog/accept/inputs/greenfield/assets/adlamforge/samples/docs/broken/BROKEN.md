# Drawings that are broken

Since the letters come from four people, the tablet export and a phone that died in the middle of saving, every second build stops. And last week one did not stop: the font had a letter with a contour of two points, and Word closed itself on the school's only computer.

**A broken drawing is left out; the rest becomes a font, and the font is right.** For each broken file one line on the error output, `PATH:LINE: what`, exit code 3. If nothing is broken, 0.

Broken is:

| what | line |
|---|---|
| a word at the start of a line that is none of mine | that line |
| a number that is none, a point that is none (`12;40`, `nan`, `1e5`), too few or too many numbers | that line |
| a number beyond 4000 or -4000 | that line |
| a curve with 1, 2, 4, 6 ... points | that line |
| `pen` not between 2 and 400 | that line |
| an advance that is negative or no whole number | that line |
| `char`, `mark`, `advance`, `top`, `bottom`, `anchor`, or a `joint` of one side for the second time | the second one |
| a character that is none: no 4 to 6 hexadecimal digits, beyond 10FFFF, D800 to DFFF, below 21 | that line |
| `use` of a part that is not there, that is broken, or that in the end uses itself | the line with `use` |
| a form that does not exist after `in`, or something else than stroke, curve, use | that line |
| no text at all (bytes that are not UTF-8) | the line with the first such byte |
| no `char` and no `mark`; no `advance` for a letter; no `anchor` for a mark; nothing drawn | the last line of the file |
| a character that another file has already | 1. The file whose name comes first keeps it |

Not broken, only strange, and it must work: a stroke that goes nowhere or back on itself, the same stroke twice, points twice, 5000 points of trembling, a letter far outside of its width, advance 0, a pen of 2, a hole that closes completely, a drawing without joints, files from Windows, an empty folder.

## Without building

`forge check DRAWINGS`: the same lines on the standard output, sorted by path, then `N drawings, M broken`. Exit code 3 if M is not 0.
