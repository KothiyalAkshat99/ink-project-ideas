# What I decide

The papers are one thing, what I make of them is another. My decisions go into `FAMILY/decisions.txt`, one line each, only ever
added to, parts separated by ` | `. The first part is `OWNER-N`: the owner from `family.txt` and the next free number, starting at 1.

    mireille-1 | same | PL-1866-031/1 | PL-1891-214/1 | same father, same street
    mireille-2 | note | PL-1891-214/1 | carried his violin to every wedding

The mentions stand in the line exactly as I typed them.

- `kinweave same FAMILY A B "WHY"` joins two mentions, and with them everybody already joined to either. It prints `mireille-1 same PL-1866-031/1 PL-1891-214/1`.
  - Already one person: it prints `already the same person`, writes nothing, exit 0.
  - A paper that names two people names two people. If the join would put two mentions of one record into one person, however
    far round, it is refused: `cannot join: record PL-1891-214 names them as two people` on stderr, exit 1, nothing written. (The first
    such record in order.)
- `kinweave note FAMILY MENTION "TEXT"` writes down what I remember about somebody. It prints `mireille-2 note PL-1891-214/1`.
- `kinweave decisions FAMILY` prints the lines as they are.

A mention that does not exist is an error naming it, exit 1.
