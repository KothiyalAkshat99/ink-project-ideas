p0:
        inx
        bvc p14
p1:
        lda #7
        bpl p0
p2:
        sta $0400
        lda #7
        lda #7
        inx
        bpl p7
p3:
        sta $0400
        sta $0400
        lda #7
        beq p1
p4:
        sta $0400
        lda #7
        sta $0400
        bvs p0
p5:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bmi p7
p6:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bvc p17
p7:
        lda #7
        lda #7
        inx
        bpl p0
p8:
        lda #7
        lda #7
        inx
        sta $0400
        bmi p6
p9:
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bcc p0
p10:
        inx
        sta $0400
        lda #7
        sta $0400
        inx
        inx
p11:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs p9
p12:
        sta $0400
        lda #7
        lda #7
        inx
        beq p0
p13:
        sta $0400
        bmi p0
p14:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl p0
p15:
        inx
        bvc p3
p16:
        sta $0400
        sta $0400
        lda #7
        bcc p5
p17:
        sta $0400
        lda #7
        bvc p31
p18:
        inx
        lda #7
        lda #7
        bne p3
p19:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bcc p30
p20:
        sta $0400
        lda #7
p21:
        inx
        inx
        lda #7
        lda #7
        inx
        inx
        bmi p10
p22:
        inx
        inx
p23:
        inx
p24:
        lda #7
        lda #7
        inx
        inx
        inx
        inx
        bmi p9
p25:
        sta $0400
        inx
        inx
        bcs p40
p26:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bpl p46
p27:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
p28:
        lda #7
        lda #7
        inx
        bcs p41
p29:
        inx
        beq p31
p30:
        lda #7
        beq p25
p31:
        sta $0400
        lda #7
        bne p16
p32:
        inx
        lda #7
        bcs p30
p33:
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        bvc p44
p34:
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
        bne p20
p35:
        lda #7
        sta $0400
p36:
        sta $0400
        sta $0400
        lda #7
        bcs p52
p37:
        sta $0400
        sta $0400
        inx
        inx
        bcs p39
p38:
        inx
        bvs p26
p39:
        sta $0400
        bpl p59
p40:
        lda #7
        sta $0400
        lda #7
        inx
        beq p52
p41:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bvs p53
p42:
        inx
        inx
        bpl p55
p43:
        inx
        sta $0400
        inx
        bcc p28
p44:
        sta $0400
        beq p31
p45:
        lda #7
        inx
        bvc p57
p46:
        lda #7
        beq p33
p47:
        lda #7
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        inx
        inx
        bpl p36
p48:
        lda #7
        bmi p53
p49:
        sta $0400
        bvc p61
p50:
        lda #7
        sta $0400
        sta $0400
p51:
        inx
p52:
        inx
        bcs p64
p53:
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        inx
        bvs p40
p54:
        sta $0400
        sta $0400
        lda #7
        bcs p65
p55:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bmi p42
p56:
        inx
p57:
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        bcc p70
p58:
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        bvc p42
p59:
        sta $0400
        sta $0400
        lda #7
        bmi p46
p60:
        sta $0400
        bvs p71
p61:
        inx
        inx
        inx
        lda #7
        bne p45
p62:
        lda #7
        bcs p64
p63:
        sta $0400
        lda #7
        inx
        lda #7
        sta $0400
p64:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bmi p52
p65:
        inx
        beq p85
p66:
        inx
p67:
        lda #7
p68:
        sta $0400
        lda #7
        beq p84
p69:
        inx
        inx
p70:
        lda #7
        bcs p90
p71:
        sta $0400
        inx
        lda #7
        inx
        inx
        lda #7
        inx
        beq p69
p72:
        inx
        bne p86
p73:
        lda #7
        sta $0400
p74:
        inx
        lda #7
        inx
        inx
        bvc p69
p75:
        lda #7
p76:
        lda #7
        bmi p78
p77:
        sta $0400
        bmi p97
p78:
        lda #7
p79:
        inx
        bne p66
p80:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
p81:
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
p82:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        beq p66
p83:
        lda #7
        inx
        inx
        lda #7
        lda #7
p84:
        sta $0400
        bcc p72
p85:
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        inx
        bmi p105
p86:
        inx
        bpl p74
p87:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
        bcc p100
p88:
        lda #7
        bne p103
p89:
        lda #7
        inx
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        bvs p87
p90:
        sta $0400
        lda #7
        bne p103
p91:
        inx
        bvc p103
p92:
        inx
        bpl p80
p93:
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        inx
        bne p81
p94:
        lda #7
        inx
        beq p114
p95:
        sta $0400
        lda #7
        sta $0400
        beq p111
p96:
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
        bmi p84
p97:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bne p85
p98:
        sta $0400
        sta $0400
        lda #7
        inx
        sta $0400
        lda #7
        bcs p78
p99:
        lda #7
        sta $0400
        bpl p115
p100:
        lda #7
        inx
        sta $0400
        lda #7
        bcc p86
p101:
        inx
        inx
        bne p99
p102:
        inx
        bpl p122
p103:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
p104:
        sta $0400
        sta $0400
        inx
        inx
p105:
        sta $0400
        lda #7
        bcc p119
p106:
        inx
        beq p122
p107:
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        lda #7
        inx
p108:
        lda #7
        lda #7
        inx
        bpl p94
p109:
        sta $0400
        sta $0400
        lda #7
        bmi p120
p110:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bcc p94
p111:
        inx
        inx
        bcc p98
p112:
        lda #7
        bne p128
p113:
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bvs p127
p114:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
p115:
        sta $0400
        sta $0400
        lda #7
        bvs p135
p116:
        inx
        lda #7
        sta $0400
        lda #7
        sta $0400
        bvs p102
p117:
        inx
        beq p129
p118:
        sta $0400
p119:
        inx
        bvs p106
p120:
        inx
p121:
        inx
        inx
        sta $0400
        inx
        lda #7
        sta $0400
        inx
        lda #7
        bmi p110
p122:
        sta $0400
        bvc p135
p123:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p124:
        sta $0400
        sta $0400
        inx
        inx
        bmi p138
p125:
        sta $0400
        lda #7
        lda #7
        inx
        bpl p127
p126:
        inx
        bmi p138
p127:
        lda #7
        inx
        bmi p115
p128:
        lda #7
        inx
        sta $0400
        lda #7
        bvc p108
p129:
        inx
        bvs p149
p130:
        lda #7
        inx
        bcs p132
p131:
        lda #7
        sta $0400
        inx
        inx
        inx
        beq p144
p132:
        inx
        lda #7
        beq p145
p133:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
p134:
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
        bvs p120
p135:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bmi p124
p136:
        inx
        bpl p124
p137:
        lda #7
p138:
        sta $0400
        bvc p124
p139:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p140:
        inx
        sta $0400
        sta $0400
        inx
        lda #7
        inx
        bvs p128
p141:
        sta $0400
        inx
        inx
p142:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq p122
p143:
        sta $0400
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
p144:
        inx
p145:
        lda #7
        sta $0400
        inx
        inx
        lda #7
        lda #7
        bmi p131
p146:
        lda #7
        beq p135
p147:
        lda #7
        inx
p148:
        lda #7
        lda #7
        sta $0400
        inx
        sta $0400
        bpl p153
p149:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        inx
p150:
        lda #7
        bcc p138
p151:
        lda #7
        bcs p139
p152:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bvc p132
p153:
        lda #7
        inx
        lda #7
        bne p165
p154:
        inx
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
        beq p156
p155:
        lda #7
        inx
        lda #7
        bmi p141
p156:
        sta $0400
        inx
        inx
        inx
        lda #7
        inx
        lda #7
        bvs p144
p157:
        inx
        sta $0400
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        beq p171
p158:
        lda #7
        inx
        bpl p142
p159:
        sta $0400
        bcc p154
p160:
        sta $0400
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bcc p145
p161:
        inx
        lda #7
        bpl p146
p162:
        lda #7
        inx
        bvc p157
p163:
        sta $0400
        beq p148
p164:
        sta $0400
        bvc p148
p165:
        sta $0400
        sta $0400
        lda #7
p166:
        lda #7
p167:
        inx
        bpl p156
p168:
        sta $0400
        sta $0400
        lda #7
        bpl p181
p169:
        lda #7
        lda #7
        inx
        bcc p154
p170:
        inx
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        lda #7
        bcs p165
p171:
        sta $0400
        lda #7
        beq p157
p172:
        inx
        lda #7
p173:
        sta $0400
        sta $0400
        lda #7
        bmi p161
p174:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bne p154
p175:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bcc p160
p176:
        lda #7
        sta $0400
        bne p189
p177:
        sta $0400
        sta $0400
        lda #7
        bmi p165
p178:
        lda #7
        inx
        bvs p194
p179:
        sta $0400
        inx
        inx
p180:
        inx
        bcc p166
p181:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bpl p201
p182:
        lda #7
        inx
        lda #7
p183:
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        inx
p184:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        lda #7
        inx
        bmi p172
p185:
        lda #7
p186:
        sta $0400
        lda #7
        bvc p166
p187:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
        bpl p172
p188:
        inx
        lda #7
        sta $0400
        inx
        inx
        beq p176
p189:
        inx
        bvs p174
p190:
        sta $0400
        bmi p203
p191:
        inx
        sta $0400
        sta $0400
        inx
p192:
        lda #7
p193:
        inx
        bvs p177
p194:
        inx
        bcs p182
p195:
        lda #7
        bcs p175
p196:
        inx
        inx
p197:
        sta $0400
        lda #7
        bcc p181
p198:
        inx
        bvs p209
p199:
        sta $0400
        lda #7
        bcs p201
p200:
        sta $0400
        inx
        inx
        bvc p202
p201:
        sta $0400
p202:
        sta $0400
        inx
        lda #7
        lda #7
        bmi p216
p203:
        lda #7
        beq p217
p204:
        inx
p205:
        sta $0400
        inx
        lda #7
        lda #7
        bcc p216
p206:
        lda #7
        lda #7
        inx
        bpl p208
p207:
        inx
        sta $0400
        sta $0400
        inx
        bcc p191
p208:
        sta $0400
        lda #7
        bcc p220
p209:
        sta $0400
        lda #7
        bne p193
p210:
        inx
        inx
        bne p190
p211:
        lda #7
        inx
        inx
        inx
        beq p198
p212:
        lda #7
        lda #7
        inx
        bcs p198
p213:
        inx
        inx
        sta $0400
        sta $0400
p214:
        sta $0400
        lda #7
        bcs p228
p215:
        sta $0400
        lda #7
        bcc p203
p216:
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
p217:
        lda #7
        bne p205
p218:
        sta $0400
        lda #7
        lda #7
        inx
        bcc p223
p219:
        sta $0400
        sta $0400
        lda #7
        beq p221
p220:
        lda #7
        lda #7
        lda #7
        lda #7
        bmi p207
p221:
        inx
        bpl p234
p222:
        lda #7
        sta $0400
p223:
        inx
        bcc p235
p224:
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        lda #7
        bcs p239
p225:
        lda #7
        bvs p241
p226:
        lda #7
        sta $0400
        sta $0400
        bpl p213
p227:
        sta $0400
        beq p212
p228:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        bvs p248
p229:
        inx
        sta $0400
        sta $0400
        inx
        beq p241
p230:
        inx
p231:
        inx
        inx
        inx
        bcs p251
p232:
        inx
p233:
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bmi p222
p234:
        inx
        bmi p218
p235:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
p236:
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
p237:
        inx
        sta $0400
        lda #7
        lda #7
p238:
        sta $0400
        sta $0400
        lda #7
        bvs p249
p239:
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        sta $0400
        bcc p227
p240:
        lda #7
        sta $0400
        sta $0400
p241:
        sta $0400
        sta $0400
        lda #7
        bne p229
p242:
        inx
        bmi p230
p243:
        sta $0400
        lda #7
        bvc p230
p244:
        sta $0400
        inx
        inx
p245:
        inx
        sta $0400
        inx
        bcs p232
p246:
        sta $0400
        bvs p233
p247:
        lda #7
        bcs p242
p248:
        lda #7
        lda #7
        inx
        bmi p236
p249:
        lda #7
        bne p237
p250:
        sta $0400
        lda #7
        lda #7
        inx
        bvs p263
p251:
        lda #7
p252:
        sta $0400
        bpl p263
p253:
        sta $0400
        inx
        inx
        bcc p268
p254:
        sta $0400
        bvs p242
p255:
        lda #7
        inx
        inx
        sta $0400
        inx
        bne p241
p256:
        sta $0400
        sta $0400
        inx
        inx
        beq p276
p257:
        inx
        sta $0400
        lda #7
        lda #7
        bpl p241
p258:
        inx
        bpl p247
p259:
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        beq p247
p260:
        sta $0400
        lda #7
        lda #7
        inx
p261:
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        bvs p274
p262:
        inx
p263:
        lda #7
        sta $0400
        bvc p279
p264:
        inx
        bne p277
p265:
        lda #7
        inx
p266:
        sta $0400
        sta $0400
        lda #7
        bvc p278
p267:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
p268:
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        bmi p255
p269:
        sta $0400
        beq p282
p270:
        sta $0400
        inx
        inx
        inx
        sta $0400
        lda #7
        beq p259
p271:
        lda #7
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        inx
        beq p256
p272:
        lda #7
p273:
        inx
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        bvc p278
p274:
        lda #7
        lda #7
        lda #7
        lda #7
        bpl p287
p275:
        lda #7
        bvc p273
p276:
        sta $0400
        lda #7
        sta $0400
p277:
        sta $0400
        lda #7
p278:
        sta $0400
        lda #7
        bpl p265
p279:
        sta $0400
        sta $0400
        lda #7
        bne p274
p280:
        inx
        bvc p268
p281:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bmi p266
p282:
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
p283:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bne p295
p284:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bpl p297
p285:
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        bmi p273
p286:
        sta $0400
        inx
        inx
        bcc p273
p287:
        lda #7
        bpl p292
p288:
        sta $0400
        lda #7
        inx
        inx
        sta $0400
        inx
p289:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
p290:
        inx
        sta $0400
        sta $0400
        inx
        inx
        lda #7
p291:
        inx
        bmi p276
p292:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bne p305
p293:
        inx
        sta $0400
        sta $0400
        inx
        bmi p281
p294:
        inx
        inx
        bcs p308
p295:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bcs p280
p296:
        lda #7
        inx
        sta $0400
        lda #7
        inx
        lda #7
        lda #7
        inx
        bcc p316
p297:
        sta $0400
        sta $0400
        sta $0400
        lda #7
p298:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
p299:
        lda #7
        bcs p285
p300:
        lda #7
        bpl p285
p301:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bcc p303
p302:
        sta $0400
        lda #7
        bvc p282
p303:
        lda #7
        inx
p304:
        sta $0400
        bcs p306
p305:
        sta $0400
        lda #7
p306:
        inx
        lda #7
        bpl p326
p307:
        inx
        bcs p294
p308:
        inx
        bcs p321
p309:
        lda #7
        bcc p304
p310:
        sta $0400
        lda #7
        bvc p305
p311:
        inx
        lda #7
        beq p296
p312:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        bne p323
p313:
        sta $0400
        bvc p324
p314:
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        lda #7
        bvc p328
p315:
        lda #7
        inx
        beq p300
p316:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bne p336
p317:
        lda #7
        sta $0400
        sta $0400
        bcs p330
p318:
        sta $0400
        lda #7
        sta $0400
        bmi p330
p319:
        inx
p320:
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        bvs p307
p321:
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        bvc p333
p322:
        inx
        inx
        bvc p307
p323:
        lda #7
        bcc p334
p324:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bmi p326
p325:
        lda #7
        inx
        bcc p310
p326:
        sta $0400
        beq p339
p327:
        lda #7
        bne p311
p328:
        sta $0400
        lda #7
        bpl p333
p329:
        lda #7
        bpl p341
p330:
        sta $0400
        lda #7
        bcc p343
p331:
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
p332:
        inx
        inx
        lda #7
        lda #7
        lda #7
        bvc p327
p333:
        lda #7
        bmi p345
p334:
        lda #7
        bne p322
p335:
        lda #7
        sta $0400
p336:
        inx
        inx
        bne p325
p337:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bpl p352
p338:
        inx
        bvs p325
p339:
        lda #7
        lda #7
        sta $0400
        inx
p340:
        sta $0400
        lda #7
        sta $0400
        lda #7
        sta $0400
        inx
p341:
        lda #7
p342:
        inx
        inx
p343:
        sta $0400
        inx
        lda #7
        lda #7
        sta $0400
        sta $0400
        bne p332
p344:
        lda #7
        bvc p357
p345:
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        bne p357
p346:
        sta $0400
        sta $0400
        lda #7
p347:
        lda #7
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bcs p360
p348:
        inx
        bpl p337
p349:
        sta $0400
        lda #7
        bvc p337
p350:
        sta $0400
        lda #7
        bvs p366
p351:
        inx
        bcs p353
p352:
        lda #7
        bcc p372
p353:
        sta $0400
        bpl p358
p354:
        sta $0400
        inx
        lda #7
        lda #7
        inx
        lda #7
        bcc p367
p355:
        inx
        bne p375
p356:
        sta $0400
        inx
        lda #7
        inx
        inx
        bvc p344
p357:
        lda #7
        inx
        inx
        sta $0400
        inx
        bcs p345
p358:
        inx
        inx
        bmi p370
p359:
        sta $0400
        lda #7
p360:
        lda #7
        lda #7
        sta $0400
        inx
        bvc p373
p361:
        inx
        bcs p348
p362:
        lda #7
        inx
p363:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvs p368
p364:
        lda #7
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        beq p376
p365:
        inx
        lda #7
        bne p349
p366:
        sta $0400
        lda #7
        bcs p353
p367:
        sta $0400
        inx
        sta $0400
        lda #7
        lda #7
p368:
        inx
        inx
        lda #7
        sta $0400
        inx
p369:
        lda #7
        lda #7
        sta $0400
        inx
        bvs p357
p370:
        lda #7
        sta $0400
        bmi p358
p371:
        inx
p372:
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        bvs p377
p373:
        sta $0400
        lda #7
        bvc p388
p374:
        lda #7
        lda #7
        sta $0400
        sta $0400
        lda #7
        lda #7
        bcc p387
p375:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
p376:
        lda #7
        sta $0400
        bvs p364
p377:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bvs p363
p378:
        lda #7
        lda #7
        inx
        beq p367
p379:
        sta $0400
        lda #7
        beq p363
p380:
        inx
p381:
        lda #7
        sta $0400
        bpl p369
p382:
        sta $0400
        lda #7
        lda #7
        inx
        bcs p367
p383:
        lda #7
        inx
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        inx
p384:
        lda #7
        bpl p397
p385:
        sta $0400
        inx
        inx
        sta $0400
        lda #7
        inx
        bne p398
p386:
        inx
        lda #7
        bne p370
p387:
        inx
        inx
        bmi p392
p388:
        inx
        lda #7
        bcc p368
p389:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
p390:
        lda #7
        inx
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        beq p379
p391:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bvc p378
p392:
        lda #7
        sta $0400
        bvc p379
p393:
        inx
        bvs p381
p394:
        sta $0400
        inx
        inx
p395:
        lda #7
        inx
        beq p408
p396:
        lda #7
        bpl p416
p397:
        sta $0400
        bcc p402
p398:
        lda #7
        inx
p399:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
p400:
        sta $0400
        bpl p405
p401:
        sta $0400
        bcs p390
p402:
        lda #7
        inx
        bcc p382
p403:
        inx
        bcc p414
p404:
        inx
        lda #7
        lda #7
        bvs p416
p405:
        inx
p406:
        inx
        bcs p401
p407:
        sta $0400
        inx
        sta $0400
        lda #7
        inx
        inx
p408:
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bmi p396
p409:
        inx
        bvc p422
p410:
        lda #7
        inx
        bne p398
p411:
        lda #7
        inx
p412:
        lda #7
        inx
        bpl p425
p413:
        lda #7
        bvc p426
p414:
        inx
        bvs p427
p415:
        inx
        bvs p417
p416:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        beq p400
p417:
        lda #7
        bmi p401
p418:
        lda #7
        inx
        bcc p407
p419:
        sta $0400
        bcs p399
p420:
        lda #7
        lda #7
        lda #7
        lda #7
        bvs p418
p421:
        sta $0400
        lda #7
        sta $0400
        bmi p409
p422:
        sta $0400
        bvs p410
p423:
        sta $0400
        lda #7
        bvs p435
p424:
        lda #7
        bcs p408
p425:
        sta $0400
        bcs p413
p426:
        sta $0400
        lda #7
        sta $0400
        bmi p441
p427:
        lda #7
        bmi p425
p428:
        sta $0400
        lda #7
        sta $0400
        sta $0400
p429:
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bpl p413
p430:
        sta $0400
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bvs p442
p431:
        lda #7
        inx
        bne p429
p432:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bne p427
p433:
        inx
        sta $0400
        sta $0400
        inx
        bmi p421
p434:
        sta $0400
        inx
        lda #7
        lda #7
        beq p448
p435:
        lda #7
        inx
        bcs p448
p436:
        lda #7
        beq p448
p437:
        inx
        bmi p439
p438:
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bcc p422
p439:
        inx
        bvc p453
p440:
        lda #7
        inx
        bvs p429
p441:
        sta $0400
        beq p436
p442:
        sta $0400
        inx
        lda #7
        inx
        sta $0400
        lda #7
        inx
        inx
p443:
        lda #7
        bvs p438
p444:
        sta $0400
        sta $0400
        lda #7
        inx
        inx
        lda #7
        lda #7
        bne p424
p445:
        sta $0400
        inx
        inx
        bcs p461
p446:
        lda #7
        sta $0400
        sta $0400
        bvs p434
p447:
        lda #7
        bvs p460
p448:
        inx
        bcc p463
p449:
        inx
        lda #7
        lda #7
        lda #7
        inx
        bvs p461
p450:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        inx
        lda #7
        beq p448
p451:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bvc p464
p452:
        inx
        lda #7
        bcc p466
p453:
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        inx
        inx
p454:
        inx
        lda #7
        bmi p469
p455:
        sta $0400
        inx
        sta $0400
        inx
        bvs p470
p456:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        beq p471
p457:
        inx
p458:
        lda #7
        inx
        lda #7
        bmi p471
p459:
        inx
p460:
        lda #7
        inx
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        inx
p461:
        inx
p462:
        sta $0400
        bcc p450
p463:
        inx
        bpl p443
p464:
        inx
        lda #7
        inx
        inx
        bcs p452
p465:
        inx
        bmi p454
p466:
        sta $0400
        lda #7
        beq p454
p467:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bcc p452
p468:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
p469:
        sta $0400
        lda #7
        lda #7
        inx
p470:
        sta $0400
        bne p486
p471:
        lda #7
        sta $0400
        lda #7
        inx
        bcs p459
p472:
        inx
        inx
        bvs p487
p473:
        inx
        bmi p484
p474:
        sta $0400
        sta $0400
        lda #7
p475:
        sta $0400
        sta $0400
        inx
        lda #7
        lda #7
p476:
        inx
        inx
p477:
        inx
        bcs p497
p478:
        lda #7
        bvc p465
p479:
        inx
        bmi p477
p480:
        inx
        bne p495
p481:
        inx
        sta $0400
        inx
        bmi p467
p482:
        inx
        bvc p469
p483:
        sta $0400
        inx
        inx
p484:
        lda #7
        sta $0400
        bne p496
p485:
        lda #7
        lda #7
        inx
        bvc p487
p486:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bpl p472
p487:
        lda #7
        bne p473
p488:
        inx
p489:
        sta $0400
        bmi p505
p490:
        inx
        bcc p495
p491:
        inx
        sta $0400
        lda #7
        lda #7
        sta $0400
p492:
        inx
        lda #7
        lda #7
        lda #7
        inx
        sta $0400
        bmi p480
p493:
        inx
        lda #7
p494:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bmi p496
p495:
        lda #7
        bcs p515
p496:
        inx
        sta $0400
        lda #7
        lda #7
        inx
        lda #7
p497:
        inx
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        bmi p495
p498:
        inx
        bmi p514
p499:
        lda #7
        inx
        inx
        inx
p500:
        inx
        bcc p488
p501:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        bcc p514
p502:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bvc p514
p503:
        sta $0400
        bcs p523
p504:
        inx
        sta $0400
        sta $0400
        inx
        bne p524
p505:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        beq p520
p506:
        sta $0400
        inx
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        bne p518
p507:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
p508:
        lda #7
        bvc p520
p509:
        lda #7
        inx
        bvc p495
p510:
        inx
        sta $0400
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        bvc p523
p511:
        lda #7
        bcc p509
p512:
        inx
        inx
p513:
        inx
        beq p524
p514:
        lda #7
        inx
        sta $0400
        sta $0400
        lda #7
        beq p526
p515:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc p531
p516:
        inx
p517:
        inx
        lda #7
        sta $0400
        sta $0400
        inx
        inx
        bcc p504
p518:
        lda #7
        lda #7
        inx
        bvs p531
p519:
        lda #7
        inx
        sta $0400
        inx
        inx
        sta $0400
        sta $0400
        bcc p507
p520:
        lda #7
        bne p507
p521:
        lda #7
        inx
        bmi p519
p522:
        sta $0400
        bvc p510
p523:
        lda #7
p524:
        sta $0400
        bvs p540
p525:
        inx
        lda #7
        bpl p537
p526:
        sta $0400
        sta $0400
        lda #7
        bvc p514
p527:
        lda #7
        sta $0400
        bvc p541
p528:
        sta $0400
        inx
        inx
        bvc p512
p529:
        sta $0400
        beq p534
p530:
        inx
        bcs p514
p531:
        sta $0400
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcs p551
p532:
        sta $0400
        sta $0400
        lda #7
        bne p544
p533:
        lda #7
        sta $0400
        lda #7
        inx
p534:
        sta $0400
        bcc p550
p535:
        lda #7
        bmi p551
p536:
        sta $0400
        lda #7
        beq p520
p537:
        inx
        inx
p538:
        inx
        inx
        bpl p558
p539:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bcc p551
p540:
        lda #7
        bvc p551
p541:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bmi p529
p542:
        inx
        inx
        bne p529
p543:
        sta $0400
        lda #7
        bvs p556
p544:
        sta $0400
        inx
        inx
p545:
        lda #7
        inx
        inx
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
p546:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bcc p560
p547:
        inx
        bpl p559
p548:
        lda #7
        sta $0400
p549:
        inx
p550:
        inx
        inx
        lda #7
        inx
        bvc p545
p551:
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        inx
        bmi p563
p552:
        sta $0400
        bvs p547
p553:
        lda #7
        inx
        bcc p558
p554:
        sta $0400
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
p555:
        lda #7
        inx
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bvc p535
p556:
        lda #7
        bne p568
p557:
        lda #7
        bpl p541
p558:
        lda #7
        sta $0400
        sta $0400
p559:
        inx
p560:
        lda #7
        bvc p574
p561:
        inx
        bvc p566
p562:
        inx
        sta $0400
        lda #7
        inx
        sta $0400
        inx
        bcc p567
p563:
        sta $0400
        inx
        lda #7
        lda #7
        bne p561
p564:
        sta $0400
        bpl p584
p565:
        sta $0400
        lda #7
        lda #7
        sta $0400
        sta $0400
        inx
        bcs p554
p566:
        inx
        inx
        sta $0400
        bmi p561
p567:
        sta $0400
p568:
        inx
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
p569:
        lda #7
        bmi p558
p570:
        sta $0400
        inx
        sta $0400
        lda #7
        sta $0400
        lda #7
        bmi p575
p571:
        sta $0400
        lda #7
        lda #7
        sta $0400
        inx
        bmi p551
p572:
        inx
        lda #7
p573:
        sta $0400
        bvc p584
p574:
        inx
        lda #7
        bne p586
p575:
        inx
        bcs p555
p576:
        sta $0400
        lda #7
        lda #7
        inx
        inx
        lda #7
        bvc p563
p577:
        inx
        sta $0400
        sta $0400
        lda #7
        lda #7
        lda #7
        inx
        bcc p557
p578:
        inx
p579:
        lda #7
p580:
        sta $0400
        lda #7
        bcc p578
p581:
        lda #7
        beq p583
p582:
        sta $0400
        lda #7
        bpl p562
p583:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        lda #7
p584:
        lda #7
        lda #7
        sta $0400
        inx
        bvs p579
p585:
        lda #7
        lda #7
        sta $0400
        inx
        bvs p596
p586:
        lda #7
        sta $0400
        inx
        sta $0400
        lda #7
        bcc p575
p587:
        sta $0400
        inx
        inx
        sta $0400
        bcc p582
p588:
        inx
        bvc p590
p589:
        inx
        lda #7
        beq p574
p590:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        sta $0400
        bmi p603
p591:
        lda #7
        bvs p596
p592:
        inx
        inx
p593:
        sta $0400
        bcc p582
p594:
        sta $0400
        sta $0400
        lda #7
p595:
        sta $0400
        sta $0400
        lda #7
        inx
        lda #7
p596:
        lda #7
        beq p607
p597:
        lda #7
        inx
        bpl p611
p598:
        lda #7
        beq p618
p599:
        lda #7
        sta $0400
        bpl p597
p600:
        sta $0400
        lda #7
        bmi p614
p601:
        inx
        lda #7
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        beq p617
p602:
        sta $0400
        lda #7
        bpl p607
p603:
        inx
        sta $0400
        sta $0400
        inx
        bmi p615
p604:
        sta $0400
        lda #7
p605:
        lda #7
        inx
        bcs p625
p606:
        sta $0400
        sta $0400
        lda #7
        bne p601
p607:
        sta $0400
        sta $0400
        lda #7
p608:
        lda #7
        sta $0400
        sta $0400
        lda #7
        inx
        bne p623
p609:
        sta $0400
        sta $0400
        lda #7
p610:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        sta $0400
        bpl p590
p611:
        inx
        bne p600
p612:
        sta $0400
        sta $0400
        sta $0400
        lda #7
        bvc p614
p613:
        inx
        bvc p624
p614:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcs p602
p615:
        sta $0400
        lda #7
        inx
        lda #7
        bvs p629
p616:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        bcs p601
p617:
        inx
        bcs p612
p618:
        sta $0400
        bcs p629
p619:
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        beq p624
p620:
        inx
        bcc p609
p621:
        sta $0400
        inx
        inx
        lda #7
        sta $0400
        inx
        bmi p607
p622:
        inx
        sta $0400
        inx
        bvs p627
p623:
        sta $0400
        lda #7
        beq p621
p624:
        sta $0400
        bcc p611
p625:
        sta $0400
        sta $0400
        inx
        sta $0400
        inx
        bcs p612
p626:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
p627:
        inx
        bne p638
p628:
        inx
        bcc p644
p629:
        sta $0400
        inx
        inx
        beq p615
p630:
        sta $0400
        bmi p617
p631:
        sta $0400
        bcc p642
p632:
        lda #7
        sta $0400
        sta $0400
        lda #7
        sta $0400
        inx
        beq p621
p633:
        inx
        bvs p620
p634:
        sta $0400
        sta $0400
        lda #7
        bcc p614
p635:
        lda #7
        sta $0400
        bmi p649
p636:
        sta $0400
        sta $0400
        lda #7
        lda #7
        inx
        bne p624
p637:
        sta $0400
        lda #7
        bcs p617
p638:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bcs p624
p639:
        sta $0400
        inx
        sta $0400
        inx
        bne p650
p640:
        inx
        lda #7
        lda #7
        sta $0400
        bvs p620
p641:
        lda #7
        bvc p653
p642:
        inx
        bpl p657
p643:
        inx
        inx
        bcs p630
p644:
        lda #7
        lda #7
        inx
        bmi p633
p645:
        lda #7
        bcc p659
p646:
        lda #7
        inx
        bvs p658
p647:
        inx
        lda #7
        sta $0400
        sta $0400
        lda #7
        bpl p649
p648:
        lda #7
        sta $0400
        bpl p660
p649:
        inx
        bne p633
p650:
        inx
        lda #7
        lda #7
        sta $0400
        beq p661
p651:
        lda #7
        inx
        lda #7
        lda #7
        inx
        bcc p636
p652:
        lda #7
        lda #7
        inx
        bpl p664
p653:
        sta $0400
        inx
        sta $0400
        inx
        bmi p655
p654:
        sta $0400
        inx
        lda #7
        lda #7
        bvs p665
p655:
        lda #7
        sta $0400
        sta $0400
        sta $0400
        bmi p643
p656:
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bcs p641
p657:
        lda #7
        inx
        bvs p655
p658:
        inx
        bcc p670
p659:
        lda #7
        bne p671
p660:
        sta $0400
        sta $0400
        lda #7
        bcc p648
p661:
        lda #7
        bne p656
p662:
        inx
        beq p651
p663:
        sta $0400
        inx
        lda #7
        lda #7
p664:
        inx
        sta $0400
        sta $0400
        inx
        bvs p648
p665:
        sta $0400
        lda #7
p666:
        sta $0400
        lda #7
        lda #7
        inx
        bvs p671
p667:
        inx
        sta $0400
        sta $0400
        sta $0400
        inx
        bne p669
p668:
        sta $0400
        lda #7
        beq p681
p669:
        sta $0400
        bvs p681
p670:
        lda #7
        lda #7
        inx
        lda #7
        lda #7
        lda #7
        bpl p682
p671:
        lda #7
        inx
        bcc p659
p672:
        inx
        lda #7
        inx
        lda #7
        lda #7
        bcs p685
p673:
        sta $0400
        lda #7
        lda #7
        sta $0400
        lda #7
        lda #7
        bvs p658
p674:
        sta $0400
        bvs p669
p675:
        sta $0400
        bvc p661
p676:
        sta $0400
        bcs p688
p677:
        sta $0400
        lda #7
        bcs p682
p678:
        lda #7
        sta $0400
        sta $0400
        inx
        lda #7
        sta $0400
        bvs p665
p679:
        inx
        inx
        lda #7
        inx
p680:
        inx
        inx
p681:
        lda #7
        bcc p668
p682:
        sta $0400
        sta $0400
        lda #7
        sta $0400
        bcs p666
p683:
        inx
        bmi p696
p684:
        inx
        sta $0400
        inx
        bvc p670
p685:
        sta $0400
        beq p699
p686:
        inx
        bpl p699
p687:
        lda #7
        sta $0400
        inx
        lda #7
        bne p699
p688:
        lda #7
        sta $0400
        lda #7
        sta $0400
        lda #7
        lda #7
        bmi p693
p689:
        sta $0400
        inx
        sta $0400
        sta $0400
        inx
        bmi p677
p690:
        inx
p691:
        sta $0400
        bvc p693
p692:
        sta $0400
        sta $0400
        sta $0400
        sta $0400
        inx
        inx
p693:
        sta $0400
        beq p688
p694:
        sta $0400
        lda #7
        lda #7
        lda #7
        lda #7
        lda #7
        inx
        bcc p692
p695:
        lda #7
        bcc p699
p696:
        inx
p697:
        lda #7
        inx
        lda #7
        inx
        inx
        inx
        lda #7
        inx
        beq p685
p698:
        inx
        bvc p685
p699:
        lda #7
