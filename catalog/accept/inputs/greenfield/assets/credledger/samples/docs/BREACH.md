# Breach records and rotation state — v1 (June 2026)

Written with Jun (privacy officer). PIPEDA, s. 10.3, and the Breach of Security Safeguards Regulations, s. 6: we
must keep a record of **every** breach of security safeguards involving personal information under our control,
reportable or not, for **24 months after the day we determined the breach occurred**, and give it to the Office of
the Privacy Commissioner (OPC) on request. Where there is a real risk of significant harm (RROSH) we report to the
OPC and notify the individuals as soon as feasible. Jun decides which exposures are breaches; credl keeps the record.

## Rotation state

- `credl rotated --inv INV --cred ID --at YYYY-MM-DD` → `rotated ID on DATE`. A rotated credential leaves the plan.
  Unknown id → `refused: unknown credential ID` (stderr, exit 2).
- `credl status --inv INV --csv OUT` → `cred,state,since` for every credential, sorted by cred: state `rotated`
  since the rotation date, or `open` since first_seen.

## Breach records

- `credl breach record --inv INV --cred ID --determined YYYY-MM-DD --rrosh yes|no` →
  `recorded B-YYYY-NNNN keep until YYYY-MM-DD`. Ids count per year of determination in the order recorded
  (`B-2026-0001`, `B-2026-0002`, …). Unknown credential → refused as above.
- keep until = the determination day plus 24 calendar months; if that month is shorter, its last day
  (determined 2024-02-29 → keep until 2026-02-28).
- `credl breach report --inv INV --id B-... --date YYYY-MM-DD` → `reported ID to the OPC on DATE`. A date before the
  determination is refused (`refused: ID was determined on DATE`); an unknown id is refused.
- `credl breach list --inv INV --asof YYYY-MM-DD --csv OUT` → `id,cred,determined,rrosh,reported,keep_until,status`
  sorted by year then number; reported empty until reported; status `expired` when asof is after keep_until,
  otherwise `report_due` when rrosh is yes and it was never reported, otherwise `kept`. On keep_until itself the
  record is still kept.
- `credl breach purge --inv INV --asof YYYY-MM-DD` deletes the expired records and nothing else →
  `purged N, kept M`.

All dates are Toronto calendar dates. Nothing here may ever be deleted before its keep-until day — that would be the
compliance problem we are trying to avoid.
