# VTS export v2 (from the Straits VTS, November 2025)

Semicolon separated, CRLF, UTF-8, header row:
IMO_OR_REF;VESSEL_NAME;ETA_UTC;DIRECTION;LOA_DM;SPEED_KN;IMDG_CLASS;SHIP_TYPE
- ETA_UTC: arrival at the entrance, UTC, ISO 8601 with Z.
- DIRECTION: SOUTHBOUND (enters at the north, Black Sea side) or NORTHBOUND (enters at the south).
- LOA_DM: length overall in decimetres (integer).  SPEED_KN: knots, dot as decimal mark.
- IMDG_CLASS: empty when no dangerous goods; otherwise the IMDG class of the cargo (1.1 ... 9).
  For the traffic regulation, dangerous cargo is every class except 2.2 (non-flammable, non-toxic gas) and 9
  (miscellaneous).
- SHIP_TYPE: free text from the VTS (GENERAL CARGO, BULK CARRIER, CONTAINER, TANKER, LNG TANKER, PASSENGER).
The v1 arrival lists stay in use for the older studies.
