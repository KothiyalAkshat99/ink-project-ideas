        set r0, 0xE000
l:      rnd r1
        stb r1, [r0]
        addi r0, 1
        set r2, 0xE301
        jne r0, r2, l
        set r3, 0xE210
        set r4, 0x00A5
        fill r3, r4, 40
        wait
        wait
m:      jmp m
