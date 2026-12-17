# Recordings that are broken

The watch dies in the rain, the cable is loose, the flash is old. Files arrive cut off, with holes of rubbish, with pieces missing or twice. What is good in them is mine and I want it.

`show`, `weeks` and everything else read what can be read:

- A record counts if it starts with A5, its length is right for its type and its check is right. Anything else: go on looking **one byte after** that A5 (not after the length that the broken record claims). An unknown type counts as a record if its check is right.
- The first good start record is the start. Others are ignored. If there is none: the file name, `2026-08-03-0602.run`, is the start (the watch names them like that); other name: `not a run`.
- Points must go forward. A point whose second is not later than that of the last good point, or whose distance is smaller, is left out. And a point that would need more than 12 metres per second from the last good one is left out (a flipped bit in the distance can pass the check, one in 256). The first good point is compared with second 0 and distance 0.
- No end record, or one that breaks these rules: the run ends with its last good point. Without any point and end: `not a run`.
- Pause and go on only between good points' seconds: not earlier than the last good point.
- `show` says in a last line how bad it was, only if anything was skipped or left out: `damaged: 212 bytes skipped, 3 points left out`. Bytes that belong to no good record are skipped bytes.

Never a crash, never a hang, never 4 GB of memory, whatever is in the file. I tried with a photo of my sister.

## mend

`longrun mend FILE OUT`: a clean file: start, the good points, pauses, go ons and an end, in their order, nothing else. `show OUT` says the same as `show FILE` without the last line. An existing OUT is not overwritten (exit 1).
