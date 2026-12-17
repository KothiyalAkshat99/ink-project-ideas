# search for 101
qubits 3
h 0
h 1
h 2
mark prepare
x 1
h 2
ccx 0 1 2
h 2
x 1
mark oracle
h 0
h 1
h 2
x 0
x 1
x 2
h 2
ccx 0 1 2
h 2
x 0
x 1
x 2
h 0
h 1
h 2
mark spread
