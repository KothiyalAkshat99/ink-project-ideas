# Two phones

`rumah/hp.txt` holds the name of the phone: `siti`. From now on every line the program writes ends with the phone and a number, which grows by one per phone: `2026-12-27 beli beras 5 kg @siti-41`. By hand I may add the time behind the date: `2026-12-27 17:05 beli ...`. Old lines have neither; they are the same on both phones and stay as they are.

`dapurku gabung rumah ../dari-ucok/rumah`: takes every line with a phone and a number from the other log that we do not have yet, puts it at the end of ours, `14 baris baru`. Lines without a number are never taken. The other folder is not touched.

What must come out:

- both phones show the same `isi`, whoever took from whom first, how often, and over how many corners (his sister's phone too)
- a line counts once, even if it stands in the log twice
- we both bought rice: that is two times rice. It happened
- so the order in the file means nothing any more. Order: date, time (no time is 00:00), then phone name (old lines first), then number. Old lines among themselves: as in the file
- both used the last bunch: kurang. Also happened

`dapurku dobel rumah`: what both bought on the same day: `2026-12-27  beras  siti 5 kg, ucok 5 kg`. By date, then name. None: `tidak ada`. For discussion at home.
