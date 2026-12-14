(* Centre library: function blocks every exercise from module 3 on may use. S. Kulkarni. *)
FUNCTION_BLOCK MotorStarter
VAR_INPUT
    Start : BOOL;
    Stop : BOOL;
    Feedback : BOOL;
    FbTime : TIME;
    Reset : BOOL;
END_VAR
VAR_OUTPUT
    Run : BOOL;
    Fault : BOOL;
END_VAR
VAR
    T_Fb : TON;
END_VAR
IF Reset THEN Fault := FALSE; END_IF;
IF Stop OR Fault THEN Run := FALSE; ELSIF Start THEN Run := TRUE; END_IF;
T_Fb(IN := Run AND NOT Feedback, PT := FbTime);
IF T_Fb.Q THEN Fault := TRUE; Run := FALSE; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK PulseOut
VAR_INPUT
    Trigger : BOOL;
    Width : TIME;
END_VAR
VAR_OUTPUT
    Out : BOOL;
END_VAR
VAR
    Edge : R_TRIG;
    T_W : TON;
    Busy : BOOL;
END_VAR
Edge(CLK := Trigger);
IF Edge.Q THEN Busy := TRUE; END_IF;
T_W(IN := Busy, PT := Width);
IF T_W.Q THEN Busy := FALSE; END_IF;
Out := Busy;
END_FUNCTION_BLOCK
