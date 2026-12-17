# 4 qubits and 5 that never meet
qubits 9
bits 8
cx 5 2
cx 2 7
cx 7 1
cx 8 4
rx -4/3 1
cx 4 3
cx 3 6
cx 6 0
rz -7/5 7
x 1
cx 6 4
s 7
cx 6 4
cz 3 6
ccx 1 2 7
swap 6 8
y 6
cx 2 7
cx 6 4
ry 2/5 1
tdg 1
cx 0 3
cz 6 0
y 0
ccx 5 7 1
cx 8 6
tdg 2
h 8
cx 0 8
t 7
h 3
p -2/7 1
x 4
x 0
cx 6 4
cx 1 5
cx 6 0
sdg 3
rz 7/5 2
cx 2 5
x 1
cx 6 3
ry -7/3 2
ccx 7 1 5
cz 0 4
z 3
z 5
swap 8 4
cx 2 5
swap 0 6
h 8
s 6
z 3
x 8
swap 0 8
p 4/8 1
tdg 7
s 4
s 2
cx 4 3
swap 6 4
sdg 4
x 0
z 6
z 8
s 6
z 7
cx 7 5
cz 6 0
sdg 2
cz 4 3
swap 3 8
cz 7 2
h 4
cx 2 5
x 7
measure 8 -> 0
rz -2/3 7
measure 4 -> 1
measure 5 -> 2
measure 2 -> 3
measure 3 -> 4
measure 7 -> 5
if 5=1 x 0
if 5=1 ry 1/3 1
measure 1 -> 6
measure 0 -> 7
