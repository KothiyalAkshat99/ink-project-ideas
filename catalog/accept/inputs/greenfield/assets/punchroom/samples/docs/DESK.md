# The desk

When the total was wrong, and it was, you took the deck and the paper to a desk and went backwards. Card by card, until the paper and you agreed. I want that, only without the coffee.

## punchroom desk D.deck --board F --keys K

K has one thing to do in each line:

| Line | What |
|---|---|
| `on`, `on 20` | that many cards forward |
| `back`, `back 3` | that many back |
| `to 118` | after card 118 has passed. `to 0`: before the first |
| `end` | after the last one, with its totals |
| `wrong` | see below |

After each line it prints where it is:

    after card 118 of 5200
    counter 1 00001234
    counter 2 99999954
    paper: KUHNS BROS            021    001240

The counters that have an `at` line on the board, with all their wheels as they stand, nothing nice; and the last line that has been printed, `paper:` alone if there is none. "After card 118" is the moment when card 118 has turned the wheels and been printed, and nothing has been said about 119, so no totals yet that 119 will cause. After `end` it's `after the end of 5200`. Going further than there is: to the end of the deck. `on` after the last card is `end`. `back` from the end is after the last card.

## --paper P

P is the listing as it was printed then. `wrong` goes to the first TOTAL line on which P and our machine don't agree (lines of cards are not looked at, we know the cards). It looks like this and then the place as above, which is after the last card of that group:

    total 14, line 231
      paper                                                    1240
      machine                                                  1204

`total 14`: the fourteenth of all total lines; `line 231`: of the listing. P with another number of lines: `the paper has 230 lines, the machine 231`, and it stays where it was. No difference: `the paper is right`, and it stays.

## How much it may read

A deck is 6,000 cards and I go back one at a time, two hundred times. Each time a card goes through the machine, also if it has gone through before, counts. `--stats`: at the end on the error output `passed N cards`. For any keys: not more than ten times the deck and two hundred for each line of K. A few dozen places to begin again from are plenty for that.

## suspects

A line in K, after `wrong`; it prints only what follows here. Which single card would explain it? We all knew these by heart. For the counter whose printed total differs (the first one, if there are several), by how much is the paper more than the machine: D, with sign. Asked are the cards since this counter was last cleared. A is what a card has put into it (minus, if it was subtracted):

    card 96: left out on paper, 36
    card 97: a minus lost on paper, 18
    card 102: 45 for 54

* left out on paper: -A is D. (Or the other way round, A is D: `card 96: twice on paper, 36`.)
* a minus lost: A is negative, and -2A is D: `a minus lost on paper`. A positive, and -2A is D: `a minus too many on paper`. The amount is printed without sign.
* two digits side by side changed places, and that makes D: `45 for 54`, what paper has for what the card has, without zeros in front.

Cards in order; for one card in this order; for digits from the left. Nobody, or no total differs but only words: `no single card`.
