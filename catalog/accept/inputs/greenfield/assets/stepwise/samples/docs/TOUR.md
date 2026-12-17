# Walking through a run

"And what was it before?" I cannot show that. So: `step tour FILE --go GO`, where GO is a file with one instruction per line (and `step walk FILE` with keys, the same thing on the screen).

`first` (before step 1), `last`, `to 120`, `forward 10`, `back 1`. Too far means as far as it goes. After each one it prints where we are, and an empty line:

    step 8 of 10, line 5: set total to total + price
      total = 37.5
      price = 12.5

    step 0 of 10

* The state after that step. The line as it is written, without blanks at its ends and without the note. Then the names in the order in which they got their first value, values like in docs/STEPS.md, the part after `=` cut the same way (60, 57 and `...`).
* If own words are at work: first the names of the program, then for each open word `  in area:` and its names, two blanks further to the right, the outermost word first. More than four open words: the first two, `  ... 13 more`, the last two.
* If something was said: `  said 3 lines, the last: You pay 12` (cut the same way; a question that was asked is said too, with its answer).
* At the last step, if it stopped with a mistake: `  here it stopped, line 7`.

**Long runs.** Kwame sorts 2,000 numbers. That is millions of steps, and I want to go one back, again and again, on laptops with 2 GB. So:

* The whole thing never needs more than 500 MB.
* The program is run once from beginning to end. After that, no instruction in GO may run more than 5 of 100 of all steps again (below 10,000 steps nobody will notice). `--stats` prints at the end `most steps run again: 1234`, the largest number that one instruction needed.

`back to NAME` goes to the last step before this one that gave NAME a value (also one thing in a list, also as a name of an own word). If there is none, we stay and the first line is `NAME had no value before step 12`, then as always. It may run as much again as it needs.
