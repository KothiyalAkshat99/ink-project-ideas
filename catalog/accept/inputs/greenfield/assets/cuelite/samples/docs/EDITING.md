# The edit console

Jonas, June 2026 (notes/night-edit.txt). Designers change cues on site, late, tired. Every change must be
undoable, as far back as the session goes.

```
cuelite edit SHOW                   commands from the keyboard
cuelite edit SHOW --script FILE     the same commands from a file, for testing
```

One command per line; one answer per line on stdout: `ok`, or `error: WHAT` (a refused command changes nothing and
is not an undo step). Comments with `#`.

| Command | Does |
|---|---|
| `SET CUE TARGET CHANNEL LEVEL` | set the level in the cue's entry for that target (fixture or @group); a target with no entry in the cue gets a new entry at the end; the pairs stay in channel order |
| `CLEAR CUE TARGET CHANNEL` | remove that channel from the target's entry (the first one that has it); an entry left with no channels goes |
| `FADE CUE SECONDS` | set the fade time |
| `LABEL CUE "text"` | set the label |
| `COPY CUE NEW` | copy the cue (entries and effects) to a new number; refused if NEW exists |
| `DELETE CUE` | delete the cue |
| `UNDO` | undo the last change that is not undone yet; `error: nothing to undo` when there is none |
| `REDO` | redo the last undone change; any new change clears what could be redone; `error: nothing to redo` |
| `SAVE` | write the show to its file, in canonical form (SHOW.md), in the show's own format version |

- Undo goes back through the whole session (at least 2,000 steps), across SAVEs.
- Undoing everything and saving gives back the file byte for byte, if it was canonical to begin with.
- A cue number that does not exist, a target or channel that does not exist, or a level out of range is an error.
