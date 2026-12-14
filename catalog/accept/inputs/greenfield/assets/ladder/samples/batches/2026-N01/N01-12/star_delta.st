PROGRAM StarDelta
VAR
    StopPb    AT %IX1.0 : BOOL;   (* NC: TRUE when not pressed *)
    StartPb   AT %IX1.1 : BOOL;
    OlHealthy AT %IX1.2 : BOOL;   (* overload relay NC contact *)
    KM1_Main  AT %QX1.0 : BOOL;
    KM3_Star  AT %QX1.1 : BOOL;
    KM2_Delta AT %QX1.2 : BOOL;
    TripLamp  AT %QX1.3 : BOOL;
    Run : BOOL;
    T_Star : TON;
    T_Gap : TON;
END_VAR
Run := (StartPb OR Run) AND NOT StopPb AND OlHealthy;
T_Star(IN := Run, PT := T#4S);
T_Gap(IN := T_Star.Q, PT := T#100MS);
KM1_Main := Run;
KM3_Star := Run AND NOT T_Star.Q;
KM2_Delta := Run AND T_Gap.Q;
TripLamp := NOT OlHealthy;
END_PROGRAM
