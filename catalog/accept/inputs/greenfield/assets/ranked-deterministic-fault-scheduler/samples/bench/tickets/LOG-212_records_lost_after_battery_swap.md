# LOG-212 Records lost after battery swap (field units, fw 1.4)

Reported by: field service. Units that had their battery swapped mid-write come back with the log ending early:
everything after some point is gone, although the unit kept logging for days after the swap.

Bench: reproduced once in three weeks with the relay rig (see captures/). Sweep on 200 records: see the powercut
report attached by Ana.

Fix constraints: on-flash format must not change (units in the field keep their logs; the office reader parses
FORMAT.md as is). Records written by fw 1.4 must still be read.
