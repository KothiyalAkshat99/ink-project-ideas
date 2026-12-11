# Data desk style notes: chart descriptions (alt text and long descriptions)

Last edited by Gethin, October 2026. Applies to every chart we publish in English and Welsh.

## Alt text (short description)
- Say what the chart is (line chart, bar chart), what it measures and where, and the period it covers.
- Give the highest and lowest points with their periods, then the latest figure.
- Answer the reporter's question (their note sits next to the chart) in one sentence.
- Numbers to one decimal place, as published. Use "%" in English and "y cant" in Welsh.
- A change in a rate is in **percentage points** ("down 1.9 percentage points"), never "%".
- Keep it under 300 characters where possible; long detail goes in the long description.

## ONS Labour Force Survey periods
- LFS headline figures are rolling three-month averages. In ONS time-series downloads (the CDID files, e.g. YCNM)
  each three-month period is labelled by its **middle month**: "2026 AUG" is July to September 2026.
- Our tidy CSVs keep that label as `period` (2026-08). Always write the full period: "July to September 2026",
  never "August 2026" or "September 2026" on its own.
- Quarterly rows ("2026 Q3") are calendar quarters: July to September 2026.
- Annual rows are calendar-year averages.

## Missing values
- A blank cell, `[x]` (not published) or `..` (not available) is a gap, not a zero. Say the figure was not
  published. Never compare with a gap.
- A real `0` is a value: "no services were cancelled".

## Welsh
- Month names: see terms/termau.csv. After "o", "i", "at" and "hyd at" the month takes the soft mutation
  (o Fehefin i Fedi, hyd at Orffennaf). After "yn"/"ym" the nasal mutation can appear (yng Ngorffennaf).
- "percentage points" = "pwynt canran"; "per cent" = "y cant".
- The Welsh text must carry exactly the same numbers and periods as the English one.

## Chart titles
- English title in the spec's `title`; Welsh title in `usermeta.title_cy`.
