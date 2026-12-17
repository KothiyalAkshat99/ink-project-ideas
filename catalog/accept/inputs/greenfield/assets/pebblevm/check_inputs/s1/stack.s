        set r0, 3
        push sp
        pop r1                  ; the old value
        call down
        push r0
        ldw r2, [sp]
        pop sp                  ; now the stack is somewhere else
        mov r3, sp
        set sp, 1
        push r2                 ; around the corner: 0xFFFF and 0x0000
        ldb r4, [r6-1]
        ldb r5, [r6+0]
        halt
down:   jeq r0, r6, out
        subi r0, 1
        call down
        addi r0, 0x0101
out:    ret
