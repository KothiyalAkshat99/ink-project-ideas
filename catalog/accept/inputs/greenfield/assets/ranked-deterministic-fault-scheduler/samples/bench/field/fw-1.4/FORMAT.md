# Log record format (logger firmware 1.4)

Region: flash 0x000000-0x007FFF (sectors 0-7), erased (0xFF) when the unit is provisioned. Records follow each other
from 0x000000, each starting on a 4-byte boundary.

| Offset | Size | Field |
|---|---|---|
| 0 | 1 | magic 0xA5 |
| 1 | 1 | commit marker: 0xFF while writing, 0x5A once the record is complete |
| 2 | 2 | payload length (little endian), 0..64 |
| 4 | 4 | sequence number (little endian), 0 for the first record, +1 per record |
| 8 | len | payload |
| 8+len | 4 | CRC-32 (IEEE, as zlib) over magic, length, sequence and payload (commit byte not included) |

Size on flash = 12 + len rounded up to a multiple of 4; padding bytes stay 0xFF.

Write order: header with the commit byte left at 0xFF, then payload + CRC, then the commit byte alone. A record
counts as acknowledged when `logstore_append` returns `LS_OK`.

At power-up `logstore_mount` walks the records from the start and hands every complete, committed record with a
good CRC to the caller; the next append goes after the last good record.
