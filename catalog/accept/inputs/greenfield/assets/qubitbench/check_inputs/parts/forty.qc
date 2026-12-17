# two times twenty, and one alone
qubits 41
bits 8
cx 25 5
cx 12 0
cx 5 29
cx 29 23
cx 0 22
cx 22 17
cx 23 37
cx 17 21
cx 21 10
cx 10 18
cx 18 39
cx 37 8
cx 8 11
cx 11 3
cx 3 15
cx 15 30
cx 30 40
cx 39 33
cx 33 32
cx 32 14
cx 14 26
cx 26 34
cx 34 24
cx 40 19
cx 19 9
cx 24 1
cx 9 4
cx 4 20
cx 20 35
cx 35 27
cx 1 28
cx 28 16
cx 27 36
cx 36 6
cx 16 38
cx 6 2
ry 7/5 3
z 30
p 9/7 36
cx 38 7
cx 7 13
tdg 30
cx 22 26
cx 28 16
cx 35 11
y 25
ry -4/5 25
cx 21 1
x 16
rx 8/8 13
sdg 35
ry 1/5 14
t 18
cx 4 35
h 20
rx -2/5 9
cx 34 21
rz -4/5 17
p 9/3 13
ccx 11 8 3
z 3
rz -8/5 6
p -1/8 39
p 7/7 8
t 21
rx 2/5 37
y 17
s 14
cz 24 39
ry 5/8 25
rx 3/8 28
ry 5/3 15
s 4
rx -5/8 40
y 6
p 0/8 39
cx 19 5
tdg 25
cz 16 21
t 14
cx 33 0
ry -7/8 38
ccx 4 2 8
z 18
x 21
rz -7/3 17
rz 4/5 21
rx 1/8 14
s 19
t 16
h 12
x 8
t 32
ry 4/8 26
h 26
swap 19 15
rx 9/8 15
x 11
sdg 25
p -1/7 30
h 35
cz 3 23
ccx 22 1 32
h 5
p 2/8 22
y 29
ccx 13 10 18
x 28
cz 27 19
rx -3/8 18
cz 13 28
z 33
tdg 6
cx 24 39
rx -7/7 13
ry -1/7 28
t 37
h 11
ccx 22 0 38
cx 23 4
ry -9/8 3
s 9
h 35
p 7/8 10
swap 32 13
rz 8/5 23
rx 8/8 13
z 25
x 15
rx -7/8 13
rx 3/8 25
x 5
rz 4/3 35
rx 7/8 18
x 13
z 16
h 30
sdg 37
x 39
swap 2 27
s 15
cx 32 16
z 26
s 8
cx 23 2
p -7/5 37
cx 0 39
z 16
p -3/3 21
swap 32 0
rx 5/5 35
swap 8 35
t 38
x 30
tdg 32
y 30
cx 1 24
y 34
measure 12 -> 0
measure 25 -> 1
measure 0 -> 2
measure 5 -> 3
measure 29 -> 4
measure 22 -> 5
if 5=1 ry 1/3 2
if 5=1 ry 1/3 13
measure 13 -> 6
measure 2 -> 7
