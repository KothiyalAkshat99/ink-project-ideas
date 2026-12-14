# The power-up check (fsck --quick)

The logger runs this at every power-up before it writes, so it must cost the same on a 64 MB card and on a 64 GB
one: at most 2,048 block reads, whatever the card size and wherever the head is (counted with `--stats`).

## tslog fsck CARD --quick

    fsck: superblock ok
    fsck: quick oldest_seq=1 head_seq=393216 dropped=1
    fsck: last_record=2026-11-30T01:03:59Z
    fsck: repaired

* superblock line, `last_record` and the last line as for the full fsck (docs/FSCK.md).
* `head_seq`: the highest valid seq on the card. ckpt_seq in the superblock is only a hint: it may be years old.
* `dropped`: the blocks right after the head (at most 8, stopping at an all-zero block or a valid one) that are not
  valid and not all zeros: a torn last write. They are zeroed.
* `oldest_seq`: on a ring that has not wrapped, the block at position 0; on a wrapped one, the first valid block
  after the head and the blocks dropped.
* It does not read the rest of the ring: holes in the middle are the full fsck's business.
* It writes the superblock (both copies, one after the other) with ckpt_seq = head_seq.

`tslog append` does the same check first, so appending to a big card is cheap too and never continues from a torn
block.
