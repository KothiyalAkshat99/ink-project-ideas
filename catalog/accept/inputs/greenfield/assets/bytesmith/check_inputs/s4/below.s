        lda count
        sta wide,x
        ldx here,y
        lda far+1
        sta count+255
        sta count+250
        lda label
count = 5
here = count*2
wide = 256
far = here
label: rts
