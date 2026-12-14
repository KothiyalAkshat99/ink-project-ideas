# palletplan assets (card ranked-interchange-pallet-fit-viewer) — Liam's wms/, master/, plans/ and notes/ folders

Everything is generated (own work, CC0) by `gen/build_all.py` (stdlib). The SKU master holds 23 invented convenience
products (fictional brands) on ISO case modules 600 x 400, 400 x 300 and 300 x 200 mm with plausible weights, units per
case, this-way-up flags, maximum top loads and a BOTTOM_ONLY rule for glass; one 1.7 m parasol carton that cannot stand
upright on any pallet. WMS order exports are semicolon CSV with CRLF (OrderNo; Route; Stop; StoreCode; StoreName; SKU;
Qty; UOM CS/EA; PalletType; DeliveryDate). Store names are invented. `gen/refpack.py` is a reference column packer
that proves each order set can be planned under all rules (asserted with `check_inputs/plancheck.py` at build time)
and gives pallet-count ceilings; its plans for the checked days stay in `truth/`. The approved plan in `plans/` is the
reference packer's plan for last week's R12 orders (12 May; those orders are not shipped as a fixture).

Regenerate (from this folder): `python3 -I gen/build_all.py` (about 2 s).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/master/sku_master.csv`, `samples/master/pallets.json` | SKU master; EUR (1200 x 800, deck 144, 1800, 750 kg) and UK (1200 x 1000, deck 150, 1800, 900 kg) | s1+ | generated | CC0 | 3 KB | build_all |
| `samples/wms/orders_2026-05-12.csv` | 6 stores; EA and CS lines; one split case (30 EA cornflakes) | s1, s2 | seed 512 | CC0 | 3 KB | build_all |
| `samples/wms/orders_2026-05-13.csv` | parasol line; two stores on UK pallets | s3 | seed 513 | CC0 | 2 KB | build_all |
| `samples/wms/orders_2026-05-14.csv` | route R11, 3 drops, glass/eggs/crisps/tissue | s4, s5 | seed 514 | CC0 | 2 KB | build_all |
| `samples/wms/route_R12_2026-05-19.csv` | route R12, 4 drops, 260 cartons | s6, s7, s10 | seed 519 | CC0 | 3 KB | build_all |
| `samples/plans/R12_2026-05-12_approved.csv`, `samples/plans/cog_example_R12-06.csv` | last week's approved plan; the pallet Liam worked out by hand | s7, s9 | seed 518 + refpack | CC0 | 25 KB | build_all |
| `samples/wms/orders_week22.csv` | week 22, routes R20–R24, 825 cartons | s8 | seed 521 | CC0 | 12 KB | build_all |
| `samples/master/sku_master_v2.csv`, `samples/wms/route_R12_2026-05-26.csv` | cola tray 300 → 310 mm; CAN-ORG-24 without height | s9 | generated | CC0 | 3 KB | build_all |
| `samples/notes/plan_csv_format.txt` | the plan file layout and physical rules Liam wrote down (added 2026-12-14, front-load fix: the S2 opener points here instead of restating them) | s2+ | hand-written in build_all | CC0 | 1 KB | build_all |
| `samples/notes/current_load_sheet.txt`, `samples/notes/loader_sheet_columns.txt` | the paper sheet; the night shift's columns | s5, s10 | hand-written in build_all | CC0 | 1 KB | build_all |
| `truth/palletplan.json` | order totals; pallet ceilings; unplaceable SKU; CoG of the example and per pallet of the approved plan; broken pallets under v2 | s1–s10 | generator | — | 6 KB | build_all |
| `truth/ref_plan_s4.csv`, `truth/ref_plan_s6_*.csv` | reference plans (feasibility proof) | s4, s6–s8 | refpack | — | 55 KB | build_all |
| `check_inputs/plancheck.py`, `check_inputs/pngstat.py` | QA measurers run by the adapter; never staged | s2–s10 | hand-written | CC0 | 14 KB | hand-written |

Totals: committed ≈ 0.2 MB; nothing uncommitted.

Truth notes: rules are exactly those in `plancheck.py`'s docstring (1 mm tolerance; support ≥ 70 % of the base on
carton tops at the carton's bottom height; load above = all cartons above with overlapping footprint; reach = no
later-drop carton above, or in front towards y = 0 with overlapping x and z ranges; CoG from cartons only). Pallet
ceilings (11 for 12 May, 16 for R12, 39 for week 22 fewest) are the reference packer's counts, not optima.
