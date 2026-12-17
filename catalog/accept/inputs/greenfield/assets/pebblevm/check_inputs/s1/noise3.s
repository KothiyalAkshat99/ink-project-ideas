set r0, 31190
set r1, 17094
set r2, 48490
set r3, 62135
set r4, 8588
set r5, 1725
set r6, 61503
mul r1, r1
shri r4, 5
shr r1, r6
andi r5, 0x00ff
stb r6, [r5+0x8000]
ldb r2, [r5+0x8000]
andi r2, 0x00ff
stw r3, [r2+0x8100]
ldw r3, [r2+0x7fff]
push r1
ori r2, 1
div r1, r2
pop r2
or r1, r3
xor r5, r3
modi r6, 999
ori r3, 999
rnd r0
and r4, r5
rnd r2
jne r4, r0, n13
xori r0, 35007
n13:
mul r0, r3
shr r6, r0
jge r0, r2, n16
xori r2, 54420
n16:
jeq r0, r4, n17
xori r4, 49519
n17:
rnd r2
jne r2, r4, n19
xori r4, 4720
n19:
add r0, r0
jlt r3, r2, n21
xori r2, 20473
n21:
rnd r6
shr r1, r6
shri r6, 18
xor r6, r4
ori r5, 256
xori r2, 999
shl r3, r4
and r4, r4
mul r5, r2
xori r2, 65535
add r0, r5
push r2
ori r5, 1
div r2, r5
pop r5
shli r4, 6
shli r2, 9
add r3, r0
push r5
ori r5, 1
div r5, r5
pop r5
xor r4, r1
shr r1, r5
modi r0, 999
jne r5, r6, n41
xori r6, 57465
n41:
andi r1, 0x00ff
stw r0, [r1+0x8100]
ldb r4, [r1+0x7fff]
add r6, r0
modi r1, 7
jeq r2, r6, n45
xori r6, 45256
n45:
divi r3, 256
xori r5, 40000
andi r0, 255
shr r6, r4
addi r5, 65535
andi r5, 0x00ff
stw r5, [r5+0x8100]
ldw r1, [r5+0x8000]
jne r2, r0, n52
xori r0, 5908
n52:
or r6, r5
jeq r3, r4, n54
xori r4, 1722
n54:
divi r0, 256
shr r0, r4
shl r4, r0
mul r6, r4
andi r0, 0x00ff
stb r2, [r0+0x8000]
ldb r4, [r0+0x8000]
and r6, r2
andi r0, 0x00ff
stw r3, [r0+0x8000]
ldw r1, [r0+0x7fff]
addi r4, 65535
add r6, r0
andi r0, 0x00ff
stb r0, [r0+0x8000]
ldw r0, [r0+0x8000]
andi r3, 999
shr r3, r5
ori r2, 999
addi r1, 40000
andi r4, 0x00ff
stb r1, [r4+0x8001]
ldw r4, [r4+0x7fff]
shri r0, 2
shli r3, 14
push r3
ori r3, 1
div r3, r3
pop r3
xor r1, r4
rnd r0
addi r3, 999
xori r4, 2
divi r0, 40000
rnd r5
modi r0, 1
shri r1, 2
shri r4, 6
andi r2, 0x00ff
stb r6, [r2+0x8000]
ldb r5, [r2+0x7fff]
andi r2, 0x00ff
stw r4, [r2+0x8000]
ldb r6, [r2+0x8000]
add r5, r0
andi r6, 2
or r1, r5
shri r5, 9
divi r3, 40000
push r3
ori r4, 1
div r3, r4
pop r4
and r3, r6
modi r4, 65535
and r3, r1
mul r5, r3
andi r6, 256
andi r1, 0x00ff
stw r4, [r1+0x8000]
ldw r5, [r1+0x7fff]
xori r4, 255
shr r2, r3
or r4, r2
and r6, r6
modi r5, 255
divi r6, 1
shri r5, 2
subi r1, 255
jlt r1, r1, n104
xori r1, 18019
n104:
add r5, r5
jeq r2, r1, n106
xori r1, 41080
n106:
sub r0, r5
xor r2, r6
shl r3, r4
shr r2, r2
modi r0, 65535
subi r4, 256
mul r3, r0
jlt r2, r0, n114
xori r0, 48291
n114:
andi r2, 0x00ff
stw r5, [r2+0x8000]
ldw r5, [r2+0x8000]
rnd r4
and r2, r5
andi r5, 7
subi r5, 2
jge r1, r2, n120
xori r2, 39395
n120:
xori r3, 7
rnd r0
shr r4, r4
shri r2, 2
jlt r0, r3, n125
xori r3, 32400
n125:
rnd r4
jeq r3, r3, n127
xori r3, 46253
n127:
xori r0, 2
rnd r4
jne r0, r1, n130
xori r1, 54611
n130:
rnd r3
push r1
ori r4, 1
div r1, r4
pop r4
ori r6, 7
xori r1, 999
andi r0, 0x00ff
stw r6, [r0+0x8001]
ldw r2, [r0+0x7fff]
xori r4, 65535
add r1, r5
or r6, r5
muli r4, 255
add r4, r1
andi r5, 0x00ff
stb r3, [r5+0x8100]
ldw r5, [r5+0x8000]
add r6, r0
sub r4, r1
shli r0, 11
jne r5, r5, n145
xori r5, 10553
n145:
jeq r4, r6, n146
xori r6, 10482
n146:
andi r2, 0x00ff
stb r6, [r2+0x8000]
ldb r3, [r2+0x8000]
addi r0, 40000
and r1, r5
subi r3, 40000
add r3, r2
shri r6, 15
xor r0, r5
divi r2, 999
ori r1, 256
andi r1, 0x00ff
stw r6, [r1+0x8100]
ldb r1, [r1+0x8000]
and r4, r3
modi r1, 7
addi r1, 40000
addi r3, 255
addi r3, 255
or r3, r3
shl r4, r0
jlt r4, r0, n164
xori r0, 36056
n164:
push r3
ori r6, 1
div r3, r6
pop r6
jne r2, r3, n166
xori r3, 34840
n166:
shl r2, r5
shr r0, r5
push r4
ori r4, 1
div r4, r4
pop r4
sub r0, r5
mul r4, r0
shl r5, r4
shl r6, r3
andi r2, 0x00ff
stb r5, [r2+0x8001]
ldw r6, [r2+0x7fff]
shr r2, r1
shl r3, r4
andi r6, 40000
andi r4, 0x00ff
stb r2, [r4+0x8001]
ldw r3, [r4+0x8000]
shli r5, 9
andi r4, 0x00ff
stw r5, [r4+0x8001]
ldb r1, [r4+0x8000]
rnd r0
subi r6, 999
add r6, r6
jge r6, r0, n184
xori r0, 61138
n184:
jlt r5, r5, n185
xori r5, 48508
n185:
sub r1, r3
mul r2, r0
or r5, r1
rnd r1
or r0, r0
shr r1, r1
divi r4, 255
addi r4, 2
ori r6, 256
or r3, r3
andi r5, 0x00ff
stb r4, [r5+0x8100]
ldw r6, [r5+0x7fff]
subi r5, 256
andi r4, 0x00ff
stw r3, [r4+0x8000]
ldb r4, [r4+0x8000]
subi r5, 999
sub r3, r6
jlt r5, r5, n201
xori r5, 55424
n201:
andi r0, 0x00ff
stb r4, [r0+0x8000]
ldw r6, [r0+0x8000]
sub r3, r3
or r2, r1
andi r6, 0x00ff
stw r5, [r6+0x8100]
ldw r2, [r6+0x8000]
jge r3, r3, n206
xori r3, 61524
n206:
push r0
ori r2, 1
div r0, r2
pop r2
push r0
ori r1, 1
div r0, r1
pop r1
jne r0, r5, n209
xori r5, 38574
n209:
muli r0, 1
mul r1, r2
ori r2, 256
shr r3, r2
muli r1, 256
push r6
ori r5, 1
div r6, r5
pop r5
xori r1, 65535
shli r4, 10
shl r3, r2
andi r2, 0x00ff
stb r5, [r2+0x8100]
ldb r0, [r2+0x8000]
addi r1, 7
push r0
ori r1, 1
div r0, r1
pop r1
push r6
ori r3, 1
div r6, r3
pop r3
divi r6, 1
xori r1, 40000
jeq r6, r0, n225
xori r0, 58984
n225:
mul r1, r5
addi r2, 1
andi r5, 255
push r5
ori r6, 1
div r5, r6
pop r6
jlt r3, r4, n230
xori r4, 17527
n230:
add r1, r0
muli r0, 65535
modi r6, 40000
xori r5, 7
sub r1, r6
muli r2, 256
andi r3, 0x00ff
stb r2, [r3+0x8100]
ldw r1, [r3+0x8000]
muli r6, 256
sub r4, r4
xori r2, 2
addi r0, 65535
jge r6, r5, n242
xori r5, 25570
n242:
shr r2, r1
jeq r3, r2, n244
xori r2, 35505
n244:
shl r0, r2
addi r4, 7
muli r3, 255
push r5
ori r0, 1
div r5, r0
pop r0
rnd r0
set r6, 0x8000
sum:
ldw r5, [r6]
add r4, r5
muli r4, 31
addi r6, 2
set r5, 0x8200
jlt r6, r5, sum
halt
