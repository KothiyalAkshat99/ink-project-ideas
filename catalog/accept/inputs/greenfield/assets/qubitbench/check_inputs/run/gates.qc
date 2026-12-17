# every gate
qubits 5
s 1
cz 4 0
rx -9/7 1
y 2
s 2
p 9/5 3
cx 4 3
x 3
rz 0/5 0
z 2
s 1
h 3
x 1
rz 4/8 4
rz 6/3 4
cx 1 4
swap 0 2
cz 2 3
z 4
cz 3 1
cx 4 3
p 5/8 1
swap 0 4
ry 6/8 2
t 2
cz 2 3
cx 0 2
h 1
y 4
h 3
p -8/8 3
cx 1 4
x 0
cx 0 3
ry -6/7 2
cz 3 4
z 2
x 0
x 1
rz 7/3 0
tdg 0
swap 1 0
y 3
z 4
cx 0 2
cx 4 1
ry -9/3 2
p 8/7 1
swap 1 2
h 4
sdg 4
cx 3 1
cx 1 2
tdg 4
sdg 4
h 4
cx 3 2
cx 4 0
z 0
x 0
