# How we state uncertainty (agreed with the PI, for the funder report)

- Everything is 1-sigma unless a line says otherwise.
- Emlid's Easting/Northing RMS are taken as 1-sigma, but never below 0.010 m per axis (the rover is optimistic).
- The frame tie of a visit is a shift: the mean over the benchmarks used of (known - measured), easting and northing
  separately. Its variance per axis is the sum of the benchmarks' measured variances divided by (number used)^2.
  (The benchmark coordinates' own error is ignored here; covariance.toml says how to treat it.)
- Displacement of a stake = (later point + later tie) - (earlier point + earlier tie). Its variance per axis = the two
  point variances + the two tie variances. Distance = horizontal length of the displacement; its sigma is the
  displacement covariance projected on the direction of motion.
- Time of a point = middle of its averaging window (Averaging start/end, UTC). Days between the two points of the
  stake; a year is 365.25 days.
- A point whose Solution status is not FIX is kept and flagged, but left out of every glacier mean.
- Error ellipses on maps: 95 % (scale the 1-sigma ellipse by 2.4477).
