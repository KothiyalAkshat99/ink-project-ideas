# Checking a text

`sozdik check FILE` prints every word that has no reading, one per line, in the order of the text:

    12:7: кушдар
    340 words, 1 unknown

Line and column count from 1. A column is one character of the file, not one byte. The last line is always there.

* A word is a run of letters. A hyphen between two letters belongs to the word (`той-тойдо`); if the whole has no
  reading, it is fine when each part has one. Digits, quotes and everything else stand between words.
* Capital letters do not matter for knowing a word, and the word is printed as it stands in the text.

## My own words

`--words FILE` adds roots of my own for this run: one per line, anything after a tab is a note, lines with `#` are
comments, `!` as in the dictionary. They take endings like any other root.

## Loose reading

Half of the country types on Russian keyboards, where ө, ү and ң do not exist: озгочо for өзгөчө.
`check --loose` lets a word through when it would be right with some of its о, у, н changed to ө, ү, ң (and the other way
round). Without `--loose` nothing changes.

In a word list a line that starts with `~` is loose always, with or without the option: `~озгочо` lets through өзгөчө,
озгочо, озгочого, however it was typed.
