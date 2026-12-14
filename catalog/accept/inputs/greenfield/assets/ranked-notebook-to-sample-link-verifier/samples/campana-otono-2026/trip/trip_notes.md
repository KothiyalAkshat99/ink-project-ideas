# Campaña otoño 2026 — trip notes (Camila)

Survey of 40 streams in three basins of Los Ríos (Cruces = CRU, Calle-Calle = CAL, lower Valdivia tributaries = VAL)
for the museum's freshwater invertebrate collection. Field days 30 March – 6 April 2026, back in Valdivia 7 April,
lab intake 8–9 April.

## Crews and devices
- Crew A: Camila Rojas + Matías Vergara (pickers CR, MV). Tablet A, Samsung Galaxy Tab Active3, ODK Collect.
  Tablet A's time zone is set to UTC (Matías set it like that for the GNSS app last year and nobody changed it).
- Crew B: Josefa Paillalef + Felipe Araya (pickers JP, FA). Tablet B, same model, ODK Collect. Time zone set by
  hand to GMT-03:00 (automatic zone off since the tablet got Chile's summer time wrong in 2024); it did NOT follow
  the change of hour on 5 April. Crew B also carries a Garmin GPSMAP 66s and marks a waypoint when they arrive at
  a stream (name = basin + stream number, e.g. CAL014; Garmin stores waypoint times in UTC).
- Tablet B's battery went flat on the night of 2–3 April. When Josefa switched it on in the morning of 3 April the
  clock had gone back to 1 January 2019 and kept running from there; nobody noticed until the evening of 4 April,
  when Felipe set the date and time again from his phone (20:30 local). Everything they saved in between has 2019
  dates. The clock ran normally the whole time, it just started from the wrong date.

## Time in Chile
- America/Santiago was on summer time (UTC-3) until Saturday 4 April 2026 at 24:00, when clocks went back to
  23:00 (UTC-4). As an instant: the change is 2026-04-05T03:00:00Z. Before it local = UTC-3, from it local = UTC-4.
- Bag dates and times written in pencil, the lab's intake list and this itinerary are in local Chile time.

## Labels and vials
- Pre-printed QR labels, one per vial: BASIN-YY-NNN-L, e.g. VAL-26-017-B = Valdivia basin, 2026, stream 017,
  vial B. Stream numbers are per basin, so CRU and VAL can both have a 017.
- Vials per stream: A = Ephemeroptera, B = Plecoptera, C = Trichoptera (Surber, 250 µm, day), D = Aeglidae
  (night hand search with headlamps, only at some streams, usually after 21:00).
- One ODK form (muestras_bentos_2026, version 2026031801) per vial. The label is typed by hand from the vial; in
  the rain people type half of it (017-B) or misspell it.
- Discarded vials are written in the field notebook; copied to trip/descartes.csv.

## Exports
- Both tablets sent their forms to the museum's ODK Central on 7 April (museum Wi-Fi). Exported from Central as
  CSV, filtered by app user (tableta-A, tableta-B) → odk/tablet-A.csv, odk/tablet-B.csv.
- Lab intake: Ignacio (IM) and Valentina (VS) scanned the QR on every returned vial with the Zebra scanner into
  Excel and saved it as CSV (intake/recepcion_2026-04-08.csv). Some vials got scanned twice.
- trip/streams.csv: stream list with reference coordinates, land tenure and data-release consent (si / no /
  pendiente). Only "si" may be published.

## How I link vials to notes (rules from my old spreadsheet)
- Exact: the note's label is the vial's code (upper/lower case and spaces around it don't matter) and the note was
  taken on the bag date (the date pencilled on the bag, in the intake list).
- Two notes on that day carry the label: "conflict", with both note ids, no link.
- The label is only on notes of other days: "date mismatch".
- Partial labels (three digits, a dash and a letter, e.g. 017-B): the candidates are the vials whose code ends in it,
  bagged on the note's day and not already linked exactly. One candidate: link it, "partial". More: the note is
  "held" and its candidates are ranked by distance from the note's GPS to each stream's reference point in
  trip/streams.csv (show the metres).
- "By time", the old trick, last: for a vial whose code is in no note, take its sibling vials (same stream, same bag
  date) that linked by label and the earliest of their notes' times; pick the nearest note from the same tablet within
  30 minutes whose label is not a full code and matched nothing (a note waiting in review is not free). Otherwise
  "no note".

## Reviewing held notes
- One question per held note: its candidates by rank, or hold.
- Replaying a review: answers piped in, one line per held note (the candidate's number, or h to hold), or a
  decisions file, CSV note_key,choice (choice = a vial code or hold). A saved decision shows as "reviewed".

## Tablet B's clock (how to get the real times back)
- The reset notes are tablet B's notes stamped before 2026.
- For each waypoint in crew B's Garmin file, the earliest reset note within 150 m of it is an anchor;
  its offset = waypoint time - note time.
- The offset for all reset notes is the median of the anchors' offsets (whole seconds; a half rounds up).
  Inferred time = stamp + offset. Keep the original stamp and the device id.
