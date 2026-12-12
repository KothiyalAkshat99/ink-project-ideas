# Policy files (Ivana, March 2027)

One file per set of yard rules. Mr Holub wants the same months run under our rules and Lipník's.

| key | meaning |
|---|---|
| name | shown in reports |
| layout | the layout file the rules are for (path relative to this file) |
| weight_step_kg | R4: max kg a box may be heavier than the one below |
| max_tier | per block, tier limit per row (aisle row first); blocks not listed keep the layout's limits |
| empties_apart | R3 on/off |
| dg_one_class_per_stack | R5 one-class rule on/off |
| rail_block | the siding-2 block and how close its train must be: `{"block": "S", "max_hours_to_train": 48}` |
| planner | `first-free` (yard/first_free.md) or `pickup-aware` (ours) |

Anything else in a file is a mistake and should be refused, not ignored.
