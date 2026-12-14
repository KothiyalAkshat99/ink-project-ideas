PROGRAM Dosing
(* Chlorine dosing for the municipal sump: pump runs proportional steps on the residual chlorine reading. *)
VAR
    Residual AT %IW3 : INT;    (* tenths of mg/L *)
    Flow     AT %IX7.0 : BOOL;
    DoseHi   AT %QX7.0 : BOOL;
    DoseLo   AT %QX7.1 : BOOL;
    NoFlow   AT %QX7.2 : BOOL;
    T_NoFlow : TON;
END_VAR
DoseHi := Flow AND Residual < 5;
DoseLo := Flow AND Residual >= 5 AND Residual < 10;
T_NoFlow(IN := NOT Flow, PT := T#3S);
NoFlow := T_NoFlow.Q;
END_PROGRAM
