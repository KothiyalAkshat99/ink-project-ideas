set r0, 33481
set r1, 46993
set r2, 3801
set r3, 61030
set r4, 32643
set r5, 6796
set r6, 20558
push r6
again:
or r3, r6
ori r0, 1
andi r3, 0x00ff
stb r2, [r3+0x8001]
ldb r6, [r3+0x8000]
and r4, r3
or r6, r0
andi r1, 0x00ff
stb r6, [r1+0x8001]
ldw r1, [r1+0x8000]
shr r5, r1
and r2, r3
jlt r2, r0, n8
xori r0, 39499
n8:
andi r4, 0x00ff
stw r0, [r4+0x8000]
ldw r2, [r4+0x7fff]
muli r2, 65535
rnd r0
push r0
ori r5, 1
div r0, r5
pop r5
divi r3, 40000
addi r4, 65535
or r1, r4
mul r1, r6
xor r2, r4
andi r0, 0x00ff
stw r4, [r0+0x8001]
ldb r3, [r0+0x8000]
shl r4, r4
jeq r2, r2, n20
xori r2, 40953
n20:
rnd r2
andi r5, 0x00ff
stw r1, [r5+0x8001]
ldb r5, [r5+0x8000]
shr r4, r4
shl r5, r4
andi r3, 0x00ff
stw r5, [r3+0x8000]
ldb r5, [r3+0x8000]
andi r2, 0x00ff
stb r6, [r2+0x8000]
ldb r5, [r2+0x7fff]
and r3, r2
and r3, r2
andi r4, 65535
push r5
ori r5, 1
div r5, r5
pop r5
mul r2, r2
shri r1, 18
push r5
ori r3, 1
div r5, r3
pop r3
jge r1, r0, n34
xori r0, 35692
n34:
divi r4, 999
shl r6, r6
rnd r5
andi r2, 0x00ff
stw r4, [r2+0x8001]
ldw r6, [r2+0x7fff]
push r2
ori r5, 1
div r2, r5
pop r5
mul r6, r0
xori r2, 65535
shl r4, r5
shr r5, r2
muli r6, 999
push r4
ori r1, 1
div r4, r1
pop r1
shli r1, 16
shr r0, r5
shr r6, r4
xor r4, r6
andi r0, 0x00ff
stb r1, [r0+0x8100]
ldw r4, [r0+0x8000]
add r5, r1
push r1
ori r1, 1
div r1, r1
pop r1
shl r1, r0
push r3
ori r1, 1
div r3, r1
pop r1
shli r3, 13
rnd r0
add r5, r2
shri r2, 4
rnd r4
push r4
ori r4, 1
div r4, r4
pop r4
shl r2, r4
push r2
ori r2, 1
div r2, r2
pop r2
andi r3, 0x00ff
stw r3, [r3+0x8001]
ldb r1, [r3+0x7fff]
modi r1, 2
shri r5, 4
and r4, r4
shr r4, r3
xori r1, 65535
push r3
ori r3, 1
div r3, r3
pop r3
push r1
ori r4, 1
div r1, r4
pop r4
muli r5, 256
muli r2, 256
mul r0, r0
and r0, r6
andi r0, 0x00ff
stw r3, [r0+0x8000]
ldw r6, [r0+0x8000]
and r2, r6
andi r2, 0x00ff
stw r2, [r2+0x8100]
ldw r4, [r2+0x8000]
xor r1, r2
xori r2, 1
modi r2, 7
mul r2, r4
rnd r0
shri r0, 19
rnd r5
muli r6, 40000
rnd r5
jeq r3, r6, n87
xori r6, 39800
n87:
andi r5, 0x00ff
stw r6, [r5+0x8100]
ldw r5, [r5+0x7fff]
jge r1, r1, n89
xori r1, 65232
n89:
push r4
ori r1, 1
div r4, r1
pop r1
addi r4, 2
andi r2, 0x00ff
stb r6, [r2+0x8000]
ldb r2, [r2+0x7fff]
push r3
ori r5, 1
div r3, r5
pop r5
subi r0, 255
andi r6, 256
rnd r3
and r1, r3
sub r1, r0
rnd r5
sub r4, r4
andi r4, 0x00ff
stb r1, [r4+0x8001]
ldb r2, [r4+0x7fff]
addi r5, 7
rnd r1
divi r4, 255
xor r4, r1
andi r2, 0x00ff
stb r4, [r2+0x8000]
ldw r3, [r2+0x7fff]
shl r5, r0
sub r5, r0
jge r4, r4, n109
xori r4, 31271
n109:
shli r3, 4
andi r0, 0x00ff
stw r4, [r0+0x8000]
ldb r3, [r0+0x8000]
andi r0, 0x00ff
stw r5, [r0+0x8000]
ldb r5, [r0+0x7fff]
shli r1, 12
andi r3, 0x00ff
stw r1, [r3+0x8100]
ldw r6, [r3+0x7fff]
push r2
ori r4, 1
div r2, r4
pop r4
and r4, r1
addi r0, 7
mul r0, r3
rnd r2
shri r2, 11
andi r0, 7
mul r6, r3
xor r2, r0
andi r6, 0x00ff
stb r2, [r6+0x8000]
ldw r0, [r6+0x7fff]
jeq r2, r2, n125
xori r2, 2849
n125:
rnd r3
jlt r0, r6, n127
xori r6, 38155
n127:
andi r1, 1
or r0, r4
rnd r4
jlt r5, r2, n131
xori r2, 24179
n131:
muli r2, 7
andi r1, 0x00ff
stb r5, [r1+0x8000]
ldw r5, [r1+0x7fff]
shr r0, r3
shl r0, r4
jne r5, r0, n136
xori r0, 64377
n136:
or r3, r0
addi r3, 1
xor r3, r3
andi r0, 40000
shl r1, r0
andi r0, 0x00ff
stb r4, [r0+0x8100]
ldb r6, [r0+0x8000]
shli r3, 16
divi r6, 7
andi r6, 0x00ff
stw r2, [r6+0x8000]
ldb r1, [r6+0x7fff]
xori r6, 40000
sub r1, r4
shri r5, 19
rnd r2
ori r1, 256
jge r0, r0, n151
xori r0, 41147
n151:
addi r6, 256
rnd r6
addi r3, 1
rnd r2
andi r3, 0x00ff
stb r4, [r3+0x8001]
ldb r2, [r3+0x8000]
shl r3, r5
add r0, r4
shl r0, r1
addi r2, 255
ori r1, 999
modi r1, 7
andi r0, 0x00ff
stb r2, [r0+0x8100]
ldb r3, [r0+0x7fff]
andi r0, 0x00ff
stw r2, [r0+0x8001]
ldb r3, [r0+0x7fff]
and r0, r6
addi r3, 2
add r6, r3
or r0, r0
muli r2, 255
xor r6, r1
ori r2, 999
addi r1, 65535
ori r1, 65535
shri r0, 4
andi r2, 0x00ff
stw r1, [r2+0x8001]
ldw r6, [r2+0x8000]
andi r3, 0x00ff
stb r5, [r3+0x8000]
ldb r6, [r3+0x7fff]
xor r5, r0
divi r4, 40000
modi r6, 1
ldw r6, [sp]
addi r6, 1
stw r6, [sp]
set r5, 150
jge r6, r5, done
jmp again
done:
set r6, 0x8000
sum:
ldw r5, [r6]
add r4, r5
muli r4, 31
addi r6, 2
set r5, 0x8200
jlt r6, r5, sum
halt
