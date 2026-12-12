# Traffic system: daily playlist export (what the traffic team sends master control)

One CSV per channel per day in traffic/<CHANNEL>/<CHANNEL>_<YYYYMMDD>.csv, UTF-8, comma-separated, header row.

| Column | Content |
|---|---|
| BroadcastDay | the day the playlist belongs to (YYYY-MM-DD) |
| EventNo | running number within the playlist |
| BreakId | the commercial break the event sits in (blank for programmes and billboards) |
| Position | position in the break, 1 = first |
| Start | scheduled start, HH:MM:SS:FF at 25 frames per second |
| Duration | HH:MM:SS:FF |
| HouseId | the house number of the material (copy) to play; the same copy can play several times a day |
| EventType | PROG, SPOT, PROMO, BILLBOARD |
| Advertiser, Product, Category, Campaign | for spots; Category is the product category used for separation |
| Daypart | BT 06-09, DT 09-17, PT 17-23, LN 23 onwards |
| Programme | the programme the event belongs to or follows |
