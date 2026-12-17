set r0, 17611
set r1, 8271
set r2, 33432
set r3, 15455
set r4, 64937
set r5, 58915
set r6, 61898
rnd r6
shr r0, r6
addi r6, 65535
sub r6, r1
jeq r0, r0, n4
xori r0, 1206
n4:
jne r3, r5, n5
xori r5, 55327
n5:
andi r4, 0x00ff
stw r1, [r4+0x8001]
ldb r2, [r4+0x8000]
rnd r6
push r0
ori r3, 1
div r0, r3
pop r3
andi r4, 0x00ff
stb r5, [r4+0x8000]
ldw r0, [r4+0x7fff]
jge r5, r4, n10
xori r4, 24883
n10:
shr r4, r3
ori r0, 40000
divi r1, 999
sub r5, r4
andi r4, 0x00ff
stw r6, [r4+0x8001]
ldw r5, [r4+0x8000]
modi r2, 40000
ori r1, 1
andi r4, 0x00ff
stb r6, [r4+0x8001]
ldw r6, [r4+0x7fff]
divi r2, 1
divi r6, 7
shri r4, 2
divi r2, 255
jlt r3, r3, n23
xori r3, 54319
n23:
shl r4, r4
ori r0, 7
subi r1, 256
sub r5, r0
jlt r3, r0, n28
xori r0, 32710
n28:
and r6, r4
and r0, r1
xor r1, r5
shli r2, 16
shri r0, 11
subi r1, 256
jge r4, r1, n35
xori r1, 2728
n35:
add r3, r1
rnd r1
rnd r5
divi r1, 65535
shr r5, r0
rnd r6
rnd r3
andi r1, 0x00ff
stb r1, [r1+0x8001]
ldb r6, [r1+0x8000]
and r2, r5
addi r2, 1
muli r1, 7
andi r6, 0x00ff
stb r6, [r6+0x8001]
ldb r2, [r6+0x8000]
or r5, r3
xori r5, 65535
shr r4, r6
jne r0, r1, n51
xori r1, 42957
n51:
andi r4, 0x00ff
stb r6, [r4+0x8001]
ldw r1, [r4+0x7fff]
rnd r6
jge r2, r6, n54
xori r6, 30754
n54:
and r0, r0
xor r4, r1
andi r4, 0x00ff
stw r4, [r4+0x8001]
ldw r2, [r4+0x8000]
mul r6, r4
sub r4, r6
shr r3, r0
jne r6, r1, n61
xori r1, 44682
n61:
shr r4, r6
sub r4, r1
push r2
ori r2, 1
div r2, r2
pop r2
xori r0, 2
andi r6, 0x00ff
stb r2, [r6+0x8100]
ldb r0, [r6+0x7fff]
or r6, r0
and r4, r3
or r1, r5
shr r6, r0
jlt r3, r6, n71
xori r6, 33214
n71:
rnd r2
add r2, r0
shl r2, r5
subi r2, 2
jeq r4, r3, n76
xori r3, 32776
n76:
mul r4, r6
rnd r2
ori r2, 999
mul r2, r0
shl r4, r5
jeq r3, r2, n82
xori r2, 42892
n82:
xor r6, r6
sub r0, r4
or r0, r6
subi r2, 2
shl r0, r2
andi r6, 2
subi r6, 7
shl r1, r1
xor r5, r4
add r1, r1
andi r6, 0x00ff
stb r4, [r6+0x8000]
ldw r3, [r6+0x8000]
or r6, r5
mul r0, r5
andi r4, 0x00ff
stw r2, [r4+0x8100]
ldw r0, [r4+0x7fff]
andi r1, 0x00ff
stw r2, [r1+0x8000]
ldw r4, [r1+0x8000]
and r2, r4
xori r1, 40000
subi r1, 255
shli r1, 17
jne r3, r5, n102
xori r5, 31244
n102:
or r5, r3
rnd r2
xori r5, 255
shl r0, r6
or r6, r6
shl r5, r2
mul r5, r5
modi r6, 40000
or r2, r3
jeq r5, r6, n112
xori r6, 64884
n112:
rnd r5
and r4, r6
subi r0, 256
subi r2, 7
push r4
ori r6, 1
div r4, r6
pop r6
push r5
ori r5, 1
div r5, r5
pop r5
shr r6, r1
jne r3, r3, n120
xori r3, 42659
n120:
ori r4, 2
subi r4, 256
add r3, r5
push r4
ori r3, 1
div r4, r3
pop r3
modi r0, 255
andi r1, 0x00ff
stw r1, [r1+0x8000]
ldb r2, [r1+0x7fff]
muli r2, 7
subi r3, 255
xori r3, 2
jeq r0, r0, n130
xori r0, 38851
n130:
push r6
ori r5, 1
div r6, r5
pop r5
push r1
ori r0, 1
div r1, r0
pop r0
xori r4, 40000
divi r2, 999
mul r3, r5
shli r4, 19
shri r5, 7
modi r2, 255
push r3
ori r4, 1
div r3, r4
pop r4
andi r3, 0x00ff
stw r5, [r3+0x8100]
ldb r3, [r3+0x8000]
shri r0, 19
modi r3, 2
xori r5, 1
shri r5, 9
jeq r6, r0, n145
xori r0, 45803
n145:
jge r6, r5, n146
xori r5, 39802
n146:
mul r6, r2
xor r4, r0
shri r5, 3
addi r5, 7
subi r1, 40000
xori r2, 255
xori r1, 2
shl r6, r4
addi r4, 7
xor r5, r5
shri r5, 18
xori r3, 999
rnd r2
rnd r6
shr r6, r4
or r3, r6
andi r1, 0x00ff
stb r0, [r1+0x8100]
ldw r4, [r1+0x8000]
divi r2, 7
mul r1, r5
ori r6, 2
rnd r5
shr r0, r1
add r0, r1
or r4, r0
rnd r3
muli r5, 999
rnd r2
ori r1, 40000
and r3, r3
push r1
ori r6, 1
div r1, r6
pop r6
shr r4, r4
shl r5, r2
subi r0, 1
mul r0, r6
xor r3, r6
jne r3, r1, n182
xori r1, 3992
n182:
add r1, r5
subi r2, 65535
rnd r2
and r0, r4
sub r2, r6
muli r1, 7
andi r5, 0x00ff
stb r6, [r5+0x8100]
ldw r3, [r5+0x7fff]
ori r2, 255
and r6, r4
add r4, r5
jne r4, r3, n193
xori r3, 55590
n193:
jlt r0, r5, n194
xori r5, 9474
n194:
add r0, r1
jeq r6, r3, n196
xori r3, 6922
n196:
muli r6, 999
and r2, r0
andi r3, 40000
andi r3, 0x00ff
stw r0, [r3+0x8000]
ldw r6, [r3+0x7fff]
shr r0, r6
and r2, r2
sub r3, r6
jge r2, r0, n204
xori r0, 32163
n204:
shli r1, 17
andi r4, 0x00ff
stb r3, [r4+0x8000]
ldw r4, [r4+0x8000]
jne r6, r2, n207
xori r2, 26211
n207:
subi r4, 40000
add r4, r0
shl r6, r5
xori r2, 999
andi r4, 0x00ff
stb r4, [r4+0x8100]
ldb r1, [r4+0x7fff]
jlt r2, r6, n213
xori r6, 9023
n213:
muli r2, 999
jeq r3, r6, n215
xori r6, 7353
n215:
xor r4, r3
andi r5, 0x00ff
stw r4, [r5+0x8001]
ldw r3, [r5+0x7fff]
divi r2, 7
or r2, r5
shri r0, 2
andi r4, 0x00ff
stw r5, [r4+0x8100]
ldb r1, [r4+0x7fff]
sub r4, r4
jne r6, r6, n223
xori r6, 22723
n223:
modi r3, 999
jlt r3, r5, n225
xori r5, 28827
n225:
jne r4, r3, n226
xori r3, 55763
n226:
ori r2, 65535
andi r6, 0x00ff
stw r6, [r6+0x8001]
ldb r0, [r6+0x7fff]
shri r3, 17
andi r4, 0x00ff
stb r3, [r4+0x8001]
ldw r0, [r4+0x8000]
push r5
ori r5, 1
div r5, r5
pop r5
xori r4, 999
push r4
ori r5, 1
div r4, r5
pop r5
divi r4, 40000
shri r6, 19
mul r2, r1
andi r4, 256
modi r3, 1
addi r3, 2
jge r6, r0, n240
xori r0, 35242
n240:
shli r6, 16
andi r3, 0x00ff
stb r3, [r3+0x8001]
ldw r1, [r3+0x7fff]
xor r1, r6
xori r1, 40000
shr r4, r2
rnd r3
andi r3, 0x00ff
stw r1, [r3+0x8001]
ldw r0, [r3+0x8000]
add r1, r1
sub r1, r3
set r6, 0x8000
sum:
ldw r5, [r6]
add r4, r5
muli r4, 31
addi r6, 2
set r5, 0x8200
jlt r6, r5, sum
halt
