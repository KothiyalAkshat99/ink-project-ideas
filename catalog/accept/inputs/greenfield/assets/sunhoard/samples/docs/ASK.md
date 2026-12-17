# 5. "Can I iron now?"

`sunhoard can HOUSE DAY LOAD MINUTES --at 14:10`: what if LOAD runs from 14:10 for so many minutes, on top of everything in the day file? (If it is on anyway in that time, it stays on for what the day file says.) Compare with the day as it is.

- `yes, 61% at the end of the day` if there is not one dark minute more than without, and nothing is shed in any minute in which it was not shed without.
- `no, dark at 21:04` the first minute that is dark now and was not before.
- `no, rank 4 goes off at 19:20` the first minute in which a rank is shed and was not before. If both: the earlier one; same minute: dark.
- `no, the inverter does not carry it` if the first dark one is because of the inverter.

`sunhoard when HOUSE DAY LOAD MINUTES`: the earliest start (whole ten minutes, from 00:00, all of it inside the day) for which the answer is yes: `from 10:20`, otherwise `not today`.

## Allowances

So that nobody empties the battery alone: in the house file `room kitchen kettle iron fridge` says which loads belong to a room, `allow kitchen 900 Wh` how much it may use in a day. When a room has used that much (from 00:00, counted each minute after it ran), its loads are off for the rest of the day, also when ZESA is on. `day` prints at the end, rooms in the order of the file: `kitchen used 900 of 900 Wh, off since 17:42` or `kitchen used 610 of 900 Wh`. (Used rounded down; `since`: the first minute in which its loads were held off.)
