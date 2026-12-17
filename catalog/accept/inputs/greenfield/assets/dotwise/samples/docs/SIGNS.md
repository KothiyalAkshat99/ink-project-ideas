# The signs I use

Braille files hold one character per cell, in the usual "braille ASCII" that every embosser and my display understand. Letters are
written small: `a` is dot 1. This is uncontracted braille, letter for letter. The signs are those of Unified English Braille, apart
from the three Setswana letters, which I write the way I learnt at school.

| print | cells |
|---|---|
| a to z | `a` to `z` |
| ê ô š | `@e` `@o` `@s` |
| one capital letter | `,` in front: Kabelo `,kabelo`, Š `,@s` |
| a whole word in capitals (two letters or more) | `,,` in front: BDF `,,bdf` |
| two or more capitals, then small letters | `,,` in front and `,'` where they end: BWs `,,bw,'s` |
| digits 1 to 9, 0 | `#` once, then `a` to `i`, `j`: 1966 `#aifg` |
| point or comma between two digits | `4` or `1`, and the number goes on: P3.50 `,p#c4ej`, 12,000 `#ab1jjj` |
| a letter right after a number | if it is a small a to j, `;` stands between, so that it is not read as a digit: 5a `#e;a`, 5m `#em` |

| , | ; | : | . | ! | ? | ' ’ | - | – — | ( | ) | “ | ” | ‘ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `1` | `2` | `3` | `4` | `6` | `8` | `'` | `-` | `,-` | `"<` | `">` | `8` | `0` | `,8` |

| … | / | & | @ | % | * | = | + | [ | ] | # | \ | ° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `444` | `_/` | `@&` | `@a` | `.0` | `"9` | `"7` | `"6` | `.<` | `.>` | `_?` | `_*` | `^j` |

A straight `"` opens (`8`) after a blank, after `(` and at the start; anywhere else it closes (`0`).

## Lines

A print file is plain text, UTF-8. An empty line ends a paragraph; line ends inside a paragraph mean nothing more than a blank, and
several blanks are one. A paragraph begins in cell 3, its other lines in cell 1. A line has at most 40 cells and is filled with as
many whole words as fit; words are divided at blanks only. No blanks at the end of a line. There is no empty line between paragraphs.
