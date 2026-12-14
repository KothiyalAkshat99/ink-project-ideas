# Refusal codes (Youssef)

Checks run in this order; the first one that fails gives the code. `fbimg verify` prints exactly one code.

| Code | Meaning |
|---|---|
| OK | the image may be installed |
| E_TRUNC | file shorter than the header, or than header + payload size |
| E_MAGIC | not `FBIM` |
| E_VERSION | a header version this loader does not know |
| E_HDR_SIZE | header size field wrong for that version |
| E_TOO_BIG | payload would not fit in a slot (384 KiB minus the header); watch the arithmetic, sizes come from the file |
| E_SIZE | file longer than header + payload size |
| E_HWID | not built for this board |
| E_SIG | signature does not verify with the fleet key (from the day signatures are switched on) |
| E_HASH | payload SHA-512 differs from the header |
| E_ROLLBACK | security counter lower than the unit's (from the day signatures are switched on) |
| E_BUSY | not an image problem: an install while the unit is still on a trial image |

Order: E_TRUNC (header), E_MAGIC, E_VERSION, E_HDR_SIZE, E_TOO_BIG, E_TRUNC (payload), E_SIZE, E_HWID, E_SIG,
E_HASH, E_ROLLBACK.
