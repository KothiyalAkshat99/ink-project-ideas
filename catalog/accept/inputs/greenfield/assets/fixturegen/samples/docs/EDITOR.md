# The editor

    fg edit --season DIR --schedule FILE [--constraints FILE] [--script FILE] [--out FILE]

Without `--script` it is interactive: a `fg> ` prompt, one command per line, plus `check` (prints the check
line), `save FILE` and `quit`. With `--script FILE` it runs the file's commands without a prompt and prints
exactly one line per command (blank lines and `#` comments skipped), then writes `--out` (schedule version 2,
docs/SCHEDULE.md order) if given. The same commands and lines in both modes.

| command | effect | line |
|---|---|---|
| `move ID DATE START VENUE COURT` | puts the game there; status empty if DATE is its round's date, else MOVED | `ok move ID` |
| `swap ID1 ID2` | the two games exchange date, start, venue and court; statuses worked out again as for move | `ok swap ID1 ID2` |
| `postpone ID` | status POSTPONED, slot kept | `ok postpone ID` |
| `undo [N]` | takes back the last N accepted edits (default 1), newest first | `undone K` (K = how many it could) |
| `redo [N]` | puts back the last N undone edits | `redone K` |

- An edit is refused when the schedule after it has a hard row (code, fixture, team) of `fg check` (with
  `--constraints` if given) that it did not have before; the schedule is left as it was and the line is
  `refused move ID code=CODE` (or `refused swap ID1 ID2 code=CODE`) with the code of the first new row in
  report order. A postpone is never refused. A swap with a POSTPONED game is refused with `code=POSTPONED`.
- An unknown game: `error unknown fixture ID`; an unknown command: `error unknown command WORD`; nothing changes.
- Refused and error lines are not edits: undo skips them. An accepted edit after an undo throws away what
  could have been redone.
- Undo restores the games exactly as they were, status included: undoing all edits gives back the starting
  schedule byte for byte (as the tool writes it).
