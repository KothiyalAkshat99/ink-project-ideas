# qubit 0 goes to qubit 2
qubits 3
bits 3
ry 1/3 0
h 1
cx 1 2
cx 0 1
h 0
measure 0 -> 0
measure 1 -> 1
if 1=1 x 2
if 0=1 z 2
ry -1/3 2
measure 2 -> 2    # always 0
