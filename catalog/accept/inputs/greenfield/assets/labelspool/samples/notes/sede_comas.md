# Sede Comas (Rosa, diciembre 2025)

The network opens a collection site in Comas with 24 printers; the central lab keeps its 40 (no more SALA printers:
those four move to HOSP as reserve). printers_2sedes.csv adds the column sede (CENTRAL or COMAS).
Routing becomes a rules file instead of code (reglas_ruteo.conf): one rule per line,
  <id> <priority> <pool> <key>=<value>[|<value>...] ...
keys: section, ward, site, priority; the lowest priority number among the rules whose conditions all hold wins.
orders gain the column sede. The old rules P1-P5 are in the file with their ids, so traces keep naming them.
Without a rules file the built-in P1-P5 still apply (the central lab's printers.csv must keep working).
