# Solvane hybrids (2026-11-10)

We pick up eleven small sites with Solvane HX6-H / HX10-H hybrid inverters next month (battery + PV, schools and
surgeries). They speak SunSpec, but the newer DER models (701-705, 713) instead of the 1xx/12x ones the Arvenkos
use, plus model 160 for the MPPT trackers. Register exports from the Solvane installer app for both firmwares we
will meet are in dumps/datasheet/ (2.4.0 on the HX10, 1.7.2 on the older HX6 stock).

What's different:
- the volt-var curves (705) are repeating groups: NCrv curves, each with NPt points, and the two firmwares have
  different numbers of both; curve 1 is read-only on the HX10 (the "UK default"), the others can be edited;
- model 160 has one block per MPPT tracker, and the number of trackers only follows from the model length;
- firmware 2.4 has four more registers at the end of 702 than the SunSpec JSON we have describes. The Solvane app
  doesn't mind; our tool must not lose its place in the chain because of it.

Their DNO wants volt-var curve 1 checked point by point at commissioning (sheets/solvane-hybrid.yaml).
