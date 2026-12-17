# What `check` says

    $ fablelock check karim.fab
    karim.fab:7:13: unknown-name cofe
    karim.fab:12:1: unknown-word plase

`FILE:LINE:COLUMN: CODE`, and after that whatever helps. All mistakes of the file, not only the first, from the top; one per line of the story, the one
furthest left. Exit 1. A good story: `fine`, exit 0.

Lines and columns count from 1. A column is one character, the way I count when I put the cursor there: é is one, a letter of Arabic is one,
an emoji is one, a tab is one. A byte order mark at the start of a file is nothing. Lines may end the Windows way.

## The shape of a line

    title TEXT                          start PLACE
    place NAME TEXT                     thing NAME TEXT in PLACE | nowhere | held
    person NAME TEXT in PLACE | nowhere fact NAME [true]
    do TEXT [at PLACE]                  ending good|bad NAME TEXT [at PLACE]
      under a place:   text [when CONDITIONS] TEXT      exit NAME PLACE [needs CONDITIONS]
      under a do:      needs CONDITIONS   takes THING-OR-PERSON   gives THING   puts THING-OR-PERSON in PLACE
                       sets FACT   clears FACT   goes PLACE   says TEXT
      under an ending: needs CONDITIONS   text [when CONDITIONS] TEXT

Conditions: `[not] have THING`, `[not] see THING-OR-PERSON`, `[not] is FACT`, commas between them.

## The codes, and where they point

| code | when | column of |
|---|---|---|
| `unknown-word` | the first word of a line is none of the words above | the word |
| `not-here` | a line for "under" that is not under anything, or under the wrong thing (an `exit` in a `do`, an `exit` at the left edge) | the word |
| `bad-indent` | a line starts with one space or a tab | 1 |
| `expected` | something else has to stand here: a text and there is a word, `in` and there is something else, a condition that starts with none of its words; after the conditions of a `text when`, anything but a comma or the text | what stands there |
| `missing` | the line ends and something is still to come | one after the last character that is not a space (a comment does not count as part of the line) |
| `too-much` | the line is complete and there is more | the first thing too much |
| `bad-name` | where a name has to be there is a word that is no name (`Café`, `2nd`) | the word |
| `twice` | a place, thing, person or fact with a name that one of them already has; an ending with the name of another ending; a second `title` or `start` | the second name, or the second `title`/`start` |
| `unknown-name` | nothing has this name | the name |
| `wrong-kind` | it is there but is something else (`have samira`, `goes lamp`) | the name |
| `open-text` | a `"` that is not closed on its line | the `"` |
| `no-title`, `no-start` | the file has none | 1:1, `no-title` first |

One mistake should be one line. A `place` whose text is missing is still a place, so nobody complains about the exits that lead there; what is under a line whose
first word is unknown is not looked at.
