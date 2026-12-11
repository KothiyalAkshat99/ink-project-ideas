Occultation 2026-11-14, Okhotsk group -- conventions for the timing (K. Mori)

* All times UTC, seconds. Station recordings are in recordings/, the station list with Occult's predicted
  mid-times is stations.csv.
* Every timestamp in our files is the START of the exposure. Exposure = 1/fps for video; EXPTIME for FITS.
  Report times of frames at MID-exposure.
* 1PPS LED: lit for the first 100 ms of every UTC second while switched on. The first frame that shows it
  contains the start of a second; how bright it is tells how much of the exposure came after that start.
* PC clocks: offset = PC time - UTC (positive: PC ahead). Drift in ms per minute.
* PyMovie CSVs: FrameNum, timeInfo [HH:MM:SS.ffff] from the VTI; empty timeInfo = no time inserter.
* FITS: DATE-OBS is exposure start in the scale named by TIMESYS (UTC or GPS; GPS - UTC = 18 s).
  Target star near pixel (10, 9), LED spot near (3, 14) (1-based x, y).
* D = disappearance, R = reappearance (UTC), mid = (D + R) / 2. Uncertainty: 1-sigma.
