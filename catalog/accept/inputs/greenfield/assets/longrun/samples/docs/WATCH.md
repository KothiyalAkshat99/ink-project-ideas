# What my watch writes

I took it apart with a hex viewer on the matatu. A `.run` file is one record after the other, nothing around them:

    A5  type  length  payload (length bytes)  check

Check: CRC-8, polynomial 0x07, start 0, over type, length and payload. Numbers are little-endian.

| type | payload | |
|---|---|---|
| 1 | u32 | start: seconds since 2000-01-01 00:00:00, the watch's own (local) time |
| 2 | u16 u32 u8 i16 | point: second since the start, distance so far in decimetres, heart (0: not measured), metres above the sea |
| 3 | u16 | pause button, second since the start |
| 4 | u16 | go on |
| 5 | u16 u32 | end: second, distance |

Other types exist (the battery, I think). Skip them by their length.

## show

`longrun show FILE`

    2026-08-03 06:02  10.42 km in 52:13
    pace 5:01  heart 151
     1  5:12  142
     2  5:03  149
    11  2:01  158  (0.42 km)

- Distance and time of the end record. Kilometres with two decimals, cut, not rounded. Time `52:13`, from an hour on `1:04:09`.
- Pace: time per kilometre over all of it, whole seconds, halves up. Heart: mean of all points that have one, halves up; none at all: `-`.
- One line per kilometre (number in 2 places). The moment a kilometre is full lies between two points: a straight line between them, the moment rounded to whole seconds, halves up. The split is the difference of these rounded moments. Heart: the points after the last moment up to and including this one (by the rounded moments).
- What is left at the end in metres: one more line with its time and `(0.42 km)`. Exactly at a full kilometre: no such line.

A file that is not like this: `bad.run: not a run`, exit 1.
