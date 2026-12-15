FUNCTION_BLOCK Valve01
VAR_INPUT
    Open : BOOL;
    LsOpen : BOOL;
END_VAR
VAR_OUTPUT
    Coil : BOOL;
    Discrepancy : BOOL;
END_VAR
VAR
    T_Travel : TON;
END_VAR
Coil := Open AND NOT Discrepancy;
T_Travel(IN := Open XOR LsOpen, PT := T#2S);
Discrepancy := T_Travel.Q;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Valve02
VAR_INPUT
    Open : BOOL;
    LsOpen : BOOL;
END_VAR
VAR_OUTPUT
    Coil : BOOL;
    Discrepancy : BOOL;
END_VAR
VAR
    T_Travel : TON;
END_VAR
Coil := Open;
T_Travel(IN := Open XOR LsOpen, PT := T#3S);
Discrepancy := T_Travel.Q;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Valve03
VAR_INPUT
    Open : BOOL;
    LsOpen : BOOL;
END_VAR
VAR_OUTPUT
    Coil : BOOL;
    Discrepancy : BOOL;
END_VAR
VAR
    T_Travel : TON;
END_VAR
Coil := Open;
T_Travel(IN := Open XOR LsOpen, PT := T#4S);
Discrepancy := T_Travel.Q;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Valve04
VAR_INPUT
    Open : BOOL;
    LsOpen : BOOL;
END_VAR
VAR_OUTPUT
    Coil : BOOL;
    Discrepancy : BOOL;
END_VAR
VAR
    T_Travel : TON;
END_VAR
Coil := Open;
T_Travel(IN := Open XOR LsOpen, PT := T#4S);
Discrepancy := T_Travel.Q;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Valve05
VAR_INPUT
    Open : BOOL;
    LsOpen : BOOL;
END_VAR
VAR_OUTPUT
    Coil : BOOL;
    Discrepancy : BOOL;
END_VAR
VAR
    T_Travel : TON;
END_VAR
Coil := Open;
T_Travel(IN := Open XOR LsOpen, PT := T#3S);
Discrepancy := T_Travel.Q;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Valve06
VAR_INPUT
    Open : BOOL;
    LsOpen : BOOL;
END_VAR
VAR_OUTPUT
    Coil : BOOL;
    Discrepancy : BOOL;
END_VAR
VAR
    T_Travel : TON;
END_VAR
Coil := Open;
T_Travel(IN := Open XOR LsOpen, PT := T#4S);
Discrepancy := T_Travel.Q;
END_FUNCTION_BLOCK
