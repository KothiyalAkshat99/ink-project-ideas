# `near` goes

- A file with `near` is refused: `lesson.ruler:9: near is gone, use left or right (rulerproof upgrade lesson.ruler)`, for a line and a circle `use first or second`. Exit code 2.
- `rulerproof upgrade FILE` writes each `near P` as the word that gives the same point where the free points stand in the file now, over the old file. Everything else in it stays as it is, comments, spaces, empty lines. It prints `line 9: near A -> left` for each, or `nothing to do`.
- In a tool `near` can mean different things for different uses. If all uses in the file agree, it is replaced as above. If not, or if the tool is never used in this file, the line stays, it prints `line 12: near K depends on the use`, and the exit code is 1.
