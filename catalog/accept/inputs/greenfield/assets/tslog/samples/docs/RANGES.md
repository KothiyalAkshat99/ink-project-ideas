# Time ranges and counting reads

## --from / --to

`tslog extract CARD --channel NAME --csv OUT --from T1 --to T2`: only records with T1 <= utc < T2. Either may be
left out. Same output otherwise.

On the logger the same code will look up a time on a card that may hold years of data over SPI at a few hundred
KB/s, so a range must not read the whole card: find the start by the block headers (base_utc only grows with seq),
then read forward until the range ends.

## --stats

Any command given `--stats` prints, as the LAST line on stderr:

    stats: block_reads=N block_writes=M

N counts every block read from the card (a read of k blocks at once counts k), M every block written. Reads of a
legacy folder count 0. These are the numbers I will hold the library to, so count honestly: every read of the
image file goes through one place.
