# The rule file

One statement per line. `#` starts a comment, outside quotes. Empty lines are fine. A name must be defined on a line above
the place that uses it. `rules/nouns.rules` is the example: it says what docs/ENDINGS.md says.

| statement | meaning |
|---|---|
| `letters NAME = а о {other} ...` | a set of letters; NAME in small latin letters; `{other}` puts in a set from above |
| `form X by vowel : а у -> а \| о -> о` | X (one capital latin letter) is decided by the nearest vowel before it, however far |
| `form X by letter : {vowel} р -> л \| т -> т` | the same, decided by the letter just before it |
| `soften п -> б before {vowel}` | the last letter of what stands before an ending, when the ending begins with one of these |
| `write й у -> ю` | two letters that meet at a seam are written as one |
| `slot NAME : none \| TAG "ending" \| TAG "ending" after TAG TAG` | a place in the train; NAME and TAG in capital latin letters and digits |
| `order NAME NAME ...` | the slots from left to right |

"Vowel" for `by vowel` means the set called `vowel`. `none` means the slot may stay empty; without it the slot must be
filled. In an ending a capital latin letter is a form, a letter in brackets is written only where it keeps two vowels or two
consonants apart. When a tag appears twice in a slot, the one with `after` is used if the last ending before it carries one of
those tags, the plain one otherwise. A form that has no case for what stands before it makes no word at all.
Softening and writing together happen where a root or an ending meets the next ending. A root marked `!` never softens.

## Mistakes

A rule file with a mistake is not used at all: exit code 2 and every mistake, in the order of the file, as

    rules/nouns.rules:14:23: what is wrong

Line and column count from 1; a column is one character. One line of the file gives at most one mistake, the first one from
the left; then reading goes on with the next line. A name whose own line has a mistake still counts as defined, so one
slip does not bring ten more. Where the column points:

| mistake | column of |
|---|---|
| the line starts with a word that is no statement | that word |
| a name that is defined already | the name |
| `{name}` that is not defined above | the `{` |
| the same letter decided twice in one form | the second one (for a letter that comes out of `{name}`, the `{`) |
| an ending whose quote is never closed | the opening quote |
| a capital latin letter in an ending that no form above defines | that letter |
| the same tag twice in a slot, both without `after` | the second tag |
| `after` with a tag that no slot above has | that tag |
| `order` with a slot that does not exist | that slot's name |
| anything else that does not belong there | the first thing that does not fit |
| something missing at the end of the line | one past the last character of the statement |
