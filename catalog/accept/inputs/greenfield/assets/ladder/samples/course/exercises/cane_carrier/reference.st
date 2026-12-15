PROGRAM CaneCarrier
(* Sugar mill feed: cane cutter, leveller, carrier. Start upstream first (cutter, then leveller 5 s after
   the cutter runs, then carrier 5 s after the leveller); stop the carrier at once, leveller 5 s later,
   cutter 10 s later. Any motor fault stops the line. *)
VAR
    StartPb    AT %IX3.0 : BOOL;
    StopPb     AT %IX3.1 : BOOL;   (* NC *)
    FbCutter   AT %IX3.2 : BOOL;
    FbLeveller AT %IX3.3 : BOOL;
    FbCarrier  AT %IX3.4 : BOOL;
    ResetPb    AT %IX3.5 : BOOL;
    Cutter     AT %QX3.0 : BOOL;
    Leveller   AT %QX3.1 : BOOL;
    Carrier    AT %QX3.2 : BOOL;
    FaultLamp  AT %QX3.3 : BOOL;
    M_Cut : MotorStarter;
    M_Lev : MotorStarter;
    M_Car : MotorStarter;
    StartEdge : R_TRIG;
    Running : BOOL;
    T_Lev : TON;
    T_Car : TON;
    T_StopLev : TON;
    T_StopCut : TON;
END_VAR
StartEdge(CLK := StartPb);
IF StartEdge.Q AND StopPb THEN Running := TRUE; END_IF;
IF NOT StopPb OR M_Cut.Fault OR M_Lev.Fault OR M_Car.Fault THEN Running := FALSE; END_IF;
T_Lev(IN := Running AND M_Cut.Run AND FbCutter, PT := T#5S);
T_Car(IN := Running AND M_Lev.Run AND FbLeveller, PT := T#5S);
T_StopLev(IN := NOT Running, PT := T#5S);
T_StopCut(IN := NOT Running, PT := T#10S);
M_Cut(Start := Running, Stop := T_StopCut.Q, Feedback := FbCutter, FbTime := T#2S, Reset := ResetPb);
M_Lev(Start := T_Lev.Q, Stop := T_StopLev.Q, Feedback := FbLeveller, FbTime := T#2S, Reset := ResetPb);
M_Car(Start := T_Car.Q, Stop := NOT Running, Feedback := FbCarrier, FbTime := T#2S, Reset := ResetPb);
Cutter := M_Cut.Run;
Leveller := M_Lev.Run;
Carrier := M_Car.Run;
FaultLamp := M_Cut.Fault OR M_Lev.Fault OR M_Car.Fault;
END_PROGRAM
