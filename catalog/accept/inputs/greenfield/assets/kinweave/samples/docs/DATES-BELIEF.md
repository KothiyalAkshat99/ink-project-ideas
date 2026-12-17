# Dates and belief

`kinweave order "DATE" "DATE"` prints one line about the first date: `before` (every day of it lies before every day of the other), `after`, `the same day` (both are one
day, and the same), or `cannot say`. I would rather read `cannot say` than a guess.

From now on `born` and `died` are weighed as spans, not as words. Look for the days that the most weight can agree on: for any day, add the
weights of the papers whose span holds it; the stretch of days with the highest sum is what is believed. A paper is `for` it if its span touches
that stretch, otherwise `against`. Papers that weigh 0 do not move the stretch. Two stretches with the same highest sum: undecided between them.
`about 1864` agrees with 1862 and with 1866, and those two still do not agree with each other.

The believed date is written as one day `3 mar 1866`, or `1 jan 1864 to 31 dec 1866`. A stretch that begins at an open side is `up to 4 may 1870`; one that
ends at an open side is `from 5 may 1870`. In the list each paper keeps its own words.

## What cannot be

`kinweave oddities FAMILY`, people in order of ID, only what no reading of the believed dates allows (undecided dates are left out):

- `X died before being born`
- `X was born before the father, Y, was twelve` (or `the mother, Y`): the last day X can be born is less than 4383 days after the first day Y can be born
- `X was born after the father, Y, had died`: the first day X can be born is more than 300 days after the last day Y can have died. For the mother: after that day at all.

With X and Y as `NAME (ID)`; for one person in that order, father before mother. Or `nothing impossible`.
