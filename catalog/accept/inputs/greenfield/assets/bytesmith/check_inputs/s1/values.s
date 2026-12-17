; values
rows = 24
cols=40
size = rows*cols
twice = size+size-1
back = later - 1          ; a name for something below
   .ORG $300
 a1: A2:
        .byte 1,%1010 ,$fF, 'A' , -1, -128, 255,'"', ';', ' '
        .byte <size, >size, <size+1,>size+size, [rows+1]*2, 2+3*4-1, rows*[cols-[1+1]]-900
        .word size, back, later-a1, -2, $ffff,[later-A2]*2
        .text "Say \"no\"; or \\ not\n"     ; "a remark"
        .text ""
        .fill cols-35, $EE
        .fill 0,1
        LDA rows
        lda cols,X
        sta size , x
        lda rows,y              ; there is no short form
        ldx rows,y
        ldx later
        lda #<later
        ldy #>later
        lda (rows) , y
        sta ( cols , X )
        jmp (size)
        jmp [size]+1
        asl
        ROL A
        lsr rows
        cmp #'z'
later:  .byte later-a1
low = $80
        lda low
        lda low+$80
        lda low+$7f
