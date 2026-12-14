PROGRAM HoldingTube
(* HTST pasteuriser, fast task (10 ms). Holding-tube temperature in tenths of a degree on %IW0.
   Forward flow only while the 15 s average (1,500 samples) is at least 72.0 C; the flow-diversion valve is
   energised for forward flow, so a de-energised valve diverts. *)
VAR
    TempIn   AT %IW0 : INT;
    RunSel   AT %IX5.0 : BOOL;
    AckPb    AT %IX5.1 : BOOL;
    Forward  AT %QX5.0 : BOOL;
    LowAlarm AT %QX5.1 : BOOL;
    AvgOut   AT %QD0 : DINT;
    Buf : ARRAY[0..1499] OF INT;
    Pos : INT;
    Filled : DINT;
    Sum : DINT;
    Avg : DINT;
END_VAR
Sum := Sum - Buf[Pos] + TempIn;
Buf[Pos] := TempIn;
Pos := Pos + 1;
IF Pos >= 1500 THEN Pos := 0; END_IF;
IF Filled < 1500 THEN Filled := Filled + 1; END_IF;
Avg := Sum / Filled;
Forward := RunSel AND Filled >= 1500 AND Avg >= 720;
IF RunSel AND Filled >= 1500 AND Avg < 720 AND NOT AckPb THEN LowAlarm := TRUE; END_IF;
IF AckPb THEN LowAlarm := FALSE; END_IF;
AvgOut := Avg;
END_PROGRAM

PROGRAM PanelTrend
(* slow task (100 ms): last 150 s of holding-tube temperature, min and max for the operator panel *)
VAR
    TempIn AT %IW0 : INT;
    MinOut AT %QW1 : INT;
    MaxOut AT %QW2 : INT;
    Trend : ARRAY[0..1499] OF INT;
    Pos : INT;
    Count : INT;
    i : INT;
    Mn : INT;
    Mx : INT;
END_VAR
Trend[Pos] := TempIn;
Pos := Pos + 1;
IF Pos >= 1500 THEN Pos := 0; END_IF;
IF Count < 1500 THEN Count := Count + 1; END_IF;
Mn := 32767;
Mx := -32768;
FOR i := 0 TO 1499 DO
    IF i < Count THEN
        IF Trend[i] < Mn THEN Mn := Trend[i]; END_IF;
        IF Trend[i] > Mx THEN Mx := Trend[i]; END_IF;
    END_IF;
END_FOR;
MinOut := Mn;
MaxOut := Mx;
END_PROGRAM
