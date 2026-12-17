# Another shop

Dale runs a smaller museum, in Kettering. He has a smaller tabulator: 88 printing wheels, counters with six wheels, and only four of those; no `cr`, his prints a `-` there. And his sorter does 450 a minute. These numbers are written all over my program. 80, 120, 8, 10, 650, I found them in eleven places.

So: what a machine IS, in one place, and a file for another shop. `--shop FILE` with `sort`, `tab`, `board`, `desk`. (For `run` the list stays, and `--machines FILE` is this file.)

    # Dale
    sorter speed 450
    sorter gather 2
    tabulator print 88
    tabulator counters 4
    tabulator wheels 6
    tabulator selectors 2
    tabulator positions 5
    tabulator minus -
    other speed 80

* `gather`: minutes for picking up after each pass. `selectors`, `positions`: how many, and how many places each has. `minus`: what `cr N.1` and on give, one hub for each character. `other speed`: cards a minute for merge, copy and tab in a job.
* What isn't said is as with me: 650, 1, 120, 10, 8, 8, 10, `CR`, 100.
* Only whole numbers from 1, at most 999, `minus` one to four characters from the table of cards. Something else: `FILE:LINE: what`.
* The nines, the left wheel, the carry around: with six wheels as with eight.
* Without `--shop` everything is as it was, to the byte.

## punchroom fits F.board --shop S

Will my board work at Dale's? `it fits`, or exit code 1 and each line of the board that can't: `12: print 101-104: Dale has 88`. The words behind the name of the hub as they're in the file; the first hub of a line that doesn't fit; the name of the shop is its first remark, without `# `, otherwise the name of the file.

What he has: the number of wheels, counters, selectors, positions, wheels in a counter, characters of a minus.
