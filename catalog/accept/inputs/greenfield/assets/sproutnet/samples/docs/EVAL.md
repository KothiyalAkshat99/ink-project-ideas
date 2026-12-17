# eval

    sproutnet eval MODEL --data FILE.csv

    right 188 of 200 (94.0%)
    koha heard as trishaw: 4
    kottoruwa heard as koha: 4
    trishaw heard as polkichcha: 1

First line always. Then one line per kind of mistake, the most common first, equal counts in byte order of the line. A
label in the file that the model does not know counts as a mistake and is shown the same way.
