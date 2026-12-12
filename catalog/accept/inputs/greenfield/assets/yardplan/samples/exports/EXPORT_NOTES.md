# Notes on the gate/rail export (BRANA gate system, "Export pohybů" menu)

One row per lift. `;`-separated, UTF-8 with a BOM, CRLF, one file per calendar month. Columns:

| column | meaning |
|---|---|
| ts | local time (Europe/Prague) `YYYY-MM-DD HH:MM:SS` when the lift happened |
| event | GATE_IN, GATE_OUT (truck), RAIL_IN, RAIL_OUT (train), MOVE (yard move), CORRECT (number corrected) |
| container | ISO 6346 number, 11 characters |
| iso | ISO size-type code: first character is the length (2 = 20 ft, 4 = 40 ft, L = 45 ft); R in the third place = reefer |
| status | F full, E empty |
| gross_kg | gross weight in kg |
| imdg | IMDG class for dangerous goods, empty otherwise |
| set_temp | reefer set temperature with a decimal comma (`-18,0`), empty if the reefer is not running |
| from_slot / to_slot | where it was lifted from / put down (block-bay-row-tier) |
| carrier | truck plate, or train/wagon position |
| ref | booking: `TR <train> <date>` = export booked on that train; `REL`/`RET` = empty release / return; for MOVE `DIG` or `HK`; for CORRECT `was <old number>` |
| user | reach stacker / driver who did the lift |

Things I know about the file:
- The rail clerk keys a whole train at the end of her shift, so the rail rows come later in the file than the time
  they happened. The file is in the order rows were entered, not in time order.
- The gate system sometimes sends a row twice (same everything).
- The OCR camera at the gate misreads a number now and then. When the gate clerk notices, a CORRECT row follows with
  the right number and `was <wrong number>` in ref. Not every misread gets noticed.
- Once in a while a clerk books a box out that is already gone.
