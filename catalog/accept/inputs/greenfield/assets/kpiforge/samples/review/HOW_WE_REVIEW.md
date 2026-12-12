# Weekly worst-cell review

Monday 10:00, optimisation crew + me. We go through last week (Monday to Sunday, Prague time).

- The list: cells that were bad on enough days (thresholds.toml), worst first by impact = how many failures the
  cell caused over the whole week (a cell at 97 % with 40,000 attempts hurts more than one at 90 % with 600).
- Cells in exclusions.csv are under planned work for those days: those days do not count for the cell.
- For each listed cell we also look at its busy hour: per day, the local hour with the most DL traffic, and the KPI
  in that hour.
- The crew imports the list as tickets (CSV, one row per cell and KPI: cell, site, cluster, kpi, bad_days,
  worst_day, worst_value, impact).
- A per-cluster table for the week goes on top of the Markdown summary I send to the regional managers.
