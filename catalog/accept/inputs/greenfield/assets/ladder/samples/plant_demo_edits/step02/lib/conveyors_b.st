FUNCTION_BLOCK Conveyor07
VAR_INPUT
    Enable : BOOL;
    Jam : BOOL;
    Speed : INT;
END_VAR
VAR_OUTPUT
    Run : BOOL;
    Fault : BOOL;
    Rate : INT;
END_VAR
VAR
    T_Jam : TON;
END_VAR
T_Jam(IN := Jam AND Run, PT := T#800MS);
IF T_Jam.Q THEN Fault := TRUE; END_IF;
IF NOT Enable THEN Fault := FALSE; END_IF;
Run := Enable AND NOT Fault;
IF Run THEN Rate := Speed * 3; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Conveyor08
(* checked with the bottling line, 1 Dec *)
VAR_INPUT
    Enable : BOOL;
    Jam : BOOL;
    Speed : INT;
END_VAR
VAR_OUTPUT
    Run : BOOL;
    Fault : BOOL;
    Rate : INT;
END_VAR
VAR
    T_Jam : TON;
END_VAR
T_Jam(IN := Jam AND Run, PT := T#500MS);
IF T_Jam.Q THEN Fault := TRUE; END_IF;
IF NOT Enable THEN Fault := FALSE; END_IF;
Run := Enable AND NOT Fault;
IF Run THEN Rate := Speed * 4; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Conveyor09
VAR_INPUT
    Enable : BOOL;
    Jam : BOOL;
    Speed : INT;
END_VAR
VAR_OUTPUT
    Run : BOOL;
    Fault : BOOL;
    Rate : INT;
END_VAR
VAR
    T_Jam : TON;
END_VAR
T_Jam(IN := Jam AND Run, PT := T#1200MS);
IF T_Jam.Q THEN Fault := TRUE; END_IF;
IF NOT Enable THEN Fault := FALSE; END_IF;
Run := Enable AND NOT Fault;
IF Run THEN Rate := Speed * 3; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Conveyor10
VAR_INPUT
    Enable : BOOL;
    Jam : BOOL;
    Speed : INT;
END_VAR
VAR_OUTPUT
    Run : BOOL;
    Fault : BOOL;
    Rate : INT;
END_VAR
VAR
    T_Jam : TON;
END_VAR
T_Jam(IN := Jam AND Run, PT := T#1200MS);
IF T_Jam.Q THEN Fault := TRUE; END_IF;
IF NOT Enable THEN Fault := FALSE; END_IF;
Run := Enable AND NOT Fault;
IF Run THEN Rate := Speed * 4; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Conveyor11
VAR_INPUT
    Enable : BOOL;
    Jam : BOOL;
    Speed : INT;
END_VAR
VAR_OUTPUT
    Run : BOOL;
    Fault : BOOL;
    Rate : INT;
END_VAR
VAR
    T_Jam : TON;
END_VAR
T_Jam(IN := Jam AND Run, PT := T#800MS);
IF T_Jam.Q THEN Fault := TRUE; END_IF;
IF NOT Enable THEN Fault := FALSE; END_IF;
Run := Enable AND NOT Fault;
IF Run THEN Rate := Speed * 4; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Conveyor12
VAR_INPUT
    Enable : BOOL;
    Jam : BOOL;
    Speed : INT;
END_VAR
VAR_OUTPUT
    Run : BOOL;
    Fault : BOOL;
    Rate : INT;
END_VAR
VAR
    T_Jam : TON;
END_VAR
T_Jam(IN := Jam AND Run, PT := T#1200MS);
IF T_Jam.Q THEN Fault := TRUE; END_IF;
IF NOT Enable THEN Fault := FALSE; END_IF;
Run := Enable AND NOT Fault;
IF Run THEN Rate := Speed * 3; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK
