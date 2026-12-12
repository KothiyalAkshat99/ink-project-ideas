# As-run log, playout system A (master control: Kids, Cooking, Motoring)

One XML file per channel per calendar date: asrun/<CHANNEL>/<CHANNEL>_asrun_<YYYY-MM-DD>.xml. Root <AsRunLog
channel date system fps>, one <Event> per event played or skipped, in time order:
HouseId, Class (COMM commercial, PROMO, BB billboard, PROG programme), Title, ActualStart (date and HH:MM:SS:FF,
local time), ActualDuration (HH:MM:SS:FF), Status (PLAYED or SKIPPED). A break dropped by the operator may appear as
SKIPPED events or not at all.
