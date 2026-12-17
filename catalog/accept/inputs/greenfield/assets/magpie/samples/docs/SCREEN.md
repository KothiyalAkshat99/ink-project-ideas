# Leafing through

    magpie browse --store store [--keys FILE --dump FILE]

Live in the terminal; with the two options it reads one key per line from the first file and writes the screen into the second, once at the beginning and once after every key, each followed by a line of 78 `=`.

The screen has 20 lines, at most 78 letters in each, spaces at the end of a line removed:

    > ереван хлеб                                        3 notes
    
      1993-01-12  Մհերի հացը
    * 1993-02-03  Хлеб по карточкам
      2004-06-02  What a loaf costs
    
    from: Нина Аркадьевна   1993/khleb.txt
    Four lines of the text around the first place, broken at
    78 letters ...

- Line 1: `> ` and what is typed so far. When it is empty: `> ` without anything, and all notes, newest first. The number of notes stands after the text, two spaces between.
- Line 2 empty. Lines 3 to 12: ten notes of the list in the order of `find`, `* ` before the chosen one, `  ` before the others; date, two spaces, title, cut at 78 letters. Line 13 empty.
- Line 14: `from: SOURCE  PATH` of the chosen one (no source: `from: -`). Lines 15 to 20: the text, all white space made into single spaces, beginning at the first word that was found in it (in the text, not
  the title; if there is none at the beginning), broken before the word that would go beyond 78 letters.
- If nothing is found lines 3 to 20 are empty.

Keys: `type TEXT` puts TEXT at the end of what is typed (a real keyboard types it letter by letter), `rub` takes away the last letter, `clear` all of them, `down` and `up` move the choice (it stops at both ends; the list moves on by
one when the choice would leave it), `enter` shows the whole note instead of lines 2 to 20, from its first line, long lines broken as above, `down` and `up` move by one line, `back` returns to the list as it was; `quit` ends. Typing begins at the
first note again. A key that does nothing still makes a screen.

After `enter` line 1 is `PATH  N lines`, N after the breaking, an empty line counts as one.
