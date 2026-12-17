# How well do I forget

x 5/2 is a number from somebody's blog. I have four years of my own forgetting in the log.

`recallrun fit` reads the log and writes `me/model.txt`. `recallrun guess --ask FILE` reads lines `2026-03-14 pulse` (a study day and a card) and prints for each `2026-03-14 pulse 0.87`: how sure it is that I will know the card on that day, that is anything but `again`. Four places after the point, between 0.0100 and 0.9900.

* It may use everything in the log before that study day. Nothing from that day or later, not even if it is in the log.
* Without `fit`: exit code 1, `fit first`.
* Same log, same model, same numbers, on every computer.
* Waiting longer never makes me know it better: same card, no review between, a later day is never a higher number.
* How good is good enough? I take days it has not seen. Two stupid ways to guess:
  - A: always my average, how often I knew a card at all.
  - B: a table. How many days since the last review (0, 1, 2 to 3, 4 to 7, 8 to 15, 16 to 31, 32 and more), and how often I knew a card after that.

  The error of a guess p is `-ln(p)` if I knew it and `-ln(1 - p)` if not, the average over all. It has to be smaller than both by 0.005 at least. Cards are not equal: some I forget ten times, some never. The log knows which.
* `fit` takes less than a minute for 40,000 lines, on my machine. A card never answered before that day: your best guess.
