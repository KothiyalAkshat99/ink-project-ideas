# One story

At the hut three phones showed three different evenings. Clocks are wrong, sticks arrive late, somebody's phone was off for two days. Rule: **phones that have the same messages show the same thing.** And an answer never stands above what it answers.

`after` in a message: the ids of the newest messages this phone had in that conversation (open, or that epoch's group) when it was written: all that no other message it has names in its `after`; if that is more than 20, the last 20 in the order of `read`. Key letters do not count. What nobody is shown (`seen`) counts.

Order of `read`: a message can be shown when all messages its `after` names are shown. Of all that can be shown, the one with the earliest time comes next; same time: by name, then by `c`, then by id. An `after` this phone does not have: do not wait for it, but mark the line: ` (something before this is missing)`.
Messages without `after` (from before today) wait for nothing.

The order goes over the whole group, over all its epochs: a message waits also for everything the key letter of its epoch names in its `after`. (If that is not here: no mark.)

## fix

`hushmesh fix naseem/ --to rescue "road open" --at T`: corrects my own latest message there (not a help call): kind `fix`, `q` its id. `read` shows the new text in the place of the old one with ` (fixed)`. Several fixes of one message: the last in order counts. A fix of somebody else's message: not shown, nothing changes.

## Who goes?

`hushmesh need naseem/ --to rescue "rope to the east gully" --at T` and `hushmesh go zarmina/ --to rescue 1 --at T`: number 1 of her list. A number that is not there: exit 1. `hushmesh needs HOME --to rescue`:

    1  rope to the east gully  zarmina goes
    2  tea  nobody yet

Needs in the order of the story. Kinds `need` and `go` (`q`: the need). Two people say go before they know of each other: the first in order goes, the line ends ` (gul too)`. `read` shows `naseem: needs rope to the east gully` and `zarmina: goes for rope to the east gully`.
