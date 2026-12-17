# 4. The evening

A folder with `evening.txt` and recordings:

    evening samedi, chez Odile
    3 Odile violon odile.rec 100
    5 Rémi accordéon remi.rec 70

Number, name, instrument, file, level in percent (missing: 100; more than 100 is allowed). Lines with `#` and empty ones: skipped. Everything that is not like this: exit 1 with the line number.

## 4.1 jam mix

    jam mix FOLDER out.wav --delay 40

Everybody with the same fixed delay (whole ms; without `--delay`: 40). For a block at place p of one person: its beginning is (b + 5000 p + 1000 x delay) us, b = the smallest value of arrival - 5000 x place of this person. It is heard if the packet's arrival is not later than its beginning, otherwise it is missing.
The wav begins at 0 us (our clock) and ends with the end of the last block that is heard. The sample at which a block begins: us x 24 / 1000, rounded, half up. Samples: each person's value x level / 100, cut toward 0, all added, then limited to -32768 ... 32767.

Says per person `Odile: 812 heard, 3 late, 1 missing` (late: arrived, but after its beginning; twice does not count), in the order of the file.

## 4.2 The gate

Odile's line is thin. `jam send ... --gate 200`: a block in which every sample is smaller than 200 (absolute value, before mu-law) is sent as kind 2, `quiet`, L = 0. `send` says `400 packets, 121 quiet`.
Kind 2 is a block of 120 times 0, in `play`, `live`, `mix`, and an ordinary packet for `who`, `graph` and `lane`.
