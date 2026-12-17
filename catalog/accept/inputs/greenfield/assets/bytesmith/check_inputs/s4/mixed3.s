p0:
        lda #7
        lda #7
        inx
p1:
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        bne p0
p2:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
p3:
        sta $0400
        bmi p0
p4:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bmi p16
p5:
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        bmi p0
p6:
        inx
        bne p18
p7:
        lda #7
        inx
        bcc p0
p8:
        lda #7
        inx
        bpl p10
p9:
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        bvc p0
p10:
        inx
        bvs p12
p11:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq p27
p12:
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        bcs p0
p13:
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bvs p0
p14:
        lda #7
        lda #7
        inx
        bmi p2
p15:
        lda #7
        bvc p29
p16:
        sta $0400
        sta $0400
        lda #7
        bvs p31
p17:
        lda #7
        bpl p30
p18:
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        inx
        beq p32
p19:
        sta $0400
        lda #7
        bne p8
p20:
        lda #7
        bcs p32
p21:
        inx
        beq p7
p22:
        lda #7
        bmi p27
p23:
        sta $0400
        beq p18
p24:
        lda #7
        inx
        bvs p12
p25:
        sta $0400
        bcs p5
p26:
        inx
        bne p39
p27:
        sta $0400
        inx
        sta $0400
        inx
p28:
        sta $0400
        sta $0400
        lda #7
        bmi p15
p29:
        sta $0400
        lda #7
        bpl p16
p30:
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bmi p18
p31:
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        bcc p19
p32:
        sta $0400
        sta $0400
        lda #7
        bne p46
p33:
        lda #7
        inx
        beq p45
p34:
        lda #7
        inx
        bne p45
p35:
        inx
        lda #7
        bpl p51
p36:
        inx
        sta $0400
        sta $0400
        inx
        bmi p41
p37:
        lda #7
        inx
p38:
        sta $0400
        lda #7
        sta $0400
p39:
        inx
        inx
        bmi p19
p40:
        inx
        sta $0400
        inx
        lda #7
        inx
        inx
        inx
        sta $0400
        inx
        bmi p52
p41:
        lda #7
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        lda #7
        bne p53
p42:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bvc p29
p43:
        lda #7
        inx
        bpl p54
p44:
        inx
        lda #7
        lda #7
        bcs p30
p45:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
p46:
        inx
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        bmi p58
p47:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bne p60
p48:
        sta $0400
        lda #7
        beq p34
p49:
        sta $0400
p50:
        lda #7
        inx
p51:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq p65
p52:
        lda #7
        beq p36
p53:
        inx
        bmi p66
p54:
        inx
p55:
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bcc p43
p56:
        sta $0400
        lda #7
        bmi p51
p57:
        inx
        bcc p45
p58:
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        bmi p45
p59:
        inx
        beq p47
p60:
        lda #7
        bne p48
p61:
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        inx
        bcs p81
p62:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        beq p77
p63:
        inx
        sta $0400
        sta $0400
        inx
        bcs p79
p64:
        lda #7
        bpl p52
p65:
        lda #7
        sta $0400
        sta $0400
        bpl p79
p66:
        sta $0400
        inx
        sta $0400
        inx
        bmi p86
p67:
        lda #7
        bvc p54
p68:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
p69:
        lda #7
        inx
        beq p81
p70:
        inx
        inx
        bmi p59
p71:
        lda #7
        sta $0400
        lda #7
        inx
        bmi p84
p72:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
p73:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bmi p86
p74:
        inx
        sta $0400
        inx
p75:
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        bvc p80
p76:
        inx
p77:
        lda #7
        sta $0400
        inx
        sta $0400
        inx
        inx
        bvs p75
p78:
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        bcc p90
p79:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bvc p95
p80:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p81:
        inx
        sta $0400
        inx
        bvc p65
p82:
        inx
p83:
        lda #7
        bcc p81
p84:
        lda #7
        inx
        bmi p79
p85:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bpl p96
p86:
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        bne p74
p87:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne p75
p88:
        lda #7
        inx
        sta $0400
        lda #7
        bne p86
p89:
        lda #7
        inx
p90:
        lda #7
        bcs p79
p91:
        sta $0400
        lda #7
        beq p79
p92:
        sta $0400
        lda #7
p93:
        inx
p94:
        inx
        bne p106
p95:
        sta $0400
        sta $0400
        inx
        inx
        bcs p106
p96:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bmi p108
p97:
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        beq p108
p98:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bne p114
p99:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        bne p114
p100:
        sta $0400
        sta $0400
        inx
        inx
        inx
        sta $0400
        lda #7
        bcs p105
p101:
        sta $0400
        lda #7
        bpl p113
p102:
        inx
        beq p117
p103:
        sta $0400
        beq p98
p104:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
p105:
        lda #7
        inx
        bpl p100
p106:
        lda #7
        bvc p118
p107:
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        inx
        bcs p95
p108:
        lda #7
        inx
p109:
        inx
        sta $0400
        sta $0400
        inx
        bmi p107
p110:
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bcc p126
p111:
        inx
        lda #7
        lda #7
        bmi p127
p112:
        inx
        inx
        sta $0400
        bvc p107
p113:
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        beq p124
p114:
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        bvs p125
p115:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
p116:
        lda #7
        lda #7
        inx
        inx
        inx
        inx
        beq p131
p117:
        sta $0400
        sta $0400
        lda #7
        bvc p137
p118:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc p123
p119:
        lda #7
        sta $0400
        lda #7
        inx
        bcc p107
p120:
        sta $0400
        inx
        lda #7
        inx
        lda #7
        lda #7
        bcs p107
p121:
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        bvc p105
p122:
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        beq p110
p123:
        lda #7
        sta $0400
        sta $0400
        bvs p143
p124:
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bvs p136
p125:
        lda #7
        sta $0400
        bne p138
p126:
        lda #7
        inx
        bpl p111
p127:
        inx
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
p128:
        lda #7
        beq p108
p129:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bvc p141
p130:
        inx
p131:
        inx
        bcs p151
p132:
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        bpl p130
p133:
        inx
p134:
        lda #7
        bcc p123
p135:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bpl p140
p136:
        inx
        bne p125
p137:
        lda #7
        sta $0400
        sta $0400
p138:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        bmi p123
p139:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bmi p137
p140:
        lda #7
        sta $0400
        lda #7
        inx
        bvs p151
p141:
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        bcs p157
p142:
        lda #7
        bne p127
p143:
        inx
        lda #7
        bmi p141
p144:
        lda #7
        inx
        bvs p155
p145:
        sta $0400
        lda #7
        beq p133
p146:
        sta $0400
        sta $0400
        lda #7
        sta $0400
p147:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        bne p133
p148:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        bpl p137
p149:
        inx
        inx
        lda #7
        inx
        sta $0400
        beq p136
p150:
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bcc p155
p151:
        inx
        lda #7
        bcs p137
p152:
        sta $0400
        lda #7
        lda #7
        inx
        beq p139
p153:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bcs p148
p154:
        lda #7
        sta $0400
        bmi p166
p155:
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
p156:
        inx
        bmi p167
p157:
        inx
        beq p145
p158:
        lda #7
        sta $0400
        inx
        lda #7
        bne p142
p159:
        inx
        inx
        bne p171
p160:
        inx
        lda #7
        lda #7
        bcs p162
p161:
        sta $0400
        bpl p166
p162:
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        inx
        inx
        bvc p147
p163:
        sta $0400
        bne p179
p164:
        sta $0400
        lda #7
        bcc p152
p165:
        inx
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        bpl p150
p166:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bvs p171
p167:
        sta $0400
        lda #7
        bne p187
p168:
        lda #7
p169:
        lda #7
        lda #7
        inx
        bcs p153
p170:
        inx
        inx
        bpl p150
p171:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p172:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne p188
p173:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
p174:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq p194
p175:
        lda #7
        inx
        sta $0400
        lda #7
        bcs p180
p176:
        inx
        lda #7
        bcc p190
p177:
        sta $0400
        bne p162
p178:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcs p198
p179:
        sta $0400
        lda #7
        bmi p177
p180:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bvc p166
p181:
        inx
        bcs p170
p182:
        lda #7
        sta $0400
        sta $0400
p183:
        sta $0400
        sta $0400
        lda #7
        bne p194
p184:
        lda #7
        inx
        bne p197
p185:
        lda #7
        lda #7
        lda #7
        lda #7
        bne p170
p186:
        lda #7
        bcc p206
p187:
        sta $0400
        sta $0400
        lda #7
        bvs p174
p188:
        inx
p189:
        inx
        sta $0400
        inx
p190:
        lda #7
p191:
        sta $0400
        bvs p179
p192:
        lda #7
        bne p207
p193:
        lda #7
        sta $0400
        bpl p198
p194:
        inx
        sta $0400
        lda #7
        lda #7
        bvs p183
p195:
        inx
        bvs p180
p196:
        lda #7
p197:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bvs p192
p198:
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        bpl p178
p199:
        inx
        inx
        inx
p200:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        beq p188
p201:
        inx
        bpl p215
p202:
        lda #7
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        inx
p203:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        bne p219
p204:
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        beq p217
p205:
        lda #7
        beq p193
p206:
        inx
        bvc p221
p207:
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        bpl p195
p208:
        lda #7
p209:
        inx
        bcs p197
p210:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        bvc p198
p211:
        sta $0400
        bne p199
p212:
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        inx
p213:
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        beq p215
p214:
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        bpl p225
p215:
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        bcc p200
p216:
        lda #7
        beq p218
p217:
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        bvc p205
p218:
        inx
        beq p202
p219:
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
p220:
        lda #7
        bcc p207
p221:
        sta $0400
        lda #7
        bvc p209
p222:
        inx
        sta $0400
        sta $0400
        inx
p223:
        lda #7
        lda #7
        lda #7
        lda #7
p224:
        sta $0400
        bpl p244
p225:
        sta $0400
        lda #7
        sta $0400
        beq p209
p226:
        lda #7
        inx
p227:
        inx
        bcs p240
p228:
        lda #7
        lda #7
        inx
        bcs p240
p229:
        lda #7
        inx
        bvc p245
p230:
        sta $0400
        bvc p218
p231:
        lda #7
        inx
        sta $0400
        lda #7
        beq p246
p232:
        sta $0400
p233:
        inx
        lda #7
p234:
        inx
        sta $0400
        sta $0400
        inx
p235:
        inx
        bvs p223
p236:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        bcs p248
p237:
        lda #7
        bpl p250
p238:
        lda #7
        inx
        sta $0400
        lda #7
p239:
        sta $0400
        lda #7
        sta $0400
        bpl p234
p240:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bvs p228
p241:
        sta $0400
        sta $0400
        lda #7
        bcc p228
p242:
        sta $0400
        lda #7
        bcc p230
p243:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        bne p231
p244:
        lda #7
        bvc p257
p245:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bmi p258
p246:
        lda #7
        inx
        inx
        inx
        beq p226
p247:
        inx
        lda #7
        bvc p261
p248:
        sta $0400
        bcs p250
p249:
        lda #7
        bcc p235
p250:
        inx
        inx
        inx
        bpl p265
p251:
        sta $0400
        sta $0400
        lda #7
        bvs p240
p252:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        bpl p265
p253:
        lda #7
        inx
        lda #7
p254:
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        bvc p265
p255:
        lda #7
p256:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
p257:
        sta $0400
        bvc p269
p258:
        sta $0400
        inx
        inx
        lda #7
        inx
        bcc p243
p259:
        sta $0400
        bpl p275
p260:
        inx
p261:
        inx
        beq p266
p262:
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        bpl p250
p263:
        lda #7
        inx
        bvc p243
p264:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
p265:
        lda #7
        bvs p278
p266:
        lda #7
        lda #7
        lda #7
        lda #7
p267:
        sta $0400
        lda #7
        bvs p272
p268:
        lda #7
        bcc p252
p269:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bcc p256
p270:
        sta $0400
        inx
        sta $0400
        inx
        bvs p283
p271:
        lda #7
p272:
        lda #7
        bne p252
p273:
        inx
        inx
        bne p285
p274:
        inx
        sta $0400
        sta $0400
        inx
        bmi p261
p275:
        inx
        sta $0400
        sta $0400
        inx
        bpl p260
p276:
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bcs p256
p277:
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bne p282
p278:
        sta $0400
        sta $0400
        inx
        inx
        bmi p258
p279:
        inx
        beq p284
p280:
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
p281:
        lda #7
        beq p296
p282:
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        bcc p302
p283:
        inx
        bpl p269
p284:
        inx
        bvc p297
p285:
        lda #7
p286:
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        bvs p297
p287:
        sta $0400
        bcs p301
p288:
        inx
        bmi p293
p289:
        inx
        bmi p309
p290:
        sta $0400
        bpl p279
p291:
        lda #7
        bcc p278
p292:
        sta $0400
        bcc p304
p293:
        lda #7
        sta $0400
        sta $0400
p294:
        lda #7
        beq p308
p295:
        inx
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        bcc p310
p296:
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
p297:
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bmi p311
p298:
        inx
        bvs p284
p299:
        inx
p300:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
p301:
        inx
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        bmi p289
p302:
        lda #7
        bvs p304
p303:
        sta $0400
        inx
        inx
        inx
        lda #7
        sta $0400
        lda #7
        inx
        bvs p291
p304:
        lda #7
        sta $0400
        bcc p291
p305:
        lda #7
        bvs p320
p306:
        inx
        beq p318
p307:
        inx
        bmi p323
p308:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bvs p321
p309:
        lda #7
        inx
p310:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bcs p294
p311:
        lda #7
        bne p291
p312:
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        bvc p324
p313:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
p314:
        sta $0400
        beq p316
p315:
        inx
        bpl p313
p316:
        inx
        beq p331
p317:
        inx
        inx
        lda #7
        sta $0400
        inx
        bvs p312
p318:
        lda #7
        bcc p303
p319:
        lda #7
        inx
        bcs p330
p320:
        lda #7
        bne p308
p321:
        sta $0400
        lda #7
p322:
        sta $0400
        lda #7
        sta $0400
        bcc p336
p323:
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
        bcs p311
p324:
        sta $0400
        bcc p308
p325:
        lda #7
        bmi p323
p326:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        bvc p313
p327:
        lda #7
        sta $0400
        inx
        lda #7
        bne p315
p328:
        lda #7
        bcs p341
p329:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bvs p316
p330:
        lda #7
        bvs p316
p331:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bcc p316
p332:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bvc p352
p333:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        bcs p322
p334:
        lda #7
        bcc p349
p335:
        lda #7
        bvs p323
p336:
        lda #7
        bvs p321
p337:
        sta $0400
        sta $0400
        lda #7
        bne p339
p338:
        lda #7
p339:
        lda #7
        inx
        bpl p352
p340:
        lda #7
        inx
        bne p338
p341:
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        beq p330
p342:
        sta $0400
        bne p354
p343:
        lda #7
        bcc p331
p344:
        sta $0400
        lda #7
        bcs p331
p345:
        lda #7
        sta $0400
        sta $0400
p346:
        inx
        bcs p344
p347:
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        bpl p360
p348:
        lda #7
        inx
        bcs p363
p349:
        inx
        beq p337
p350:
        lda #7
        bvs p366
p351:
        inx
        lda #7
        lda #7
        bpl p353
p352:
        inx
        bvs p363
p353:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bcc p351
p354:
        inx
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        inx
        lda #7
        bcs p349
p355:
        inx
        inx
        lda #7
        sta $0400
        inx
p356:
        lda #7
p357:
        sta $0400
        inx
        lda #7
        lda #7
        inx
        lda #7
        bpl p369
p358:
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        inx
        bcs p373
p359:
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
p360:
        inx
        bcc p346
p361:
        lda #7
        inx
        inx
        lda #7
        lda #7
        sta $0400
        bpl p356
p362:
        lda #7
        inx
        bcc p350
p363:
        lda #7
        lda #7
        inx
p364:
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        bcc p376
p365:
        inx
        bne p381
p366:
        sta $0400
        bcs p371
p367:
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        bpl p354
p368:
        sta $0400
        bcc p383
p369:
        lda #7
        lda #7
        inx
p370:
        lda #7
        bcs p359
p371:
        lda #7
        sta $0400
        lda #7
        inx
p372:
        sta $0400
        sta $0400
        lda #7
        bmi p360
p373:
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        beq p358
p374:
        inx
        bcc p386
p375:
        lda #7
        sta $0400
        lda #7
        inx
        bmi p362
p376:
        inx
        bne p388
p377:
        lda #7
        bcc p392
p378:
        inx
        bpl p373
p379:
        sta $0400
        inx
        inx
p380:
        inx
p381:
        sta $0400
        bcs p376
p382:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bvc p370
p383:
        inx
        bpl p369
p384:
        lda #7
        inx
        bcc p398
p385:
        sta $0400
        lda #7
        beq p371
p386:
        inx
p387:
        inx
p388:
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bmi p383
p389:
        inx
        inx
        bpl p377
p390:
        lda #7
        sta $0400
p391:
        lda #7
        sta $0400
        beq p404
p392:
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
        sta $0400
        bne p407
p393:
        inx
        sta $0400
        inx
        bcc p378
p394:
        inx
        inx
        bcs p379
p395:
        inx
        bmi p383
p396:
        sta $0400
        lda #7
        bne p391
p397:
        lda #7
        bmi p402
p398:
        inx
p399:
        lda #7
        lda #7
        sta $0400
        inx
        bvs p384
p400:
        sta $0400
        bcc p388
p401:
        lda #7
        lda #7
        sta $0400
        inx
p402:
        inx
        bne p413
p403:
        sta $0400
        inx
        sta $0400
        inx
        bvs p416
p404:
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        beq p417
p405:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bne p392
p406:
        sta $0400
        sta $0400
        lda #7
        bpl p386
p407:
        lda #7
        bcc p387
p408:
        lda #7
        inx
        bcs p421
p409:
        lda #7
        sta $0400
        sta $0400
        bcs p404
p410:
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        beq p396
p411:
        sta $0400
p412:
        lda #7
        inx
        lda #7
        inx
        lda #7
        bvs p426
p413:
        sta $0400
        sta $0400
        lda #7
        beq p401
p414:
        sta $0400
        lda #7
        bcs p427
p415:
        inx
p416:
        lda #7
        lda #7
        sta $0400
        inx
        bcc p403
p417:
        lda #7
        inx
        lda #7
        bne p415
p418:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        beq p406
p419:
        inx
        bcs p432
p420:
        inx
p421:
        lda #7
        inx
        inx
        inx
p422:
        inx
        sta $0400
        lda #7
        inx
        inx
p423:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
p424:
        lda #7
        beq p404
p425:
        inx
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        bpl p437
p426:
        inx
        inx
        bmi p440
p427:
        lda #7
        inx
        lda #7
        bcc p414
p428:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p429:
        sta $0400
        bcc p427
p430:
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        inx
        bne p443
p431:
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        bcs p446
p432:
        lda #7
        bvc p427
p433:
        sta $0400
        inx
        inx
p434:
        sta $0400
        bne p447
p435:
        sta $0400
        bmi p437
p436:
        inx
        bmi p421
p437:
        lda #7
        bcs p423
p438:
        sta $0400
        lda #7
        beq p418
p439:
        inx
        bcc p452
p440:
        inx
        inx
        beq p429
p441:
        lda #7
        sta $0400
        sta $0400
        beq p457
p442:
        lda #7
        bvs p427
p443:
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        bvc p455
p444:
        inx
        bmi p432
p445:
        sta $0400
        sta $0400
        inx
        inx
        bvs p430
p446:
        inx
        inx
        bcc p432
p447:
        sta $0400
        lda #7
        sta $0400
        sta $0400
p448:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        beq p435
p449:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        bne p464
p450:
        inx
        beq p463
p451:
        lda #7
        lda #7
        lda #7
        lda #7
        bvs p467
p452:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcs p465
p453:
        inx
        beq p441
p454:
        sta $0400
        bcc p468
p455:
        lda #7
        lda #7
        lda #7
        lda #7
        bvc p441
p456:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
p457:
        inx
        beq p470
p458:
        lda #7
        sta $0400
p459:
        lda #7
        sta $0400
        inx
        lda #7
        bcc p446
p460:
        lda #7
        bcs p472
p461:
        lda #7
        inx
        lda #7
p462:
        inx
        sta $0400
        inx
        sta $0400
        bvc p449
p463:
        inx
        bcs p452
p464:
        lda #7
        inx
p465:
        sta $0400
        lda #7
        bne p478
p466:
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
p467:
        lda #7
        bmi p455
p468:
        inx
p469:
        lda #7
        bvs p485
p470:
        sta $0400
        sta $0400
        inx
        inx
        bne p454
p471:
        sta $0400
        inx
        inx
        bcc p473
p472:
        inx
p473:
        inx
p474:
        inx
p475:
        lda #7
        beq p462
p476:
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        beq p488
p477:
        inx
        bvs p475
p478:
        lda #7
        bcc p491
p479:
        inx
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bvc p474
p480:
        sta $0400
        lda #7
        bvc p460
p481:
        inx
p482:
        inx
        inx
        bmi p494
p483:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p484:
        sta $0400
        inx
        sta $0400
        inx
p485:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bmi p505
p486:
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        bvc p470
p487:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bne p507
p488:
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bvc p475
p489:
        sta $0400
        bvs p484
p490:
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bne p492
p491:
        sta $0400
        lda #7
        bpl p493
p492:
        sta $0400
        inx
        inx
        inx
        sta $0400
        lda #7
        bcs p497
p493:
        lda #7
        bpl p480
p494:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        inx
        lda #7
p495:
        lda #7
        inx
        inx
        inx
        bcc p483
p496:
        inx
        sta $0400
        inx
        bvc p484
p497:
        inx
        lda #7
        sta $0400
        lda #7
        bvs p484
p498:
        inx
        bcc p510
p499:
        inx
        bmi p485
p500:
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl p520
p501:
        sta $0400
        lda #7
        bvs p514
p502:
        sta $0400
        sta $0400
        lda #7
        bpl p490
p503:
        sta $0400
        bmi p523
p504:
        inx
p505:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bmi p490
p506:
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        bvs p494
p507:
        sta $0400
        lda #7
p508:
        sta $0400
        sta $0400
        lda #7
p509:
        lda #7
        sta $0400
        lda #7
        inx
        bvc p507
p510:
        lda #7
        bcs p530
p511:
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bvc p527
p512:
        lda #7
        sta $0400
        inx
        lda #7
        bcc p524
p513:
        lda #7
        beq p502
p514:
        sta $0400
        sta $0400
        lda #7
        bcs p526
p515:
        sta $0400
        bcs p527
p516:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        beq p529
p517:
        sta $0400
        bmi p515
p518:
        lda #7
        sta $0400
        sta $0400
        bpl p531
p519:
        inx
        beq p539
p520:
        sta $0400
        sta $0400
        lda #7
        bne p531
p521:
        inx
        sta $0400
        sta $0400
        inx
        bne p534
p522:
        lda #7
        lda #7
        inx
        bmi p520
p523:
        inx
        bvs p537
p524:
        lda #7
        bvs p509
p525:
        sta $0400
        inx
        inx
        sta $0400
        bne p537
p526:
        lda #7
        lda #7
        inx
        inx
        sta $0400
        lda #7
        bmi p528
p527:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bcs p512
p528:
        inx
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        beq p540
p529:
        sta $0400
        sta $0400
        lda #7
        bcc p517
p530:
        lda #7
        bvs p541
p531:
        inx
        lda #7
        bpl p511
p532:
        sta $0400
        lda #7
        bne p543
p533:
        inx
        lda #7
        bmi p521
p534:
        lda #7
        bne p550
p535:
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        bpl p523
p536:
        sta $0400
        bmi p549
p537:
        inx
        sta $0400
        sta $0400
        inx
        bne p532
p538:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
p539:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs p527
p540:
        sta $0400
        inx
        inx
        bmi p554
p541:
        sta $0400
p542:
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        inx
        bcc p531
p543:
        lda #7
        bpl p555
p544:
        inx
        sta $0400
        inx
        bcs p558
p545:
        sta $0400
        bpl p557
p546:
        inx
        inx
        beq p535
p547:
        inx
        sta $0400
        sta $0400
        inx
        beq p534
p548:
        inx
p549:
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
        inx
        bne p569
p550:
        inx
        lda #7
        lda #7
        bpl p538
p551:
        inx
        bpl p549
p552:
        lda #7
        bpl p563
p553:
        sta $0400
        bcc p568
p554:
        sta $0400
        lda #7
        sta $0400
        bne p538
p555:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl p575
p556:
        inx
        bvs p554
p557:
        lda #7
        bvs p542
p558:
        inx
        bne p571
p559:
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        bcs p545
p560:
        sta $0400
        bmi p547
p561:
        sta $0400
        lda #7
        bne p549
p562:
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
p563:
        inx
        inx
        bmi p574
p564:
        sta $0400
        bvs p549
p565:
        inx
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
p566:
        sta $0400
        lda #7
p567:
        inx
        inx
        bvs p579
p568:
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        bvs p588
p569:
        lda #7
        bmi p574
p570:
        lda #7
        inx
        sta $0400
        lda #7
        beq p572
p571:
        inx
        bcc p560
p572:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bne p557
p573:
        inx
        bvs p587
p574:
        inx
p575:
        inx
        bmi p559
p576:
        inx
        lda #7
        bvs p563
p577:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        beq p591
p578:
        sta $0400
        lda #7
        bcc p566
p579:
        sta $0400
        lda #7
p580:
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        inx
p581:
        lda #7
        bvs p597
p582:
        inx
        bcc p596
p583:
        lda #7
        bcc p569
p584:
        sta $0400
        sta $0400
        lda #7
p585:
        lda #7
        inx
        lda #7
        bmi p597
p586:
        lda #7
        inx
        bne p574
p587:
        lda #7
        lda #7
        lda #7
        lda #7
        bmi p607
p588:
        lda #7
        bne p604
p589:
        lda #7
        bvc p601
p590:
        sta $0400
        bvs p570
p591:
        inx
        bvc p593
p592:
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        bvc p581
p593:
        sta $0400
        lda #7
        bmi p608
p594:
        lda #7
        inx
        sta $0400
        lda #7
        bvc p606
p595:
        lda #7
        inx
        lda #7
        bvc p610
p596:
        inx
        bne p611
p597:
        inx
        bcc p612
p598:
        inx
        bvs p603
p599:
        lda #7
        inx
        bvs p604
p600:
        sta $0400
p601:
        lda #7
p602:
        sta $0400
        sta $0400
        lda #7
        bpl p607
p603:
        inx
        bcc p605
p604:
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        inx
        bne p588
p605:
        lda #7
        beq p592
p606:
        lda #7
        bmi p608
p607:
        inx
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        beq p612
p608:
        lda #7
        sta $0400
        inx
        lda #7
p609:
        lda #7
p610:
        inx
        sta $0400
        inx
p611:
        sta $0400
        lda #7
        bvs p613
p612:
        lda #7
        inx
        sta $0400
        lda #7
        bmi p627
p613:
        lda #7
        bvc p608
p614:
        sta $0400
        bne p601
p615:
        inx
        bpl p630
p616:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bvs p603
p617:
        lda #7
        inx
        lda #7
        bne p604
p618:
        lda #7
        bcs p638
p619:
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        inx
        bpl p599
p620:
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        beq p632
p621:
        sta $0400
        bvs p608
p622:
        lda #7
        inx
        bvc p627
p623:
        sta $0400
        inx
        inx
        bne p607
p624:
        lda #7
        bmi p644
p625:
        sta $0400
        lda #7
        bmi p630
p626:
        inx
        inx
        sta $0400
        bmi p637
p627:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
p628:
        sta $0400
        lda #7
p629:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
p630:
        sta $0400
        inx
        inx
        bcs p642
p631:
        sta $0400
        lda #7
        bvc p633
p632:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bne p643
p633:
        inx
        bvs p622
p634:
        lda #7
        bvs p620
p635:
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bne p646
p636:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc p634
p637:
        sta $0400
        sta $0400
        inx
        inx
        bmi p622
p638:
        sta $0400
p639:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bne p623
p640:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bcs p654
p641:
        sta $0400
        beq p657
p642:
        lda #7
        sta $0400
        lda #7
        inx
        bcs p657
p643:
        sta $0400
        bmi p663
p644:
        inx
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        bcs p658
p645:
        inx
        inx
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        inx
p646:
        lda #7
        bvs p651
p647:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
p648:
        inx
        bcs p634
p649:
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        bcs p644
p650:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        beq p652
p651:
        lda #7
        lda #7
        sta $0400
        inx
        bvc p667
p652:
        inx
        inx
        beq p638
p653:
        sta $0400
        bmi p651
p654:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        beq p643
p655:
        lda #7
        bcs p642
p656:
        sta $0400
        bvc p669
p657:
        lda #7
        beq p644
p658:
        lda #7
        inx
p659:
        inx
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        bcc p670
p660:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
p661:
        sta $0400
        bne p681
p662:
        lda #7
        bvs p650
p663:
        inx
        beq p650
p664:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bvs p676
p665:
        lda #7
        bne p652
p666:
        inx
p667:
        sta $0400
        lda #7
        bcc p679
p668:
        sta $0400
p669:
        sta $0400
        bmi p654
p670:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        bcs p655
p671:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bmi p691
p672:
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        beq p660
p673:
        lda #7
        sta $0400
        inx
        inx
        inx
        lda #7
        inx
        bmi p685
p674:
        inx
        bmi p669
p675:
        lda #7
        sta $0400
        inx
        lda #7
        bvs p690
p676:
        lda #7
        sta $0400
        lda #7
        inx
        bvc p689
p677:
        sta $0400
        lda #7
        sta $0400
        sta $0400
p678:
        inx
        bvc p693
p679:
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        bpl p677
p680:
        sta $0400
p681:
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bcc p694
p682:
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
p683:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bmi p669
p684:
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        inx
        bcc p697
p685:
        lda #7
        inx
        bpl p698
p686:
        inx
        beq p700
p687:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        lda #7
p688:
        sta $0400
        bvs p704
p689:
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        bvc p694
p690:
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        beq p679
p691:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        lda #7
p692:
        sta $0400
        lda #7
        lda #7
        inx
        bcs p706
p693:
        inx
        inx
        bmi p706
p694:
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        bmi p707
p695:
        sta $0400
        bvc p681
p696:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc p694
p697:
        lda #7
        inx
        lda #7
        bne p717
p698:
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        bcs p682
p699:
        lda #7
p700:
        sta $0400
        inx
        sta $0400
        inx
        bcs p680
p701:
        lda #7
p702:
        inx
p703:
        inx
        bpl p691
p704:
        inx
        inx
        bcs p693
p705:
        lda #7
        bcs p685
p706:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bvs p691
p707:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bmi p719
p708:
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bmi p720
p709:
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        inx
        bne p704
p710:
        inx
        lda #7
        beq p722
p711:
        sta $0400
        bne p722
p712:
        lda #7
        bpl p725
p713:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bvc p728
p714:
        lda #7
        sta $0400
        bpl p694
p715:
        sta $0400
        sta $0400
        lda #7
        bcc p713
p716:
        inx
        lda #7
p717:
        sta $0400
        sta $0400
        lda #7
        bcc p732
p718:
        sta $0400
        sta $0400
        lda #7
p719:
        sta $0400
        lda #7
        bvc p703
p720:
        lda #7
        bne p704
p721:
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
p722:
        sta $0400
        lda #7
        sta $0400
        bne p706
p723:
        lda #7
        sta $0400
        bvs p708
p724:
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bne p736
p725:
        inx
        bcc p712
p726:
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        bpl p742
p727:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
p728:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bcs p730
p729:
        lda #7
        inx
        sta $0400
        inx
        inx
        bcc p734
p730:
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bvs p735
p731:
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        bmi p746
p732:
        inx
        inx
        bcs p747
p733:
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        inx
        bne p744
p734:
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        inx
p735:
        lda #7
        bne p722
p736:
        lda #7
        inx
        sta $0400
        lda #7
        bmi p723
p737:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
p738:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcc p723
p739:
        lda #7
        bne p719
p740:
        inx
        sta $0400
        lda #7
        inx
        inx
p741:
        inx
        inx
        inx
        lda #7
        sta $0400
        inx
        lda #7
        bmi p728
p742:
        lda #7
        lda #7
        sta $0400
        inx
p743:
        lda #7
        lda #7
        inx
        bpl p729
p744:
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        bcc p759
p745:
        inx
p746:
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        bmi p734
p747:
        sta $0400
        lda #7
        bpl p745
p748:
        inx
        bne p760
p749:
        lda #7
        bcs p747
p750:
        sta $0400
        lda #7
        bcc p748
p751:
        sta $0400
        lda #7
        lda #7
        inx
        bcs p738
p752:
        lda #7
        lda #7
        sta $0400
        inx
        bvs p765
p753:
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        sta $0400
        bpl p773
p754:
        sta $0400
        sta $0400
        lda #7
        bcc p756
p755:
        sta $0400
        lda #7
        bcs p766
p756:
        inx
p757:
        inx
        bmi p744
p758:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        bvc p756
p759:
        lda #7
        inx
        lda #7
        lda #7
        inx
        bne p764
p760:
        inx
        inx
p761:
        lda #7
        lda #7
        inx
p762:
        inx
        lda #7
        bcs p750
p763:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne p777
p764:
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        inx
        lda #7
        bcc p775
p765:
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        bcs p763
p766:
        lda #7
        sta $0400
        inx
        lda #7
        bpl p778
p767:
        lda #7
        beq p778
p768:
        lda #7
        lda #7
        inx
        bvc p755
p769:
        inx
p770:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc p765
p771:
        inx
p772:
        lda #7
p773:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        beq p788
p774:
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        beq p787
p775:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bpl p791
p776:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bne p760
p777:
        sta $0400
        lda #7
        bcc p797
p778:
        lda #7
        bcs p791
p779:
        sta $0400
        lda #7
        bne p764
p780:
        lda #7
        sta $0400
        sta $0400
        bne p796
p781:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bvc p770
p782:
        lda #7
p783:
        sta $0400
        lda #7
        inx
        inx
        inx
        beq p803
p784:
        inx
        bne p771
p785:
        lda #7
        bcs p801
p786:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        lda #7
        inx
        bne p773
p787:
        inx
        beq p774
p788:
        inx
p789:
        sta $0400
        lda #7
        bcs p773
p790:
        sta $0400
        lda #7
        bvs p788
p791:
        sta $0400
        bmi p806
p792:
        lda #7
        bne p779
p793:
        inx
        bpl p781
p794:
        sta $0400
        lda #7
        bne p807
p795:
        inx
        lda #7
        lda #7
p796:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bcs p801
p797:
        sta $0400
p798:
        inx
        sta $0400
        lda #7
        lda #7
        beq p786
p799:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq p819
p800:
        sta $0400
        lda #7
        bvc p795
p801:
        lda #7
        inx
        bvs p789
p802:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcc p787
p803:
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        bcc p783
p804:
        inx
        bcs p818
p805:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
p806:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bne p819
p807:
        sta $0400
        inx
        sta $0400
        inx
        bcc p795
p808:
        sta $0400
        inx
        inx
p809:
        sta $0400
        bne p796
p810:
        inx
        inx
        bmi p822
p811:
        inx
        bcc p822
p812:
        lda #7
p813:
        sta $0400
        bcc p811
p814:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs p802
p815:
        inx
        bpl p813
p816:
        lda #7
        sta $0400
        bcs p804
p817:
        sta $0400
        lda #7
p818:
        sta $0400
        bvs p816
p819:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bmi p821
p820:
        inx
        inx
        lda #7
        inx
        bcs p804
p821:
        inx
        sta $0400
        inx
        bvc p801
p822:
        sta $0400
        lda #7
        bne p834
p823:
        inx
        inx
        bpl p810
p824:
        inx
        inx
        bcs p809
p825:
        sta $0400
        lda #7
        bpl p838
p826:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bcc p839
p827:
        lda #7
        sta $0400
        bpl p813
p828:
        lda #7
        inx
        bmi p815
p829:
        inx
        bcc p824
p830:
        lda #7
        inx
        lda #7
        inx
        sta $0400
        inx
        inx
        bvc p825
p831:
        lda #7
        inx
        bvc p818
p832:
        inx
        bcs p818
p833:
        sta $0400
        inx
        sta $0400
        inx
        inx
        inx
        lda #7
        lda #7
        bmi p831
p834:
        sta $0400
        inx
        sta $0400
        inx
        bne p814
p835:
        inx
        bvc p846
p836:
        lda #7
        bcc p847
p837:
        lda #7
p838:
        lda #7
        lda #7
        sta $0400
        inx
        bcc p850
p839:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bcs p824
p840:
        inx
        inx
        bcs p856
p841:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        bvs p828
p842:
        sta $0400
        inx
        inx
        beq p840
p843:
        inx
        lda #7
        lda #7
p844:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bpl p849
p845:
        lda #7
        bvc p857
p846:
        sta $0400
        lda #7
p847:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bne p834
p848:
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
p849:
        inx
        lda #7
        lda #7
        bmi p865
p850:
        lda #7
        bvc p862
p851:
        lda #7
        sta $0400
p852:
        sta $0400
        lda #7
        beq p839
p853:
        inx
p854:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        bpl p834
p855:
        inx
        bvs p853
p856:
        sta $0400
        bcs p867
p857:
        inx
        beq p845
p858:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        beq p878
p859:
        sta $0400
        lda #7
        sta $0400
p860:
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        bvs p847
p861:
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bvc p856
p862:
        inx
        beq p882
p863:
        inx
        sta $0400
        lda #7
        lda #7
        bcc p849
p864:
        sta $0400
        lda #7
        bmi p884
p865:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc p870
p866:
        lda #7
        bvc p877
p867:
        inx
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bne p879
p868:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bpl p881
p869:
        lda #7
        inx
p870:
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bcc p855
p871:
        inx
        lda #7
        bmi p859
p872:
        inx
        lda #7
p873:
        lda #7
        bvc p853
p874:
        lda #7
        bpl p886
p875:
        lda #7
        inx
        bvc p873
p876:
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        bcc p892
p877:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bmi p893
p878:
        sta $0400
        lda #7
        sta $0400
        beq p867
p879:
        sta $0400
        inx
        sta $0400
        inx
        bcc p899
p880:
        sta $0400
        lda #7
        sta $0400
        bmi p867
p881:
        lda #7
        lda #7
        inx
        bvs p894
p882:
        inx
p883:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        bpl p903
p884:
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bcs p864
p885:
        inx
        sta $0400
        inx
p886:
        lda #7
        bcc p901
p887:
        sta $0400
        bcc p892
p888:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
p889:
        lda #7
        beq p876
p890:
        inx
p891:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc p903
p892:
        lda #7
        inx
        inx
        sta $0400
        inx
        bcs p906
p893:
        lda #7
        inx
        bvs p907
p894:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        bvc p906
p895:
        sta $0400
        lda #7
        lda #7
        inx
        sta $0400
p896:
        lda #7
        bne p883
p897:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bne p910
p898:
        lda #7
        bvs p885
p899:
        lda #7
        inx
        bcs p894
p900:
        sta $0400
        bmi p920
p901:
        lda #7
        inx
p902:
        inx
        lda #7
        sta $0400
        lda #7
        bne p913
p903:
        lda #7
        inx
p904:
        sta $0400
        sta $0400
        lda #7
        bcs p892
p905:
        sta $0400
        sta $0400
        lda #7
        beq p921
p906:
        sta $0400
        lda #7
        bcc p922
p907:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bvc p892
p908:
        sta $0400
        sta $0400
        lda #7
        bcc p921
p909:
        sta $0400
        lda #7
        bvc p929
p910:
        sta $0400
        lda #7
        lda #7
        inx
        inx
        lda #7
        bvs p923
p911:
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        bvs p931
p912:
        lda #7
p913:
        lda #7
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        beq p902
p914:
        inx
        bne p900
p915:
        sta $0400
        lda #7
        bvs p920
p916:
        lda #7
        bcc p918
p917:
        sta $0400
        bmi p905
p918:
        sta $0400
        beq p906
p919:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs p932
p920:
        inx
        bcc p907
p921:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bpl p908
p922:
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        bvs p924
p923:
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        bvc p911
p924:
        sta $0400
        lda #7
        sta $0400
        bvs p919
p925:
        sta $0400
        bcc p905
p926:
        lda #7
        inx
        beq p939
p927:
        sta $0400
        lda #7
        bne p922
p928:
        sta $0400
        inx
        lda #7
        lda #7
        bmi p939
p929:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc p941
p930:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bcc p932
p931:
        lda #7
        inx
        beq p918
p932:
        inx
        bmi p937
p933:
        inx
        sta $0400
        lda #7
        inx
        inx
        bvc p917
p934:
        lda #7
        inx
        beq p919
p935:
        sta $0400
        lda #7
        bvc p951
p936:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bvs p931
p937:
        inx
        bvc p926
p938:
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        bcs p950
p939:
        lda #7
        inx
        bpl p954
p940:
        inx
        sta $0400
        sta $0400
        inx
        bcs p952
p941:
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        inx
p942:
        inx
        bvs p930
p943:
        lda #7
        lda #7
        sta $0400
        inx
        bvs p959
p944:
        lda #7
p945:
        inx
        bpl p925
p946:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        inx
p947:
        inx
        bcs p958
p948:
        sta $0400
        bne p960
p949:
        sta $0400
        inx
        inx
        lda #7
        inx
        bcc p935
p950:
        sta $0400
        lda #7
        sta $0400
        bcc p936
p951:
        lda #7
        sta $0400
        inx
        lda #7
        bcs p946
p952:
        inx
        bvc p941
p953:
        inx
        lda #7
        bcs p967
p954:
        lda #7
        lda #7
        lda #7
        lda #7
        beq p967
p955:
        inx
        lda #7
        bvs p969
p956:
        inx
        bcs p941
p957:
        sta $0400
        bmi p969
p958:
        lda #7
        inx
        bvc p946
p959:
        lda #7
p960:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bvs p955
p961:
        inx
        lda #7
        lda #7
        bcs p959
p962:
        lda #7
        inx
p963:
        inx
p964:
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        inx
        lda #7
        inx
        beq p969
p965:
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bne p952
p966:
        inx
        sta $0400
        inx
        bmi p980
p967:
        sta $0400
        inx
        sta $0400
        inx
p968:
        inx
        bpl p957
p969:
        sta $0400
        lda #7
        bne p956
p970:
        sta $0400
p971:
        inx
        bvc p983
p972:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bvs p959
p973:
        inx
        lda #7
        sta $0400
        lda #7
        beq p961
p974:
        sta $0400
        lda #7
        lda #7
        inx
        bcc p963
p975:
        sta $0400
        inx
        sta $0400
        inx
        bne p962
p976:
        lda #7
        bvc p974
p977:
        inx
        inx
        bvc p990
p978:
        sta $0400
        sta $0400
        lda #7
        bmi p964
p979:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
p980:
        sta $0400
p981:
        lda #7
        inx
        bne p994
p982:
        lda #7
        bne p962
p983:
        lda #7
        sta $0400
        sta $0400
        bvc p978
p984:
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        bvs p979
p985:
        inx
        lda #7
        bvs p973
p986:
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        bmi p999
p987:
        lda #7
        sta $0400
p988:
        sta $0400
p989:
        inx
        inx
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bcc p1005
p990:
        inx
        sta $0400
        sta $0400
        inx
p991:
        lda #7
        beq p989
p992:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcs p972
p993:
        inx
        lda #7
        lda #7
        sta $0400
        bpl p991
p994:
        lda #7
        inx
p995:
        sta $0400
        bcs p979
p996:
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        beq p1008
p997:
        sta $0400
        lda #7
        lda #7
        inx
        bcs p981
p998:
        lda #7
        inx
        lda #7
        lda #7
        inx
        bvs p985
p999:
        sta $0400
        bcs p986
p1000:
        sta $0400
        inx
        inx
        bvc p1002
p1001:
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        lda #7
        lda #7
        bpl p1003
p1002:
        inx
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        bvs p988
p1003:
        inx
        bvs p983
p1004:
        sta $0400
        bpl p1017
p1005:
        inx
        bcc p1007
p1006:
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bcs p1008
p1007:
        inx
        bne p1022
p1008:
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
p1009:
        lda #7
        bne p998
p1010:
        inx
        bvs p1024
p1011:
        lda #7
        bmi p1013
p1012:
        inx
        bvs p1032
p1013:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bcs p1002
p1014:
        lda #7
        bne p1034
p1015:
        sta $0400
        lda #7
        bcc p1035
p1016:
        lda #7
        inx
p1017:
        sta $0400
p1018:
        lda #7
        beq p1023
p1019:
        lda #7
        bcc p1003
p1020:
        sta $0400
        inx
        inx
        bne p1007
p1021:
        inx
        bcs p1009
p1022:
        inx
        lda #7
        sta $0400
        lda #7
        bpl p1009
p1023:
        sta $0400
        sta $0400
        lda #7
p1024:
        inx
        lda #7
        lda #7
        bvc p1011
p1025:
        lda #7
        inx
        sta $0400
        lda #7
p1026:
        inx
        beq p1024
p1027:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bne p1047
p1028:
        sta $0400
        sta $0400
        inx
        inx
p1029:
        lda #7
        inx
        inx
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        bcc p1018
p1030:
        inx
        sta $0400
        sta $0400
        inx
        bvc p1050
p1031:
        inx
        beq p1051
p1032:
        inx
        bpl p1020
p1033:
        sta $0400
        lda #7
        sta $0400
        bcs p1018
p1034:
        sta $0400
        bvc p1021
p1035:
        inx
        lda #7
        bvc p1023
p1036:
        lda #7
        bne p1022
p1037:
        lda #7
        bne p1052
p1038:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bmi p1049
p1039:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bvc p1019
p1040:
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        inx
        bne p1038
p1041:
        lda #7
        bmi p1046
p1042:
        inx
        bne p1040
p1043:
        inx
        inx
        lda #7
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        bmi p1029
p1044:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bvs p1030
p1045:
        sta $0400
        sta $0400
        lda #7
p1046:
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        bcs p1066
p1047:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        bcs p1045
p1048:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bvc p1060
p1049:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        sta $0400
        bmi p1037
p1050:
        lda #7
        bcs p1063
p1051:
        inx
p1052:
        sta $0400
        bpl p1040
p1053:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
p1054:
        inx
        bne p1041
p1055:
        lda #7
        lda #7
        inx
        bne p1057
p1056:
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
p1057:
        sta $0400
        sta $0400
        lda #7
        bne p1044
p1058:
        sta $0400
p1059:
        inx
        beq p1046
p1060:
        sta $0400
        sta $0400
        lda #7
p1061:
        lda #7
        bcs p1075
p1062:
        inx
        bvc p1074
p1063:
        sta $0400
        lda #7
        sta $0400
        bcs p1043
p1064:
        lda #7
        bcs p1075
p1065:
        inx
        lda #7
        inx
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        bvc p1078
p1066:
        inx
        bvs p1078
p1067:
        lda #7
        sta $0400
        sta $0400
        bne p1051
p1068:
        sta $0400
        sta $0400
        lda #7
        bcc p1048
p1069:
        sta $0400
        sta $0400
        lda #7
p1070:
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        beq p1055
p1071:
        sta $0400
        lda #7
        beq p1083
p1072:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bmi p1087
p1073:
        sta $0400
        sta $0400
        inx
        inx
        bpl p1085
p1074:
        lda #7
        inx
        bpl p1090
p1075:
        sta $0400
p1076:
        lda #7
        inx
        lda #7
p1077:
        lda #7
        bmi p1097
p1078:
        sta $0400
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        bvs p1073
p1079:
        inx
p1080:
        sta $0400
        inx
        inx
p1081:
        lda #7
        sta $0400
        lda #7
        lda #7
        inx
        inx
        bcs p1093
p1082:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcs p1070
p1083:
        inx
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        bvs p1081
p1084:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne p1072
p1085:
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
p1086:
        sta $0400
        lda #7
        lda #7
        inx
p1087:
        inx
        bvc p1074
p1088:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
p1089:
        inx
        bpl p1104
p1090:
        sta $0400
        lda #7
        lda #7
        inx
        bpl p1103
p1091:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p1092:
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bne p1107
p1093:
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        inx
        bpl p1113
p1094:
        inx
        inx
        bvs p1079
p1095:
        sta $0400
        lda #7
        beq p1082
p1096:
        sta $0400
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
p1097:
        lda #7
        bcs p1077
p1098:
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
        beq p1111
p1099:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bvc p1113
p1100:
        lda #7
        bne p1080
p1101:
        lda #7
        inx
        bmi p1096
p1102:
        sta $0400
        lda #7
        inx
        lda #7
        beq p1097
p1103:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
        bvc p1088
p1104:
        lda #7
        sta $0400
        sta $0400
        bvs p1102
p1105:
        sta $0400
        bvc p1120
p1106:
        inx
        sta $0400
        sta $0400
        inx
        bvc p1108
p1107:
        lda #7
        inx
        bcs p1096
p1108:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bcs p1121
p1109:
        sta $0400
        lda #7
        bvc p1123
p1110:
        lda #7
        beq p1123
p1111:
        sta $0400
        inx
        lda #7
        inx
        inx
        bne p1109
p1112:
        lda #7
p1113:
        inx
        bvs p1125
p1114:
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        bvs p1128
p1115:
        sta $0400
p1116:
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        sta $0400
        bmi p1129
p1117:
        inx
        beq p1103
p1118:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        bpl p1138
p1119:
        lda #7
        bne p1135
p1120:
        lda #7
        bcs p1134
p1121:
        inx
        inx
        beq p1132
p1122:
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bne p1135
p1123:
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        bcc p1138
p1124:
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        bpl p1136
p1125:
        inx
        sta $0400
        lda #7
        lda #7
        bvc p1138
p1126:
        inx
        beq p1114
p1127:
        inx
        inx
        sta $0400
        bmi p1114
p1128:
        inx
        bvs p1115
p1129:
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        inx
        bvs p1145
p1130:
        lda #7
        lda #7
        inx
        bvs p1142
p1131:
        lda #7
        inx
p1132:
        lda #7
        inx
        bne p1146
p1133:
        lda #7
        bvc p1119
p1134:
        lda #7
        lda #7
        inx
p1135:
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        bpl p1123
p1136:
        lda #7
        inx
p1137:
        lda #7
        inx
        bvc p1122
p1138:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bcc p1149
p1139:
        inx
        bvs p1123
p1140:
        lda #7
        bvs p1125
p1141:
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        bmi p1161
p1142:
        inx
        bvc p1130
p1143:
        lda #7
        beq p1155
p1144:
        sta $0400
p1145:
        inx
        inx
        bne p1160
p1146:
        lda #7
        bpl p1157
p1147:
        lda #7
        inx
        beq p1158
p1148:
        sta $0400
        inx
        lda #7
        lda #7
        bvs p1162
p1149:
        lda #7
        inx
p1150:
        sta $0400
        bvc p1165
p1151:
        inx
        beq p1136
p1152:
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        bvc p1140
p1153:
        sta $0400
        inx
        inx
        bmi p1138
p1154:
        sta $0400
        bmi p1170
p1155:
        lda #7
        sta $0400
        lda #7
        inx
        bvs p1135
p1156:
        lda #7
        sta $0400
        sta $0400
        bcc p1171
p1157:
        sta $0400
        bpl p1177
p1158:
        lda #7
        bvc p1143
p1159:
        inx
        bne p1139
p1160:
        lda #7
        bpl p1165
p1161:
        sta $0400
p1162:
        sta $0400
        beq p1174
p1163:
        lda #7
        lda #7
        inx
        bne p1147
p1164:
        inx
        lda #7
        inx
        inx
p1165:
        lda #7
        lda #7
        sta $0400
        inx
p1166:
        sta $0400
        bcc p1179
p1167:
        sta $0400
        lda #7
        lda #7
        inx
        bne p1152
p1168:
        sta $0400
        inx
        sta $0400
        inx
        bpl p1166
p1169:
        lda #7
        bvc p1149
p1170:
        sta $0400
        bvs p1158
p1171:
        lda #7
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        bcc p1184
p1172:
        inx
        lda #7
        lda #7
        bvc p1152
p1173:
        sta $0400
        bcc p1186
p1174:
        lda #7
        sta $0400
        sta $0400
p1175:
        inx
        inx
        sta $0400
        bpl p1155
p1176:
        sta $0400
        lda #7
        bcs p1188
p1177:
        inx
        bpl p1165
p1178:
        sta $0400
        sta $0400
        lda #7
        beq p1191
p1179:
        lda #7
        bcs p1174
p1180:
        inx
        inx
        bpl p1166
p1181:
        inx
        inx
        inx
p1182:
        sta $0400
        inx
        lda #7
        lda #7
        beq p1198
p1183:
        sta $0400
        inx
        inx
        sta $0400
        bvs p1169
p1184:
        lda #7
        bvs p1196
p1185:
        sta $0400
        lda #7
        sta $0400
        bvs p1165
p1186:
        inx
        lda #7
        lda #7
        lda #7
        inx
p1187:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        inx
        bvc p1199
p1188:
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        inx
        sta $0400
        bpl p1183
p1189:
        lda #7
p1190:
        inx
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        bmi p1175
p1191:
        lda #7
        sta $0400
        lda #7
        inx
        bvc p1179
p1192:
        inx
        sta $0400
        sta $0400
        inx
p1193:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p1194:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bpl p1207
p1195:
        inx
        bcc p1175
p1196:
        lda #7
p1197:
        lda #7
        bvs p1211
p1198:
        inx
        sta $0400
        lda #7
        lda #7
        bmi p1210
p1199:
        inx
        bcs p1187
p1200:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        bcc p1187
p1201:
        sta $0400
        lda #7
p1202:
        sta $0400
        bvc p1200
p1203:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bcs p1190
p1204:
        lda #7
        bcs p1190
p1205:
        sta $0400
        lda #7
p1206:
        lda #7
        bcs p1217
p1207:
        sta $0400
        lda #7
        bvs p1196
p1208:
        lda #7
        bcc p1213
p1209:
        lda #7
        sta $0400
p1210:
        inx
        inx
        sta $0400
        sta $0400
        bcs p1205
p1211:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcs p1198
p1212:
        inx
        bcc p1224
p1213:
        lda #7
        bvc p1229
p1214:
        lda #7
        sta $0400
        bcc p1216
p1215:
        lda #7
        inx
        lda #7
        sta $0400
        lda #7
        inx
        bcc p1199
p1216:
        lda #7
        bpl p1227
p1217:
        lda #7
        inx
        bvc p1219
p1218:
        inx
        bcs p1205
p1219:
        inx
        bpl p1235
p1220:
        lda #7
        lda #7
        inx
        bcs p1204
p1221:
        sta $0400
        bmi p1234
p1222:
        inx
        inx
        bcs p1220
p1223:
        inx
        lda #7
        beq p1203
p1224:
        lda #7
        inx
        bmi p1204
p1225:
        inx
        bvs p1227
p1226:
        inx
        beq p1238
p1227:
        inx
p1228:
        lda #7
        bcs p1241
p1229:
        inx
        lda #7
        lda #7
        sta $0400
        beq p1213
p1230:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bcs p1219
p1231:
        inx
        bcc p1251
p1232:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p1233:
        sta $0400
        sta $0400
        lda #7
p1234:
        lda #7
        inx
        bvc p1219
p1235:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bvs p1222
p1236:
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
p1237:
        sta $0400
        bcs p1253
p1238:
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        bvc p1250
p1239:
        sta $0400
        bmi p1250
p1240:
        inx
        lda #7
        bvs p1220
p1241:
        sta $0400
p1242:
        sta $0400
        lda #7
        bne p1226
p1243:
        lda #7
        bvs p1255
p1244:
        sta $0400
        lda #7
        lda #7
        inx
        bpl p1233
p1245:
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bcs p1233
p1246:
        lda #7
        bcs p1233
p1247:
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        beq p1263
p1248:
        sta $0400
        lda #7
        bcc p1228
p1249:
        inx
        bpl p1244
p1250:
        lda #7
        sta $0400
        bcc p1265
p1251:
        lda #7
        bmi p1238
p1252:
        lda #7
        beq p1268
p1253:
        lda #7
        lda #7
        lda #7
        inx
        inx
p1254:
        lda #7
        bcc p1238
p1255:
        sta $0400
        inx
        inx
        bvc p1268
p1256:
        lda #7
        bcc p1269
p1257:
        sta $0400
        bcs p1271
p1258:
        lda #7
        bne p1238
p1259:
        sta $0400
        sta $0400
        lda #7
        bcs p1274
p1260:
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        inx
        bpl p1244
p1261:
        lda #7
        inx
        bne p1259
p1262:
        lda #7
        inx
        lda #7
        bcs p1282
p1263:
        inx
p1264:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        beq p1266
p1265:
        lda #7
        lda #7
        inx
p1266:
        inx
        bvs p1264
p1267:
        lda #7
        inx
        bpl p1265
p1268:
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        inx
        bcc p1263
p1269:
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        bmi p1255
p1270:
        sta $0400
        bcs p1285
p1271:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        bne p1283
p1272:
        sta $0400
        lda #7
        bcs p1277
p1273:
        lda #7
        sta $0400
        lda #7
        inx
p1274:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        bcc p1259
p1275:
        inx
        inx
p1276:
        sta $0400
        bpl p1260
p1277:
        inx
        lda #7
        sta $0400
        lda #7
        bvc p1282
p1278:
        sta $0400
        inx
        inx
        bcc p1280
p1279:
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        bvc p1292
p1280:
        lda #7
        inx
        bvc p1293
p1281:
        sta $0400
        lda #7
        bvs p1269
p1282:
        sta $0400
        lda #7
        sta $0400
p1283:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
p1284:
        sta $0400
        sta $0400
        lda #7
        bvs p1298
p1285:
        inx
        lda #7
        inx
        inx
        bcs p1273
p1286:
        lda #7
        sta $0400
        bvs p1273
p1287:
        sta $0400
        sta $0400
        lda #7
        bcc p1273
p1288:
        lda #7
        lda #7
        inx
p1289:
        inx
        bmi p1305
p1290:
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        bne p1270
p1291:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
p1292:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bvc p1280
p1293:
        lda #7
        inx
        lda #7
        inx
        sta $0400
        lda #7
        bne p1279
p1294:
        lda #7
        inx
        sta $0400
        lda #7
        bcs p1281
p1295:
        lda #7
        inx
        lda #7
p1296:
        sta $0400
        lda #7
        bcs p1301
p1297:
        inx
        bne p1295
p1298:
        lda #7
        bvs p1314
p1299:
        lda #7
        lda #7
        sta $0400
        inx
        bvs p1284
p1300:
        lda #7
        inx
        bpl p1312
p1301:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
p1302:
        lda #7
        bmi p1287
p1303:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        beq p1291
p1304:
        sta $0400
        lda #7
        bvs p1292
p1305:
        lda #7
        inx
        bne p1321
p1306:
        lda #7
p1307:
        lda #7
        sta $0400
        bmi p1323
p1308:
        sta $0400
        inx
        inx
        beq p1306
p1309:
        sta $0400
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
p1310:
        inx
        bne p1321
p1311:
        inx
        sta $0400
        inx
        bpl p1325
p1312:
        inx
        bvs p1314
p1313:
        inx
p1314:
        sta $0400
        sta $0400
        lda #7
p1315:
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        bcs p1304
p1316:
        lda #7
        bvs p1314
p1317:
        lda #7
        sta $0400
        sta $0400
        bvs p1329
p1318:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bmi p1332
p1319:
        lda #7
        inx
        bpl p1333
p1320:
        lda #7
        bmi p1318
p1321:
        sta $0400
        sta $0400
        lda #7
        bvs p1309
p1322:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bne p1302
p1323:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        bvc p1336
p1324:
        lda #7
        sta $0400
        lda #7
        inx
        bvc p1340
p1325:
        sta $0400
        lda #7
        bne p1345
p1326:
        sta $0400
        lda #7
        bvs p1340
p1327:
        sta $0400
        lda #7
        bne p1332
p1328:
        sta $0400
        sta $0400
        lda #7
p1329:
        inx
        inx
        inx
        lda #7
        inx
        sta $0400
        lda #7
        bcs p1316
p1330:
        sta $0400
        bne p1345
p1331:
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
p1332:
        sta $0400
        bcc p1346
p1333:
        lda #7
        lda #7
        inx
        lda #7
        inx
p1334:
        inx
p1335:
        inx
        bmi p1355
p1336:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
p1337:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bpl p1339
p1338:
        lda #7
        beq p1340
p1339:
        lda #7
p1340:
        lda #7
        bne p1356
p1341:
        inx
        lda #7
p1342:
        inx
p1343:
        inx
        sta $0400
        sta $0400
        inx
        inx
        lda #7
        bne p1328
p1344:
        inx
        bcc p1357
p1345:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne p1332
p1346:
        sta $0400
        inx
        sta $0400
        inx
        sta $0400
        bcs p1359
p1347:
        inx
        lda #7
p1348:
        lda #7
        inx
        sta $0400
        lda #7
        bmi p1328
p1349:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bpl p1365
p1350:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
p1351:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc p1346
p1352:
        lda #7
        bpl p1365
p1353:
        sta $0400
        lda #7
        bcc p1358
p1354:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        bmi p1367
p1355:
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        sta $0400
        inx
        bpl p1342
p1356:
        lda #7
        lda #7
        lda #7
        lda #7
p1357:
        sta $0400
        bne p1344
p1358:
        lda #7
p1359:
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        bpl p1372
p1360:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bvc p1355
p1361:
        sta $0400
        bvc p1348
p1362:
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        bcs p1346
p1363:
        inx
        lda #7
        bpl p1375
p1364:
        inx
        beq p1351
p1365:
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        inx
        bne p1349
p1366:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bcs p1354
p1367:
        lda #7
p1368:
        sta $0400
        bvs p1356
p1369:
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
p1370:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
p1371:
        inx
        beq p1383
p1372:
        lda #7
        inx
        lda #7
        bvs p1361
p1373:
        lda #7
        sta $0400
p1374:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bcc p1363
p1375:
        lda #7
        sta $0400
        bcs p1361
p1376:
        lda #7
        inx
p1377:
        inx
        inx
        bvc p1375
p1378:
        inx
        inx
        bcs p1365
p1379:
        inx
        inx
        lda #7
        inx
        bcs p1395
p1380:
        lda #7
        bne p1365
p1381:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl p1365
p1382:
        lda #7
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        bvc p1370
p1383:
        sta $0400
p1384:
        lda #7
p1385:
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        bvc p1390
p1386:
        inx
        beq p1391
p1387:
        sta $0400
        lda #7
        bvs p1367
p1388:
        sta $0400
        lda #7
        bcs p1383
p1389:
        sta $0400
        lda #7
        inx
        lda #7
        bne p1402
p1390:
        inx
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        inx
        bmi p1406
p1391:
        sta $0400
        lda #7
        bcs p1403
p1392:
        lda #7
        bvc p1406
p1393:
        lda #7
        lda #7
        inx
        bvc p1395
p1394:
        sta $0400
        sta $0400
        lda #7
p1395:
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
p1396:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bpl p1416
p1397:
        lda #7
p1398:
        inx
        inx
        bvs p1393
p1399:
        inx
        lda #7
        lda #7
        beq p1411
p1400:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bmi p1380
p1401:
        lda #7
        inx
        bpl p1389
p1402:
        sta $0400
        lda #7
p1403:
        sta $0400
        lda #7
        beq p1387
p1404:
        inx
        lda #7
        bvs p1417
p1405:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bne p1400
p1406:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bpl p1419
p1407:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bcs p1420
p1408:
        lda #7
p1409:
        inx
        bvs p1429
p1410:
        inx
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        sta $0400
        beq p1394
p1411:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bvs p1423
p1412:
        lda #7
p1413:
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bvs p1393
p1414:
        lda #7
        bpl p1399
p1415:
        inx
        inx
        bne p1426
p1416:
        sta $0400
p1417:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
        bcc p1397
p1418:
        lda #7
p1419:
        lda #7
        bvc p1434
p1420:
        inx
        bmi p1433
p1421:
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        beq p1408
p1422:
        inx
        bpl p1410
p1423:
        sta $0400
        bne p1428
p1424:
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        bvs p1411
p1425:
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        inx
        bmi p1413
p1426:
        lda #7
p1427:
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        bne p1413
p1428:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcs p1441
p1429:
        inx
        lda #7
        beq p1441
p1430:
        inx
        inx
p1431:
        lda #7
        bvs p1433
p1432:
        sta $0400
        lda #7
        bmi p1434
p1433:
        inx
        lda #7
        bpl p1438
p1434:
        lda #7
        lda #7
        sta $0400
        inx
        inx
        inx
        inx
        bpl p1454
p1435:
        lda #7
        bvs p1424
p1436:
        inx
        lda #7
        inx
        sta $0400
        inx
        bne p1456
p1437:
        inx
        bcc p1417
p1438:
        lda #7
p1439:
        sta $0400
        bne p1452
p1440:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc p1428
p1441:
        inx
        bcc p1429
p1442:
        lda #7
        sta $0400
        bvc p1444
p1443:
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bvs p1423
p1444:
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        bpl p1442
p1445:
        lda #7
        inx
        inx
        sta $0400
        sta $0400
        inx
        beq p1443
p1446:
        lda #7
        sta $0400
        lda #7
        inx
        bcs p1458
p1447:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq p1459
p1448:
        inx
        bne p1461
p1449:
        sta $0400
        lda #7
        bcs p1434
p1450:
        sta $0400
        lda #7
        bpl p1438
p1451:
        sta $0400
        lda #7
        bvc p1466
p1452:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bcs p1439
p1453:
        sta $0400
        lda #7
        lda #7
        inx
        bcs p1448
p1454:
        lda #7
        sta $0400
        sta $0400
        bcs p1467
p1455:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        beq p1439
p1456:
        inx
p1457:
        inx
        lda #7
        sta $0400
        lda #7
        bne p1468
p1458:
        sta $0400
        lda #7
        sta $0400
        inx
        lda #7
p1459:
        sta $0400
        beq p1472
p1460:
        lda #7
        bvc p1465
p1461:
        inx
        lda #7
        inx
        lda #7
        lda #7
        inx
        sta $0400
        lda #7
        bvs p1448
p1462:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        inx
        bmi p1467
p1463:
        sta $0400
        lda #7
        bcc p1476
p1464:
        sta $0400
        sta $0400
        lda #7
p1465:
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bmi p1477
p1466:
        lda #7
        bne p1481
p1467:
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        lda #7
        beq p1454
p1468:
        sta $0400
        lda #7
        lda #7
        inx
        bpl p1453
p1469:
        lda #7
        bne p1457
p1470:
        lda #7
        bcc p1483
p1471:
        lda #7
        bpl p1455
p1472:
        lda #7
        bvc p1492
p1473:
        lda #7
        sta $0400
        sta $0400
        bcc p1488
p1474:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bvs p1486
p1475:
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        bmi p1464
p1476:
        inx
        bne p1481
p1477:
        inx
        sta $0400
        lda #7
        inx
        inx
        bcc p1497
p1478:
        sta $0400
        lda #7
        beq p1465
p1479:
        lda #7
        inx
        sta $0400
        lda #7
        bvc p1491
p1480:
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        bvc p1468
p1481:
        lda #7
        sta $0400
        sta $0400
p1482:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bcc p1499
p1483:
        sta $0400
        inx
        sta $0400
        inx
        bvc p1467
p1484:
        lda #7
        bne p1472
p1485:
        lda #7
        inx
        beq p1497
p1486:
        sta $0400
        bcs p1488
p1487:
        sta $0400
        inx
        sta $0400
        inx
        bvc p1474
p1488:
        inx
        bne p1477
p1489:
        inx
        lda #7
p1490:
        lda #7
        sta $0400
        bcs p1488
p1491:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bpl p1499
p1492:
        lda #7
        bcs p1499
p1493:
        lda #7
        sta $0400
        lda #7
        inx
        lda #7
        inx
        bcc p1498
p1494:
        inx
        bcs p1499
p1495:
        sta $0400
        beq p1499
p1496:
        inx
        sta $0400
        lda #7
        lda #7
        bvc p1483
p1497:
        lda #7
        lda #7
        inx
        inx
        sta $0400
        inx
        inx
        bmi p1485
p1498:
        inx
        bcc p1487
p1499:
        sta $0400
