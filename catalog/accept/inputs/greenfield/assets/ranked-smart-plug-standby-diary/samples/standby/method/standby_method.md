# Standby measurement method (agency notes, my own words, rev. 3, Jan 2026)

How we decide a low-power reading on the bench is good enough to report. Based on how we read the sampling method
in IEC 62301 Ed. 2 (clause 5.3), simplified for our survey. This is OUR procedure, not the standard's text.

1. Bench meter: Yokogawa WT310E, update 0.5 s (0.2 s for quick looks), logged by the Pi logger.
2. The low-power period is everything after the last reading at or above 12 W (the appliance was switched off
   or sent to standby by the remote at that point). It must be at least 15 minutes long, otherwise: "too short,
   measure again".
3. Throw away the first third of the period (warm-up, settling).
4. Split what is left into two halves by sample count.
5. Reported power = average of everything left after step 3.
6. Stability:
   - if the reported power is 1 W or less: the two half averages may differ by at most 0.010 W, and the
     least-squares slope over the kept part may be at most 0.010 W per hour (either direction);
   - above 1 W: both limits are 1 % of the reported power (W and W per hour).
   Both must hold. If not: "unstable", report no value, measure longer.
7. Overrange readings (the meter writes 9.91E+37) are not readings. Drop them, do not count them.
8. Report power to 3 decimals, the slope to 4.
