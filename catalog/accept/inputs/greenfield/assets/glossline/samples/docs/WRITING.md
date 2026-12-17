# Writing in the notebook

Each of these changes the files of the notebook and prints one line that says what happened. If something is wrong, nothing is changed, the message goes to the error stream, exit code 2.

| command | prints |
|---|---|
| `word LX PS GE [GB] [--date D]` | `entry 71: lova` |
| `set ID FIELD VALUE [--date D]` (lx, ps, ge, gb, nt) | `entry 17: ge is now road; 12 sentences` |
| `sentence TEXT TX MB FT` | `tavi.015: 6 pieces, 1 unknown` |
| `own REF N MEANING` | `tavi.003: piece 4 here: trail` |

* A new entry gets the next number after the highest one ever used. The date is today's unless `--date` says otherwise.
* A new sentence gets the next number of its text, three digits. Every piece is looked up in the dictionary by its spelling, hyphens included, capitals not minded. If several entries are spelled
  alike, the lowest number is taken and one more line is printed: `piece 4 nelori: 17 or 31, took 17`.
* A sentence whose words are not as many as its groups of pieces (docs/SHOW.md) is not taken.
* `set` counts the sentences in which the meaning line changed.
* `own` gives one piece of one sentence a meaning of its own, because sometimes nelori is a trail and not a path. It is kept in a field `\go` right after `\ge`: one item per piece, `.` where there is none:
  `\go . . . trail`. The sentence then shows that meaning, in `\ge` too, whatever the dictionary says.
