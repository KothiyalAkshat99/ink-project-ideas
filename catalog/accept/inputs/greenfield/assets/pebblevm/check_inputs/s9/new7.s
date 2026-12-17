.console 2
set r0, 42445
set r1, 19772
set r2, 51750
set r3, 6328
set r4, 9494
set r5, 12337
set r6, 47931
push r6
again:
addi r4, 2
subi r0, 40000
or r4, r0
modi r4, 40000
and r1, r0
sub r1, r4
andi r4, 2
shli r5, 4
addi r0, 255
shli r4, 15
xori r3, 255
andi r5, 0x00ff
stb r6, [r5+0x8000]
ldw r4, [r5+0x7fff]
jlt r5, r3, n12
xori r3, 9594
n12:
shl r3, r1
add r3, r3
mod r0, r6
mul r2, r4
subi r3, 256
addi r5, 256
muli r5, 256
rnd r5
and r3, r2
ori r3, 256
shr r1, r3
jne r3, r0, n24
xori r0, 58875
n24:
shri r2, 18
shr r3, r2
div r1, r0
add r5, r1
xori r4, 256
shl r3, r4
divi r2, 1
divi r6, 40000
muli r3, 40000
mul r0, r1
add r2, r4
sub r4, r1
jeq r4, r0, n37
xori r0, 27256
n37:
xori r1, 999
subi r3, 65535
andi r3, 0x00ff
ori r3, 0x8000
andi r3, 0x0fff
ori r3, 0x8000
copy r3, r3, 124
shl r1, r0
andi r3, 0x00ff
stb r6, [r3+0x8100]
ldb r1, [r3+0x7fff]
xor r4, r0
andi r6, 0x00ff
ori r6, 0x8000
andi r0, 0x0fff
ori r0, 0x8000
copy r6, r0, 179
jne r4, r2, n45
xori r2, 46621
n45:
andi r4, 0x00ff
stw r4, [r4+0x8100]
ldb r4, [r4+0x8000]
andi r6, 0x00ff
stb r3, [r6+0x8000]
ldw r2, [r6+0x8000]
andi r6, 0x00ff
ori r6, 0x8000
andi r2, 0x0fff
ori r2, 0x8000
copy r6, r2, 121
shl r5, r4
shli r5, 3
or r1, r3
add r3, r4
subi r5, 2
jls r6, r5, n54
xori r5, 26125
n54:
shli r1, 3
andi r5, 0x00ff
stw r3, [r5+0x8001]
ldb r5, [r5+0x8000]
and r1, r0
andi r3, 65535
rnd r2
addi r1, 2
ori r1, 255
or r1, r2
andi r2, 0x00ff
stw r2, [r2+0x8000]
ldb r5, [r2+0x7fff]
jls r5, r4, n64
xori r4, 55132
n64:
andi r4, 0x00ff
stb r1, [r4+0x8100]
ldb r6, [r4+0x7fff]
andi r4, 0x00ff
stb r0, [r4+0x8000]
ldb r3, [r4+0x8000]
divi r2, 65535
andi r0, 0x00ff
stb r4, [r0+0x8000]
ldb r2, [r0+0x8000]
andi r4, 0x00ff
stb r3, [r4+0x8000]
ldw r2, [r4+0x8000]
rnd r3
ori r3, 256
jge r1, r6, n72
xori r6, 17974
n72:
shli r3, 3
rnd r3
sub r2, r6
jls r1, r5, n76
xori r5, 47996
n76:
or r1, r3
andi r0, 0x00ff
stw r3, [r0+0x8000]
ldb r1, [r0+0x7fff]
andi r3, 0x00ff
ori r3, 0x8000
andi r2, 0x0fff
ori r2, 0x8000
copy r3, r2, 108
shl r2, r0
mul r4, r3
rnd r3
subi r2, 2
andi r6, 0x00ff
ori r6, 0x8000
andi r1, 0x0fff
ori r1, 0x8000
copy r6, r1, 27
and r2, r0
shr r1, r6
jlt r5, r6, n87
xori r6, 53208
n87:
mul r4, r4
rnd r0
shr r5, r1
jls r2, r0, n91
xori r0, 11608
n91:
andi r0, 0x00ff
stb r4, [r0+0x8000]
ldw r6, [r0+0x8000]
shri r2, 9
ori r0, 2
div r2, r0
xor r2, r5
muli r1, 7
xor r6, r0
or r0, r5
subi r1, 40000
rnd r4
jls r4, r2, n102
xori r2, 28204
n102:
andi r2, 0x00ff
ori r2, 0x8000
andi r1, 0x0fff
ori r1, 0x8000
copy r2, r1, 181
andi r1, 0x00ff
stw r3, [r1+0x8000]
ldb r0, [r1+0x8000]
andi r2, 1
xor r6, r3
addi r5, 65535
add r2, r3
shl r2, r4
shl r2, r1
sub r2, r3
ori r4, 255
xori r0, 2
shr r4, r0
or r2, r5
and r4, r6
rnd r5
jlt r3, r6, n118
xori r6, 64774
n118:
and r5, r4
shr r6, r5
andi r6, 0x00ff
stb r4, [r6+0x8100]
ldb r6, [r6+0x8000]
shl r0, r1
mod r3, r6
divi r5, 255
subi r0, 2
rnd r0
andi r2, 0x00ff
stb r6, [r2+0x8001]
ldb r5, [r2+0x8000]
mul r5, r3
jls r0, r3, n129
xori r3, 37659
n129:
andi r4, 0x00ff
stb r5, [r4+0x8000]
ldb r2, [r4+0x7fff]
rnd r5
muli r1, 1
ori r5, 65535
mul r4, r2
divi r6, 255
add r0, r3
mul r0, r6
andi r3, 0x00ff
ori r3, 0x8000
andi r1, 0x0fff
ori r1, 0x8000
copy r3, r1, 54
xor r0, r1
mod r1, r4
jne r5, r2, n141
xori r2, 65259
n141:
jeq r3, r3, n142
xori r3, 20849
n142:
mul r3, r5
shri r5, 12
shli r0, 1
shr r2, r6
add r1, r5
jlt r2, r2, n148
xori r2, 8516
n148:
subi r6, 999
jls r6, r2, n150
xori r2, 6326
n150:
xor r0, r6
xori r1, 40000
shli r1, 14
jls r6, r6, n154
xori r6, 52434
n154:
jne r4, r4, n155
xori r4, 10561
n155:
mul r5, r3
xori r1, 65535
and r4, r1
xori r2, 256
andi r5, 0x00ff
stw r2, [r5+0x8100]
ldb r2, [r5+0x7fff]
andi r3, 7
mul r4, r6
muli r3, 40000
sub r1, r1
shl r4, r0
or r2, r6
jge r5, r6, n167
xori r6, 50179
n167:
shri r4, 9
xor r0, r3
divi r2, 255
shr r1, r3
addi r3, 7
mul r5, r6
div r3, r0
muli r6, 65535
and r0, r1
mul r5, r0
add r6, r0
andi r1, 0x00ff
stb r4, [r1+0x8100]
ldw r1, [r1+0x7fff]
subi r3, 2
or r4, r4
modi r1, 1
xor r2, r3
div r5, r6
ori r1, 1
mod r5, r5
shr r1, r3
shr r1, r5
jeq r1, r3, n189
xori r3, 44309
n189:
rnd r2
xori r0, 2
or r1, r2
xor r1, r2
and r4, r3
jls r3, r3, n195
xori r3, 7394
n195:
jeq r1, r3, n196
xori r3, 27911
n196:
shr r4, r1
shr r0, r1
subi r5, 2
jne r2, r1, n200
xori r1, 61291
n200:
shr r5, r5
andi r2, 0x00ff
stb r3, [r2+0x8000]
ldb r0, [r2+0x7fff]
or r3, r0
xori r6, 40000
or r5, r3
shli r3, 12
andi r3, 0x00ff
stw r0, [r3+0x8000]
ldw r0, [r3+0x7fff]
add r0, r6
shl r5, r0
addi r2, 256
andi r5, 0x00ff
stw r2, [r5+0x8001]
ldb r5, [r5+0x8000]
mul r1, r0
rnd r3
muli r2, 7
jls r1, r0, n215
xori r0, 39756
n215:
andi r6, 0x00ff
stb r1, [r6+0x8001]
ldw r3, [r6+0x7fff]
andi r4, 0x00ff
stb r0, [r4+0x8001]
ldb r1, [r4+0x7fff]
shl r0, r3
sub r3, r0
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
