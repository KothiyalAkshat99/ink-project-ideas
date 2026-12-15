# Schedule block (Youssef, January 2026)

The irrigation application writes the farm's schedule into the schedule block (0x12000) whenever the agronomist
changes it on the farm's app. The text below is what the block holds (NUL-padded to the sector); it is the same
file the field team keeps per farm (schedules/).

    # comment
    offset +01:00                     # legal time minus UTC; Morocco keeps +01:00 all year (but see below)
    window NAME DAYS HH:MM MINUTES    # an irrigation window in local time
    # DAYS: daily, or a comma list of mon,tue,wed,thu,fri,sat,sun (the day the window starts)

A window may run past midnight (the canal turn on Wednesday evening runs into Thursday). Windows may overlap.

**The rule:** an update is never swapped in while water may be moving. The pump and valves need 15 minutes to prime
before a window opens, so a swap is blocked from 15 minutes before a window starts until it ends. A reboot during a
blocked time boots the current image and leaves the update pending; the next reboot outside the windows swaps it.
A crash or reboot of an image on trial is not a swap and is never blocked.

Note for me: the offset is fixed for now. Ramadan moves the legal time back to UTC+00:00 for a month every year; our
units have only been sold since June 2025, so it has not bitten yet.
