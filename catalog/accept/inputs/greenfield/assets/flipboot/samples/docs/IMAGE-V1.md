# flipboot image, header version 1 (Youssef, January 2026)

File extension `.fbi`. A 256-byte header followed by the payload. All integers little-endian.

| Offset | Size | Field |
|---|---|---|
| 0 | 4 | magic `FBIM` |
| 4 | 2 | header version = 1 |
| 6 | 2 | header size = 256 |
| 8 | 4 | payload size in bytes |
| 12 | 1+1+2 | firmware version major, minor, patch |
| 16 | 4 | security counter (anti-rollback) |
| 20 | 4 | hardware id: 0x0000B002 = board rev B2, 0x0000C001 = C1, 0x0000C003 = C3 |
| 24 | 4 | build time, seconds since 1970 UTC |
| 28 | 4 | load address (informational) |
| 32 | 32 | reserved, zero |
| 64 | 64 | SHA-512 of the payload |
| 128 | 64 | Ed25519 signature of header bytes 0..127 |
| 192 | 64 | zero |

The build server already signs every release with the fleet key; the boot code does not check signatures yet (that
comes when the cooperatives' tender asks for it), but it checks everything else. Monocypher 4.0.2 is in
vendor/monocypher-4.0.2/ (BSD-2 or CC0, our choice; the optional monocypher-ed25519 files give SHA-512 and standard
Ed25519, the same code we compile for the MCU). The order of checks and their codes are in ERRORS.md. Our released
images are in releases/.
