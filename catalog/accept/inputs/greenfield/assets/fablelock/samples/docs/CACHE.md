# Only what I touched

`prove FOLDER --cache DIR --stats` keeps in DIR what it knows about every chapter. The output is always the same as without `--cache`. On stderr, names in the order
of the book, `-` for none:

    stats: proved=souk,roof kept=arrival,quay

A chapter is proved again only if its rules have changed or its ways to begin have changed. Not rules: what a text, a `says`, a title or the name of a place,
thing, person or ending says; comments; empty lines and spaces. The words of a `do` are a command, so they are rules.

So: I fix a comma in the souk, nothing is proved. I change a condition in the souk: the souk is proved, and the roof only if the souk can now
hand over something else than before. I undo it again: nothing, he has seen that one.
