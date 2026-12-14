PROGRAM CaneCarrier
VAR
    StartPb    AT I3.0 : BOOL;
    StopPb     AT I3.1 : BOOL;   (* NC *)
    FbCutter   AT I3.2 : BOOL;
    FbLeveller AT I3.3 : BOOL;
    FbCarrier  AT I3.4 : BOOL;
    ResetPb    AT I3.5 : BOOL;
    Cutter     AT Q3.0 : BOOL;
    Leveller   AT Q3.1 : BOOL;
    Carrier    AT Q3.2 : BOOL;
    FaultLamp  AT Q3.3 : BOOL;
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
