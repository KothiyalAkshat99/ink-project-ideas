# Stacking rules, Depo Brezová (as the drivers are told them)

Written down by Ivana, January 2027, from the induction sheet and what Radek tells new drivers. Numbers are
what I want the program to use when it names a rule.

Slots are written block-bay-row-tier, e.g. `A-07-2-3` = block A, bay 07, row 2 (row 1 is the aisle row), tier 3
(tier 1 = on the ground). `yard/layout.json` has the blocks, bays, rows and the tier limit for each row.

- **R1 Length.** A and B take 40 ft and 45 ft boxes, C takes 20 ft, D and E take any length (see `lengths` in the
  layout). One stack holds one length class: 20 ft, or 40-ft corner castings (40 and 45 together). Nothing but a
  45 goes on top of a 45 (the overhang).
- **R2 Height.** Never above the tier limit of the row (`max_tier` in the layout, aisle row first). The reach
  stackers lose capacity with reach, that is why the back rows are lower.
- **R3 Empties apart.** Empties only in E, and E only empties.
- **R4 Weight.** A box may not be more than 8,000 kg heavier (gross) than the box it stands on
  (`weight_step_kg` in the layout).
- **R5 Dangerous goods.** Boxes with an IMDG class only in D, and D only for IMDG boxes. One class per stack:
  the class as written in the export, so 2.1 and 3 are different classes.
- **R6 Ground.** A box goes on top of its stack (its tier is the stack height + 1) in a slot that exists.
- **R7 Lift.** Only the top box of a stack can be lifted.

Reefers: the two old plug points by the workshop have been dead since 2025. A reefer stands like any other full
box and the driver checks its genset.
