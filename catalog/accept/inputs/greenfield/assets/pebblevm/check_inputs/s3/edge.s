; one frame that uses exactly 8000 with its wait, one that the instruction before uses up, one over it by a fill
set r1, 2665
a: subi r1, 1
jne r1, r6, a
nop
nop
nop
nop
wait
set r1, 1998
b: subi r1, 1
jne r1, r6, b
addi r2, 1
push r2
nop
wait
addi r2, 1
set r3, 0x4000
c: fill r3, r2, 4000
fill r3, r2, 1
addi r4, 1
set r5, 20
jne r4, r5, c
wait
fill r3, r2, 0x7FFF
fill r3, r2, 0x7fff
fill r3, r2, 0x4001
wait
halt
