# How we reconcile two annotations (core facility SOP, Saoirse, v3)

Objects are the pixels sharing one label id (0 = background). A is the first annotator (Ana), B the second.

Pairing and kinds, in this order:
1. Split: an A object that contains two or more B objects (each B object has at least half of its own pixels inside
   it) which together cover at least 70 % of the A object. Merge: the same with A and B swapped (only among objects
   not already used by a split).
2. Pair: among the remaining objects, A and B objects whose IoU is at least 0.5. Agree if IoU >= 0.85, otherwise a
   boundary disagreement.
3. Missed: a remaining object whose largest overlap with any object of the other file is under 10 % of its own
   pixels (only one person drew it). Anything else left is ambiguous.

Numbers for the methods section:
- IoU per pair = |A and B| / |A or B| in pixels.
- F1 at IoU 0.5 = 2 x (pairs with IoU >= 0.5) / (objects in A + objects in B). Split and merge parts do not count as
  pairs.
- Boundary pixels: object pixels with at least one 4-neighbour outside the object (or on the image edge). Mean
  boundary distance of a pair: average, over the boundary pixels of both outlines, of the Euclidean distance between
  pixel centres to the nearest boundary pixel of the other outline, times the pixel size in microns.
- Pixel size comes from the raw OME-TIFF.

Writing the reconciled image:
- Start from A's label image. Choice "ana": nothing changes. Any other choice first clears the A object(s) involved.
- Choice "tomas" on a pair: B's object is painted with the A id, only on pixels that are 0 at that moment.
- Choice "tomas" on a merge: B's object gets the smallest A id. On a split or an object only B drew: the B objects get
  new ids (max A id + 1, + 2, ...) in increasing B id order, in decision order.
- Choice "none": the A object(s) are cleared and nothing is painted.
- Decisions are applied in file order. Flags (everything that is not "agree") are reviewed in increasing A id order,
  then objects only B drew in increasing B id order.
