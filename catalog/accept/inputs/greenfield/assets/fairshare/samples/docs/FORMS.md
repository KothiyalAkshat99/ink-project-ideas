# How wishes really arrive

By phone photo, by message, from a sheet. I asked for points, not for typing lessons.

A line is a thing and a number. The thing: its short name or its whole description, capital letters do not matter. Some descriptions have a number at the end (`Books, about 900 35` is 35 for the books). Between them: spaces, tab, `:`, `=`, `;` or ` - `. The number: `180`, `180.5`, `180,5`, `1 800`, `18%` (the sign is ignored), `180 points`. Behind `#` or in `( )`: a remark, not read. Empty lines are nothing. Editors leave marks in front of the first line and Windows ends of lines.

Minus is not allowed. The same thing twice with the same number: once. With different numbers: an error, I ask them.
Unknown thing: an error, and if exactly one short name can be reached with at most two changes (one letter put in, left out or replaced), it is suggested:

    nino.txt:4: no such thing: pinao (piano?)
    nino.txt:7: samovar twice, 140 and 150

(`pinao` is two replaced letters away.) All errors of all files, by person in the order of `people`, then by line; on stderr, exit 1. Nothing is calculated.

## The sum

If it is not 1000, it was meant in proportion. Each number times 1000 divided by the sum, cut to whole points; the points that are missing to 1000 go one each to the things that lost most by cutting, the same loss: first in the list. Someone who gave nothing at all (sum 0, or no file) gave everything the same: 1 each, and then the same rule.

`fairshare wishes FOLDER`: what I understood, to read it back to them on the phone:

    Nino (written: 987)
      piano 182
      samovar 142

Only things with points, in the order of the list. `(written: 987)` only if it was not 1000; as a decimal if it was one, `987.5`; `(nothing written)`. All commands use these numbers. `--of nino`: only one person.
