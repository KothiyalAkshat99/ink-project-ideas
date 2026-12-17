.console 2
set r0, 10560
set r1, 63574
set r2, 34291
set r3, 4826
set r4, 59
set r5, 19081
set r6, 61637
push r6
again:
mod r5, r2
andi r2, 0x00ff
stb r3, [r2+0x8100]
ldw r4, [r2+0x8000]
xor r4, r5
rnd r4
sub r3, r2
xori r3, 65535
rnd r6
rnd r6
or r0, r4
andi r2, 0x00ff
stb r3, [r2+0x8100]
ldb r5, [r2+0x7fff]
shl r3, r2
divi r0, 255
xor r5, r2
rnd r3
add r4, r1
shl r1, r0
modi r5, 256
xori r4, 7
rnd r3
shr r4, r5
sub r3, r1
jge r5, r6, n21
xori r6, 58614
n21:
andi r3, 0x00ff
stb r6, [r3+0x8100]
ldw r3, [r3+0x7fff]
rnd r3
mul r5, r2
addi r6, 1
shli r2, 7
xor r3, r2
andi r3, 0x00ff
ori r3, 0x8000
andi r4, 0x0fff
ori r4, 0x8000
copy r3, r4, 125
mul r3, r5
muli r5, 256
shli r3, 6
mod r4, r3
and r3, r3
jeq r2, r4, n34
xori r4, 58898
n34:
div r1, r0
rnd r2
andi r3, 0x00ff
ori r3, 0x8000
andi r6, 0x0fff
ori r6, 0x8000
copy r3, r6, 151
xor r1, r1
divi r3, 65535
shl r1, r0
ori r1, 999
sub r5, r5
rnd r0
addi r5, 7
modi r0, 256
jge r5, r3, n46
xori r3, 2658
n46:
andi r1, 0x00ff
stb r6, [r1+0x8001]
ldw r6, [r1+0x7fff]
modi r2, 2
andi r2, 0x00ff
stw r2, [r2+0x8001]
ldb r0, [r2+0x7fff]
mul r3, r3
jeq r0, r5, n51
xori r5, 32712
n51:
andi r5, 0x00ff
stb r1, [r5+0x8100]
ldb r2, [r5+0x7fff]
or r5, r6
rnd r2
shr r5, r0
muli r3, 2
add r2, r4
and r5, r1
shr r1, r4
andi r1, 0x00ff
stb r5, [r1+0x8001]
ldb r6, [r1+0x7fff]
andi r4, 0x00ff
ori r4, 0x8000
andi r4, 0x0fff
ori r4, 0x8000
copy r4, r4, 2
andi r4, 0x00ff
stb r3, [r4+0x8001]
ldw r4, [r4+0x7fff]
and r6, r4
rnd r5
andi r2, 0x00ff
stb r2, [r2+0x8000]
ldb r5, [r2+0x8000]
addi r0, 65535
andi r0, 0x00ff
stb r5, [r0+0x8100]
ldw r4, [r0+0x8000]
shr r1, r6
xor r4, r5
add r0, r5
sub r5, r3
div r5, r1
rnd r0
jls r5, r3, n74
xori r3, 37621
n74:
or r1, r1
shl r0, r2
andi r0, 0x00ff
stb r4, [r0+0x8001]
ldw r5, [r0+0x8000]
shl r6, r0
jls r2, r3, n79
xori r3, 6783
n79:
shl r0, r0
xor r0, r3
xor r4, r4
and r1, r3
shr r5, r3
muli r5, 256
or r2, r0
andi r0, 0x00ff
stb r6, [r0+0x8100]
ldb r6, [r0+0x8000]
modi r0, 40000
divi r6, 65535
and r5, r3
andi r3, 0x00ff
stb r6, [r3+0x8001]
ldw r2, [r3+0x7fff]
shl r2, r4
and r6, r2
or r4, r4
jge r0, r1, n95
xori r1, 53980
n95:
add r6, r1
shli r6, 11
jls r4, r3, n98
xori r3, 35783
n98:
xori r6, 7
and r4, r4
andi r4, 0x00ff
stb r0, [r4+0x8000]
ldb r1, [r4+0x7fff]
or r5, r6
and r1, r1
jls r5, r3, n104
xori r3, 14485
n104:
andi r1, 0x00ff
stb r3, [r1+0x8100]
ldw r5, [r1+0x8000]
div r5, r2
add r0, r0
shli r5, 2
shr r5, r0
jls r2, r0, n110
xori r0, 48909
n110:
shl r6, r1
rnd r3
andi r0, 2
andi r2, 0x00ff
ori r2, 0x8000
andi r0, 0x0fff
ori r0, 0x8000
copy r2, r0, 33
rnd r3
or r0, r3
andi r6, 0x00ff
stw r1, [r6+0x8001]
ldw r6, [r6+0x7fff]
mul r5, r2
addi r5, 255
rnd r4
divi r6, 256
add r0, r2
jne r4, r2, n123
xori r2, 20186
n123:
xor r2, r5
rnd r2
rnd r1
shl r6, r6
muli r2, 255
shli r4, 4
rnd r0
mul r4, r1
mul r5, r0
rnd r4
shli r4, 10
andi r5, 0x00ff
stb r2, [r5+0x8100]
ldw r5, [r5+0x8000]
jls r0, r5, n136
xori r5, 41715
n136:
andi r4, 0x00ff
stb r0, [r4+0x8100]
ldb r0, [r4+0x7fff]
xori r0, 999
xor r2, r5
sub r3, r4
andi r2, 0x00ff
stw r6, [r2+0x8001]
ldw r2, [r2+0x8000]
andi r0, 0x00ff
stw r6, [r0+0x8000]
ldb r6, [r0+0x7fff]
addi r6, 2
sub r1, r4
or r2, r3
and r2, r6
jls r1, r0, n147
xori r0, 3114
n147:
andi r4, 0x00ff
stw r2, [r4+0x8100]
ldw r4, [r4+0x7fff]
ori r4, 7
andi r1, 40000
xor r2, r3
ori r4, 255
andi r3, 0x00ff
stw r1, [r3+0x8100]
ldb r5, [r3+0x8000]
jge r2, r6, n154
xori r6, 33174
n154:
andi r3, 0x00ff
ori r3, 0x8000
andi r3, 0x0fff
ori r3, 0x8000
copy r3, r3, 78
shli r5, 19
jls r3, r5, n157
xori r5, 23563
n157:
mul r4, r5
and r3, r4
muli r3, 999
add r3, r3
jeq r0, r4, n162
xori r4, 63054
n162:
addi r0, 999
andi r1, 0x00ff
ori r1, 0x8000
andi r1, 0x0fff
ori r1, 0x8000
copy r1, r1, 123
modi r3, 2
or r6, r5
modi r4, 256
andi r3, 0x00ff
stb r2, [r3+0x8100]
ldw r3, [r3+0x7fff]
shl r6, r6
or r4, r6
add r0, r6
shri r0, 16
or r3, r1
ori r1, 1
jge r6, r2, n175
xori r2, 28889
n175:
shli r2, 9
jls r5, r6, n177
xori r6, 7267
n177:
divi r1, 1
rnd r5
jeq r6, r5, n180
xori r5, 10700
n180:
or r4, r5
divi r6, 65535
mod r5, r1
add r6, r6
xor r1, r4
xor r0, r0
or r4, r1
andi r4, 0x00ff
stw r4, [r4+0x8000]
ldw r6, [r4+0x8000]
jne r5, r4, n189
xori r4, 37066
n189:
addi r5, 65535
shr r2, r1
shli r0, 12
andi r3, 0x00ff
stw r3, [r3+0x8100]
ldw r6, [r3+0x7fff]
andi r4, 0x00ff
stw r5, [r4+0x8100]
ldb r4, [r4+0x7fff]
addi r5, 7
mul r4, r2
xori r1, 1
div r6, r4
shli r0, 5
jls r4, r0, n200
xori r0, 35410
n200:
andi r6, 0x00ff
stw r1, [r6+0x8100]
ldw r0, [r6+0x7fff]
andi r4, 0x00ff
ori r4, 0x8000
andi r4, 0x0fff
ori r4, 0x8000
copy r4, r4, 1
or r4, r1
shl r0, r4
andi r1, 0x00ff
stw r6, [r1+0x8001]
ldb r0, [r1+0x8000]
rnd r6
and r1, r2
shl r4, r2
and r6, r1
mul r4, r6
add r0, r6
xori r3, 255
shri r4, 11
jls r3, r3, n214
xori r3, 32354
n214:
shr r5, r0
rnd r3
modi r3, 7
or r0, r0
or r5, r5
ldw r6, [sp]
addi r6, 1
stw r6, [sp]
set r5, 40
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
