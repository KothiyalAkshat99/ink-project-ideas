# 2. When ZESA is there, and when the inverter says no

In the day file: `05:00 zesa on`, `06:20 zesa off`. At 00:00 it is off. (It mostly is.)

While it is on, the public supply carries the loads, all of them, up to 5000 W; more than that and the house is dark for that minute. The sun goes into the battery as if load were 0, and on top the charger puts in 600 W (its 85 in 100 stay: add (sun + 600) x 85 / 100). `bought` = what loads and charger took, the charger only as far as there was room: charger watts count whole in every minute in which the battery is not full at the beginning of the minute, otherwise 0.

**Inverter.** If ZESA is off and load is more than the inverter's watts, it trips: that minute is dark, as in DAY.md 3, even if the sun shines.

After `spilled` there is then one more line, only if there was a minute with ZESA: `bought 2310 Wh`.
