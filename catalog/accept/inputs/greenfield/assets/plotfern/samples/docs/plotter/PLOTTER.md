# The plotter at the Taller

It is from 1987, it has eight pens in a carousel, and Don Chucho loves it more than his truck. It speaks HP-GL over a serial cable. `fern hpgl FILE --out FILE.hpgl`:

- Unit 0.025 mm, so 40 to the millimetre, whole numbers, to the nearest.
- Its 0,0 is the **lower** left corner of the sheet and y goes up. My sheet has y going down.
- The file begins with `IN;`. A pen is taken with `SP1;`, at the end `PU;SP0;` puts it back.
- A stroke: `PU x,y;` to its beginning with the pen up, `PD x,y,x,y,...;` through its points. No blanks inside.
- One line of the file ends with `;` and a newline and has at most 200 characters, the newline not counted. The plotter loses what is longer. A long stroke goes on in the next line
  with another `PD`, the pen stays down.
- Nothing but plain ASCII.
- Pens in rising order, every pen taken once.

`pen 2` in a sketch: from here to the end of the block, pen 2. Outside of any `pen` it is pen 1. The SVG has a group for each pen, also in rising order.

## The edge of the sheet

A line that leaves the sheet makes the old motor grind against its stop. What lies outside the sheet is cut off, exactly at the edge; where a stroke leaves and comes back it is two strokes.
This is for the plotter only. In the SVG I want to see what hangs over.
