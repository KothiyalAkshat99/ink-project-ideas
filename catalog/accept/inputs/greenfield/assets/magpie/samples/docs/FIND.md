# What a note looks like

A text file, UTF-8, in any folder below `notes/`:

    title: Մհերի հացը
    date: 1993-01-12
    source: Մհեր Գ.

    The first empty line ends the head. Everything after it is the text.

A head line may be missing. No title: the file name without `.txt`. No date: `0000-00-00`. Anything that does not end in `.txt` is not a note.

# Words

A word is a row of letters and digits, as long as it gets; everything else separates. Except the Armenian signs `՛` `՜` `՞`: we write them inside the word (ինչո՞ւ), so they are simply left out. Large and
small letters are the same.

# Finding

    magpie index notes --store store
    magpie find --store store "Մհեր հացը"

- `index` reads the notes and writes everything it needs into the folder `store`. The notes themselves are never changed. `find` does not read the notes again.
- `find` takes one argument with one or more words. A note is found if it has all of them, in title or text.
- A word of four letters or digits or more also finds longer words that begin with it: `Սևան` finds `Սևանից`. We have endings, Russians have endings.
- Points: every place where one of the words is found counts 1, in the title 5. A place that is found by two of my words counts for both.
- Order: more points first; then the newer date; then the path, byte by byte.

Printed, two spaces between:

    14  1993-01-12  1993/mher-hats.txt  Մհերի հացը
    1 of 1 notes

The path is the one inside `notes`. Ten notes at most, `--limit N` for another number. The last line: how many are shown and how many were found, also when it is `0 of 0 notes`.
