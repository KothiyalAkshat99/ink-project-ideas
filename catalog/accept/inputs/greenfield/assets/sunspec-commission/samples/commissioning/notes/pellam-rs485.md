# Mill Lane Garage - Pellam PS-8 string inverters (2026-11-20)

Three Pellam PS-8 (8.2 kW) on one RS-485 chain, units 1-3, 9600 baud 8N1, no gateway: the only way in is a
USB-RS485 adapter on the laptop (/dev/ttyUSB0 on my Linux laptop; set the line with
`stty -F /dev/ttyUSB0 9600 cs8 -cstopb -parenb raw` before anything opens it). Pellam is not SunSpec at all: their
manual has a plain register table, which I typed into maps/pellam-ps8.yaml. Their service tool saved the
registers of all three units (dumps/site/mill-lane/).

Things from the manual and the bench:
- Modbus RTU: frames end with a CRC-16 (low byte first); the manual says 3.5 character times of silence between
  frames, but through the USB adapter the bytes arrive in lumps, so you can't rely on timing to find where a frame
  ends.
- After power-up the first answer sometimes has a garbled CRC (the adapter's line bias); the Pellam tool silently
  asks again.
- Measurements are input registers (FC4), settings are holding registers (FC3, write with FC6 or FC16).
- 32-bit values are low word first.

For testing without the garage: tools/ptypair.py gives two linked pseudo-terminals (socat isn't on my laptop and I
don't have admin rights on the office PC to install it).
