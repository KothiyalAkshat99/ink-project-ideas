# Embossing again

A page takes the Romeo forty seconds and the neighbours hear every one of them. With `--work DIR` dotwise remembers the last time:

    $ dotwise emboss rules.txt --out rules.brf --contents --work .work/rules
    emboss again: 1, 4-6, 11
    take away: 14-15

`emboss again` names the pages that differ from the last time, or are new: numbers and ranges, separated by a comma and a blank; `nothing` when
all are the same; every page the first time. `take away` appears only when there are fewer pages than before, and names those that are no longer needed.

The file is the same, byte for byte, as one made without `--work`.

`--stats` prints `stats: blocks=N` on the error stream: how many paragraphs, headings and list items were turned into cells and divided into lines in this
run. One that has not changed and says the same page numbers as before is not turned again.
