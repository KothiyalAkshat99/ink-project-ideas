# How I compute water levels and hydroperiod (Mateo, for the grant method note)

- Leveloggers record total pressure as LEVEL (metres or feet of water, see UNIT in the header). The Barologger
  records air pressure (kPa in our exports). 1 kPa = 0.101972 m of water; 1 ft = 0.3048 m.
- Water above the sensor = logger LEVEL (m) - barologger (m), matched on the same timestamp. If the Barologger has no
  reading at that time, interpolate linearly between its neighbours when they are at most 6 hours apart; otherwise
  the logger reading cannot be compensated and counts as missing.
- Sensor elevation = top of casing elevation - cable length (survey.csv). Water-surface elevation (WSE) = sensor
  elevation + water above the sensor.
- Wet = WSE at or above the threshold elevation. Each reading stands for the 15 minutes starting at its timestamp.
  An inundated interval is a run of consecutive wet 15-minute slots.
- Missing slots (no reading, or no compensation) are never filled with guesses: the lower estimate counts them dry,
  the upper estimate counts them wet. Report both.
- A basin with several cells: a slot is wet for the basin if any cell with a reading is wet (each cell against its
  own threshold). Lower estimate: cells without a reading count dry; upper: they count wet. Overlapping wet slots
  count once.
- Coverage = slots with a usable reading / slots in the period, in percent.
- Days inundated = wet hours / 24.
