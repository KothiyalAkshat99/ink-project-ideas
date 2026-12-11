# fieldmask geometry (agreed with usability engineering, rev C)

Viewer and screen
- The eye looks at the centre of the panel (fixation point) along the panel's normal, at the viewing distance of the
  condition. Panel pixel pitch (mm) = diagonal (in) x 25.4 / sqrt(width_px^2 + height_px^2).
- A point on the panel at distance r mm from the panel centre is at eccentricity atan(r / distance) degrees.
- Fields: right/left = right/left of the fixation point as the patient sees the screen; superior = above it.

Widgets
- Positions come from the .ui files (all screens use absolute geometry; no layouts). A child's position is relative
  to its parent; the on-screen area of a widget is its rectangle clipped to all its ancestors and to the form.
- Builds with a UI scale factor (conditions.csv) draw the form from the panel's top-left corner; every edge is
  multiplied by the scale (logical edge x scale = device edge, no rounding).
- A device pixel belongs to a widget if its centre (x + 0.5, y + 0.5) lies inside the area (left/top edges
  inclusive, right/bottom exclusive). A pixel is lost if its centre is inside the mask: central scotoma =
  eccentricity < radius; tunnel = eccentricity > radius; hemianopia / altitudinal / quadrant = strictly on the lost
  side of the fixation point.
- A widget is visible (no pixel lost), partly hidden or hidden (all lost, or no area on screen). It is usable by
  sight if at least half of its pixels are kept.
- Knob (rotary encoder) access: the widget is in the form's tab order (<tabstops>) and is a button, spin box,
  slider, combo box or check box.
- A task is possible by sight if every step's widget is usable by sight.
