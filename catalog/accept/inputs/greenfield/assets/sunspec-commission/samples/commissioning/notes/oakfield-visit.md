# Oakfield Cold Store - visit 2026-10-14 (re-commissioning after the roof works, job CS-2588)

First real site with the new tool. 6 x AX33-TL on firmware 3.2.0, Wendmark WM3-F site meter (float registers).
I couldn't run the tool against the inverters on site (client's IT wanted the laptop off their VLAN after 20
minutes), so I captured every device with modpoll -t 4:hex in 125-register polls; files are in
dumps/site/oakfield-cold-store/ (one file per device, several polls per file).

Back in the office, against these captures, the tool shows nonsense in places:
- heat-sink and transformer temperatures of -3276.8 C on all six (the vendor app shows "---");
- DC current 23.41 A on all six, identical to the hundredth - the vendor app shows "---" there too;
- grid frequency setting (ECPNomHz) 655.35 Hz, so the sheet says FAIL on every inverter for a setting that the
  firmware simply doesn't have. The Arvenko release notes say ECPNomHz arrives in 3.4;
- INV04 lifetime energy 0 Wh (comms board swapped in March - the vendor app shows "---" again);
- the status model's time source is blank and the timestamp is 4294967295;
- the meter's per-phase PF and var readings come out as NaN.

So these firmwares fill everything they don't implement with the SunSpec "not implemented" patterns. None of our
simulator files had a single one of those. Also: I'd like the simulator to replay these captures, so I can show
the client's engineer the same numbers in the office.

SunSpec's "not implemented" values per point type (from the SunSpec model spec, so they are in one place):
  int16 and sunssf (scale factors) 0x8000; uint16, enum16, bitfield16 0xFFFF; int32 0x80000000;
  uint32, enum32, bitfield32 0xFFFFFFFF; accumulators (acc16/acc32/acc64) 0; float32 NaN; strings all zero.
  A point whose scale factor is not implemented is not implemented either.

How the tool should treat them: "not implemented" everywhere (scan, get, check, report), never a number. In a sheet
check a required setting that isn't implemented is NOT IMPLEMENTED and the verdict INCOMPLETE (not PASS, not FAIL);
optional ones are only listed. `set` refuses them.
