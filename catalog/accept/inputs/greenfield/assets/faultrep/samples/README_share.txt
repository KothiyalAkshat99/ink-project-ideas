Protection recordings share (\\fileserv\protection\recordings), working copy
==========================================================================

drop/<yyyy-mm>/   whatever the relays' disturbance recorders pushed that month (SCADA file transfer).
                  SEL-751 feeder relays (Elmwood, Harlow Road) name files the IEEE C37.232 way:
                  yymmdd,hhmmssmmm,tz,station,device,company.cfg/.dat. Old relays send ASCII DAT, the newer
                  firmware sends BINARY. Re-sent files land in a 'resent' subfolder - same content.
relays.csv        the relay list from the asset system: one row per relay, CT and VT ratios as primary/secondary,
                  the relay upstream of each feeder (the transformer incomer), the breaker it trips.
settings/         settings change orders as issued (one text file per change order) and the curve sheet.
field/, notes/    reports and notes from the field and the team.

Times in the recordings are local (AEST, +10). The network is 11 kV, 50 Hz. Rated CT primary current is
the first number of the CT ratio.
