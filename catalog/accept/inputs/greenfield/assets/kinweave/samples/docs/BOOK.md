# The family book

For paper, A5, large type: **56 characters wide, 40 lines a page**. Aunt Savitri reads it with the magnifying glass, so the page is never fuller than that.
`kinweave book FAMILY MENTION OUT.txt` writes everybody who descends from that person, pages separated by a form feed.

- People are numbered the French way: the first is `1`, the children `1.1`, `1.2` in order of ID, theirs `1.1.1`. Generation after generation: all of the first, all of
  the second, each in order of the numbers. Before the first of each a line `Generation 2` and an empty line.
- An entry: `1.2. NAME`, then indented by three `born 3 mar 1866 at Flacq`, `died ...`, `with NAME` for each spouse in the order of the papers. Only what is believed
  (dates as `why` writes them). Nothing known, no line. If a believed `born` or `died` is contested it gets a `*` and the entry ends with
  `* The records do not agree.`; undecided is `born ?*` with the same last line. Then an empty line.
- Somebody who descends twice appears the second time with `see 1.2` only.
- Long lines are broken at spaces, the next line indented the same.
- **An entry is never cut by the end of a page** and a `Generation` line stays with the entry that follows it.
- The last line of every page is the number in the middle: `page 3`.
