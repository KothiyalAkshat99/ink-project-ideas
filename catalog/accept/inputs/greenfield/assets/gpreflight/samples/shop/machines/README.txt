Machine profiles - how to read them (Ines, March 2026)

One TOML file per machine, named after the machine and its shop number (M03 = bay 1 VF-2, etc.).

Coordinates
- [travel] is in MACHINE coordinates of the spindle gauge line (mills) or the turret reference (lathes), in
  the machine's own units. Home is the top of each range unless [home] says otherwise (Haas and Fanuc mills:
  X0 Y0 Z0 at home, travel goes negative).
- Work offsets (G54..G59) on the setup sheet are the machine position of part zero with a zero-length tool,
  so with G43 Hn active:  machine Z (gauge line) = program Z + G54 Z + measured length of Hn.
  Without G43 (or after G49) the length is not added. Sinumerik: D1 on the DMG does what G43 does.
- Mill tool lengths are positive numbers, gauge line to tip, as the setter measures them.
- Lathes: X is programmed as a DIAMETER, the travel is a radius from the spindle centreline; tool offsets are
  in the turret, so the lathe check is on the tool tip.

Rates and times (for the cycle-time estimate; no acceleration, the shop's numbers)
- Rapids: each axis moves at its own [rapid] rate, the move takes as long as the slowest axis needs.
- Feeds: programmed F along the path (arcs by their length, helix included), never above [feed] max_cut.
- Tool change: [toolchanger] change_s per M6 (lathe: index_s per turret index).
- Peck cycles: G83 goes back to R after every peck and rapids down to g83_clearance above the last depth;
  G73 backs off g73_retract after every peck. Dwell P is in seconds or milliseconds as [cycles] dwell_p says
  (a P with a decimal point is always seconds).

Numbers
- integer_input = "units": X2 means 2 inches / 2 mm.  "least-increment": a number without a decimal point is
  counted in least_increment steps (the Doosans: X25000 = 25.000 mm). F, S, T, H, N, L, K are always plain.
- Arc radius tolerance: start and end radius (or the R and the chord) may disagree by [tolerance] arc_radius.
