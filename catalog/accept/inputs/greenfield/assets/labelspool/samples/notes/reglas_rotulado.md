# Reglas de rotulado (Rosa, lab central, agosto 2025)

Each rule has an id; the spooler names it in traces and errors.

E1 One tube per order, tube type and section. Tests that share a tube type and lab section go on one label.
E2 The yellow gel tube (AMARILLO) holds at most 6 tests: sort the tests by code and cut them into tubes of 6.
E3 Blood cultures (HEMOC): one bottle and one label per test.
E4 Order of draw (CLSI GP41) gives the label order inside an order: HEMOC, CELESTE, AMARILLO, VERDE, LILA, GRIS,
   ORINA, HECES; then by section code; then by the first test code.
E5 Specimen id: YYMMDD of the collection date (Lima time, as in fecha_toma) + a 5-digit sequence that restarts at
   00001 every collection date and runs over the labels in order (orders in file order, labels by E4) + E6.
E6 Check character: weights 2,3,4,5,6,7,2,3,... from the rightmost digit; r = 11 - (sum mod 11);
   r = 11 -> '0', r = 10 -> 'K', otherwise the digit.
E7 Name line: "APELLIDO_PATERNO APELLIDO_MATERNO, Nombres" cut to 26 characters (characters, not bytes: Ñ and
   accents are one character). Labels are UTF-8 (^CI28).
E8 URGENTE orders carry the black URG box.

The label (ZPL, one per tube; lines end with LF; [..] only when it applies):
^XA
^CI28
^PW400
^LL240
^FO10,8^A0N,24,24^FD<name line>^FS
^FO10,36^A0N,20,20^FDHC <hc>  <servicio>  O<order_id>^FS
^FO10,60^BY2^BCN,70,N,N,N^FD<specimen id>^FS
^FO10,136^A0N,22,22^FD<specimen id>  <tube text>^FS
^FO10,162^A0N,20,20^FD<short names of the tests, space separated, cut to 30 characters>^FS
^FO10,188^A0N,20,20^FD<dd/mm HH:MM of fecha_toma>^FS
[^FO300,180^GB90,40,40^FS]                       (URGENTE)
[^FO310,188^A0N,24,24^FR^FDURG^FS]               (URGENTE)
^XZ

Tube texts: HEMOC "HEMOCULTIVO", CELESTE "CELESTE CITRATO", AMARILLO "AMARILLO GEL", VERDE "VERDE HEPARINA",
LILA "LILA EDTA", GRIS "GRIS FLUORURO", ORINA "FRASCO ORINA", HECES "FRASCO HECES".
