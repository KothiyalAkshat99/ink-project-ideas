# Firmware 3.1: 4096-byte blocks

The 3.1 loggers (new board, 32 GB industrial cards) write in 4096-byte blocks: the card's erase and program unit
is 16 KB and 512-byte writes cost us a read-modify-write inside the card on every sync.

Nothing else changes:

* `block_size` in the superblock is 4096. The superblock copies are blocks 0 and 1 (bytes 0 and 4096 of the image);
  only the first 512 bytes of each are used, same layout, same CRC over bytes 0..507.
* The channel table is block 2 (first 512 bytes used, CRC at 508), block 3 is reserved, the ring starts at block 4.
* A data block holds up to (4096 - 16) / 8 = 510 records; `count` is still 16 bits. Header and CRC as before.
* Every count in tslog's output (`blocks=`, `ring=`, seqs, `block_reads`, `block_writes`) is in blocks of the
  card's own size.

`tslog mkfs ... --block-size 4096` makes such a card (`--block-size 512` is the default). A reader learns the block
size from the superblock: copy A is at byte 0; if copy A is bad, copy B is at byte 512 or byte 4096, whichever
holds a valid superblock with that block_size.
