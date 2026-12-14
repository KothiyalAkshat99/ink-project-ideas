PROGRAM StarDelta
(* Star-delta starter, 7.5 kW borewell pump. KM1 main, KM2 delta, KM3 star. *)
VAR
    StopPb    AT %IX0.0 : BOOL;   (* NC: TRUE when not pressed *)
    StartPb   AT %IX0.1 : BOOL;
    OlHealthy AT %IX0.2 : BOOL;   (* overload relay NC contact *)
    KM1_Main  AT %QX0.0 : BOOL;
    KM3_Star  AT %QX0.1 : BOOL;
    KM2_Delta AT %QX0.3 : BOOL;
    TripLamp  AT %QX0.4 : BOOL;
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
