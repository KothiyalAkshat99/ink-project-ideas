# Undo

Every second sentence at our table: "Appa, I didn't mean that."

`undo` takes back the last thing she **built**: put, take, turn, stamp (all of it at once). `redo` does it again. After something new there is nothing to redo. `there is nothing to undo`, `there is nothing to redo`.

Time is not taken back. If she puts a box, waits a minute and says undo, the box goes and the minute stays. And **nothing may be lost and nothing may double**, `count` has to be right after every step. She has already found out in another game that one can make 500 cakes out of 250 with undo. So:

- undo of put (and redo of take): the thing goes, what is in it goes into the bag, as with `take`.
- undo of take (and redo of put): the thing comes back exactly as it was when it went, also a begun work and what it knew (`next=`, names). What was in it comes out of the bag. If the bag does not have **all** of it any more, it comes back empty, as new, only with its name.
- undo of turn: only the direction, and whose turn it is at a sharer stays; what is in it stays.
- several things of one stamp go and come back in the order of the stamp.

`wait`, `go`, `pet` and `copy` are not building and are not undone.

## Tomorrow

What she built yesterday she wants to undo today: undo and redo go on after saving and loading. How that stands in the save is your thing (lines below everything else).

## Names and marks

`name Momo` at a thing gives it a name (one word; `name=Momo` behind everything else in the save). A name is building too, undo gives back the old one.

`mark breakfast` remembers how it was. `back breakfast` undoes everything that was built since then, one by one, and the mark is still there. `there is no such mark`. With two marks of one name the last one counts. The mark itself is one step for undo and redo, in which nothing happens.
