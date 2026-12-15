FUNCTION_BLOCK Station01
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor03;
    D1 : Valve07;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 3);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station02
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor01;
    D1 : Valve09;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 5);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station03
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor08;
    D1 : Valve07;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 4);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station04
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor05;
    D1 : Valve10;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 8);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station05
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor03;
    D1 : Valve06;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 3);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station06
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor05;
    D1 : Valve05;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 9);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station07
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor12;
    D1 : Valve12;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 5);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station08
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor12;
    D1 : Valve01;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 8);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK
