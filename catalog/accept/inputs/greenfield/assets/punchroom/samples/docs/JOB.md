# The job

Month end. Six machines, four women, trays on wheels. A job is a file:

    sales = deck sales.deck
    returns = deck returns.deck
    sort sales 21-23
    sort returns 21-23 letters
    month = merge sales returns 21-23
    tab month totals.board -> month.txt
    keep month -> month.deck

* `NAME = deck FILE`: a tray. Files are looked for next to the job.
* `sort NAME FIELD`: on a sorter. The tray is in another order afterwards. The old order is GONE, that's cardboard.
* `copy = copy NAME`: on the reproducer, a second deck with the same holes.
* `NAME = merge A B FIELD`: on the collator. A and B don't exist any more.
* `tab NAME BOARD -> FILE`: on a tabulator. The tray stays as it is.
* `keep NAME -> FILE`: carry it back to the cabinet, no machine. It's still there.

What comes out is what would come out if one woman did one line after the other. But we don't work like that.

## punchroom run J.job --shop "sorter 2, collator 1, tabulator 2, reproducer 1" --seed 5 --out DIR

Whoever has a machine free and the cards in hand begins. The seed decides how quick everybody is and who goes first if two could, and nothing else! DIR gets the files, and `log.txt`:

    0 sorter 1 begins line 3
    0 sorter 2 begins line 4
    7 sorter 1 ends line 3
    7 carry line 7

Minutes, whole, never going down; a machine with its number. `keep` is one line, `carry line N`, and takes no time.

* A machine does one thing at a time. A tray is at ONE machine at a time, also for two `tab`.
* A machine doesn't stand there if there's a line it could do.
* A sort takes as many minutes as `sort` says (docs/SORTER.md), merge, copy and tab one for each 100 cards, rounded up. Each time plus 0 to 3, by the seed.
* A shop without a machine that the job needs: `there is no collator`, exit code 1, nothing written.
* Names that don't exist, or that were merged away: `FILE:LINE: what`, before anything begins. So is a name that's given twice, and a board that isn't good.

## Jams

`--jam 10`: ten of a hundred times a machine jams. Then the log has `9 sorter 1 jams line 3`, the bent cards are punched again, the tray is put back as it was before this line, and somebody begins the line again, on any machine that's free. Ends as if nothing had been. Never more than three times for one line.
