# The one who has least

`split` keeps the promises, and there are many such splits. In some of them one person comes out with 290, in others nobody has less than 340. I think of the one with 290.

`fairshare best FOLDER`: among all splits that keep the **first** promise, one in which the person with the fewest points (each in their own points) has as many as possible. Output as for `split`, only the last line is different:

    nobody has less than 361

Several are equally good: any.

Four heirs and thirty things: 4 to the power of 30 ways. Nobody lives that long. With `--stats` a last line on stderr: `steps: 12345`. A step: one thing is tried in one person's hands, each time, whatever the method. At most 500000 for 4 people and 30 things, and for everything smaller. And it must be the best, not a good one. I will be asked.

## --at-least

`--at-least Luka 400`: as above, but Luka must have at least 400 (he has three children and no flat; the others have agreed). Several possible. If it cannot be done: exit 1, `not possible`. Then the least of the others is made as large as possible, Luka does not count in it. `nobody else has less than 340`.
