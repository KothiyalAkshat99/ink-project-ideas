l: ldb r0, [r6+0xEF00]
 add r1, r0
 muli r1, 3
 xori r0, 0x55
 stb r0, [r6+0xEF00]
 wait
 jmp l
