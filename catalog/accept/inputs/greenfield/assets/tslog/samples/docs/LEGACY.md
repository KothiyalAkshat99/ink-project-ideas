# Legacy v2 cards (firmware 2.x, 2017-2022)

The v2 loggers wrote a FAT card with plain text files. We keep the cards as folders (a copy of the card), so a
legacy CARD is a directory:

    STATION.TXT
    DATA/20251026.TXT
    DATA/20251027.TXT
    ...

All files are ISO-8859-2 with CRLF line endings.

## STATION.TXT

    ID=RO-AP-03
    NAME=Scărişoara
    FW=2.4
    CH1=level,m,3
    CH2=temp_w,degC,2
    CH3=rain,mm,1,counter
    CH4=batt,V,2

`CHn=name,unit,decimals[,counter]`: channel n (n is also its id). The name is ISO-8859-2, so it has the cedilla
letters (docs/STATIONS.md applies).

## DATA/YYYYMMDD.TXT

One file per LOCAL day (Romanian legal time, see below), named by the local date. Only names of exactly that shape
are data files; anything else in DATA/ (a README, a copy called `20241030 (2).TXT`) is ignored. Files are read in
name order. Each line:

    HH:MM:SS;N;VALUE

local time, channel number, value with a decimal COMMA (`0,412`, `-3,5`). A line counts only when it ends with a
line ending: a last line cut short by a power loss is ignored. Lines that do not parse, or name a channel that
STATION.TXT does not have, are ignored too, with a warning on stderr.

## Local time

The v2 loggers kept Romanian legal time: EET (UTC+2) in winter, EEST (UTC+3) in summer, switching on the last
Sunday of March at 03:00 local (to 04:00) and on the last Sunday of October at 04:00 local (back to 03:00). To get
UTC:

* On the last Sunday of October the hour from 03:00:00 to 03:59:59 happens twice. A line in that hour is in the
  first occurrence (EEST) until the file has gone back in time once (a line earlier than the line before it);
  after that, in the second (EET).
* On the last Sunday of March the times 03:00:00 to 03:59:59 do not exist. A logger whose clock switched late
  wrote some anyway; such lines are ignored, with a warning on stderr.

## In tslog

`tslog info` and `tslog extract` take a legacy folder wherever they take a CARD, with the same output; info's second
line is `format: legacy-v2 days=N` (N data files) and there is no `blocks:` line. Records are in file order, times
converted to UTC.
