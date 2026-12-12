# Reconciling spots (Jules, ops procedure draft)

- A scheduled SPOT matches a PLAYED commercial in the as-run with the same house ID whose actual start is within 30
  minutes of the scheduled start. Matches are one-to-one; when a copy plays several times, the pairs closest in time
  win (smallest absolute difference first).
- Status: `aired` if the actual start is within 60 seconds of the scheduled start, `early` / `late` beyond that,
  `missed` if nothing matches. A PLAYED commercial that matches nothing is `unscheduled`.
- Output per channel per day: recon/<CHANNEL>_<YYYYMMDD>_spots.csv with columns
  event_no,house_id,scheduled,actual,offset_s,status. Times as HH:MM:SS:FF on the schedule's clock; offset_s is
  actual minus scheduled in seconds, two decimals; actual and offset_s empty for missed spots. Unscheduled
  commercials are listed separately with their house ID and time.
