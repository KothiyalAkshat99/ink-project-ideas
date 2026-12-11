Conventions for screenlab (Sunita, prepress)

Screens: ruling in lpi, angle in degrees counter-clockwise from the x axis. A screen repeats every 90 deg.
Moire between two screens: the beat of their frequency vectors. Reduce the angle difference into
-45..45 deg; |f1 - f2| = sqrt(L1^2 + L2^2 - 2 L1 L2 cos(d)); period = 25.4 / |f1 - f2| mm.
Grey levels of a screen = floor((device dpi / lpi)^2) + 1.
Dot size: round dot of area a in a cell of side s: diameter 2 s sqrt(a / pi). Elliptical, axis ratio r:
smaller axis 2 r s sqrt(a / (r pi)). Smallest tint held: the lowest tint in 0.5 % steps whose dot (smaller
axis) is at least the plate's minimum dot.
Dot gain: the supplier's CSV gives gain at listed tints; interpolate linearly, 0 at 0 % and 100 %.
Scans: Epson flatbed, RGB TIFF; the dpi comes from the TIFF resolution tags (inch or centimetre unit). No
tag, no measurement.
Registration: marks_layout.json gives every cross's nominal place (mm on the sheet). Black is the
reference: fit the scan's rotation, shift and scale from the four black crosses, then each colour's dx, dy
(mm, x right, y down, the colour's shift at the layout's rotation centre) and rotation (deg) against black.
Off = more than 0.05 mm or 0.02 deg (ticket). A cross that is smudged or not wholly on the scan is uncertain: name it and leave it out.
