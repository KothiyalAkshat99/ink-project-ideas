FUNCTION_BLOCK Valve07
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
T_Travel(IN := Open XOR LsOpen, PT := T#2S);
Discrepancy := T_Travel.Q;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Valve08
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

FUNCTION_BLOCK Valve09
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
T_Travel(IN := Open XOR LsOpen, PT := T#2S);
Discrepancy := T_Travel.Q;
END_FUNCTION_BLOCK

FUNCTION_BLOCK Valve10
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

FUNCTION_BLOCK Valve11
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

FUNCTION_BLOCK Valve12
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
T_Travel(IN := Open XOR LsOpen, PT := T#2S);
Discrepancy := T_Travel.Q;
END_FUNCTION_BLOCK

FUNCTION_BLOCK HornPulse
VAR_INPUT
    Trigger : BOOL;
END_VAR
VAR_OUTPUT
    Out : BOOL;
END_VAR
Out := Trigger;
END_FUNCTION_BLOCK
