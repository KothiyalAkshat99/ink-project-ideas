# No more rules

## What happened

notes/forty-boards.txt. `prefer theirs words` stood in kimerge.rules, I wrote it for the texts on the silk. Values are `words` too.

- Rules do not decide anything any more. Every conflict is a conflict.
- Old branches have a `kimerge.rules`. It stays where it is, whatever is in it, no error. When a merge has conflicts that a rule would have decided: one line on stderr, before the line with the
  number, `kimerge.rules does not count any more`. Otherwise nothing.

## Recheck

I need to know what was decided for me in the last months.

`kimerge recheck BASE OURS THEIRS MERGED`: merges the first three again, without rules, and looks in MERGED how each conflict was decided:

    R3 fp_text 1b6e07a2-90c4-4d5e-a3b8-7e12c4d5f601 / words: base value "10m", ours value "5m", theirs value "20m" -> theirs
    net N$1 name: base N$1, ours VIN, theirs PVIN -> ours
    footprint 5f0c2c7e-0c0b-4c62-a3f1-5d6c1f0e7a11 all: changed and deleted -> gone
    R8 at: base (at 61 52), ours (at 63 52), theirs (at 61 55) -> something else

- In the order of the conflicts. First the reference, or word and id, or `net X`, or `file`. Part, the three values, then what is there now: `ours`, `theirs`, `base`, `gone` (it, or the thing that had it, is not there), `something else`. If two are the same: the first of those.
- For `all`: `changed and deleted` instead of values; then `kept` or `gone`.
- The reference is the one in the conflict; the thing is found by its id. After a rename: a net is found by what its pads are called in MERGED.
- Nothing to say: `nothing was decided`, exit 0. Otherwise exit 1.

## What is still open

`kimerge pending DIR`: every `*.conflicts` file below DIR, by path (plain byte order, `/`), how many `take`s are empty: `hw/sunbox.kicad_pcb: 2 of 5 open`. Exit 1 when one is open, else 0 and nothing. I put it in the hook before commit.
A `take` with another word than `ours`, `theirs`, `base` is open.
