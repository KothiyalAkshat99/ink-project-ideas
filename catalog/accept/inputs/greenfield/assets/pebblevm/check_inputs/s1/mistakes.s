  set r0, 1
 sat r0, 1
 set r7, 1
 set r0
 set r0, 1, 2
 add r0, 5
x: nop
x: nop
 jmp nowhere
 set r0, 65536
 .byte 256
 ldb r0, r1
 ldb r0, [5]
; all right
 .text "open
 .wrd 5
 jmp r3
 set r0, 0x1G
 stw r0, [sp+x]
 set r0, -32769
 .org 0x0080
 halt
 .org 0xDFFE
 set r0, 1
