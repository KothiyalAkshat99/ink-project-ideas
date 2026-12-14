# Scenario comparison (Elif, June 2025)

For the paper: the same arrival list under two scenarios, side by side: per group (all, southbound, northbound,
restricted, dangerous, other) ships, mean wait and max wait, and the difference. The first comparison is the
one-way threshold: 200 m (temel_kilavuzlu.ini) against 150 m (esik150.ini) on January 2025.

Seeded traffic: for runs without an arrival list, draw arrivals per day from data/trafik_oranlari.csv (ships per day
as a Poisson count, uniform minutes of the day, entrance N or S with equal chance, dangerous with the month's share;
LOA, speed and type as in the January list). The same seed must give the same traffic.
