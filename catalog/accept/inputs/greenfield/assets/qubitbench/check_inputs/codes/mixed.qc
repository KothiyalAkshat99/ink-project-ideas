# Clifford gates, measured in between
qubits 9
bits 12
swap 1 7
s 0
h 2
swap 7 5
sdg 0
s 7
z 6
cz 8 1
z 8
s 1
cx 5 1
sdg 6
s 7
x 3
s 1
h 3
sdg 7
z 8
swap 8 0
sdg 3
swap 6 4
sdg 1
x 8
cz 3 1
swap 4 8
measure 3 -> 0
if 0=1 y 6
reset 8
if 0=0 cz 3 6
y 3
cz 0 3
y 0
sdg 8
swap 4 5
cx 8 6
s 2
cx 0 2
cx 6 1
cx 3 1
swap 7 8
cx 1 6
cx 4 6
x 3
s 7
cx 2 0
h 8
x 4
swap 5 3
s 8
cx 5 4
cx 6 7
s 7
cx 7 2
cx 7 4
measure 7 -> 1
if 1=1 y 5
reset 2
if 1=0 cz 7 5
swap 6 4
sdg 6
cx 2 4
cz 0 7
h 2
h 1
sdg 5
cx 0 3
y 4
swap 0 6
cz 7 1
cx 3 1
sdg 5
y 3
swap 5 2
h 1
x 0
cx 7 1
h 8
y 1
y 4
cx 7 0
y 3
cx 7 8
cx 8 4
measure 7 -> 2
if 2=1 z 1
reset 6
if 2=0 cz 7 1
sdg 4
sdg 0
x 8
s 4
s 7
cx 7 5
h 1
z 3
cz 0 2
sdg 5
h 0
z 6
sdg 1
y 1
cx 8 2
cx 7 1
y 1
sdg 8
h 2
cz 2 8
s 2
cz 6 3
z 2
cx 2 5
z 8
measure 0 -> 3
if 3=1 z 6
reset 1
if 3=0 cz 0 6
cx 8 7
h 6
cz 8 2
z 8
sdg 4
y 2
y 2
cx 1 0
h 0
cx 0 1
cz 1 5
swap 0 8
cz 3 6
z 4
x 7
x 0
y 7
x 1
y 0
h 6
s 4
cx 3 8
cz 3 4
swap 0 4
cz 5 1
measure 0 -> 4
if 4=1 x 5
reset 2
if 4=0 cz 0 5
z 0
sdg 5
cx 0 5
y 0
h 5
x 7
h 7
s 1
swap 4 3
y 2
cx 8 2
z 6
swap 6 7
s 4
y 4
h 3
cx 1 2
swap 1 0
cz 2 1
y 6
cx 7 8
z 6
y 7
h 5
cx 4 5
measure 2 -> 5
if 5=1 z 4
reset 8
if 5=0 cz 2 4
z 0
s 2
x 6
swap 3 1
z 6
cx 2 8
cz 0 7
sdg 5
swap 6 4
x 4
y 0
x 2
cz 8 1
x 1
x 3
sdg 5
y 3
y 2
z 2
cx 7 1
swap 2 7
z 5
y 5
s 1
s 0
measure 0 -> 6
if 6=1 s 8
reset 3
if 6=0 cz 0 8
sdg 0
h 4
x 6
swap 5 1
sdg 2
y 5
cx 6 0
cz 2 1
cx 5 0
y 8
cx 4 1
cx 1 6
z 8
y 7
sdg 4
cz 5 4
cz 4 7
cz 0 3
swap 0 7
cz 8 4
y 0
sdg 0
z 4
z 2
s 0
measure 4 -> 7
if 7=1 z 8
reset 5
if 7=0 cz 4 8
z 2
swap 0 1
sdg 2
sdg 2
cx 3 7
cx 8 5
x 1
cx 0 3
swap 7 4
z 0
cx 8 4
cz 4 5
s 6
sdg 1
cz 6 2
s 0
cz 5 0
x 1
h 7
cx 8 1
y 4
sdg 0
x 4
s 5
cx 6 1
measure 1 -> 8
if 8=1 s 4
reset 6
if 8=0 cz 1 4
cx 4 8
z 0
h 8
cz 6 2
z 4
h 1
s 2
cz 1 0
cx 4 7
z 1
s 2
y 2
x 0
z 5
cx 7 8
cx 5 7
z 2
cz 1 3
y 6
z 5
cx 4 3
swap 3 0
cx 3 6
swap 1 0
sdg 5
measure 7 -> 9
if 9=1 s 4
reset 3
if 9=0 cz 7 4
s 5
cz 5 0
cx 2 4
s 7
z 1
cx 2 5
swap 6 7
sdg 1
cx 6 7
h 1
swap 1 7
cx 0 8
cz 8 5
sdg 2
y 7
cz 1 6
swap 1 0
sdg 3
swap 8 4
swap 8 4
cx 5 0
swap 5 6
s 2
cx 5 0
h 8
measure 3 -> 10
if 10=1 x 0
reset 6
if 10=0 cz 3 0
h 7
x 8
cx 7 5
cx 3 8
sdg 2
x 3
h 3
s 6
z 5
cx 5 2
sdg 4
z 8
h 8
z 3
cx 8 0
cx 0 1
x 1
swap 3 1
cz 7 5
y 7
z 0
z 5
z 8
swap 4 2
swap 0 8
measure 4 -> 11
if 11=1 y 1
reset 3
if 11=0 cz 4 1
