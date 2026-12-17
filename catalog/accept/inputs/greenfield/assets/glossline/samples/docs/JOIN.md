# Two notebooks, two islands

`glossline -n MINE join --base BASE --other THEIRS --out NEW` makes one notebook out of two that both began as BASE. Nothing but NEW is written. It must not matter who is MINE and who is THEIRS: NEW is the same, byte for byte, apart from the name in `\nb`, which is MINE's.

**Entries that were in BASE.** Field by field: changed on one side only, or the same way on both: that is the value. Changed differently: both values, in the order of their character codes, with ` // ` between, and the name of the field in a field `\cf` at the
end of the record (several with blanks, in the order the fields have in an entry). `\dt` is never a conflict: the later one.
An entry that one side has merged away is merged away, and whatever the other side did to its fields is lost, except for one thing: all uses on both sides go to where it went. If both merged it into different ones, the lower number (of the new notebook) gets it; if that one was merged away on the other side, follow on; if this goes round in a circle, the lowest number
of the circle stays. `\mg` of an entry: all numbers of BASE that ended up there.

**New entries** of both sides are put in a row by date, then spelling, part of speech, meaning, Bislama, note (character codes), then number, and get the numbers after the highest number BASE ever used. Two new entries that are equal in spelling, part of speech and meaning
are one; the later date stays, where only one of them has Bislama or a note that one is taken, and if both have and they differ it is a conflict like above. The uses follow. Numbers that were given and merged away since BASE are forgotten.

**Sentences in BASE.** Field by field in the same way, with `\mb`, `\li` and `\go` together as one thing; if that is changed differently, the side whose line of pieces and numbers (after renumbering) comes first in character codes is taken, and `mb` stands in `\cf`.
Its conflict line shows both: `conflict: yams.004 mb: e- sua (1 9) // esua (0)`.
**New sentences** with a name that only one side has are taken. The same name on both sides: equal is equal; different ones are both kept, the one whose `\tx` comes first gets an `a` behind the name, the other a `b`. Sentences stand by number, then by that letter. **Texts** that are in only one notebook are taken; the first record
of a text is compared like an entry. A text's conflicts are printed before those of its sentences, with the name of the text. Recordings are copied too. Nothing is ever deleted except by merging.

`\ge` is worked out anew everywhere.

Printed, in the order of entries, then sentences:

    conflict: entry 17 ge: path // road
    conflict: yams.004 ft: He sleeps. // The old man sleeps.
    new: 5 entries, 7 sentences
    2 conflicts

The words never change with the number: 1 conflicts.
`set ID FIELD VALUE` on a field that stands in `\cf` settles it and takes it out of `\cf`.
