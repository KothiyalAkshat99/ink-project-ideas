# A conversation

    guesswork talk MODEL.gw [--script FILE]

reads one command per line from the keyboard, or from the file, and answers. The `ask` lines of the model are the questions; its `observe` lines count as already said.

    seen fever
    1: fever
    ask dengue
      yes 0.380282
      no 0.619718

| command | what it does |
|---|---|
| `seen EXPRESSION` | one more observation; prints its number and the text, then all answers as in `run` (without `seen ...` at the end) |
| `forget N` | takes observation N back, numbers of the others stay; prints `forgot N: fever`, then the answers |
| `list` | what has been said, one per line as `1: fever` |
| `quit` | ends; so does the end of the file |

With `--script` every command is printed before its answer, exactly as it stands in the file. On the keyboard it stands there anyway.

A command that makes no sense gets one line that begins with `? ` and changes nothing. So does something that cannot be true together with what was said before: then the line is `? that cannot be, after 1, 3`, with the numbers that are to blame: go through what was
said from the first to the last and leave out each one that is not needed for the contradiction. Numbers are not used twice.
