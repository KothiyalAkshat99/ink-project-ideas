PROGRAM TankFill
VAR
    LowWet   AT I2.0 : BOOL;
    HighWet  AT I2.1 : BOOL;
    ResetPb  AT I2.2 : BOOL;
    Pump     AT Q2.0 : BOOL;
    ProbeAlm AT Q2.1 : BOOL;
    DryRun   AT Q2.2 : BOOL;
    Fill : BOOL;
    T_Dry : TON;
END_VAR
ProbeAlm := HighWet AND NOT LowWet;
IF NOT LowWet THEN Fill := TRUE; END_IF;
IF HighWet THEN Fill := FALSE; END_IF;
T_Dry(IN := Pump AND NOT LowWet, PT := T#30S);
IF T_Dry.Q THEN DryRun := TRUE; END_IF;
IF ResetPb THEN DryRun := FALSE; END_IF;
Pump := Fill AND NOT ProbeAlm AND NOT DryRun;
END_PROGRAM
