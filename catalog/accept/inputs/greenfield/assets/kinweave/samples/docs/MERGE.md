# Two families, one book

`kinweave merge OURS THEIRS OUT` makes a new folder. Ours and theirs are only read. Papers and decisions of both are kept, all of them.

**Papers.** Same ID and the same content (empty lines and `#` lines aside): one paper. Same ID, different content: both readings are kept, as `ID~owner` each (`PL-1936-118~dominique`), and every decision that named the
paper follows its own owner's reading. Two readings are still one paper: for belief they go back to the same original and count once, at the lowest ID.

**Decisions.** Both lists, numbers unchanged, sorted by owner, then number. `family.txt` keeps our owner. A cousin may also have written
`dominique-3 | differ | A | B | WHY`: these are two people.

**Whose view.** Nobody is overruled. A folder can be read as one person sees it: every command takes `--view NAME`, and without it the owner of the folder is asked. A view takes that person's
decisions first, in their order, then the others', owner by owner in alphabetical order, each in their order. A decision that cannot stand with those already taken is **set aside**:

- a `same` that would join, however far round, two mentions held apart by a `differ`, or two mentions of one record
- a `differ` about two mentions that are already one person

So it does not matter which folder was ours in the merge: the same view gives the same family.

`merge` prints `records: 41 (12 in both)`, where the 12 are the same in both folders, then one line `two readings: PL-1936-118` for each of the others they share, in order. If OUT is already
there it stops and touches nothing.
