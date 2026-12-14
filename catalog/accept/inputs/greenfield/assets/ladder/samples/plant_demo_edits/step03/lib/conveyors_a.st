FUNCTION_BLOCK Conveyor01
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
IF Run THEN Rate := Speed * 5; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Conveyor02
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
IF Run THEN Rate := Speed * 3; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Conveyor03
VAR_INPUT
    Enable : BOOL;
    Slow : BOOL;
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
IF Run THEN Rate := Speed * 5; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Conveyor04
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
IF Run THEN Rate := Speed * 5; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Conveyor05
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
IF Run THEN Rate := Speed * 5; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Conveyor06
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
IF Run THEN Rate := Speed * 2; ELSE Rate := 0; END_IF;
END_FUNCTION_BLOCK
