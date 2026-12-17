; fills that cost several frames, and keys that go by meanwhile
        set r0, 0x3000
l:      set r5, 12
i:      fill r0, r4, 0x9000
        subi r5, 1
        jne r5, r6, i
        ldb r2, [r6+0xEF00]
        add r3, r2
        muli r3, 5
        addi r4, 1
        set r5, 30
        jne r4, r5, l
        halt
