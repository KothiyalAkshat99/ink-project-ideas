# FORMAT.md errata (January 2026)

1. **Only one lap counts.** A valid block whose seq is ring_blocks or more below the head (seq <= head_seq -
   ring_blocks) is from an earlier lap of the ring: its sector should have been overwritten. Some cards hand such
   sectors back after a power loss (the card's own controller remaps a sector to its previous contents). Such a
   block does not count: it is not one of the card's records, fsck drops it, and the newer seq that should be
   there is missing.
2. **Holes.** A missing seq between oldest and head is a hole, not the end of the card: readers carry on after it.
   `tslog extract` prints one line per hole on stderr, `gap: seq A..B missing (T1 .. T2)` with the same times as
   fsck's `missing` lines, and still exits 0.
3. **Looking up a time** (docs/RANGES.md) must give the same rows on a card with holes and stale sectors as reading
   the whole card would.
