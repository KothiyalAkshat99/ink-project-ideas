# What did they mean?

`sozdik suggest WORD ...` prints one line per word, at most five suggestions:

    тоолрдо: тоолордо боордо оордо тоодо

Suggestions are words with endings, not only roots. One slip is: a letter missing, a letter too many, a wrong letter, or two
neighbouring letters swapped. Only words at most two slips away are suggested (a letter that was swapped is not changed
a second time). Order: fewer slips first, then fewer endings, then alphabetical order as in docs/ENDINGS.md. The same
word is given once. Nothing near enough: `-`.

## What it may cost

`--stats` prints one more line for each word, on the error stream:

    stats: compared=1138

That is the number of dictionary and ending letters that were laid against the typed word: one letter of a root or of an
ending, compared with the whole typed word, counts one. When ten roots begin with the same three letters and those three are
laid down once, they count three and not thirty.
