# CX-8 controller (board rev B2): flash layout (Youssef, January 2026)

The controller's internal flash is 1 MiB: 256 sectors of 4 KiB, erased to 0xFF. The hardware can do two
things that change flash, and each one is one "write step":
- erase one 4 KiB sector (all bytes become 0xFF);
- program one 256-byte page at a 256-byte boundary (bits can only go from 1 to 0).
Reads are free (but count them, see SIM.md).

| Range | Size | What |
|---|---|---|
| 0x00000-0x0FFFF | 64 KiB | the bootloader itself (not simulated; the sim runs our boot code on the host) |
| 0x10000-0x11FFF | 2 sectors | boot control (your layout; two copies, so one can be torn while the other is good) |
| 0x12000-0x12FFF | 1 sector | schedule block (written by the irrigation application) |
| 0x13000-0x1AFFF | 8 sectors | boot log ring |
| 0x1B000-0x1FFFF | 5 sectors | spare |
| 0x20000-0x7FFFF | 384 KiB | slot A |
| 0x80000-0xDFFFF | 384 KiB | slot B |
| 0xE0000-0xFFFFF | 128 KiB | factory data (unit id, calibration), not touched by the boot code |

An image (header + payload, see IMAGE-V1.md) starts at the first byte of its slot. The application runs from
whichever slot is active (it is built position-independent); there is no copying between slots.
