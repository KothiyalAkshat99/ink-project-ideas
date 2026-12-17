# Records, as I type them

`family/records/*.txt` is what I have: one block per paper, one line per thing the paper says. I type what is written, mistakes
included. Nothing in that folder is ever changed by the program. `family/family.txt` says whose folder it is.

    record PL-1891-214
    what: marriage act
    place: Port Louis
    written: 14 feb 1891
    told by: self
    seen: microfilm at Coromandel, 2019
    1: Veerapen Ramsamy, man
    1 born: about 1866
    1 spouse: 2
    2: Marie Louise Appadoo, woman
    2 father: 3
    3: Moutou Appadoo, man

- `record ID` opens a block. IDs have no spaces and no `/`, and no two blocks share one. Blank lines and lines starting with `#` say nothing.
- Head lines: `what`, `place`, `written`, `told by`, `seen`, `copied from`, `voice`. Any may be missing.
- `N: NAME, man|woman|unknown` is a person on that paper. I call that a **mention** and write it `PL-1891-214/1`.
- `N FACT: VALUE` is what the paper says about that person. Facts: `born`, `born at`, `died`, `died at`, `father`, `mother`, `spouse`, `work`.
  For `father`, `mother` and `spouse` the value is the number of another person on the same paper.
- A line that fits none of this is an error: the file, the line number and what is wrong, exit 1, nothing else printed on stdout.

## Order, and what a person is called

Mentions are ordered by record ID (plain byte order), then by number. Two mentions that I have joined are one person. A person can be
addressed by **any** of their mentions; the program answers with the first one in order. That is the person's ID.
The name shown is the spelling used by the most mentions; if two are used equally often, the one that comes first in order.
Wherever a line shows a person it shows `NAME (ID)`.

## people

`kinweave people FAMILY`, one line per person in order of ID, two spaces between the parts:

    PL-1891-214/1  Veerapen Ramsamy  (3 records)
    PL-1891-214/2  Marie Louise Appadoo  (1 record)

## person

`kinweave person FAMILY MENTION`: the person, the other spellings in order of first use, then every statement of every paper in
order, with its paper. Two papers that disagree are two lines. I never want one of them to disappear.

    Veerapen Ramsamy (PL-1866-031/1)
    also written: Virapin Ramsamy; Veerapen Ramasawmy
    born: 3 mar 1866  [PL-1866-031]
    father: Ramsamy (PL-1866-031/2)  [PL-1866-031]
    born: about 1864  [PL-1891-214]
    note: carried his violin to every wedding  [mireille-2]

Notes come last, in the order of the mentions they were written to.
