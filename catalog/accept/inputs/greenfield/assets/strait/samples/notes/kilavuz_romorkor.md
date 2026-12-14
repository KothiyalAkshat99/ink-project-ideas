# Pilots and tugs (Elif, after the meeting with the pilots' association, April 2025)

Pilots
- Two pilot stations: north (Rumeli Feneri) and south (Ahırkapı). Pool sizes in the scenario ([pilots] north/south).
- A ship of loa_m >= [pilots] loa_m needs a pilot from the station at its entrance. Without a free pilot it waits.
- The pilot leaves the ship at the other end and drives back: free again at their own station return_min minutes
  after the ship's exit.

Tugs
- One tug pool ([tugs] count). A ship of loa_m >= [tugs] loa_m, or with dangerous cargo, needs one escort tug.
- The tug is free again return_min minutes after the ship's exit (it returns to the pool, wherever that is).

Pool sizes and times are in senaryolar/kilavuzlu.ini. Both are extra conditions for a start (rule 4 and 5).
A scenario without a [pilots] or [tugs] section does not model them (senaryolar/temel.ini keeps its results).
