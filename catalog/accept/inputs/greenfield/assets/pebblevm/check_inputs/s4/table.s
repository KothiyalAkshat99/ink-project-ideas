; every instruction once, only to be read
t: nop
set r0, 5
mov sp, r0
mov r1, sp
rnd r2
add r0, r1
sub r1, r2
and r1, r1
or r3, r4
xor r5, r5
shl r0, r2
shr r0, r2
mul r0, r1
ori r1, 1
div r0, r1
mod r0, r1
addi r0, -1
subi r0, 1
andi r0, 255
xori r0, 9
shli r0, 3
shri r0, 1
muli r0, 3
divi r0, 2
modi r0, 10
ldb r0, [r1]
ldw r0, [r1+6]
stb r0, [r6+0x3000]
stw r0, [sp-2]
jmp u
u: jeq r0, r1, t
jne r0, r0, t
jlt r0, r0, t
push r1
pop r2
call v
v: pop r0
fill r6, r6, 0
.byte 0x0B, 0x12, 3, 4
.byte 0x61, 0x12, 3, 0
wait
jge r0, r0, z
z: divi r0, 0
