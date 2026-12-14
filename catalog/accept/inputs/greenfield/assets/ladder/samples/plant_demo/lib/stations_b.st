FUNCTION_BLOCK Station09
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
    D1 : Valve01;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 7);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station10
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor04;
    D1 : Valve02;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 8);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station11
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor06;
    D1 : Valve05;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 6);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station12
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor06;
    D1 : Valve08;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 8);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station13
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
    D1 : Valve09;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 4);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station14
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor06;
    D1 : Valve11;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 7);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station15
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor04;
    D1 : Valve09;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 2);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Station16
VAR_INPUT
    Enable : BOOL;
    Sensor : BOOL;
END_VAR
VAR_OUTPUT
    Alarm : BOOL;
    Busy : BOOL;
END_VAR
VAR
    D0 : Conveyor09;
    D1 : Valve06;
END_VAR
IF NOT Enable THEN Alarm := FALSE; END_IF;
D0(Enable := Enable, Jam := Sensor, Speed := 8);
IF D0.Fault THEN Alarm := TRUE; END_IF;
D1(Open := Enable AND Sensor, LsOpen := Sensor);
IF D1.Discrepancy THEN Alarm := TRUE; END_IF;
Busy := Enable AND Sensor;
END_FUNCTION_BLOCK
