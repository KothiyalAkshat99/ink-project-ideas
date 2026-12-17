# Dates the way the papers have them

Nobody before 1900 in this family knew their birthday, and three calendars were in use. A date on a paper is a **span of days**: the first day it can
mean and the last. Capitals and accents do not matter (`nivose`, `Nivôse`).

| written | means |
|---|---|
| `3 mar 1866`, `mar 1866`, `1866` | that day, month, year (English short months) |
| `about 1864` | 1 jan two years before to 31 dec two years after. Only with a year |
| `before D`, `after D` | up to the day before D begins; from the day after D ends. The other side is open |
| `between D and E` | from the first day of D to the last day of E |
| `12 nivôse an VI`, `nivôse an VI`, `an VI` | the Republican calendar, kept at Isle de France until 1805 |
| `5 ramadan 1284 AH`, `ramadan 1284 AH`, `1284 AH` | the Hijri calendar of the Plaine Verte side |

**Republican.** Twelve months of 30 days: vendémiaire, brumaire, frimaire, nivôse, pluviôse, ventôse, germinal, floréal, prairial, messidor, thermidor,
fructidor, then the days `1 complémentaire` to `5` (6 in some years) up to the next new year. New year's day, 1 vendémiaire: an I 22 sep 1792, II 22 sep 1793, III 22 sep 1794,
IV 23 sep 1795, V 22 sep 1796, VI 22 sep 1797, VII 22 sep 1798, VIII 23 sep 1799, IX 23 sep 1800, X 23 sep 1801, XI 23 sep 1802, XII 24 sep 1803, XIII 23 sep 1804,
XIV 23 sep 1805 (and it would have been 23 sep 1806).

**Hijri.** Months: muharram, safar, rabi i, rabi ii, jumada i, jumada ii, rajab, shaban, ramadan, shawwal, dhu al-qada, dhu al-hijja; 30 and 29 days in turn
starting with 30. In a cycle of 30 years the years 2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29 have one day more, at the end of dhu al-hijja. 1 muharram 1 AH is
16 July 622 of the old Julian calendar; to check: 1 muharram 1300 AH is 12 nov 1882. A month began when somebody saw the moon, so reality can be a day off:
every Hijri date gets **one day more on both sides**.

A day that does not exist (`31 apr 1866`, `6 complémentaire an VI`) and a text that is no date are errors, exit 1.

`kinweave when "TEXT"`:

    first: 30 dec 1867
    last: 1 jan 1868
    days: 3

With an open side, `first: open` or `last: open`, and `days: open`.
