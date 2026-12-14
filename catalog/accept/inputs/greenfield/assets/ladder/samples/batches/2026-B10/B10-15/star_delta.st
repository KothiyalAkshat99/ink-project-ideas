PROGRAM StarDelta
VAR
    StopPb    AT I0.0 : BOOL;   (* NC: TRUE when not pressed *)
    StartPb   AT I0.1 : BOOL;
    OlHealthy AT I0.2 : BOOL;   (* overload relay NC contact *)
    KM1_Main  AT Q0.0 : BOOL;
    KM3_Star  AT Q0.1 : BOOL;
    KM2_Delta AT Q0.3 : BOOL;
    TripLamp  AT Q0.4 : BOOL;
    Run : BOOL;
    T_Star : TON;
    T_Gap : TON;
END_VAR
Run := (StartPb OR Run) AND StopPb AND OlHealthy;
T_Star(IN := Run, PT := T#4S);
T_Gap(IN := T_Star.Q, PT := T#100MS);
KM1_Main := Run;
KM3_Star := Run AND NOT T_Star.Q;
KM2_Delta := Run AND T_Gap.Q;
TripLamp := NOT OlHealthy;
END_PROGRAM
