# Traffic system: make-good import file

Plain text, one line per booking, fields separated by "|":
MG|<proposal_id>|<BreakId>|<HouseId>|<Advertiser>|<duration in seconds>|<booked by>
File name traffic-import/makegoods_<YYYYMMDD-HHMM>.txt. The traffic system books every line it reads.
