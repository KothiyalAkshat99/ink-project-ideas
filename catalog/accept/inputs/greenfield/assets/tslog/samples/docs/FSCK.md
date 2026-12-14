# fsck, syncs and the tear hook

## tslog fsck CARD

Checks the card and repairs it in place. Exactly these lines on stdout:

    fsck: superblock ok
    fsck: blocks valid=373 dropped=1 oldest_seq=1 head_seq=373
    fsck: missing seq=124..124 (2026-01-23T23:59:00Z .. 2026-01-24T02:00:00Z)
    fsck: last_record=2026-01-17T04:09:00Z
    fsck: repaired

* `superblock ok` when both copies are valid; `superblock repaired` when one was not (it is rewritten from the
  good one). Neither valid: exit 2, `fsck: no valid superblock`.
* `valid`: valid blocks. `dropped`: ring blocks that are not valid and not all zeros; fsck zeroes them.
  `oldest_seq` / `head_seq`: lowest and highest valid seq (`-` on an empty card).
* one `missing` line for each run of seqs between oldest and head that has no valid block, with the time of the
  last record before the hole and the base_utc of the block after it. None when there is no hole.
* `last_record`: the time of the card's last record (`-` when empty).
* last line: `clean` when nothing was dropped and both superblock copies were valid, else `repaired`.

Running fsck again on a repaired card says `clean`.

## Syncs

`tslog append CARD --csv FILE --sync-every N`: after every N records of FILE (and at the end) the records so far
must be on the card for good: whatever happens to the card afterwards, a later fsck keeps them. Each sync prints
`synced K` (K = records of FILE so far) on stdout. Without the option there is one sync, at the end.

## The tear hook

For the brown-out tests every program that writes to a card obeys two environment variables:

* `TSLOG_TEAR_AT=k`: the k-th block write of this run (counting from 1, superblock and table writes included) is
  torn: only its first `TSLOG_TEAR_BYTES` bytes (default 0) reach the card, the rest of that block keeps what it
  held before; then the program prints `TORN WRITE at block write k` on stderr and exits with status 75 without
  writing anything else. The image file keeps everything written before.
* `TSLOG_TEAR_BYTES=b`: see above, 0 <= b < block size.

`--stats` counts block writes the same way, so `block_writes=M` from a clean run tells me how many k to try.
