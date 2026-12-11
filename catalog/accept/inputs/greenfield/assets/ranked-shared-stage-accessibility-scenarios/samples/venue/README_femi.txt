Femi's conventions for sightcheck

Layouts: my export from the venue CAD, all lengths in millimetres. Plan x = east from the stage lip (stage is
on the west wall), y = north from the south wall, z = up from the hall floor. Outputs in metres (widths,
lengths, heights) and millimetres for C-values.
Sightlines: see sightline_notes.md.
Step-free route: every corridor on it at least 1200 mm clear, every ramp 1:12 or shallower (rise/length),
no closed or blocked element. A door is an element; a corridor is blocked if either of its end nodes is.
Time windows: blocked_from inclusive, blocked_until exclusive (blocked until 16:30 = open at 16:30).
Furniture in a corridor takes its overlap off the corridor's clear width.
Route choice: shortest usable route from any usable door unless I name the door.
Steps read out: start, then at each junction left / right / straight (within 20 degrees), then arrive.
Widths with a tolerance (width_tol): if the answer is different at width - tol and width + tol, say it
depends on that corridor; don't pick one.
