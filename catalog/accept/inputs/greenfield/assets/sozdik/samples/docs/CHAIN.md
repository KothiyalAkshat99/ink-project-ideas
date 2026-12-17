# The word chain, as Begimai and I play it

You say a word, I say one that begins with the last letter of yours, you one that begins with the last letter of mine.

* Only plain roots from the dictionary, without endings, longer than one letter and without a hyphen.
* No word twice in a game, whoever said it.
* If no word of the dictionary begins with the last letter (ң, ь), take the nearest letter before it that can begin one.
* You begin, with any word.

`sozdik chain --seed N` plays it in the terminal; `--keys FILE` takes the lines of a file instead of the keyboard, for
trying things out. Everything said is printed, one line each:

    you: тоо
    me: от
    no: already said
    you win
    I win
    bye

`no:` says why a word does not count (not a word I know, already said, wrong letter); you may try again, but at the third
`no` of the game I win. I lose when I have no word left. A line with only `.` ends the game, and so does the end of the file.
The same seed and the same words give the same game.
