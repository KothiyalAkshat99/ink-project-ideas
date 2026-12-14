# Clock changes

Version 9, October 2026.

## when, with or without an offset

Tablets on firmware 4.2 send `when` with the offset they used: `2026-10-25T01:40+00:00`. `+00:00` and `+01:00` are the
only offsets; the offset must be the UK's offset at that instant (`2026-07-01T10:00+00:00` is `E_TIME`). Older tablets
still send plain local times.

A plain local time is resolved with the batch it came in, entries taken in file order:

- On the last Sunday of March, 01:00 to 01:59 never happens: `E_TIME`.
- On the last Sunday of October, 01:00 to 01:59 happens twice (BST, then GMT). A plain time in that hour is the first
  (BST) one, unless the batch has already passed the change (an earlier entry of the batch is at or after 01:00 UTC
  that day) or it is earlier than the previous entry of the batch that fell in that hour (the clocks went back between
  them). Then it is the GMT one.
- Every other local time has exactly one meaning.

`E_TIME` is checked straight after `E_SYNTAX`. The register keeps `when` as sent; wherever the register needs the
instant (lateness, pages, shift reports, verify) it resolves it the same way, batch by batch (`batch` field) in
register order.

## Reports

Register order is the order of record, not the order of `when`. Shift reports select by the resolved instant and
print the resolved offset; the night of 24 October 2026 is 13 hours long, the night of 28 March 2026 11.
