# tslog on the PC: what I want to type

The library is `libtslog` (C11, no allocation in the core path, so it can go back into the firmware later). The
command is `tslog`. A CARD is an image file of a whole SD card (we read them with `dd` on the field laptop).

Times on the command line and in CSV are UTC, written `2026-02-14T06:00:00Z`. Exit 0 on success, 2 on bad input
with a message on stderr that names the problem, nothing written.

## tslog mkfs CARD --blocks N --station ID --name NAME --channels FILE

Creates CARD as a fresh card of N blocks (the file is N * 512 bytes; it may be sparse). FILE lists the channels,
one per line: `id name unit decimals [counter]`; `#` starts a comment. Prints `mkfs: CARD blocks=N ring=R`.

## tslog append CARD --csv FILE

Appends records the way the logger would. FILE: a header line `utc,channel,value`, then one record per line,
channel by name, value as a decimal with a point (rounded half away from zero to the channel's decimals).
Records must not go back in time, from the card's last record on: otherwise exit 2 and
`append: line N: time goes backwards` (N counts the header as line 1). A channel the card does not have: exit 2
and `append: line N: unknown channel NAME`. Either way nothing is written. On success it prints
`append: N records`.

## tslog info CARD

Exactly these lines:

    station: RO-AP-01 Arieșeni
    format: v3 block_size=512 blocks=2048 ring=2044
    blocks: oldest_seq=1 head_seq=874
    time: 2026-02-01T00:00:00Z .. 2026-03-01T13:19:00Z
    channel 1 level m decimals=3 records=41120
    channel 2 temp_w degC decimals=2 records=4112

`oldest_seq` and `head_seq` are the lowest and highest seq of the valid blocks; `time` is the first and last
record; one `channel` line per channel, in table order, with its number of records on the card. A card with no
records says `blocks: empty` and `time: -`. Station names follow docs/STATIONS.md.

## tslog extract CARD --channel NAME --csv OUT

Writes one channel to OUT: header `utc,value`, then one line per record in card order, the value with exactly the
channel's decimals (`0.412`, `-3.5`, `12`). LF line endings. Prints `extract: NAME rows=N`.
