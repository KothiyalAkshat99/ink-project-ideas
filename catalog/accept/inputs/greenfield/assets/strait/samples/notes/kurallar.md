# Transit rules for the simulator (Elif, March 2025; from the 1998 Turkish Straits traffic regulation as the
# group models it, and the faculty's current table)

Time
- Arrival lists give local time with its UTC offset (ISO 8601). Work in whole minutes.
- Every output time is Istanbul local time with its offset, minute precision.

The strait
- Five sections from south (Ahırkapı) to north (Rumeli Feneri), lengths in data/bogaz_kesimleri.csv, 17.0 nm.
- Surface current per section and month in data/akinti_aylik.csv, knots, positive = flowing south.
- Ships entering at N (Black Sea side) go south: speed over ground = speed through water + current.
  Ships entering at S (Marmara side) go north: speed over ground = speed through water - current.
- Transit time = sum over sections of length / speed over ground, in minutes, rounded UP to a whole minute,
  with the current of the month (Istanbul local) in which the ship starts.

When a waiting ship may start at minute t
1. it has arrived (arrival <= t);
2. separation: at least separation_min minutes since the last start in its own direction;
3. one-way: a restricted ship (loa_m >= large_loa_m, or dangerous cargo) may not start while a restricted ship of
   the opposite direction is in the strait (started at or before t and exit after t);
4. (more rules come later: pilots, tugs, daylight.)

Dispatch
- At every minute, go through the waiting ships in order of arrival time, then ship_id, and start every ship whose
  conditions hold, one after the other (a start counts for the ships after it in the same minute).
- A ship that cannot start does not hold up the ships behind it.
- A ship that starts at t is in the strait from t until t + transit time (its exit).
- A ship that would make less than 2 knots over ground in any section cannot transit: report it and leave it out
  of the run (it never starts).

Output: per ship start, exit and wait (start - arrival, minutes); summary per group: all, southbound, northbound,
restricted, dangerous, other: ships, mean and max wait.
