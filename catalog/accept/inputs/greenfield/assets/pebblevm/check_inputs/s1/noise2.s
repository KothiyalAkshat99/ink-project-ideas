set r0, 7412
set r1, 12004
set r2, 11124
set r3, 47324
set r4, 22162
set r5, 40388
set r6, 32975
modi r4, 7
push r5
ori r3, 1
div r5, r3
pop r3
andi r6, 0x00ff
stw r4, [r6+0x8100]
ldw r4, [r6+0x7fff]
jlt r6, r0, n3
xori r0, 60934
n3:
jne r3, r3, n4
xori r3, 23256
n4:
shl r0, r1
shl r4, r4
push r5
ori r4, 1
div r5, r4
pop r4
shr r3, r6
andi r6, 0x00ff
stw r2, [r6+0x8001]
ldw r1, [r6+0x7fff]
rnd r3
muli r3, 999
rnd r3
muli r5, 65535
rnd r2
rnd r1
xor r3, r2
push r5
ori r6, 1
div r5, r6
pop r6
modi r4, 40000
shl r1, r3
jlt r4, r0, n20
xori r0, 1103
n20:
jeq r1, r5, n21
xori r5, 7701
n21:
modi r0, 255
rnd r0
ori r6, 255
jeq r0, r3, n25
xori r3, 7444
n25:
addi r1, 2
add r0, r0
andi r0, 0x00ff
stw r2, [r0+0x8000]
ldb r5, [r0+0x8000]
modi r0, 1
andi r1, 0x00ff
stb r1, [r1+0x8000]
ldw r4, [r1+0x8000]
xor r3, r0
addi r6, 256
andi r6, 0x00ff
stb r4, [r6+0x8001]
ldb r0, [r6+0x7fff]
andi r0, 0x00ff
stb r3, [r0+0x8100]
ldw r3, [r0+0x7fff]
xor r2, r2
addi r3, 7
rnd r2
mul r1, r0
addi r4, 255
xor r3, r0
shl r1, r4
add r3, r2
and r3, r3
or r5, r0
or r0, r1
mul r0, r4
shri r4, 7
rnd r6
andi r3, 0x00ff
stb r3, [r3+0x8100]
ldb r3, [r3+0x8000]
jge r5, r6, n50
xori r6, 47996
n50:
shl r0, r4
add r2, r2
jeq r3, r0, n53
xori r0, 40097
n53:
add r6, r5
andi r0, 0x00ff
stw r3, [r0+0x8001]
ldb r4, [r0+0x8000]
xor r0, r2
jge r0, r1, n57
xori r1, 25212
n57:
mul r2, r3
sub r2, r3
shl r0, r0
subi r1, 1
addi r3, 65535
shl r3, r1
mul r4, r6
rnd r5
xori r3, 40000
xor r3, r4
subi r5, 2
and r1, r4
andi r0, 0x00ff
stb r6, [r0+0x8100]
ldb r1, [r0+0x7fff]
shli r5, 15
and r2, r0
subi r6, 999
xori r5, 7
jne r3, r5, n75
xori r5, 52974
n75:
jne r2, r6, n76
xori r6, 61165
n76:
modi r0, 40000
jeq r1, r3, n78
xori r3, 63236
n78:
shr r2, r5
rnd r3
push r2
ori r5, 1
div r2, r5
pop r5
andi r5, 0x00ff
stb r0, [r5+0x8100]
ldb r3, [r5+0x7fff]
push r5
ori r0, 1
div r5, r0
pop r0
mul r4, r5
rnd r6
shr r1, r5
jne r0, r3, n87
xori r3, 35967
n87:
andi r4, 0x00ff
stb r4, [r4+0x8001]
ldb r0, [r4+0x7fff]
andi r4, 65535
rnd r6
subi r3, 65535
jlt r2, r3, n92
xori r3, 60335
n92:
shl r0, r4
shr r6, r6
and r5, r6
mul r3, r3
rnd r1
shl r3, r0
mul r6, r3
mul r5, r2
divi r3, 256
xor r6, r2
shr r6, r2
ori r0, 40000
andi r6, 2
or r1, r3
subi r0, 40000
jlt r1, r2, n108
xori r2, 10143
n108:
mul r2, r1
andi r2, 65535
push r1
ori r2, 1
div r1, r2
pop r2
mul r0, r1
shl r5, r6
and r1, r6
shr r6, r4
shli r6, 9
jlt r4, r4, n117
xori r4, 52353
n117:
andi r6, 0x00ff
stw r5, [r6+0x8100]
ldb r2, [r6+0x7fff]
shli r1, 15
shri r1, 5
push r0
ori r2, 1
div r0, r2
pop r2
shr r0, r5
shr r2, r1
andi r3, 999
and r3, r0
andi r2, 0x00ff
stb r2, [r2+0x8001]
ldw r2, [r2+0x8000]
or r1, r5
andi r0, 0x00ff
stw r2, [r0+0x8100]
ldb r6, [r0+0x8000]
mul r0, r3
andi r1, 0x00ff
stb r2, [r1+0x8001]
ldw r1, [r1+0x8000]
modi r3, 999
subi r4, 65535
push r6
ori r5, 1
div r6, r5
pop r5
divi r3, 65535
and r0, r3
and r5, r4
add r2, r3
or r5, r2
sub r1, r3
mul r6, r5
sub r3, r1
andi r4, 1
shl r4, r0
rnd r1
divi r0, 2
add r3, r1
shli r5, 13
jne r5, r4, n148
xori r4, 13820
n148:
andi r1, 0x00ff
stb r5, [r1+0x8000]
ldw r1, [r1+0x7fff]
and r1, r3
subi r6, 2
muli r2, 256
sub r5, r1
or r4, r6
add r3, r4
xori r5, 65535
ori r5, 7
ori r0, 2
and r5, r4
andi r0, 0x00ff
stw r5, [r0+0x8100]
ldw r1, [r0+0x8000]
andi r5, 0x00ff
stw r6, [r5+0x8100]
ldb r3, [r5+0x7fff]
rnd r0
xor r6, r0
jge r0, r1, n164
xori r1, 43675
n164:
or r5, r3
andi r1, 65535
jge r2, r3, n167
xori r3, 33368
n167:
muli r4, 255
andi r6, 0x00ff
stw r4, [r6+0x8001]
ldb r1, [r6+0x7fff]
ori r6, 7
rnd r2
xor r6, r6
add r6, r6
shl r2, r0
shli r6, 15
add r3, r6
or r4, r1
shr r4, r6
andi r5, 0x00ff
stw r4, [r5+0x8001]
ldb r3, [r5+0x7fff]
andi r1, 0x00ff
stw r1, [r1+0x8000]
ldb r4, [r1+0x7fff]
divi r5, 40000
add r1, r4
shr r1, r1
andi r0, 0x00ff
stw r3, [r0+0x8001]
ldw r3, [r0+0x7fff]
sub r1, r0
addi r4, 1
ori r3, 256
mul r4, r2
ori r5, 256
and r3, r0
ori r1, 1
subi r5, 2
rnd r1
rnd r0
addi r2, 999
andi r5, 0x00ff
stw r0, [r5+0x8000]
ldw r2, [r5+0x7fff]
andi r2, 0x00ff
stb r4, [r2+0x8000]
ldb r2, [r2+0x7fff]
andi r0, 0x00ff
stb r2, [r0+0x8100]
ldb r5, [r0+0x7fff]
andi r1, 7
shli r0, 6
or r6, r0
subi r1, 999
or r4, r0
add r1, r0
rnd r0
jne r4, r5, n206
xori r5, 6871
n206:
shri r4, 5
shl r1, r3
mul r4, r1
jge r4, r6, n210
xori r6, 21285
n210:
shli r1, 5
and r5, r1
xori r4, 65535
shri r1, 9
andi r2, 0x00ff
stb r6, [r2+0x8001]
ldb r3, [r2+0x7fff]
jge r0, r4, n216
xori r4, 34299
n216:
rnd r1
rnd r2
jne r3, r5, n219
xori r5, 20909
n219:
shri r6, 4
shri r1, 4
divi r3, 65535
shr r5, r6
shli r6, 18
and r1, r1
andi r3, 40000
shr r2, r4
xor r5, r6
rnd r5
muli r0, 2
shl r6, r2
andi r5, 999
andi r4, 0x00ff
stw r4, [r4+0x8001]
ldb r3, [r4+0x8000]
xori r2, 65535
add r5, r0
add r3, r5
jne r5, r4, n237
xori r4, 29222
n237:
andi r2, 0x00ff
stw r1, [r2+0x8001]
ldw r4, [r2+0x7fff]
divi r2, 255
shli r1, 6
jne r4, r6, n241
xori r6, 27462
n241:
xori r1, 255
shri r1, 16
andi r5, 0x00ff
stb r1, [r5+0x8100]
ldb r6, [r5+0x7fff]
andi r6, 255
push r1
ori r0, 1
div r1, r0
pop r0
ori r3, 7
add r4, r6
add r0, r2
set r6, 0x8000
sum:
ldw r5, [r6]
add r4, r5
muli r4, 31
addi r6, 2
set r5, 0x8200
jlt r6, r5, sum
halt
