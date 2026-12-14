# Boot log: the flight recorder (Youssef, February 2026)

Returned units come back to the Casablanca workshop with a story nobody can tell ("it stopped watering on the 12th").
From now on the boot code keeps a log in flash, and the workshop reads it out with the SWD probe into a 32 KiB file
(the ring only) or a full 1 MiB image of the flash.

**Ring:** 8 sectors at 0x13000-0x1AFFF, 128 records of 32 bytes per sector. Records are written in order. When a
record would be the first one in a sector, that sector is erased first (so the oldest 128 records go). After a
restart the writer carries on after the newest record (a torn one's slot is skipped). Factory provisioning erases
the ring; sequence numbers start at 1 and go up by one per record, continuing from the newest good record.

**Record (32 bytes, little-endian):**

| Offset | Size | Field |
|---|---|---|
| 0 | 1 | 0xB1 |
| 1 | 1 | event: 1 BOOT, 2 INSTALL, 3 REFUSED, 4 SWAP, 5 DEFER, 6 CONFIRM, 7 ROLLBACK |
| 2 | 4 | sequence number |
| 6 | 4 | RTC time, seconds since 1970 UTC |
| 10 | 1+1+2 | version major, minor, patch of the image concerned (0.0.0 for REFUSED) |
| 14 | 1 | slot: 0 = A, 1 = B, 0xFF = none (REFUSED) |
| 15 | 1 | argument: BOOT: trial boot number (1-3), 0 when confirmed; REFUSED: code number; DEFER: window number (1 = first window line of the schedule) |
| 16 | 12 | zero |
| 28 | 4 | CRC-32 (the zlib/PNG one) of bytes 0-27 |

Code numbers: 0 OK, 1 E_TRUNC, 2 E_MAGIC, 3 E_VERSION, 4 E_HDR_SIZE, 5 E_TOO_BIG, 6 E_SIZE, 7 E_HWID, 8 E_KEY,
9 E_SIG, 10 E_HASH, 11 E_TLV, 12 E_LOADER, 13 E_ROLLBACK, 14 E_BUSY (8, 11 and 12 are kept for header version 2).

**What is logged:** an accepted install (INSTALL, the slot written, the new version); a refused one (REFUSED with the
code); on every boot, first what the boot code decided (SWAP to the pending slot, DEFER because of window N, or
ROLLBACK of the failed trial slot with its version), then BOOT of the slot it runs; CONFIRM when an image on trial
confirms. A slot whose first byte is 0xB1 but whose CRC is wrong is a torn record (power lost while writing it).

**The decoder:** `fblog decode DUMP --csv OUT.csv` takes either kind of file and writes
`seq,utc,event,slot,version,detail` sorted by seq, utc as `2026-01-15T05:10:00Z`, slot A/B/-, detail `trial=N` for
trial boots, `code=E_HASH` for refusals, `window=N` for deferrals, empty otherwise. It prints one line:
`records=N torn=T first_seq=F last_seq=L` (`-` for an empty log).
