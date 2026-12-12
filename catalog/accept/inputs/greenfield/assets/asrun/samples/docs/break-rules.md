# Break-level checks (sales and traffic, agreed March 2026)

Per break: the actual start of its first spot, the offset from the scheduled break start, spots scheduled and aired.
Per spot that aired: `truncated` if it ran more than one second shorter than booked and the break was cut (the next
event started before the spot's full length); `short-copy` if the copy itself was 10 seconds shorter than booked
(wrong copy version); `reordered` on the break if its spots aired in a different order from their positions.
Output: breaks/<CHANNEL>_<YYYYMMDD>_breaks.csv (break_id,scheduled,actual,offset_s,spots_scheduled,spots_aired,issues)
and breaks/<CHANNEL>_<YYYYMMDD>_spot_issues.csv (event_no,house_id,issue,booked_s,aired_s).
