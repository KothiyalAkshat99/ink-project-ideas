# Protocolo de control v2 (Rosa, octubre 2025)

The new LIS (and our own tools) speak v2: one JSON object per line, UTF-8.
A connection is v2 when its first line is a JSON object with "v": 2; otherwise it is v1 and works exactly as before
(the old LIS stays until 2026).
Requests carry "id" (a string chosen by the client); every reply echoes it. Keys in replies are written in this
order and without spaces: id, ok, then the rest as listed.
  {"v":2,"id":..,"op":"print","order":{order_id,hc,apellido_paterno,apellido_materno,nombres,servicio,prioridad,
     pruebas:[codes],fecha_toma}}
     -> {"id":..,"ok":true,"specimens":[ids]}  or  {"id":..,"ok":false,"error":"<code>","detail":"<text>"}
        (codes as v1: FIELDS, TEST, DATE, SERVICIO; detail is free text)
  {"v":2,"id":..,"op":"status","specimen":id} -> {"id":..,"ok":true,"state":"PRINTED"|...}
  {"v":2,"id":..,"op":"bye"} -> {"id":..,"ok":true} and the server closes
Unknown ops: {"id":..,"ok":false,"error":"OP","detail":"unknown op <op>"}.
