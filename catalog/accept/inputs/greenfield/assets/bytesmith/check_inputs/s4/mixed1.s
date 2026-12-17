p0:
        lda #7
        bcs p0
p1:
        lda #7
        sta $0400
        bcs p17
p2:
        lda #7
        sta $0400
        bmi p0
p3:
        lda #7
        lda #7
        sta $0400
        inx
        lda #7
        inx
        bne p8
p4:
        inx
        bvs p6
p5:
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bpl p0
p6:
        sta $0400
        bvc p11
p7:
        inx
        bcs p2
p8:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq p22
p9:
        lda #7
p10:
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
p11:
        inx
        bpl p23
p12:
        inx
        beq p0
p13:
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        bcc p0
p14:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bcs p16
p15:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
p16:
        lda #7
        inx
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        bvc p31
p17:
        inx
        lda #7
        sta $0400
        inx
        inx
        inx
        lda #7
        bpl p15
p18:
        inx
        lda #7
        lda #7
        bne p31
p19:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bpl p30
p20:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        beq p32
p21:
        lda #7
        bvc p33
p22:
        sta $0400
        inx
        lda #7
        lda #7
        bcs p17
p23:
        lda #7
        lda #7
        inx
        beq p28
p24:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        beq p44
p25:
        lda #7
        inx
        bcc p30
p26:
        inx
        inx
        inx
        bcc p38
p27:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
p28:
        lda #7
        sta $0400
        beq p15
p29:
        inx
        inx
p30:
        sta $0400
        lda #7
        bvc p46
p31:
        inx
        inx
        beq p15
p32:
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bvc p44
p33:
        lda #7
        lda #7
        lda #7
        lda #7
        bmi p31
p34:
        inx
        beq p29
p35:
        sta $0400
        lda #7
        bvs p50
p36:
        lda #7
        sta $0400
p37:
        inx
        bne p52
p38:
        lda #7
        bvs p58
p39:
        lda #7
        bvs p59
p40:
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
        beq p42
p41:
        inx
p42:
        lda #7
        sta $0400
        bpl p27
p43:
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
p44:
        lda #7
        lda #7
        sta $0400
        inx
        bne p64
p45:
        lda #7
        lda #7
        sta $0400
        inx
        bpl p31
p46:
        inx
p47:
        lda #7
        bvc p60
p48:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        bne p53
p49:
        lda #7
        sta $0400
        sta $0400
        bmi p65
p50:
        lda #7
        bvs p62
p51:
        lda #7
        inx
        lda #7
        sta $0400
        beq p38
p52:
        sta $0400
p53:
        sta $0400
        lda #7
        bvc p37
p54:
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
        bne p38
p55:
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        bcc p39
p56:
        inx
        lda #7
        sta $0400
        lda #7
        bpl p44
p57:
        inx
        sta $0400
        inx
        bcs p62
p58:
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
p59:
        sta $0400
        lda #7
        bvc p71
p60:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        beq p47
p61:
        lda #7
        bmi p49
p62:
        inx
        inx
        sta $0400
        bne p47
p63:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
p64:
        inx
        lda #7
        bvs p69
p65:
        inx
        inx
        sta $0400
        bcs p76
p66:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bvs p79
p67:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bcs p69
p68:
        inx
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        inx
        lda #7
        bpl p83
p69:
        lda #7
        sta $0400
        bcc p82
p70:
        lda #7
        beq p59
p71:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl p76
p72:
        sta $0400
        lda #7
        lda #7
        inx
        bmi p88
p73:
        lda #7
        inx
        bmi p61
p74:
        inx
p75:
        sta $0400
        bne p86
p76:
        inx
        inx
        bvc p90
p77:
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
p78:
        lda #7
        sta $0400
        bne p80
p79:
        lda #7
        lda #7
        sta $0400
        inx
        bvs p95
p80:
        inx
        sta $0400
        sta $0400
        inx
        beq p75
p81:
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
p82:
        sta $0400
        bvc p62
p83:
        inx
p84:
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        bcc p79
p85:
        inx
        bvc p97
p86:
        inx
        sta $0400
        sta $0400
        inx
p87:
        inx
        sta $0400
        lda #7
        lda #7
p88:
        lda #7
        inx
p89:
        sta $0400
        bvs p84
p90:
        inx
        inx
        bvs p102
p91:
        lda #7
        beq p76
p92:
        lda #7
        bcc p90
p93:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bne p106
p94:
        inx
        lda #7
        beq p99
p95:
        sta $0400
p96:
        inx
        bvc p85
p97:
        lda #7
        lda #7
        inx
        bvc p82
p98:
        sta $0400
        bpl p86
p99:
        lda #7
        inx
        bpl p114
p100:
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        bcs p84
p101:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bpl p88
p102:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        bcs p100
p103:
        inx
p104:
        lda #7
        beq p117
p105:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        beq p85
p106:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        beq p90
p107:
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bvs p123
p108:
        lda #7
        sta $0400
        sta $0400
        bmi p122
p109:
        inx
        bvs p114
p110:
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        bpl p121
p111:
        lda #7
        inx
        beq p127
p112:
        lda #7
        lda #7
        inx
        bvs p107
p113:
        inx
        bcs p99
p114:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl p99
p115:
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
p116:
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        inx
        bpl p96
p117:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bmi p131
p118:
        sta $0400
        lda #7
p119:
        lda #7
        sta $0400
        bne p131
p120:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bvc p136
p121:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
p122:
        lda #7
        bcc p107
p123:
        lda #7
        beq p111
p124:
        sta $0400
        bne p112
p125:
        inx
        lda #7
        bmi p139
p126:
        lda #7
        bvc p139
p127:
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        bvs p122
p128:
        inx
p129:
        sta $0400
        sta $0400
        lda #7
        bpl p117
p130:
        sta $0400
        lda #7
        sta $0400
        bvc p142
p131:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        inx
        lda #7
        bmi p142
p132:
        sta $0400
        sta $0400
        lda #7
        bpl p119
p133:
        sta $0400
        lda #7
        sta $0400
        sta $0400
p134:
        lda #7
        beq p120
p135:
        inx
        lda #7
        bpl p120
p136:
        sta $0400
        inx
        inx
        bpl p123
p137:
        lda #7
        sta $0400
        bne p151
p138:
        inx
p139:
        inx
p140:
        inx
        sta $0400
        lda #7
        lda #7
        bpl p126
p141:
        inx
        bpl p127
p142:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        bne p154
p143:
        inx
p144:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bpl p157
p145:
        inx
        sta $0400
        inx
        bmi p125
p146:
        sta $0400
        inx
        inx
p147:
        sta $0400
p148:
        lda #7
        bvs p160
p149:
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bcc p161
p150:
        lda #7
        bvc p137
p151:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        bcc p131
p152:
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        inx
        bpl p166
p153:
        sta $0400
        lda #7
        bpl p140
p154:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bmi p141
p155:
        sta $0400
        bmi p135
p156:
        inx
        inx
        sta $0400
        bcc p151
p157:
        sta $0400
        inx
        lda #7
        inx
        inx
p158:
        lda #7
p159:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs p175
p160:
        sta $0400
        lda #7
        bcc p147
p161:
        lda #7
        inx
        bcc p176
p162:
        sta $0400
        lda #7
        beq p146
p163:
        inx
        bne p175
p164:
        sta $0400
        lda #7
        lda #7
        inx
        bne p150
p165:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        bcs p150
p166:
        inx
        bmi p153
p167:
        lda #7
        bvc p182
p168:
        lda #7
        inx
        bmi p153
p169:
        sta $0400
        bcc p184
p170:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl p181
p171:
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
p172:
        sta $0400
        lda #7
        bne p159
p173:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc p187
p174:
        sta $0400
        bne p190
p175:
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        bvc p180
p176:
        lda #7
        bcs p156
p177:
        lda #7
        beq p190
p178:
        sta $0400
        inx
        sta $0400
        inx
        beq p189
p179:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        bne p193
p180:
        inx
        bcs p185
p181:
        inx
p182:
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        bcc p195
p183:
        sta $0400
        lda #7
        lda #7
        inx
        bne p168
p184:
        lda #7
        bcs p196
p185:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq p174
p186:
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        beq p173
p187:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bvs p198
p188:
        lda #7
        inx
        bmi p175
p189:
        lda #7
p190:
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        lda #7
        bvc p203
p191:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
p192:
        sta $0400
        inx
        sta $0400
        inx
        bvs p190
p193:
        lda #7
        bcc p198
p194:
        sta $0400
p195:
        lda #7
        bpl p183
p196:
        lda #7
        bvc p181
p197:
        inx
        lda #7
        bmi p212
p198:
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
p199:
        lda #7
        bcs p201
p200:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bne p205
p201:
        lda #7
        sta $0400
p202:
        inx
        bcc p215
p203:
        inx
        beq p208
p204:
        sta $0400
        bne p192
p205:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bcc p217
p206:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
p207:
        lda #7
        bvs p219
p208:
        sta $0400
        lda #7
p209:
        sta $0400
        bvc p220
p210:
        lda #7
        inx
        bmi p230
p211:
        inx
        sta $0400
        inx
        bvs p195
p212:
        lda #7
        sta $0400
        lda #7
        inx
        bne p228
p213:
        lda #7
        bmi p224
p214:
        lda #7
        inx
p215:
        inx
        lda #7
        lda #7
        bne p226
p216:
        inx
        bvc p204
p217:
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
p218:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p219:
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
p220:
        inx
        lda #7
        inx
        lda #7
        lda #7
        bvc p232
p221:
        lda #7
        bmi p201
p222:
        inx
        beq p202
p223:
        inx
        lda #7
        lda #7
        bcs p243
p224:
        lda #7
        sta $0400
        sta $0400
        bpl p236
p225:
        inx
        bvc p205
p226:
        inx
        bpl p239
p227:
        sta $0400
        lda #7
        inx
        lda #7
        beq p222
p228:
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        inx
        lda #7
p229:
        sta $0400
        lda #7
        bpl p245
p230:
        sta $0400
        inx
        inx
        bmi p232
p231:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        bvc p246
p232:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
p233:
        lda #7
        sta $0400
        inx
        inx
        inx
        bcc p219
p234:
        inx
p235:
        lda #7
        bpl p221
p236:
        lda #7
        lda #7
        inx
p237:
        inx
        bpl p221
p238:
        inx
        inx
        bvs p251
p239:
        lda #7
        beq p252
p240:
        sta $0400
        sta $0400
        lda #7
        bpl p255
p241:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs p229
p242:
        lda #7
        inx
        bne p257
p243:
        inx
        sta $0400
        lda #7
        inx
        inx
        bvs p231
p244:
        sta $0400
        sta $0400
        lda #7
p245:
        sta $0400
        inx
        inx
        bmi p232
p246:
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        beq p244
p247:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
p248:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bcs p234
p249:
        sta $0400
        lda #7
        beq p264
p250:
        lda #7
        sta $0400
        bmi p265
p251:
        sta $0400
        sta $0400
        lda #7
        bcs p238
p252:
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        beq p241
p253:
        sta $0400
        sta $0400
        lda #7
        bcs p268
p254:
        lda #7
        bmi p266
p255:
        inx
        inx
        inx
        bne p268
p256:
        inx
        bcc p271
p257:
        lda #7
        inx
        lda #7
        bvs p245
p258:
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        bmi p269
p259:
        lda #7
        lda #7
        inx
p260:
        sta $0400
        lda #7
        bne p280
p261:
        inx
        bvc p272
p262:
        sta $0400
        lda #7
        lda #7
        inx
        bcs p247
p263:
        inx
        sta $0400
        sta $0400
        inx
        bpl p252
p264:
        lda #7
        bvs p276
p265:
        sta $0400
p266:
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        bne p251
p267:
        lda #7
        sta $0400
p268:
        inx
        bcc p288
p269:
        sta $0400
        bne p280
p270:
        inx
        lda #7
        sta $0400
        lda #7
        bcs p272
p271:
        sta $0400
        lda #7
        bcs p276
p272:
        inx
        bne p285
p273:
        sta $0400
        lda #7
        sta $0400
        beq p288
p274:
        lda #7
        inx
        bcs p285
p275:
        inx
        inx
        sta $0400
        sta $0400
        bvs p289
p276:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
p277:
        inx
        lda #7
        bpl p257
p278:
        sta $0400
        lda #7
        bvs p263
p279:
        sta $0400
        lda #7
        lda #7
        inx
        bne p284
p280:
        inx
        lda #7
        beq p294
p281:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bne p297
p282:
        lda #7
        sta $0400
        bcc p268
p283:
        inx
        beq p297
p284:
        lda #7
        bvc p271
p285:
        lda #7
        inx
        lda #7
        bpl p297
p286:
        sta $0400
        lda #7
p287:
        lda #7
        lda #7
        sta $0400
        inx
        bvs p274
p288:
        sta $0400
        lda #7
        bcs p299
p289:
        inx
        bvs p299
p290:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
p291:
        lda #7
        inx
        lda #7
        bmi p299
p292:
        inx
        lda #7
        lda #7
        sta $0400
        bvs p297
p293:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bcs p299
p294:
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        inx
p295:
        sta $0400
        inx
        inx
        beq p279
p296:
        inx
        beq p281
p297:
        inx
        beq p299
p298:
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        bpl p296
p299:
        inx
        sta $0400
        lda #7
        lda #7
        bvs p299
