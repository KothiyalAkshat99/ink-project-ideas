# For the wall

In the hall hangs a calendar from the bank, with a camel on it. I want ours.

## A month

`wall(name, month)`, table-valued, column `line`, month as `2026-03`:

                       March 2026
       Mon    Tue    Wed    Thu    Fri    Sat    Sun
                                                   1

         2      3      4      5      6      7      8*
       ABC    ABC    ABC    ABC    ABC    ABC
         9     10     11     12     13     14     15
       ABC    ABC    ABC    ABC    ABC    ABC

(The block here stands four blanks further in than it is.)

- Seven columns of 7 characters. First line the month in English and the year, in the middle of 49: blanks in front (49 - length) / 2, rounded down.
- Everything stands right in its column, ending in the sixth character: names of days, numbers, shifts. Second line the days.
- For each week two lines. In the first one the numbers; the seventh character is `*` for a holiday, `-` for a moved free day, `+` for a moved worked day, else a blank.
- In the second line the names of the shifts that **start** on that day, sorted, one letter each (the first one), without a blank, right, ending in the sixth character; at most six of them. Stretches without a name: `x`, once. A calendar `hall/C` shows only C.
- No blanks at the end of a line. Below, an empty line, and for every `*` of the month `8 Xalqaro xotin-qizlar kuni`, by day.
- The second line of a week is there also when it is empty.

`wspan hall.cal wall 2026-03` prints the same.

## In Uzbek

`wall(name, month, 'uz')`: `Mart 2026`; Yanvar Fevral Mart Aprel May Iyun Iyul Avgust Sentabr Oktabr Noyabr Dekabr; Du Se Cho Pa Ju Sha Yak, each right in its column, ending in the sixth character. Another word instead of `uz`: `no language "ru"`. `wspan hall.cal wall 2026-03 uz`.

## For the telephones

`calendar_ics(name, start, stop)`: the stretches that start in this time as an iCalendar file, so that everybody has the own shift in the phone.

- RFC 5545: `BEGIN:VCALENDAR`, `VERSION:2.0`, a `PRODID`, then per stretch a `VEVENT`, lines end with CR LF, none longer than 75 bytes: longer ones are folded.
- `DTSTART:20260320T220000`, `DTEND:...`, local, without zone. Stretches as they are, not cut, not joined: A, B and C are three events.
- `SUMMARY` name of the calendar, a blank, the shift: `hall C`; without a name only the calendar. `,` `;` `\` and new lines with a backslash, as the RFC says.
- `UID`: different for each event, the same each time for the same calendar, shift and start. `DTSTAMP` is the start of the event, with `Z`; whoever runs it twice wants the same file.
- Holidays in this time as events of a day: `DTSTART;VALUE=DATE:20260321`, `SUMMARY:Navro'z`.
- In the order of their start, a holiday before the stretches of its day, else by name.
