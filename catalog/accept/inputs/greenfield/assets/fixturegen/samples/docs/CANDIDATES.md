# Washouts from 1 August: the tool proposes, a convenor decides

`fg washout` no longer moves anything. Every washed-out game (same test as before) gets status POSTPONED and
keeps its slot; it prints

    washout washed=W moved=0 postponed=W

With `--candidates OUT` it writes up to three proposals per postponed game: `id,rank,date,start,venue,court`,
sorted by id, rank. Each game is looked at on its own against the schedule with every washed game postponed
(two games may get the same proposal); dates, slot order and rules as before, and at most one proposal per
(date, start, venue): the lowest court that works.

The convenor then moves the game in the editor (`move` takes a POSTPONED game; it becomes MOVED or empty).
