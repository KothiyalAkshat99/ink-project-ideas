# Who did that

    byexample why RULE FILE --out why.csv

For every row a few lines, one for each step that wrote something:

    row,from,to,text,step,cell_from,cell_to
    14,1,3,Ana,1,14,16
    14,4,4," ",2,,
    14,5,14,Souza Lima,3,1,10

- `from` and `to`: the place in the new cell; `cell_from` and `cell_to`: the place in the old cell where it comes from. Counted in signs (docs/LETTERS.md), beginning with 1, both ends included. For `write` the last two are empty.
- `step`: the number in the order of the file, whatever number stands there.
- A rule with a part of a part: the place of what is taken in the end, in the old cell.
- A cell in which the rule does not fit has one line: `20,,,,3,,` with the first step that does not work.

With `--row 14` it prints on the terminal, for people:

    Souza Lima, Ana
    Ana Souza Lima
    ~~~             1 take word 1 from the end
       ~            2 write " "
        ~~~~~~~~~~  3 take piece 1 by ","
