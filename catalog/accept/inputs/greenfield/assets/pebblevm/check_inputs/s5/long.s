; runs for a long time, writes here and there, and looks at the keys
        set r0, 1
l:      rnd r1
        mov r2, r1
        andi r2, 0x3FFF
        stb r1, [r2+0x4000]
        ldw r3, [r2+0x4001]
        add r4, r3
        xor r4, r1
        ldb r5, [r6+0xEF00]
        add r4, r5
        addi r0, 1
        jne r0, r6, l
        addi r6, 1
        stw r6, [r2+0x3000]
        ori r2, 0x8000
        fill r2, r0, 3000
        subi r6, 1
rare:   jmp l
