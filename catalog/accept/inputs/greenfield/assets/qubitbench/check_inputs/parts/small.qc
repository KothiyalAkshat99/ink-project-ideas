qubits 10
bits 11
cx 6 9
cx 2 4
cx 4 0
cx 0 8
cx 9 7
cx 1 5
p 3/5 7
ccx 8 4 0
ry 4/8 9
rz -1/3 0
sdg 5
z 5
p -6/3 2
p -6/3 8
ry 8/7 4
tdg 8
x 1
cz 0 4
p 4/5 0
cx 5 1
rx 2/3 8
ry 5/5 7
tdg 9
h 6
swap 2 8
p -5/7 8
cz 9 7
s 1
t 7
x 4
swap 7 9
ccx 4 2 8
sdg 9
tdg 9
p 9/5 2
swap 7 9
t 9
z 4
x 2
cx 1 5
s 9
ry 2/5 6
z 1
p 3/8 2
cz 0 8
cx 9 7
rx -5/8 4
s 5
cx 1 5
h 0
sdg 0
cz 7 9
x 5
swap 5 1
sdg 8
h 4
rz 3/7 9
swap 5 1
x 4
p 1/5 9
p -4/3 4
swap 7 9
measure 2 -> 0
measure 4 -> 1
rz 0/7 6
measure 6 -> 2
measure 9 -> 3
measure 7 -> 4
if 4=1 ry 1/3 7
measure 1 -> 5
measure 7 -> 6
measure 5 -> 7
if 7=1 x 5
measure 5 -> 8
measure 0 -> 9
if 9=1 ry 1/3 8
measure 8 -> 10
