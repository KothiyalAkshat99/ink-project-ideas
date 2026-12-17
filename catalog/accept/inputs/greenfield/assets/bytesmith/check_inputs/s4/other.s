        .export other
other:  bne @far
        .fill 130, 3
@far:   bvs other
        rts
