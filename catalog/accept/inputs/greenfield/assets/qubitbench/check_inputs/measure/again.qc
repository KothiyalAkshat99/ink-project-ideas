# resets, and bits that are written again
qubits 3
bits 4
h 0
t 0
h 0
cx 0 1
measure 0 -> 0
reset 1
ry 2/5 1
if 0=0 h 1
measure 1 -> 1
reset 0
rx 1/7 0
measure 0 -> 0
if 0=1 1=0 x 2
measure 2 -> 2
if 2=1 measure 0 -> 3
