# Liquids, units and exact quantities

Version 3, April 2026.

From April the register holds oral liquids (formulary export `formulary-2026-04.csv`, unit `mL`). The bound liquid
pages were where most of last year's discrepancies came from, so quantities must be exact: decimal or rational
arithmetic everywhere, never binary floating point. A balance that is 37.35 mL is 37.35, and a CHECK that counts
37.35 mL against it is not a discrepancy.

## Strength

| `strength` | Unit | Content |
|---|---|---|
| `10 mg` | tab, cap, amp | 10 mg per tablet, capsule or ampoule |
| `10 mg/1 mL`, `1 mg/2 mL` | amp | the ampoule's whole content: 10 mg, 1 mg |
| `10 mg/5 mL`, `100 mg/5 mL` | mL | 2 mg per mL, 20 mg per mL |
| `1 mg/mL`, `10 mg/mL` | mL | 1 mg per mL, 10 mg per mL |
| `25 microgram/h` | patch | a rate, not an amount: patches have no mg content |

1 mg = 1000 microgram. Morphine 10 mg/5 mL and morphine 100 mg/5 mL concentrate are different products with
different pages and balances; so are oxycodone 5 mg/5 mL and 10 mg/mL. Mixing them is the error that matters most.

## Quantities

- Count products (tab, cap, amp, patch): the product's own unit and a whole number, as before.
- mL products: either `mL` with at most two decimal places (`2.5 mL`, `0.15 mL`), or the dose in `mg` or `microgram`,
  which the register turns into mL with the product's strength. The result must be exact to two decimal places
  (0.01 mL is the finest an oral syringe reads): `5 mg` of 100 mg/5 mL is 0.25 mL; `2.5 mg` of it would be 0.125 mL
  and is refused with `E_UNITS` (the nurse must record the measured volume).
- `mg` or `microgram` on a count product is `E_UNITS`.

The register stores `qty` as the tablet sent it (the signature covers it); balances are kept in the product's unit.

## WASTE

New kind for liquids drawn up and not given: `WASTE` at a ward, mL products only (`E_UNITS` otherwise), - qty at the
ward, witness required; roles as ADMIN.

## cdl totals --reg REG --csv OUT

```
location,drug,mg
```

For every location and drug: the sum over that drug's products with an mg content of balance times content, in mg.
One row for each (location, drug) that has at least one such product with a balance row, sorted by location code then
drug name. Patches are left out. Same number format as REPORTS.md.
