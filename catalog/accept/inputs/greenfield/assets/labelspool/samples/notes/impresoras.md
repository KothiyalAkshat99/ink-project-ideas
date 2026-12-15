# Impresoras y pools (Rosa, agosto 2025)

printers.csv: id, pool, host, port (raw 9100), model, ubicacion. 40 Zebra printers in 9 pools.

Routing (first that applies):
P2 section MICRO -> pool MICRO
P1 servicio EMG -> pool EMERGENCIA
P3 servicio UCI -> pool UCI
P4 servicio CEX (consulta externa) -> pool TOMA
P5 every other servicio -> pool HOSP

The labels of one order that go to the same pool are one "part" and print together, in E4 order, on one printer
(the phlebotomist takes the whole set at once). Parts follow the order of their first label.

Choosing the printer: each pool keeps a round-robin pointer; a part goes to the next printer after the one that
got the pool's previous part (pool order = order in printers.csv).

Before each part the spooler opens a TCP connection, sends ~HS, reads the three status lines (each STX ... ETX CR LF)
and only then sends the part's labels on the same connection and closes it.
~HS line 1 fields (comma separated): comm, PAPER OUT (2nd), PAUSE (3rd), label length, formats in buffer, buffer full,
...; line 2: function settings, unused, HEAD UP (3rd), RIBBON OUT (4th), ...; line 3: password, static RAM.
A printer with paper out, pause, head up or ribbon out, or that refuses the connection, is down for the rest of the
run: the part goes to the pool's next printer. When the whole pool is down the part goes to the fallback pool
(EMERGENCIA->HOSP, UCI->EMERGENCIA, MICRO->HOSP, TOMA->HOSP, HOSP->TOMA, SALA-* -> HOSP), once; if that is down too the
part is HELD and listed.

Urgent ward copies (Dr. Salas, jefatura de enfermeria): URGENTE orders from MED, CIR, PED and GIN print every label
once more on the ward's own printer (pool SALA-<servicio>), after the order's other parts, with the extra line
^FO280,8^A0N,20,20^FDCOPIA SALA^FS before ^XZ, so the nurse can label the tubes before the courier arrives.

The old LIS interface (v1, TCP, one line per command, UTF-8, LF):
  PRINT|order_id|hc|apellido_paterno|apellido_materno|nombres|servicio|prioridad|pruebas|fecha_toma
     -> OK <number of labels> <specimen ids comma separated>   or   ERR <rule or field> <message>
  STATUS <specimen id> -> QUEUED | PRINTED | UNCERTAIN | HELD | UNKNOWN
  QUIT -> BYE
ERR codes the LIS knows: ERR FIELDS (wrong number of fields), ERR TEST <code> (unknown test), ERR DATE (fecha_toma not
yyyy-mm-dd HH:MM), ERR SERVICIO <code>.
