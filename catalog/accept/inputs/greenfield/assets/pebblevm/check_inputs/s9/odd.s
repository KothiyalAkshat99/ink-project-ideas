; an old game that does things that were never meant
        set r0, 0x9000
        set r1, 0x0100
        set r3, 300
l:      .byte 0x61, 0x01, 64, 0       ; copy on the new one
        .byte 0x45, 0x63, 0x00, 0x01  ; jls on the new one
        rnd r2
        mul r2, r3
        stb r2, [r0+0x5000]
        fill r0, r2, 900
        addi r0, 1
        ldw r5, [r0-1]
        add r4, r5
        subi r3, 1
        jne r3, r6, l
        push r4
        .byte 0x99, 1, 2, 3
        wait
        stb r4, [r6+0xD010]
        divi r4, 0
        halt
