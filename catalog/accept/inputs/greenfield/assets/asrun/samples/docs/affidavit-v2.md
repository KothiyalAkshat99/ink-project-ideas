# Affidavit of broadcast, format 2 (requested by Harbour Media Agency from May 2026)

Plain text per advertiser per week:
`AFFIDAVIT OF BROADCAST`, `format: 2`, `advertiser: <name>`, `week: <ISO week, e.g. 2026-W16>`, a blank line, a CSV
block with header channel,broadcast_day,break_id,position,scheduled,aired_utc,house_id,product,booked_s,aired_s, one
line per spot that aired (sorted by channel, broadcast day, scheduled time), a blank line and `spots: <n>`.
aired_utc is ISO 8601 UTC with centiseconds and a Z (YYYY-MM-DDTHH:MM:SS.ccZ); aired_s two decimals.
Agencies not on format 2 keep receiving v1, byte for byte as before.
