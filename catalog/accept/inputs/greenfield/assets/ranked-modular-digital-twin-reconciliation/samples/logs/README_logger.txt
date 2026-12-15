OPC UA logger (C#, lab tool) - one CSV per day, written by the gateway PC.
Columns: timestamp (PLC local time, no zone), station, event, carrier (RFID carrier 1-12), part_id, order, result.
Events per station: ARRIVE (carrier at the stopper), START / END (process), LEAVE (stopper released).
ST20 Bohren only drills the FC-100 covers; grey covers pass through (ARRIVE and LEAVE only).
ST30 Kamera writes OK or NOK in result on END. NOK parts still go to ST60 (reject chute).
