# Undo

Mine. Not Calum's. I hit undo after `join` and forty lines of his were gone; he did not say anything for a whole day.

`cowright undo eilidh/`: takes back the last thing **I** did that is not taken back yet, whatever came from others meanwhile. Again: the one before. It is a new thing done (with `"undoes": id`), it goes to the others like everything.

- my `add`: the line is cut, but only my version of it. Has somebody written something else there since: theirs stays.
- my `change` (also `choose`): what it was over comes back, all versions of it, each with a `change` of its own: the first with `over` my version, the others with `over` empty, in their order. Only if my version still stands. If not: nothing happens.
- my `cut`: what it was over comes back in the same way, all with `over` empty. Only if the line is still cut.
- my `move`: back to the place it had, so `"after":` the old place. Only if it still stands where I put it.
- a `suggest`, a `decline`, a `rename`: comes with the sessions in which they come.
- a scene that was moved with one command, a file that was read: one thing for undo. Such things have `"with":` the id of the first of them, from now on (the first has it too). Undone from the last to the first.

`undo` says what: `undone: change of line 13` (or `add`, `move`; the number it has before the undo), `undone: cut of "CALUM: No."` (the words of the first version that comes back), `undone: 14 things` for several. Nothing happened: `undone: change of "MOIRA: Then we swim.", but calum has written something else since` (or `add`; the words I had written), `..., but calum has cut it since` if nothing stands there (the cut with the highest count), `undone: cut of "CALUM: No.", but it is back already`, `undone: move of line 13, but calum has moved it since`. It counts as undone all the same. If a line that was moved is not in the play: its words in place of the number, the first version it had last. Nothing left: `nothing to undo`, exit 1.
Locks are not undone.

How it is written down: the things that undo have `"undoes"`: the id of what they take back; several for one: each, and `"with"`. If nothing happens: `"do":"nothing","undoes":...`. What brings a version, a place (later a name) back has `"again"`: the id of that version or place, the oldest one of such a chain. "My version still stands" means: it, or one that brought it back. (So undo, undo works on two changes of one line.)

## redo

`cowright redo eilidh/`: takes back my last undo, if I have done nothing but undo and redo since (exit 1: `nothing to redo`). By the same rules: an undo is a thing done too. Says `redone`.
