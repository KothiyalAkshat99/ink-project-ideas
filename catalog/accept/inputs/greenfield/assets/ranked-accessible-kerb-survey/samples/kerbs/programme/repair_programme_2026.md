# Dropped kerb repair programme 2026/27: how crossings are scored

From the programme manager, agreed at the highways board in February. This is our own scoring for ranking the
works list; it is not a statement of national guidance.

Only approved measurements count. Weeks 12 to 14 were collected before the approval field existed: treat those
records as approved.

## Points per crossing

1. Tactile paving: 40 points for each approach with no tactile paving, 20 points for each approach where it is
   partial or damaged.
2. Upstand: take the higher of the two approaches. Above 6 mm: 10 points plus 2 points for every mm above 6,
   at most 50 points.
3. Gradient: 15 points if either approach is steeper than 1:12 (more than 8.33 %).

Location points are added only to a crossing that scored something above:

4. +10 if the street is on a bus route, +10 if it is an A road (streets.csv).
5. +15 if the crossing is within 150 m of a site in sites_2026.csv (once, however many sites are near).

A crossing with 0 points is not on the list.

## Not ranked: list separately, with every reason that applies

- an approach was not surveyed (only one side)
- an approach has no approved measurement
- an approach has an unknown upstand
- an approach has conflicting approved measurements that nobody has resolved
- both approaches carry the same side letter

## Other

- An approximate upstand (estimated from a photo or by eye) is scored as it is, but the crossing is marked
  "verify on site" when that value decides the upstand points.
- Ties: the higher upstand first, then the crossing reference.
