# La cola de la manana (Rosa, setiembre 2025)

From 06:30 the eight windows of toma de muestras send orders at the same time; on Mondays a school or company group
arrives at one window and its forty orders used to block the other seven.

Simulation (to size the TOMA pool before buying printers): orders with a window (1-8) and an arrival time in ms.
- Each part waits in its pool's queue under its window. When a printer of the pool is free, the pool serves the
  windows in turn: the next window after the one served last (by number, wrapping) that has a waiting part, its
  oldest part first; the free printer with the lowest position in the pool takes it.
- Printing time of a label: base by model (ZD421 1100 ms, GK420d 1500 ms, ZT230 900 ms) + h mod 300, and + 45000 ms
  (a jam) when h mod 97 = 0, where h = splitmix64(seed * 1000003 + p * 10007 + n) with p the printer's position in
  printers.csv (1-based) and n the label's number on that printer (1-based), all modulo 2^64.
  splitmix64(x): z = x + 0x9E3779B97F4A7C15; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9;
  z = (z ^ (z >> 27)) * 0x94D049BB133111EB; return z ^ (z >> 31) (64-bit wrapping).
- At the same instant: printers that finish first (by position), then arrivals (in file order), then assignments.
- A part's printing time is the sum of its labels'. Output per part: order_id, pool, window, printer, arrive_ms,
  start_ms, end_ms; per window: parts, total and max wait (start - arrive).

The real thing: eight windows submit at once to the daemon; every order's part must still come out together, in
order of draw, on one printer, never mixed with another order's labels.
