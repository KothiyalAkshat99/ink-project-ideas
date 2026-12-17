# No power

Mandalay, April, 41 degrees, eight hours without power. The phone is for calling. Paper works.

`recallrun paper --now TIME --nights 3 --out q.txt --key a.txt`

q.txt:

    night 2026-04-12, began __:__

      1. [ ]  What do you feel when you feel a pulse?
      2. [ ]  What does a router do with ...

    night 2026-04-13, began __:__

      3. [ ]  ...

a.txt has the same headings without `, began __:__`, and `  1.  The wall of an artery ...`.

* Nights are study days, the first is today. A night has what is due on it; what is late or waits after `again` is in the first. Order as `due`. No new cards. A card is there once, on the first night it is due.
* A night with nothing is left out. Nothing at all: no files, `nothing to do`.
* Numbers go on over the nights, three wide. An empty line after the heading and between two nights.

`me/paper.txt` remembers which number is which card. New paper, new numbers, the old sheet is gone.

## recallrun enter FILE

I write what is on the sheet:

    night 2026-04-12 22:15
    1 g
    2 a
    night 2026-04-13 00:40
    3 h

`a` again, `h` hard, `g` good. The time is on my clock, offset as in `where.txt`, and belongs to this night: 00:40 of the night 2026-04-13 is 14 April. First answer at that time, each next one 10 seconds later. Took: 0.

It writes the reviews in the log and prints `3 reviews, 1 again`. Wrong number, wrong letter, a number twice, a night that is not on the sheet: `FILE:LINE: what`, and nothing is written, not one. Entered already: the same file again writes nothing, `0 reviews, 0 again`.
