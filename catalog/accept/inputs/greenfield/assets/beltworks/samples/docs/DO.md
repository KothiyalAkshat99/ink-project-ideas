# Doing things

With keys: arrows, a letter for each thing, space for waiting; choose them so that an eight-year-old finds them. And everything she can do with keys can stand in a file, one thing per line. That is for me: I test what I build.

    go 5 3            the cursor; at the beginning it is at 0 0
    put belt right    build at the cursor
    take              take it away again
    turn              a quarter to the right
    wait 100          ticks. Only this lets time pass.
    # a comment

`beltworks play GARDEN --do FILE --save FILE --screen FILE`. Nothing stops at something that does not work, a child just goes on; it says so on stdout and does the next line:

    line 4: no, there is something

the reasons: `that is outside`, `there is a stone`, `there is something`, `nothing grows there` (a picker on grass), in this order; `there is nothing` for take and turn; and `line 7: what is foo 3` for a line that means nothing (as it is written, without comment).

`take`: what was in it is not lost, it goes into Seo-ah's bag: what it carried, held and what was waiting, and the fruits of a work that had begun (the work is lost). What the rabbit ate comes back too, he is polite. In the save: `bag flour=3 rice=1`, by name, after the `left` lines.

## The screen

Every tile two signs, blanks at line ends cut off: ` .` grass, `##` stone, a field its letter (` r`), or ` _` when it is empty. A thing: `>` `<` `^` `v` a belt, `P` picker, `M` mill, `O` pot, `S` steamer, `T` table, `H` house; behind it the letter of what it carries or holds: `r` `b` `s` `e` as on the map, `f` flour, `p` paste, `t` tteok, `*` strawberry-tteok. A machine that holds nothing shows `:` while it works. Otherwise a blank.

Below the map two lines:

    tick 373 | eaten: flour 51, tteok 2
    9 2 mill right work=4 in=rice:2

what all houses together got, by name (`eaten: nothing`), and the tile with the cursor: a thing as in the save, a field with what is left (`3 1 rice 300`), or `4 4 grass`, `8 0 stone`.
