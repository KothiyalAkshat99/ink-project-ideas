# One word or two?

## Split

`split ID GE [--gb GB] [--ps PS] --take REF:N,REF:N... [--date D]` makes a second entry with the same spelling out of one. The new entry gets the next number, the part of speech and the Bislama of the old one unless
they are given, the new meaning, no note. The places named (sentence and piece, counted from 1) now belong to the new entry. Every place must be a use of ID, otherwise nothing happens.

Both entries get the date.

    split 17: entry 72 nelori (custom way), 3 places

## Merge

`merge ID --into ID2 [--date D]` is the other way: all uses of ID go to ID2, the entry ID disappears, and ID2 remembers it: a field `\mg 31` (several numbers with blanks, ascending) after `\nt`.
Whatever ID remembered goes along. Nothing else of ID2 changes, except the date. If ID had a note and ID2 has none, the note moves; if both have one, they are joined with `; `, that of ID2 first.

    merge 31: into 17 nelori, 9 places

A number that was merged away still works in every command: 31 means 17 now.

## Undo

`undo` takes back the last change to the notebook, whatever command made it, and prints `undone: ` and the line that command had printed first. Again, the one before. `redo` does it again and prints `redone: ...`. After a new change there is nothing
to redo. `undo` with nothing to undo: exit code 2. After `undo` all files are byte for byte what they were before the command. What is needed for this is kept in the notebook folder in `history/`, which may look
as you like; `notebook.txt`, `dictionary.txt` and `texts/` never mention it.
