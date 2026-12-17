# When a model is wrong

My students should not have to ask me. For every mistake three lines on stderr:

    dengue.gw:4:11: I do not know `fevr`, did you mean `fever`?
        rash ~ if fevr then flip(0.5) else flip(0.05)
                  ^^^^

File name as it was typed, line, column (counted in letters from 1, `ñ` is one letter), then whatever you want to say. Then the line from the file with four spaces in front, and `^` under exactly what is wrong.

- All mistakes of a file at once, from top to bottom, each once, also inside `for`. Nothing is worked out, exit code 2.
- No echo: a mistake must not cause others. If the line that defines a name cannot be read, the name still counts as known.
- A line that cannot be read counts as one mistake.

| mistake | what the `^` are under | what must be said |
|---|---|---|
| something that does not fit there | the first word, number or sign that does not fit; one `^` behind the last letter if the line just stops | |
| a bracket that is never closed | the opening bracket | |
| `0,12` | all of it | `0.12` |
| a name nobody defined | the name (without the `[...]`) | if a known name differs by one or two letters (one more, one less, another one): that name, the nearest; on a tie the one defined first |
| used above its definition | the name | the line number of the definition |
| defined twice | the second one | the line number of the first |
| a probability below 0 or above 1, if it is a plain number | the number, with its minus | |
| yes or no needed and it is something else; a number needed and it is something else | the whole expression that is of the wrong kind | |
| compared with something it can never be | the thing on the right | if the left one is a word: the words it can be |
| `roll(5..1)` | `5..1` | |
