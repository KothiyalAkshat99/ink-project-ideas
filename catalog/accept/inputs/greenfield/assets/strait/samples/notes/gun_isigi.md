# Daylight rule for dangerous cargo (Elif, May 2025)

A ship with dangerous cargo may start only in daylight and must be out of the strait before dark, on the same local
(Europe/Istanbul) calendar day:  sunrise <= start  and  start + transit <= sunset.

Switched on per scenario: [rules] daylight_dangerous = yes (absent means off, so the older scenarios keep their
results). The scenarios from now on have it.

Sunrise and sunset: the NOAA solar calculator formulas, evaluated once per local date D at 12:00 UTC of D, at
latitude 41.10 N, longitude 29.06 E (Kandilli), zenith 90.833 degrees:
  JD = Julian day of D 12:00 UTC;  T = (JD - 2451545) / 36525
  L0 = 280.46646 + T(36000.76983 + 0.0003032 T)  (mod 360);  M = 357.52911 + T(35999.05029 - 0.0001537 T)
  e = 0.016708634 - T(0.000042037 + 0.0000001267 T)
  C = sin(M)(1.914602 - T(0.004817 + 0.000014 T)) + sin(2M)(0.019993 - 0.000101 T) + sin(3M) 0.000289
  lambda = L0 + C - 0.00569 - 0.00478 sin(125.04 - 1934.136 T)
  eps = 23 + (26 + (21.448 - T(46.815 + T(0.00059 - 0.001813 T)))/60)/60 + 0.00256 cos(125.04 - 1934.136 T)
  decl = asin(sin(eps) sin(lambda));  y = tan(eps/2)^2
  EqT (minutes) = 4 deg(y sin 2L0 - 2e sin M + 4ey sin M cos 2L0 - y^2/2 sin 4L0 - 5/4 e^2 sin 2M)
  HA = acos(cos(90.833) / (cos(lat) cos(decl)) - tan(lat) tan(decl))   (degrees)
  sunrise = 720 - 4 (lon + HA) - EqT,  sunset = 720 - 4 (lon - HA) - EqT   (minutes after 00:00 UTC of D)
Round sunrise UP and sunset DOWN to whole minutes.

The faculty's data go back to 2015: local time in Istanbul is NOT always UTC+3. The tz database rules for
Europe/Istanbul are in notes/tz_istanbul_tzdata2025b.txt (Turkey moved the 2015 autumn change to 8 November and
stayed on +03 from 7 September 2016).

Year-end report: for every local calendar year the run touches (from the first arrival to the last start): transits started in that year, and the ships still
waiting at local midnight at the end of 31 December (carried over), with their waiting minutes up to midnight.
