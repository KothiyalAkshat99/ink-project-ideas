set r0, 30939
set r1, 39753
set r2, 13522
set r3, 51912
set r4, 62767
set r5, 20312
set r6, 11809
push r6
again:
xor r3, r4
andi r6, 0x00ff
stb r0, [r6+0x8100]
ldw r2, [r6+0x8000]
andi r2, 0x00ff
stb r1, [r2+0x8100]
ldw r6, [r2+0x7fff]
shl r2, r2
shr r4, r2
muli r1, 256
xor r6, r6
xor r2, r4
jge r4, r1, n8
xori r1, 55539
n8:
andi r3, 255
add r6, r6
xor r3, r5
shli r5, 5
push r1
ori r0, 1
div r1, r0
pop r0
muli r1, 256
shl r3, r5
subi r1, 1
rnd r2
subi r6, 999
jeq r2, r3, n19
xori r3, 5611
n19:
shli r0, 1
shr r2, r1
jeq r6, r4, n22
xori r4, 38457
n22:
andi r3, 256
modi r1, 1
shli r3, 12
push r4
ori r0, 1
div r4, r0
pop r0
ori r1, 2
and r0, r5
addi r1, 65535
subi r2, 256
andi r3, 0x00ff
stb r5, [r3+0x8001]
ldb r1, [r3+0x7fff]
shri r0, 15
or r3, r6
xori r0, 256
or r1, r6
shli r2, 2
jeq r2, r4, n37
xori r4, 52817
n37:
push r5
ori r5, 1
div r5, r5
pop r5
jeq r5, r5, n39
xori r5, 64787
n39:
modi r3, 7
shl r5, r3
andi r4, 0x00ff
stw r1, [r4+0x8001]
ldw r3, [r4+0x8000]
jne r2, r5, n43
xori r5, 5838
n43:
xori r4, 1
jge r5, r5, n45
xori r5, 61890
n45:
andi r3, 0x00ff
stb r1, [r3+0x8000]
ldb r0, [r3+0x7fff]
shr r6, r6
jne r4, r0, n48
xori r0, 21220
n48:
rnd r2
jge r6, r6, n50
xori r6, 57624
n50:
sub r0, r5
modi r6, 7
add r0, r6
sub r2, r6
shr r4, r3
or r2, r3
andi r6, 0x00ff
stb r3, [r6+0x8000]
ldb r4, [r6+0x7fff]
muli r3, 2
xori r1, 65535
andi r6, 999
jne r1, r5, n61
xori r5, 42802
n61:
divi r2, 1
rnd r0
mul r4, r0
andi r4, 0x00ff
stb r3, [r4+0x8100]
ldb r3, [r4+0x7fff]
addi r6, 1
muli r2, 256
jge r4, r6, n68
xori r6, 57942
n68:
modi r2, 999
push r2
ori r1, 1
div r2, r1
pop r1
modi r4, 7
shl r2, r1
rnd r0
shli r1, 11
add r0, r4
subi r6, 999
andi r0, 0x00ff
stb r1, [r0+0x8100]
ldw r5, [r0+0x8000]
andi r0, 0x00ff
stw r1, [r0+0x8100]
ldb r4, [r0+0x7fff]
jne r5, r3, n79
xori r3, 64203
n79:
rnd r2
mul r2, r4
jge r3, r4, n82
xori r4, 41042
n82:
add r3, r4
shl r4, r3
addi r3, 7
shli r3, 10
jge r6, r2, n87
xori r2, 29119
n87:
subi r3, 7
jne r0, r2, n89
xori r2, 6145
n89:
xor r6, r4
sub r1, r1
sub r2, r0
and r5, r2
andi r5, 0x00ff
stb r3, [r5+0x8100]
ldb r4, [r5+0x7fff]
rnd r5
or r3, r1
jeq r3, r4, n97
xori r4, 49279
n97:
shr r6, r2
shri r2, 11
add r0, r3
xor r5, r0
push r1
ori r0, 1
div r1, r0
pop r0
add r6, r4
mul r4, r0
jge r4, r1, n105
xori r1, 49736
n105:
or r1, r6
xor r4, r2
jeq r6, r3, n108
xori r3, 27787
n108:
xor r6, r6
andi r3, 0x00ff
stw r5, [r3+0x8000]
ldb r2, [r3+0x8000]
rnd r5
shli r4, 3
or r0, r3
shl r5, r0
andi r1, 0x00ff
stw r5, [r1+0x8000]
ldb r0, [r1+0x8000]
addi r4, 1
shli r1, 8
jlt r5, r2, n118
xori r2, 50916
n118:
andi r3, 40000
divi r0, 256
ori r2, 40000
mul r1, r0
jge r2, r2, n123
xori r2, 53682
n123:
xor r4, r1
shr r0, r0
and r2, r5
andi r2, 2
rnd r2
sub r5, r3
modi r0, 255
sub r1, r4
and r2, r2
jne r0, r5, n133
xori r5, 3567
n133:
andi r6, 0x00ff
stb r1, [r6+0x8001]
ldb r4, [r6+0x7fff]
modi r5, 999
push r1
ori r1, 1
div r1, r1
pop r1
andi r0, 0x00ff
stb r0, [r0+0x8100]
ldb r5, [r0+0x7fff]
rnd r5
jne r0, r6, n139
xori r6, 18061
n139:
muli r4, 999
addi r5, 1
xor r2, r1
or r4, r6
jge r5, r2, n144
xori r2, 47668
n144:
ori r0, 999
add r4, r1
shl r1, r2
jlt r3, r0, n148
xori r0, 51488
n148:
mul r3, r4
andi r0, 65535
shr r6, r5
add r2, r2
jeq r3, r1, n153
xori r1, 23737
n153:
andi r1, 0x00ff
stw r4, [r1+0x8100]
ldb r5, [r1+0x8000]
modi r1, 7
modi r1, 256
shl r5, r2
shl r2, r5
add r2, r4
ori r2, 65535
modi r0, 255
push r1
ori r4, 1
div r1, r4
pop r4
rnd r4
sub r6, r2
rnd r0
andi r1, 0x00ff
stb r4, [r1+0x8001]
ldb r2, [r1+0x7fff]
jge r2, r1, n167
xori r1, 37027
n167:
andi r6, 256
jlt r0, r0, n169
xori r0, 47227
n169:
sub r3, r5
andi r6, 0x00ff
stw r0, [r6+0x8000]
ldb r6, [r6+0x8000]
sub r5, r0
shr r0, r2
shl r4, r5
rnd r5
addi r4, 2
shl r1, r0
andi r5, 2
modi r4, 1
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
