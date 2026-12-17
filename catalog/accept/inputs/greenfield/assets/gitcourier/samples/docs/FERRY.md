# The ferry

    # who travels      from        to          days      leaves  arrives
    trip ferry         apia        salelologa  Mon-Sat   08:00   09:40
    trip ferry         salelologa  apia        Mon-Sat   14:00   15:40
    trip Sefo          apia        manono      Tue,Fri   10:00   10:50
    trip canoe         manono      apolima     Wed       07:30   08:10
    no 2026-06-01 Independence Day
    no 2026-06-10 ferry

A file like this. Days as `Mon`, `Mon-Sat`, `Tue,Fri`; arriving earlier than leaving means on the next day. `no DAY` and a remark: nothing travels that leaves on this day; if the remark is the name of a traveller, only this one does not. Every trip takes a stick along, with a letter of the school where it starts, as it is when it leaves; whoever arrives reads it at once and can send it on from this minute, with a trip that leaves in the same minute too.

## When does it arrive

`gitcourier plan FILE --from apia --at "2026-06-01 07:00"`: what is in Apia at this moment, when is it where? All schools in the file, by time of arrival, then by name:

    apia        2026-06-01 07:00
    salelologa  2026-06-02 09:40  ferry
    manono      2026-06-02 10:50  Sefo
    apolima     2026-06-03 08:10  Sefo, canoe

Names in 12. Behind the time the travellers on the way. Are there several ways that arrive at the same time: the one with fewer trips, then the one whose trips, compared from the first on, stand further up in the file. Not within 60 days: `never`, at the end, by name.

## And when do I know

That it has arrived is something I know when a letter from there is back, by whatever way. `--known`: behind each line but the first ` known 2026-06-04 15:40`, or ` known never`: the moment at which a letter that this school has written at its arrival or later is in Apia, at the earliest. 60 days from the arrival.

## By when

`gitcourier plan FILE --from apia --by "2026-06-15 07:30"`: for each school the last moment at which something can be ready in Apia and still be there in time: `apolima     2026-06-09 10:00  Sefo, canoe`; the latest first, then by name, apia itself with the moment itself. Not within 60 days before: `never`. And below, after an empty line, `all         2026-06-09 10:00`, name in 12 as well: the one for all of them, or `never` if one of them has it. The way is the one that `--at` gives for this moment.
