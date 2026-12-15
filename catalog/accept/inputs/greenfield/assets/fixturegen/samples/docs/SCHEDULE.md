# Schedule files

A schedule puts every game of the draw on a date, a start time, a venue and a court:

    id,grade,round,date,start,venue,court,home,away

- `id`, `grade`, `round`, `home`, `away` exactly as in the draw (round as a plain number); byes are not listed.
- `date` ISO, `start` HH:MM (two-digit hours), `venue` a venue id, `court` a number.
- When the tool writes a schedule: header as above, rows sorted by date, then start, then venue id, then
  court (as a number), then id; `\n` line ends; UTF-8 without BOM.
- Reading follows docs/SEASON.md (columns by name, any order).

schedules/draft-pilot.csv is my own pilot draft, done by hand in a spreadsheet.
