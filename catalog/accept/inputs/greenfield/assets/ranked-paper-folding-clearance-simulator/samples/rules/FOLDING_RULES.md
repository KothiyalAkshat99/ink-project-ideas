# How we model a fold (Elif, sample room)

- Dielines are in mm (`$INSUNITS` 4). Panels are the regions the CUT outline is split into by creases (CREASE and
  CREASE_REV layers). Each panel and each crease carries its label (layer ANNO). DIM and REG layers are ignored.
- The flat board lies on z = 0 with the print side down; it fills z from 0 to the caliper t. The inside face is z = t.
- A fold sheet gives target angles, in degrees, per crease; a step turns one crease from where it is to that angle.
  The base panel never moves.
- Positive = valley fold: the panel on the far side turns up, about the crease line on the inside face (z = t).
  Negative = mountain fold: it turns down, about the crease line on the outside face (z = 0).
- A reverse score (layer CREASE_REV) folds the other way: the angle on the sheet is applied with the opposite sign.
- Control points are on the inside face of their panel.
- Two panels clash when they overlap by more than 0.01 mm. Panels joined by a crease never clash with each other.
  A clash "starts" at the first angle where it appears (report to 0.1 degree); while a crease turns, check at least
  every degree.
