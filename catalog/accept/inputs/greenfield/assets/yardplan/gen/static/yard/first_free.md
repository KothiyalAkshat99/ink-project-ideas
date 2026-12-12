# "First free" - how the yard is stacked today

What Radek's shift does, and what I want every planner result compared against:

- Take the blocks in the order they are listed in `layout.json` (A, B, C, D, E). Inside a block go bay 01
  upwards, and inside a bay row 1, then row 2, then row 3.
- Put the arriving box on the first stack where it may legally go (rules R1-R6).
- When a box has to come out from under others, the boxes on top are moved one by one, top first, each to the
  first stack (same order) where it may legally go - never back onto the stack being dug.
- Boxes that arrive at the same second are handled in the order of the export file.

A **dig** is one of those moves: lifting a box off the stack only to get at the one below. Radek's guys say digs
eat about a third of the reach stacker hours. In the export they are the MOVE rows with ref `DIG`; MOVE rows with
ref `HK` are housekeeping.
