# Language tables

A table says how one language is contracted. `--table FILE` adds it for a run; the option may be given several times.

    # comments begin with # and a blank
    lang af
    letter ë ^e
    word die !
    part oe \
    start ge 7
    middle aa 1

| line | meaning |
|---|---|
| `lang XX` | the two letters used in `{XX: ...}` and `@lang XX` |
| `letter L CELLS` | how a letter is written that docs/SIGNS.md does not have, or has differently |
| `word W CELLS` | a word sign, used when the word stands alone (docs/SHORT.md) |
| `start`, `part`, `middle` | signs at the beginning of a word, anywhere, between two letters of it |

Everything else is as in docs/SHORT.md: start before part before middle, inside each in the order of the file; names are never contracted; what comes out
in lower signs only is spelled; a letter that stands alone gets `;` if this table uses that letter as a word sign. `tables/parts.txt` is only for
English, and so are the lower word signs. Without `--contracted` only the `letter` lines count.

The signs of English are a table like this one too, and belong in `tables/en.tbl`.
