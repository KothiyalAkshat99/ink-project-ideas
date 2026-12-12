# As-run log, playout system B (Documentaries, Classic Films; moved to the new playout centre in April)

Text, one file per channel per UTC date: asrun/<CHANNEL>/<CHANNEL>_<YYYYMMDD>_utc.log. A first comment line, then one
line per event: time|house_id|class|duration|result|title. time is UTC (YYYY-MM-DD HH:MM:SS.cc, centiseconds),
class AD (commercial), PRM (promo), SPN (sponsor billboard), PGM (programme); duration in frames at 25 fps; result
OK or NOT PLAYED. The UK is on BST (UTC+1) from 29 March to 25 October 2026.
