# Affidavit of broadcast, format v1 (what agencies receive)

Plain text per advertiser per week:
line 1 `AFFIDAVIT OF BROADCAST v1`, line 2 `Advertiser: <name>`, line 3 `Week: <first day> to <last day>`, a blank line,
then a CSV block with header channel,broadcast_day,scheduled,aired,house_id,product,duration_s and one line per spot
that aired (sorted by channel, broadcast day, scheduled time), a blank line and `Total spots aired: <n>`.
Times HH:MM:SS:FF on the broadcast-day clock; duration_s is the booked length.
