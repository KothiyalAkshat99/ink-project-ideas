PROGRAM TankFill
(* मुख्य मोटर चालू/बंद *)
VAR
    LowWet   AT %IX2.0 : BOOL;
    HighWet  AT %IX2.1 : BOOL;
    ResetPb  AT %IX2.2 : BOOL;
    Pump     AT %QX2.0 : BOOL;
    ProbeAlm AT %QX2.1 : BOOL;
    DryRun   AT %QX2.2 : BOOL;
    Fill : BOOL;
    T_Dry : TON;
END_VAR
ProbeAlm := HighWet AND NOT LowWet;
Fill := NOT LowWet AND NOT HighWet;
T_Dry(IN := Pump AND NOT LowWet, PT := T#30S);
IF T_Dry.Q THEN DryRun := TRUE; END_IF;
IF ResetPb THEN DryRun := FALSE; END_IF;
Pump := Fill AND NOT ProbeAlm AND NOT DryRun;
END_PROGRAM
