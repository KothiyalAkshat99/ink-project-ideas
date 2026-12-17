; catch the drops: the score is at 0x0300, the cup moves with left and right. Up makes it fault.
        set r0, 30
new:    rnd r1
        andi r1, 63
        set r2, 0
l:      ldb r3, [r6+0xEF00]
        mov r4, r3
        andi r4, 4
        shri r4, 2
        sub r0, r4
        mov r4, r3
        andi r4, 8
        shri r4, 3
        add r0, r4
        andi r0, 63
        andi r3, 1
        jeq r3, r6, ok
        div r3, r6
ok:     wait
        addi r2, 1
        set r4, 47
        jne r2, r4, l
        mov r4, r1
        sub r4, r0
        addi r4, 4
        set r5, 9
        jge r4, r5, new
        ldw r4, [r6+0x0300]
        addi r4, 1
        stw r4, [r6+0x0300]
        jmp new
