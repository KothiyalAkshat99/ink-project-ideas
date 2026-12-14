PROGRAM BottleCrate
(* Dairy bottling: count bottles at the photo-eye; every 12 a crate is full and the pusher fires for 0.5 s. *)
VAR
    Bottle     AT %IX4.0 : BOOL;
    ResetCount AT %IX4.1 : BOOL;
    Pusher     AT %QX4.0 : BOOL;
    CrateCount AT %QW0 : INT;
    C_Bottles : CTU;
    Push : PulseOut;
    Crates : INT;
END_VAR
C_Bottles(CU := Bottle, R := Push.Out OR ResetCount, PV := 12);
IF C_Bottles.Q AND NOT Push.Out THEN Crates := Crates + 1; END_IF;
Push(Trigger := C_Bottles.Q, Width := T#500MS);
IF ResetCount THEN Crates := 0; END_IF;
Pusher := Push.Out;
CrateCount := Crates;
END_PROGRAM
