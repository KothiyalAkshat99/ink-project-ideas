# TL-40 log: commit rules (firmware team, rev C, 2025-05)

Flash layout (STM32L476, 2 KB pages, 64-bit programming, a double word can only be programmed when erased; doing it
again gives PROGERR and leaves the flash unchanged):

| Area | Address | Use |
|---|---|---|
| meta | 0x0807B800, 1 page | head pointer log (field firmware 2.3.x only) |
| log | 0x0807C000, 4 pages | 512 slots of 16 bytes |

Slot (little endian): bytes 0-3 seq, 4-7 RTC time, 8-9 temperature (int16, 0.01 degC), 10 flags, 11 = 0x00,
12-13 CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF) over bytes 0-11, 14-15 commit word 0xA55A.
The first double word (bytes 0-7) is programmed first, the second (bytes 8-15) last.

- **R1** A record is *committed* when its commit word is 0xA55A and its CRC matches. Nothing else counts.
- **R2** A reset or power loss never takes away a committed record: every record committed before the power went
  is still there, unchanged, once the logger has booted again.
- **R3** The logger only ever sends committed records to the docking station (`R ...` lines), at the moment it
  sends them.
- **R4** Committed records carry strictly increasing seq numbers in slot order; no seq appears twice.
- **R5** The firmware never gets a flash error (PROGERR or address error) from a program or erase.
- **R6** When the firmware announces a record as written (`REC ...` debug line), that record is committed in flash
  at that moment, with the same seq, time and temperature.

Power-cut testing: a power loss can come right after any flash operation (every erase and every double-word
program, failed ones included, numbered from 1 from the first power-on). The logger is back 500 ms later unless
the scenario says otherwise; RAM is lost, flash and RTC are kept.
