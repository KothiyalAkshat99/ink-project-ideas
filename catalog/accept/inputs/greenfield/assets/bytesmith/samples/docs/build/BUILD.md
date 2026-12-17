# Building

A game has sixty files. `game.proj`:

    # comment
    out game.m8b
    source src/main.s
    source src/room01.s

`bytesmith build game.proj` (from anywhere; the paths in it are seen from the file game.proj) assembles what is needed, links in this order and writes `out`.

- **The same bytes as from nothing.** Whatever was built before: the file is the one that a fresh copy of the folder would give, always. If not, I will switch the whole thing off and never use it again.
- What has not changed is not assembled again. Changed means: another content, of the source or of anything it includes. Not the date: I copy with old tools, and my dates are often wrong in both directions.
- What you remember is in a folder `.smith` beside game.proj. If it is gone or damaged, or from somewhere else: assemble again, no mistake.
- If there is a mistake in a source: exit 2, and `out` stays as it was.
- Only those pieces of `out` that have other bytes are written. The main part is a piece, each bank is one. (If the main part gets longer or shorter, what is behind it moves, and then all are written.)
- With `--stats` the last line is `assembled 1 of 60, pieces written 1 of 9`.
