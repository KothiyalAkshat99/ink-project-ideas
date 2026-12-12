# KPI formulas: what I want to be able to write

Notes for kpiforge's formula files (`*.kf`). Ported by hand from the PMX formula screens, October 2026.

One KPI per definition:

    kpi rrc_setup_sr "RRC setup success rate" unit % =
        100 * sum(RRC.ConnEstabSucc.*) / sum(RRC.ConnEstabAtt.*)

- `kpi <name> ["title"] [unit <unit>] = <formula>`; the formula may go on over indented lines. `#` starts a comment.
- Counter names are the names in the PM files (Valtek: TS 32.425 names). They have dots and sometimes hyphens
  (`RRC.ConnEstabAtt.mo-Data`), so a minus sign always has a space before it.
- `sum(RRC.ConnEstabAtt.*)` adds the subcounters of a family (one per cause or per QCI). Valtek also sends a
  `.Sum` subcounter; that one is their own total and is NOT part of the family.
- `+ - * /`, brackets, numbers, `min(a, b)`, `max(a, b)`.
- Dividing by zero gives no value (empty in the output), never 0 and never infinity. No value in, no value out.
- A KPI can use another KPI by name (`call_setup_sr = rrc_setup_sr * erab_setup_sr / 100`).
- `period_s` is the length of the period the data covers, in seconds (900 per quarter-hour that arrived).

How a KPI is computed for an hour, a day or a week (and later a site or the whole network):
first the counters are added up over the period, then the formula is applied. Ratio of sums, never the average of
the quarter-hour ratios. Counters that are not counts (the GAUGE and MAX types in the Valtek counter list) are not
added: a GAUGE is averaged over the quarters, a MAX takes the highest quarter. A KPI that uses another KPI uses that
KPI's value for the same period.
