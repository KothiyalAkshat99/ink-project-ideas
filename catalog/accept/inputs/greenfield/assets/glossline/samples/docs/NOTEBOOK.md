# The notebook

A notebook is a folder. Everything in it is plain text, UTF-8, because the last program I trusted with my data wanted a licence.

    notebook.txt          \nb the notebook's name, \v the version (1)
    dictionary.txt        the entries, by number
    texts/tavi.txt        one file per text: first a record about the text, then its sentences
    recordings/tavi.wav

A record is a few lines, each a backslash, a marker, one blank, a value. One empty line between records, a line end after the last line.
Fields stand in the order shown here. A field without a value is left out.

## An entry

    \id 17
    \lx nelori
    \ps n
    \ge path
    \gb rod
    \nt only for one that people use every day
    \dt 2023-05-02

Number, word, part of speech, meaning in English and in Bislama, note, date of the last change. Prefixes are written with a hyphen behind them (`e-`), suffixes with
one in front (`-ku`). Two words may be spelled alike; their numbers tell them apart. A number is never used again.

## A text

    \t Tavi goes fishing
    \by Tavi Malas, Lorevu
    \rec tavi.wav

    \ref tavi.003
    \tx Mataruvi epuma nelori.
    \mb mataruvi e- puma nelori
    \li 4 1 22 17
    \ge person 3SG- come path
    \ft The person comes along the path.
    \au 12.40 15.10

Name of the sentence, the sentence as it is written, its pieces, the number of the entry for every piece, the meaning of every piece, a free translation, where it is in the recording
(seconds). `\mb`, `\li` and `\ge` have the same number of items, separated by single blanks. A piece that is in no entry has number 0 and the meaning `?`. Blanks inside a meaning are written as a
point in the `\ge` line: "go up" is `go.up`. Hyphens of the piece are copied to its meaning.

`\ge` is worked out from the dictionary. Whenever an entry changes, the sentences that use it follow.
