# Cards and reviews

## decks/*.cards

    # comments and empty lines: nothing
    card pulse
    ask What do you feel when you feel a pulse?
    say The wall of an artery stretching with each heartbeat.
    needs artery, heartbeat

`card NAME` starts a card. `ask` and `say` must be there, one line each. `needs` can be there: cards this one is built on, from any deck. Names: small letters, digits, `-`. A name twice, a `needs` that leads nowhere, anything else: `FILE:LINE: what`, exit code 1, nothing else done.

Order of the decks: file names by alphabet, then as in the file.

## me/log.txt

The truth. One line per review. Never rewritten, only added to.

    2026-03-01T23:41:07+06:30 laptop-12 pulse good 4

When, device and number, card, answer, seconds until I turned it over (0 if unknown). `me/device.txt` is the name of the device, one word; without it `laptop`. Number: one more than the highest this device has in the log.

Everything else can be deleted and comes back from this file.

## When next

Each card has an interval in days, whole numbers, at the beginning 0.

| | interval becomes | due |
|---|---|---|
| `again` | 0 | 10 minutes after |
| `hard` | interval x 6/5, at least 1 | interval x 24 hours after |
| `good` | 0 → 1, 1 → 3, otherwise x 5/2 | " |
| `easy` | 0 → 4, otherwise x 7/2 | " |

The rest of a division is dropped. Never more than 365. Reviews count in the order in which they happened. The log can have another order. Cards that are in no deck any more: ignore.

## Commands

`--me DIR` (default `me`), `--decks DIR` (default `decks`), `--now TIME` for all that look at the clock.

* `recallrun answer CARD ANSWER --at TIME --took 4`: writes the line, prints `pulse: good, next 2026-03-04T23:41:07+06:30`.
* `recallrun due --now TIME --new 5`: what I have to do. First what is due, longest waiting first, same moment: order of the decks: `pulse  due since 2026-03-04T23:41:07+06:30`. Then up to 5 (that is also the default) I never answered, in order of the decks: `capillary  new`. Only if each card it needs has been hard, good or easy at least once. Nothing at all: `nothing to do`.
* `recallrun plan --now TIME`: every card I have answered, order of the decks: `pulse  interval 3  due 2026-03-04T23:41:07+06:30  answers 4  again 1`.

Two blanks between the columns. Times are printed with the offset that `--now` has, or `--at`.
