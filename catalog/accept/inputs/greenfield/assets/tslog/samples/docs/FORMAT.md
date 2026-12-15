# The v3 card format (logger firmware 3.x)

Mihai, March 2023, revised January 2026. This is what the loggers have written on their SD cards since firmware 3.0.
The host tool must read cards exactly as written here and, when it writes (mkfs, append), produce cards the
loggers can keep writing.

All integers are little-endian. CRC is CRC-32 (the zlib / IEEE 802.3 one, initial value 0, final xor).

## Blocks

The card is an array of blocks of `block_size` bytes, numbered from 0. Firmware 3.0 uses 512 (one SD sector).
An image file on the PC is the raw card: block n starts at byte n * block_size.

| block | what |
|---|---|
| 0 | superblock, copy A |
| 1 | superblock, copy B |
| 2 | channel table |
| 3 | reserved (zeros) |
| 4 .. total-1 | the ring: `ring_blocks = total_blocks - 4` data blocks |

## Superblock (blocks 0 and 1; only the first 512 bytes are used)

| offset | size | field |
|---|---|---|
| 0 | 8 | magic `TSLOG3\r\n` |
| 8 | 2 | version = 3 |
| 10 | 2 | block_size (512) |
| 12 | 4 | total_blocks |
| 16 | 4 | ring_start = 4 |
| 20 | 4 | ring_blocks |
| 24 | 4 | gen: generation, raised every time the superblock is rewritten |
| 28 | 4 | created: UTC seconds since 1970 when the card was formatted |
| 32 | 16 | station id, ASCII, NUL padded (`RO-AP-07`) |
| 48 | 64 | station name, UTF-8, NUL padded |
| 112 | 4 | ckpt_seq: a block seq the firmware knew was on the card when it last wrote the superblock (0 = none) |
| 116 | 2 | channel_count (1..15) |
| 118 | 390 | reserved, zero |
| 508 | 4 | CRC of bytes 0..507 |

A copy is valid when the magic and the CRC are right. When both copies are valid the one with the higher gen
counts (equal: copy A). When one is invalid the other counts. The firmware writes the superblock at mkfs and at
power-up (it updates ckpt_seq); it does not touch it while logging.

## Channel table (block 2)

Up to 15 entries of 32 bytes from offset 0, then zeros; CRC of bytes 0..507 at 508.

| offset | size | field |
|---|---|---|
| 0 | 1 | channel id (1..254) |
| 1 | 1 | decimals (0..4): a stored value v means v / 10^decimals |
| 2 | 1 | kind: 0 sample, 1 counter (rain tips: summed, never averaged) |
| 3 | 1 | reserved |
| 4 | 16 | name, ASCII, NUL padded (`level`) |
| 20 | 8 | unit, ASCII, NUL padded (`m`, `degC`, `mm`, `V`) |
| 28 | 4 | reserved |

## Data blocks (the ring)

| offset | size | field |
|---|---|---|
| 0 | 2 | magic `TB` |
| 2 | 2 | count: records in this block, 1 .. (block_size - 16) / 8 (62 at 512) |
| 4 | 4 | seq: 1 for the first block ever written on the card, then +1 for each new block |
| 8 | 4 | base_utc: UTC seconds of the block's first record |
| 12 | 4 | CRC of bytes 0..11 followed by the count * 8 record bytes |
| 16 | 8 * count | records |

A record is 8 bytes: a u32 holding `channel_id | (dt << 8)`, where dt (24 bits) is seconds after base_utc, then
the value as an i32. Bytes after the last record are not covered by the CRC.

The block with seq s lives at ring position (s - 1) mod ring_blocks, i.e. at block number 4 + (s - 1) mod
ring_blocks. When the ring is full the next block overwrites the oldest: that is the retention, there is nothing
else. A block is valid when its magic, count and CRC are right and it sits at the position its seq says.

The card's records are the records of its valid blocks, in seq order and, inside a block, in the order they are
stored. Records are written in time order (equal times are allowed, e.g. several channels at the same minute).

## How the firmware fills blocks

It collects records in RAM and starts a new block when the current one holds the maximum count or when the next
record's dt would not fit in 24 bits. A sync (the firmware syncs every 10 minutes and before sleeping) writes the
block it is filling even if it is not full.

Unwritten sectors of a new card read as zeros. A fresh card (mkfs) has both superblock copies with gen 1, the
channel table, and an empty ring.
