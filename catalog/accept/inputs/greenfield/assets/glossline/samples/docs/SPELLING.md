# The alphabet, as of this year

The language committee met in August, and will meet again. So the alphabet is a file in the notebook, `alphabet.txt`, one letter per line in its order, and behind it, with blanks between, how it has also been written:

    a
    e
    i
    k
    m
    m̃ mw
    n
    n̄ ng ŋ

A word is read from left to right, the longest letter or other spelling that fits first. `ng` is n̄ even where somebody meant n and g; where it really is two letters there is a line at the end of the file, `= tangoa t a n g o a`: this word, alone or as a whole piece, and however its letters are written, has these letters.

* **Same word.** Wherever a command takes a word (`uses`, `show` does not), it finds entries whose letters are the same, however they are written: ngoro, n̄oro, N̄ORO, and whether the mark comes as a character of its own or not. A sentence's pieces are looked up in the same way.
* **Order.** The booklet and every list of words go by the alphabet, letter by letter; a shorter word comes before a longer one that begins like it; signs that are no letters (hyphens, marks nobody wrote down) are not minded. A character that is in no line comes after all letters, by its code.
  If all is equal, by number.
* The Bislama side of the booklet is Bislama and keeps its old order.
* Without `alphabet.txt` everything is as before.

## Writing the new way

`respell` writes every `\lx`, `\tx` and `\mb` with the letters of the first column. Capitals stay capitals: Ngoro becomes N̄oro, NGORO N̄ORO. Where a letter of the first column
has two characters, the second one is a capital only if the whole word is written in capitals. Everything that is no letter of the file stays as it is. In `\tx` a letter never reaches over the border between two pieces: `an- goro` is `angoro`,
and the n and the g stay what they are. Titles, meanings, notes and translations are not touched. It prints
`respelled: 14 entries, 33 sentences`. Doing it again changes nothing.
