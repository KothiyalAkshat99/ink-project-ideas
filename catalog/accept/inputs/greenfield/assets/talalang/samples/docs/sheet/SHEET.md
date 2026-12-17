# The sheet

A dancer reads bols, not files. `tala sheet FILE --layer theka --cycles 2` prints text:

    teental 16 matras, 96 a minute, play

    cycles 1-2
    X	dha dhin dhin dha
    2	dha dhin dhin dha
    0	dha tin tin na
    3	na dhin dhin dha

- First line: name of the taal, number of matras, the tempo at the start, the layer (the first one in the file if I do not say which).
- Then an empty line and a block for each cycle. Cycles that follow each other and look the same are one block, `cycles 1-2`. A single one
  is `cycle 3`.
- One line for each vibhag: its mark, a tab, its matras with a blank between them.
- A matra with one stroke on its beginning is that bol; an empty one is `-`. A matra with more is cut into the fewest equal parts that
  hold every stroke, joined with dots: `dha.ge`, `ti.ra.ki.ta`, `dha.-.ti`.
- `--from-cycle` as everywhere.
- Accents are not shown.

`--names docs/sheet/bangla.txt` writes the bols in the script of that table (bol, tab, how it is written). A bol that is not in the
table stays as it is.
