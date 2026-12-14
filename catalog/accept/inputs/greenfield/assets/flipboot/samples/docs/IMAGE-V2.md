# flipboot image, header version 2 (Youssef, June 2026)

Why: the C3 board revision ships in July with more flash and a different hardware id; one release should cover B2
and C3. The 2026 signing key replaces the 2025 one for new builds, and the build server wants to say "this image
needs boot code 1.1 or later". Version 1 images (everything released so far, and every unit in the field) must keep
installing and booting exactly as before. The boot code that reads version 2 is boot code 1.1.

All integers little-endian. Header size is 256 to 1024 bytes, a multiple of 16; the signature is the last 64 bytes
of the header.

| Offset | Size | Field |
|---|---|---|
| 0 | 4 | magic `FBIM` |
| 4 | 2 | header version = 2 |
| 6 | 2 | header size |
| 8 | 4 | payload size |
| 12 | 1+1+2 | firmware version |
| 16 | 4 | security counter |
| 20 | 1 | key id: 1 = fleet-2025, 2 = fleet-2026 (keys/) |
| 21 | 1 | number of hardware ids (1-4) |
| 22 | 2 | zero |
| 24 | 4 | build time |
| 28 | 4 | load address |
| 32 | 16 | up to four hardware ids |
| 48 | 16 | zero |
| 64 | 64 | SHA-512 of the payload |
| 128 | ... | TLVs, up to header size - 64 |
| size-64 | 64 | Ed25519 signature of all header bytes before it |

TLV: type (2 bytes), length (2 bytes), value. Type 0 with length 0 ends the list (the rest is padding, ignored), as
does running out of room. Types with bit 15 set are critical: a loader that does not know one must refuse the image.
Known types: 0x0001 build note (text, ignored), 0x8002 minimum boot code version (2 bytes: major, minor).

Refusals, in order after the version 1 ones up to E_HWID: E_HDR_SIZE also for a size outside 256-1024 or not a
multiple of 16; E_HWID if the unit's id is not in the list; E_KEY for an unknown key id; E_SIG; E_HASH; E_TLV for a
TLV running past the area, a minimum-version TLV whose length is not 2, or an unknown critical type; E_LOADER if the
image needs a newer boot code than 1.1; E_ROLLBACK. `fbimg verify` and the install accept both versions; the boot
log records version 2 images like any other.
