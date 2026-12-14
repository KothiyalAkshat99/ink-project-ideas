# Kinds, balances, roles

Version 1, March 2026.

A balance is kept for every pair (location, product), in the product's unit. Every pair that any entry names or
changes has a balance (it may be 0).

| Kind | Where (`location`) | Balance effect | `by` roles | witness | witness roles |
|---|---|---|---|---|---|
| RECEIVE | a pharmacy | + qty at the location | PHARM, PTECH | optional | PHARM, PTECH |
| ISSUE | a ward (the one receiving) | - qty at the pharmacy, + qty at the ward | PHARM, PTECH | required (the nurse receiving it) | RN, RM, ODP |
| ADMIN | a ward | - qty at the ward | RN, RM, ODP, DR | required | RN, RM, ODP, DR, PHARM |
| RETURN | a ward (the one returning) | - qty at the ward, + qty at the pharmacy | RN, RM, ODP | required | PHARM, PTECH |
| DESTROY | any | - qty at the location | PHARM | required | AW (authorised witness appointed by the CD accountable officer) |
| CHECK | any | none: `qty` is what was counted | RN, RM, ODP, PHARM, PTECH | required | RN, RM, ODP, PHARM, PTECH |

There is one pharmacy (PHARM) for now; ISSUE and RETURN always go to and from it.

A CHECK is the two-person stock count. It never changes the balance. If the count differs from the balance at that
point of the register it is a discrepancy, which the ward manager and pharmacy investigate; the register only records
it.

Roles in staff.csv: PHARM pharmacist, PTECH pharmacy technician, RN registered nurse, RM registered midwife, ODP
operating department practitioner, DR doctor, AW authorised witness.
