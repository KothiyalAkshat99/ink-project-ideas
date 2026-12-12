Kettle Lake Telephone Co-op -- outside plant records (T. Vang)
==============================================================

What is in here
  closure_models.csv   closure types we stock, trays and splice positions per tray
  route01/             north loop (County Rd 9). Typed from the paper splice sheets, Sept-Nov 2021.
                       closures, cables, splitters, splices, OLT ports, customers.

Naming
  closures   CL-RRNN   RR = route, NN = closure on that route
  cables     FDR-RRx feeder segment, DST-<closure>-n distribution leaving <closure>, DRP-<account> drop
  splitters  SP-<closure>-n, ratio 1x4 at hubs and 1x8 in the field. Ports: IN, then legs 1..N.
  OLT ports  "OLT1 1/1/3" = OLT 1, shelf 1, slot 1, port 3 (Calix E7-2 GPON cards at the KLC central office)

Fibre colours (TIA-598 order), tubes and fibres both:
   1 BL blue    2 OR orange   3 GR green    4 BR brown    5 SL slate    6 WH white
   7 RD red     8 BK black    9 YL yellow  10 VI violet  11 RS rose    12 AQ aqua
  Fibre number in a cable = (tube - 1) x 12 + position in tube. FDR-01A GR/RD = tube 3, fibre 7 = fibre 31.
  Crews write PK (pink) for rose, GY (grey) for slate and sometimes TQ for aqua. Same colours.
  Drops are 1-fibre, I write the fibre as BL.

splices.csv: one row per fusion splice: closure, tray, slot, the two fibre ends (cable, tube, fibre),
  method, loss_db (crew's OTDR reading where they took one, blank if not), date, crew.
  A splitter end is written as the splitter id, no tube, and IN or the leg number.

Rule we have always had on paper: a fibre end is in one splice, one slot holds one splice.
