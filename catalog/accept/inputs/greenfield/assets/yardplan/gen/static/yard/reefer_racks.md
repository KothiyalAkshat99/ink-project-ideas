# Reefer racks (from 1 June 2027)

The new racks went in during May: `yard/power_2027-06.json` lists the stacks with sockets. One socket per tier,
counted from the ground, so a stack with 3 sockets powers tiers 1-3.

- A **running reefer** is a reefer (R in the third place of the type code) with a set temperature in the export.
  It must stand on a powered position from the moment it is put down until it leaves, also after it was moved for a
  dig. Empty reefers are just empties.
- Rack stacks are for running reefers only, so the sockets stay free.
- If no socket is free, the reefer waits on its chassis at the gate genset (the haulier is paid waiting time) and
  goes onto the first socket that frees, first come first served. List every reefer that had to wait.
- Rule code **R8** when a running reefer stands unpowered or something else stands in a rack stack.
