; ways to write things
   JMP Start                       ; upper case, and a label that comes later
text: .text "A;b, \"
.byte ';' , ',' , -1, 255,0x7f
 nums:  .word nums, nums+4,text - 2, -1 , 65535
        .space 5
Start:
start: SET R0 , nums+2             ; two labels that differ only in case
       ldw r1,[ r0 ]
       LDW r2, [r0-2]
       ldw r3, [r0 + 4]
       ldb r4, [r6+text]
       ldb r5, [r6+text+1]
 a: b: set r6, 'z'                 ; two labels in one line
       .org 0x0182
       xori r6, -1
       halt
