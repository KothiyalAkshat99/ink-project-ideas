"""Makes bytesmith's sources, the club's disk, the game, the tapes, check inputs and truth.  python3 -I gen/make.py   (standard library + g++ for gen/smith.cpp; opcodes, branch sizes and the running programs are checked a second way)"""
import os, random, subprocess, sys, shutil, tempfile, re
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(H); sys.path.insert(0, os.path.join(A, 'samples/tools')); import m8
R = random.Random(19); TMP = tempfile.mkdtemp(); shutil.copy(os.path.join(A, 'samples/tools/m8.py'), os.path.join(A, 'check_inputs/tools/m8.py'))
def p(f): return os.path.join(A, f)
def w(f, t): os.makedirs(os.path.dirname(p(f)), exist_ok=True); open(p(f), 'wb').write(t if isinstance(t, bytes) else t.encode('utf-8'))
def ref(*a, ok=(0,), s=10, cwd=A, err=False):
    r = subprocess.run([sys.executable, '-I', os.path.join(H, 'refcli.py')] + [str(x) for x in a], capture_output=True, text=True, cwd=cwd, env={**os.environ, 'REF_S': str(s), 'REF_BUG': ''}); assert r.returncode in ok, (a, r.returncode, r.stderr[:600]); return r.stderr if err else r.stdout
def asm(f, s=10): o = TMP + '/o.m8'; ref('asm', p(f), '-o', o, s=s); return open(o, 'rb').read()
def lines(f, *a, s=10): e = ref(*(a or ('asm', p(f), '-o', TMP + '/x')), ok=(2,), s=s, err=True); return ' '.join(sorted(set(re.findall(r'(?m)([\w.]+:\d+): ', e)), key=lambda x: (x.split(':')[0], int(x.split(':')[1]))))
def run(b, keys='', n=3000000): t, why = m8.Machine(b, keys).run(n); assert not why, why; return t
def hx(b): return b.hex() + '\n'

# ---- s1. Every instruction, its bytes taken from the simulator's own table
FORM = dict(imp='{n}', acc='{n} a', imm='{n} #$12', zp='{n} $34', zpx='{n} $34,x', zpy='{n} $34,y', abs='{n} $5678', abx='{n} $5678,x', aby='{n} $5678,y', ind='{n} ($5678)', inx='{n} ($34,x)', iny='{n} ($34),y')
src, b = ['; every instruction there is'], b''
for c in sorted(m8.M):
    n, m = m8.M[c]
    if m == 'rel': src.append(f'l{c}:   {n} l{c}'); b += bytes((c, 254)); continue
    src.append('        ' + FORM[m].format(n=n.upper() if c % 3 == 0 else n)); b += bytes([c]) + {1: b'', 2: b'\x12' if m == 'imm' else b'\x34', 3: b'\x78\x56'}[m8.SIZE[m]]
w('check_inputs/s1/all.s', '\n'.join(src) + '\n'); assert asm('check_inputs/s1/all.s')[6:] == b; w('truth/s1/all.txt', hx(asm('check_inputs/s1/all.s')))
w('check_inputs/s1/values.s', '''; values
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
        .text "Say \\"no\\"; or \\\\ not\\n"     ; "a remark"
        .text ""
        .fill cols/**/
'''.replace('cols/**/', 'cols-35, $EE') + '''        .fill 0,1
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
''')
w('truth/s1/values.txt', hx(asm('check_inputs/s1/values.s'))); assert asm('check_inputs/s1/values.s') == asm('check_inputs/s1/values.s', 1)
for f in ('hello', 'table'): assert asm(f'samples/first/{f}.s') == asm(f'samples/first/{f}.s', 1)
w('truth/s1/hello.txt', hx(asm('samples/first/hello.s'))); w('truth/s1/table.txt', run(asm('samples/first/table.s')))
w('check_inputs/s1/edge.s', 'a: ' + 'nop\n' * 126 + ' bne a\n bne b\n' + 'nop\n' * 127 + 'b: rts\n'); w('truth/s1/edge.txt', hx(asm('check_inputs/s1/edge.s', 1)))
w('check_inputs/s1/far.s', 'start: nop\n bne b\n' + 'nop\n' * 128 + 'b: rts\n beq b\n' + 'nop\n' * 126 + ' bcc b\n'); w('truth/s1/far.txt', 'exit 2: far.s:2 far.s:259\n'); assert lines('check_inputs/s1/far.s', s=1) == 'far.s:2 far.s:259', lines('check_inputs/s1/far.s', s=1); w('truth/s1/far_later.txt', 'exit 0: \n')
w('check_inputs/s1/wrong.s', '''start:  lda #256
        lda (msg),y
        ldq #1
        sta #1          ; no
        rts             ; fine
msg:    .text "FINE"
msg:    .byte 1
        .byte -129
        .word 65536
        jmp nobody
        .text "no end
        lda 5 5
        ldx msg,x
        lda #$1G
        .org $1000
        .byte
        .nothing 3
        rts
''')
w('truth/s1/wrong.txt', 'exit 2: ' + lines('check_inputs/s1/wrong.s', s=1) + '\n'); print(open(p('truth/s1/wrong.txt')).read())
w('check_inputs/s1/local.s', '''putc = $F000
first:  ldx #3
@loop:  lda #'A'
        jsr putc
count = 2
        dex
        bne @loop
second: ldx #count
@loop:  lda #'B'
        jsr putc
        dex
        bne @loop
        beq @end
@end:   rts
''')
w('truth/s1/local.txt', hx(asm('check_inputs/s1/local.s'))); w('check_inputs/s1/local_wrong.s', 'a: nop\n@x: nop\nb: bne @x\n@x: nop\n@x: nop\n'); w('truth/s1/local_wrong.txt', 'exit 2: local_wrong.s:5\n'); assert lines('check_inputs/s1/local_wrong.s') == 'local_wrong.s:5', lines('check_inputs/s1/local_wrong.s')
w('check_inputs/s1/local_gone.s', 'a: nop\n@x: nop\nb: bne @x\n'); w('truth/s1/local_gone.txt', 'exit 2: local_gone.s:3\n'); assert lines('check_inputs/s1/local_gone.s') == 'local_gone.s:3'

# ---- s2
w('check_inputs/s2/letters.s', '''начало: .text "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЬЮЯ№█"
        .text "Добър ден, 2 лева; the same: CAMEPA САМЕРА\\n"
        .byte 'Ж', 'ж', 'A', 'А', 'я'+1
Начало: lda #'Ю'
        cmp начало
        .word Начало, начало
        .byte 0
''')
w('truth/s2/letters.txt', hx(asm('check_inputs/s2/letters.s')))
w('check_inputs/s2/wrong.s', '.text "ПЛОВДИВ"\n.text "ПЛЫВДИВ"\n.byte \'é\'\n.text "5 € "\n.text "Ё"\n.text "ЩЮ"\n'); w('truth/s2/wrong.txt', 'exit 2: ' + lines('check_inputs/s2/wrong.s') + '\n')
DEFS = '''; what all files share
putc    = $F000
over    = $F003
getk    = $F006
p       = $10                   ; a pointer for say
score   = $12
        .macro point to, where
        lda #<\\where
        sta \\to
        lda #>\\where
        sta \\to+1
        .endmacro
        .macro print text       ; changes A and Y
        point p, \\text
        jsr say
        .endmacro
        .macro wait n
        ldx #\\n
@loop:  dex
        bne @loop
        .endmacro
'''
SAY = '''say:    ldy #0
@next:  lda (p),y
        beq @end
        jsr putc
        iny
        bne @next
        inc p+1
        bne @next
@end:   rts
'''
w('check_inputs/s2/macros.s', DEFS + '''start:  print one
@loop:  wait 3
        wait 4
        print two
        iny
        beq @loop
        twice @out
@out:   rts
        .macro twice where
        bne \\where
        bne @skip
@skip:  nop
        .endmacro
one:    .text "ЕДНО "
        .byte 0
two:    .text "ДВЕ\\n"
        .byte 0
'''.replace('''        twice @out
@out:   rts
        .macro twice where
        bne \\where
        bne @skip
@skip:  nop
        .endmacro
''', '''        .macro twice where
        bne \\where
        bne @skip
@skip:  nop
        .endmacro
        twice @out
@out:   twice @out
        rts
''') + SAY); w('truth/s2/macros.txt', hx(asm('check_inputs/s2/macros.s')))
w('check_inputs/s2/macro_wrong.s', '        .macro set a, b\n        lda #\\a\n        sta \\b\n        .endmacro\n        set 1, 2\n        set 300, 2\n        set 1\n        set 1, nobody\n        rts\n'); w('truth/s2/macro_wrong.txt', 'exit 2: macro_wrong.s:6 macro_wrong.s:7 macro_wrong.s:8\n'); assert lines('check_inputs/s2/macro_wrong.s') == 'macro_wrong.s:6 macro_wrong.s:7 macro_wrong.s:8'
w('check_inputs/s2/inc/main.s', '.include "parts/defs.s"\n        lda #colour\n        ldx #<font\n        rts\nfont:   .incbin "parts/font.bin"\n        .include "parts/tail.s"\n'); w('check_inputs/s2/inc/parts/defs.s', 'colour = 3\n.include "more.s"\n'); w('check_inputs/s2/inc/parts/more.s', 'tail = 9 ; and no end of line'); w('check_inputs/s2/inc/parts/tail.s', '        .byte tail, colour\n'); w('check_inputs/s2/inc/parts/font.bin', bytes(range(250, 256)) + bytes(range(8)) + b'\r\n\x1a;')
w('truth/s2/include.txt', hx(asm('check_inputs/s2/inc/main.s'))); w('check_inputs/s2/inc/bad.s', '        nop\n        .include "parts/tail.s"\n        .include "parts/none.s"\n        .incbin "font.bin"\n'); w('truth/s2/include_wrong.txt', 'exit 2: bad.s:3 bad.s:4 tail.s:1\n'); assert set(lines('check_inputs/s2/inc/bad.s').split()) == {'tail.s:1', 'bad.s:3', 'bad.s:4'}, lines('check_inputs/s2/inc/bad.s')

# ---- s3
w('check_inputs/s3/defs.s', DEFS)
w('check_inputs/s3/main.s', '''        .include "defs.s"
        .org $0A00
        .import say, draw, width, shown
        .export start
start:  print hello
        ldx #3
loop:   txa
        pha
        jsr draw
        pla
        tax
        dex
        bne loop
        lda #width
        cmp width               ; long, also for a 5
        lda shown
        clc
        adc #'0'
        jsr putc
        rts
hello:  .text "ТРИ РЕДА:\\n"
        .byte 0
''')
w('check_inputs/s3/draw.s', '''        .include "defs.s"
        .export draw, width, shown
        .export column
width   = 5
loop    = $20                   ; not the loop of main.s
shown:  .byte 0
        .proc draw
        ldx #width
loop:   lda #'*'
        jsr putc
        dex
        bne loop
        inc shown
        jsr column
        rts
        .endproc
        .proc column
loop:   lda #13
        jsr putc
        lda loop
        ldx $20
        bne done
done:   rts
        .endproc
        lda loop
''')
w('check_inputs/s3/say.s', '        .include "defs.s"\n        .export say\n' + SAY)
def objs(d, names, s=10, *opt, ok=(0,), err=False):
    o = []
    for n in names: o.append(f'{TMP}/{os.path.basename(n)}.o'); ref('asm', p(f'{d}/{n}'), '-c', '-o', o[-1], s=s)
    r = ref('link', *o, '-o', TMP + '/l.m8', *opt, s=s, ok=ok, err=err); return r if err or ok != (0,) else (open(TMP + '/l.m8', 'rb').read(), r)
b, _ = objs('check_inputs/s3', ['main.s', 'draw.s', 'say.s']); w('truth/s3/linked.txt', hx(b)); w('truth/s3/screen.txt', run(b)); b, _ = objs('check_inputs/s3', ['main.s', 'say.s', 'draw.s']); w('truth/s3/other_order.txt', hx(b))
w('check_inputs/s3/lonely.s', 'start:  nop\n        jsr nothere\n        .import missing\n        lda missing\n        .proc a\nx:      nop\n        .endproc\n        jmp x\n'); w('truth/s3/lonely.txt', 'exit 2: lonely.s:2 lonely.s:8\n'); assert lines('', 'asm', p('check_inputs/s3/lonely.s'), '-c', '-o', TMP + '/q') == 'lonely.s:2 lonely.s:8'
w('check_inputs/s3/asks.s', 'start:  nop\n        .import missing\n        .import draw\n        lda missing\n        jsr draw\n        .word missing\n'); e = objs('check_inputs/s3', ['asks.s', 'draw.s', 'say.s'], ok=(2,), err=True); assert re.findall(r'asks\.s:(\d+):', e) == ['4', '6'], e; w('truth/s3/missing.txt', 'exit 2: asks.s:4 asks.s:6\n')
w('check_inputs/s3/again.s', '        .export draw\ndraw:   rts\n'); e = objs('check_inputs/s3', ['main.s', 'draw.s', 'again.s', 'say.s'], ok=(2,), err=True); assert 'draw.s' in e and 'again.s' in e, e
w('truth/s3/names.txt', 'export column\nexport draw\nexport shown\nexport width\nimport draw\nimport say\nimport shown\nimport width\nexport start\n'.replace('import draw\nimport say\nimport shown\nimport width\nexport start\n', 'export start\nimport draw\nimport say\nimport shown\nimport width\n')); ref('asm', p('check_inputs/s3/draw.s'), '-c', '-o', TMP + '/a'); ref('asm', p('check_inputs/s3/main.s'), '-c', '-o', TMP + '/b'); assert ref('names', TMP + '/a', TMP + '/b') == open(p('truth/s3/names.txt')).read()

# ---- s4. Branches: the smallest solution a second time, by growing from all short until nothing changes
OPP = {'bne': 'beq', 'beq': 'bne', 'bcc': 'bcs', 'bcs': 'bcc', 'bpl': 'bmi', 'bmi': 'bpl', 'bvc': 'bvs', 'bvs': 'bvc'}
def smallest(it):
    """it: ('b', target label) | ('l', name) | ('c', bytes)"""
    long = set()
    while True:
        at = {}; pos = []; q = 0
        for i, (k, v) in enumerate(it):
            pos.append(q)
            if k == 'l': at[v] = q
            q += {'b': 5 if i in long else 2, 'c': v if k == 'c' else 0, 'l': 0}[k]
        new = {i for i, (k, v) in enumerate(it) if k == 'b' and i not in long and not -128 <= at[v] - pos[i] - 2 <= 127}
        if not new: return q, long
        long |= new
def source(it, head=''):
    o = [head] if head else []; nm = R.Random if False else None
    for k, v in it:
        if k == 'l': o.append(f'{v}:')
        elif k == 'b': o.append(f'        {R.choice(list(OPP))} {v}')
        else:
            while v: n = min(v, R.choice((1, 2, 3, 3, 2, 40 if v > 60 else 3))); o.append({1: '        inx', 2: '        lda #7', 3: '        sta $0400'}.get(n, f'        .fill {n}, $EA')); v -= n
    return '\n'.join(o) + '\n'
def rnd(n):
    it = []; L = []
    for i in range(n):
        it.append(('l', f'p{i}')); L.append(i); it.append(('c', R.choice((3, 5, 8, 11, 14, 2, 1))))
        if R.random() < .8: it.append(('b', f'p{max(0, min(n - 1, i + R.choice((-1, 1)) * R.choice((2, 5, 11, 12, 12, 13, 13, 14, 15, 16, 20))))}'))
    return it
def chain(n):
    """each branch exactly reaches as long as the next one stays short"""
    it = []
    for i in range(n): it += [('l', f'a{i}'), ('b', f't{i}'), ('c', 60)] + ([('l', f't{i - 2}')] if i > 1 else []) + [('c', 0)]
    return it
def chain(n):                       # branch i is followed by 125 bytes to its target: 60, branch i+1 (2), 65 ...
    ev = []; pos = 0
    for i in range(n): ev.append((i * 70, 0, ('b', f't{i}'))); ev.append((i * 70 + 2 + 127, 1, ('l', f't{i}')))
    ev[-1] = (ev[-1][0] + 1, 1, ev[-1][2]); ev.sort(key=lambda e: (e[0], e[1])); it = []; q = 0
    for at, _, x in ev:
        if at > q: it.append(('c', at - q)); q = at
        it.append(x)
        if x[0] == 'b': q += 2
    return it
def mirrored(it, t): return [(k, (t + v if k != 'c' else v)) for k, v in it]
def back(n):                        # the same backwards: the first one is too far, each next one is pushed by the one before
    ev = []
    for i in range(n): ev.append((i * 70, 1, ('l', f'u{i}'))); ev.append((i * 70 + 126, 0, ('b', f'u{i}')))
    ev[1] = (ev[1][0] + 1, 0, ev[1][2]); ev.sort(key=lambda e: (e[0], e[1])); it = []; q = 0
    for at, _, x in ev:
        if at > q: it.append(('c', at - q)); q = at
        it.append(x)
        if x[0] == 'b': q += 2
    return it
KNOTS = []
for i, (u, v) in enumerate(((120, 120), (124, 123), (125, 125), (126, 124), (125, 126), (100, 127))):   # pairs that cross: both short, if nobody makes one long
    KNOTS += [('l', f'f{i}'), ('c', 4), ('b', f'g{i}'), ('c', u - 6 if u > 6 else 0), ('b', f'f{i}'), ('c', v - 2 - (u - 6)), ('l', f'g{i}'), ('c', 3)]
PR = {'chain': chain(260) + [('c', 200)] + back(260), 'knots': KNOTS + [('c', 1)]}
for i in range(3): PR[f'mixed{i + 1}'] = rnd((300, 700, 1500)[i])
tr = ''
for n, it in PR.items():
    f = 'samples/examples/chain.s' if n == 'chain' else f'check_inputs/s4/{n}.s'; w(f, source(it, {'chain': '; each of these pushes the next one. It ends with nobody being short', 'knots': '; crossed'}.get(n, ''))); q, lg = smallest(it); b = asm(f); assert len(b) - 6 == q, (n, len(b) - 6, q); nb = sum(k == 'b' for k, _ in it); r = ref('asm', p(f), '-o', TMP + '/z', '--stats'); print(n, q, 'branches', nb, 'long', len(lg), r.strip()); assert int(r.split()[1]) < 7 * nb; w(f'truth/s4/{n}.txt', f'{len(b)} bytes\n{__import__("hashlib").sha256(b).hexdigest()}\n')
w('check_inputs/s4/below.s', '        lda count\n        sta wide,x\n        ldx here,y\n        lda far+1\n        sta count+255\n        sta count+250\n        lda label\ncount = 5\nhere = count*2\nwide = 256\nfar = here\nlabel: rts\n'); w('truth/s4/below.txt', hx(asm('check_inputs/s4/below.s')))
w('check_inputs/s4/procs.s', '''        .import other
        .export one
start:  beq one                 ; over another .proc
        .proc one
loop:   bcs last
        .fill 100, 1
        jsr other
        rts
        .endproc
        .proc two
loop:   bne loop
        .fill 60, 2
        bcc one
last2:  rts
        .endproc
last:   .byte 1
'''); w('check_inputs/s4/other.s', '        .export other\nother:  bne @far\n        .fill 130, 3\n@far:   bvs other\n        rts\n'); b, _ = objs('check_inputs/s4', ['procs.s', 'other.s']); w('truth/s4/linked.txt', hx(b))
TAIL = '''        jsr one
        rts
        .tails on
two:    jsr one
        rts
        jsr one
here:   rts                     ; somebody may come here
        jsr one
        nop
        rts
        .proc three
        jsr one                 ; a remark does not matter

        rts
        .endproc
        beq two
        jsr one
        .tails off
        rts
one:    jsr two
        rts
'''
w('check_inputs/s4/tails.s', TAIL); w('truth/s4/tails.txt', hx(asm('check_inputs/s4/tails.s', 4))); w('truth/s4/tails_gone.txt', hx(asm('check_inputs/s4/tails.s')))

# ---- s5. The club's disk
def mik(t): return b''.join(bytes([ord(c)]) if ord(c) < 128 else bytes([ord(c) - 0x410 + 0x80]) if 0x410 <= ord(c) <= 0x44F else {'═': b'\xcd', '─': b'\xc4'}[c] for c in t)
def old(f, t, rub=b'\x1a\x00\x00RTS HERE\x81\xfe\xe5\xe5'): w(f, mik(t).replace(b'\n', b'\r\n') + rub)
old('samples/disk14/PRINT.A65', '''*═══════════════════════════════════════
* ПЕЧАТ НА ТЕКСТ И ЧИСЛА      Р. Димов, юни 1988
*═══════════════════════════════════════
\tENTRY PRINTS
\tENTRY PRNUMBER
PUTCHAR EQU $F000
PTR\tEQU $20
PRINTS\tSTA PTR      долен байт в A
\tSTY PTR+1    ; горен в Y
\tLDY #0
LOOP\tLDA (PTR),Y
\tBEQ DONE
\tJSR PUTCHAR
\tINY
\tBNE LOOP
DONE\tRTS   готово
*
PRNUMBER STA TEMP   число до 99
\tLDX #'0-1
TENS\tINX
\tSEC
\tLDA TEMP
\tSBC #10
\tSTA TEMP
\tBCS TENS
\tTXA
\tJSR PUTCHAR
\tLDA TEMP
\tCLC
\tADC #10+'0
\tJMP PUTCHAR
TEMP\tDS 1
\tEND
КАКВО Е ТОВА
''')
old('samples/disk14/CHESTIT.A65', '''* ЧЕСТИТ РОЖДЕН ДЕН, за Пенка, 1989
\tORG $0C00
\tEXTERN PRINTS
\tEXTERN PRNUMBS
години\tEQU 2+3*4      ; на толкова става, ако броим отляво надясно: 20
НАЧАЛО\tLDA #>ТЕКСТ
\tLDY #<ТЕКСТ
\tJSR PRINTS
\tLDA #ГОДИНИ
\tJSR PRNUMBER
\tLDA #13
\tJSR $F000
\tRTS
ТЕКСТ\tASC "Честит рожден ден; "
\tASC 'Пенка! "'
\tDFB $41+1,$20,0      буква и край
\tEND
''')
old('samples/disk14/RING.A65', '''* ПРЪСТЕН: буфер за клавиши
BUFLEN EQU 8
BUFFER DS BUFLEN
HEAD DFB 0
TAIL DFB 0
 ENTRY PUTKEY
 ENTRY GETKEY
PUTKEY LDX HEAD
 STA BUFFER,X
 INX
 TXA
 AND #BUFLEN-1
 STA HEAD
 RTS
GETKEY LDX TAIL
 CPX HEAD
 BEQ EMPTY
 LDA BUFFER,X
 PHA
 INX
 TXA
 AND #BUFLEN-1
 STA TAIL
 PLA
 RTS
EMPTY LDA #0
 RTS
''', b'')
old('check_inputs/s5/MIXED.A65', '''\tENTRY TABLE1  първата
COUNTERS EQU 3
counter2 equ 3*2+1*2        тук е 14, а горе е друго? не: същите шест букви!
'''.replace('counter2 equ 3*2+1*2        тук е 14, а горе е друго? не: същите шест букви!', 'число equ 3*2+1*2        тук е 14') + '''TABLE1 DW TABLE1,TABLE1XY+1,$1234-ЧИСЛО
\tDFB >TABLE1,<TABLE1 , това е забележка
\tDFB >$1234,<$1234,>$1234+1*2,<$1234*2
\tDFB 'a,'Ж,'ж,';,'*
 LDA #'z+1
 lda (countx+1,x) с X
 STA (COUNTX),y
 JMP (TABLE1)
 ASL A
 asl COUNTX,x
COUNTX EQU $30
 ldy #<TABLE1+$100
 NOP това не е операнд
 CLC ; нито това
 ASC /текст; с "всичко"/
 ds counter*2
 BNE TABLE1TOO
 END
 LDA
'''); w('truth/s5/mixed.txt', hx(asm('check_inputs/s5/MIXED.A65')))
b, _ = objs('samples/disk14', ['CHESTIT.A65', 'PRINT.A65']); w('truth/s5/party.txt', hx(b)); print(run(b))
w('check_inputs/s5/new.s', '''        .import PUTKEY, GETKEY, PRINTS, PRNUMB
putc = $F000
start:  ldy #0
@in:    lda keys,y
        beq @out
        jsr PUTKEY
        iny
        bne @in
@out:   jsr GETKEY
        beq @end
        jsr putc
        jmp @out
@end:   lda #42
        jmp PRNUMB
keys:   .text "МАРИЦА"
        .byte 0
'''); fs = [p('check_inputs/s5/new.s'), p('samples/disk14/RING.A65'), p('samples/disk14/PRINT.A65')]; b, _ = objs('.', [os.path.relpath(f, A) for f in fs]); w('truth/s5/with_new.txt', hx(b)); print(run(b))
old('check_inputs/s5/WRONG.A65', '* ГРЕШКИ\nA1 LDA #300\n LDQ #1\nTABLES EQU 1\nTABLESX EQU 2\n JMP NOBODY\n ASC "без край\n RTS\n DFB 1,,2\n ASC "ПЛЫВДИВ"\n'); w('truth/s5/wrong.txt', 'exit 2: ' + lines('check_inputs/s5/WRONG.A65') + '\n'); print(open(p('truth/s5/wrong.txt')).read())
for f in ('samples/disk14/PRINT.A65', 'check_inputs/s5/MIXED.A65', 'samples/disk14/CHESTIT.A65'): ref('convert', p(f), '-o', TMP + '/c.s'); ref('asm', TMP + '/c.s', '-c', '-o', TMP + '/c.o'); ref('asm', p(f), '-c', '-o', TMP + '/d.o')
ref('convert', p('check_inputs/s5/MIXED.A65'), '-o', TMP + '/c.s'); ref('asm', TMP + '/c.s', '-o', TMP + '/c.m8'); assert open(TMP + '/c.m8', 'rb').read() == asm('check_inputs/s5/MIXED.A65')
# ---- s6. Banks
def far(name, size, body, data=''):
    """a .farproc of exactly `size` bytes: code, its sign, ballast"""
    t = f'        .farproc {name}\n{body}sign:   .text "={name.upper()}=\\n"\n        .byte 0\n{data}'; return t, size
def program(f, head, procs, tail=''):
    """fills each .farproc up to its size with a .fill whose length the reference finds out"""
    t = head
    for (b, size) in procs:
        w('x.s', DEFS + '        .farproc main0\n        .endproc\n' + b + '        .endproc\nsay: rts\n' + ''.join(f'        .farproc {n}\n        rts\n        .endproc\n' for n in re.findall(r'\.farproc (\w+)', ''.join(x for x, _ in procs)) if f'.farproc {n}\n' not in b) + 'start: .word ' + re.search(r'\.farproc (\w+)', b)[1] + '\n' + EXTRA.get(f, '')); x = asm('x.s'); z = re.search(r'\.farproc (\w+)', b)[1]
        ref('asm', p('x.s'), '-c', '-o', TMP + '/x.o'); w('x.proj', 'out x.out\nsource x.s\n'); m = ref('map', p('x.proj')); have = sum(int(l.split()[1][5:], 16) - int(l.split()[1][:4], 16) + 1 for l in m.splitlines() if l.startswith('bank') and l.split()[4] in inner(b, z))
        assert have <= size, (z, have, size); n = size - have; t += b + (f'        .fill {n}, $EA\n' if n else '') + '        .endproc\n'
    shutil.rmtree(p('.smith'), True); [os.path.exists(p(x)) and os.remove(p(x)) for x in ('x.s', 'x.proj', 'x.out')]
    w(f, t + tail)
EXTRA = {}
def inner(b, z): return {z} | set(re.findall(r'(?m)^(\w+):', b)) | set(re.findall(r'(?m)^(\w+): ', b))
SHOW = '        point p, sign\n        jsr say\n'
HEAD = DEFS + '''start:  print hello
'''
def simple(n, size, more=''): return far(n, size, SHOW + more + '        rts\n')
pr = [simple('cellar', 2100), simple('well', 4100), simple('oldstair', 3000), simple('bridge', 5000), simple('chapel', 6000), simple('lostroom', 7000), simple('granary', 4000), simple('gate', 3100)]
program('samples/examples/rooms.s', '; rooms.s: at most 3 banks. Two of the rooms are never entered\n' + HEAD + ''.join(f'        jsr {n}\n' for n in 'cellar well bridge chapel granary gate'.split()) + '        rts\nhello:  .text "СТАИ:\\n"\n        .byte 0\n' + SAY, pr)
T1 = '        ldx #2\n@l:     lda %s,x\n        jsr putc\n        dex\n        bpl @l\n        rts\n'
pr = [simple('intro', 800), far('scores', 3600, SHOW + T1 % 'names'), far('music', 3400, SHOW + T1 % 'notes'), far('notes', 3900, "        .text \"АБВ\"\n"), far('names', 3700, '        .text "ЯЮЬ"\n'), simple('unused', 2500)]
program('samples/examples/tables.s', '; tables.s: at most 2 banks. scores reads names, music reads notes\n' + HEAD + '        jsr intro\n        jsr scores\n        jsr music\n        rts\nhello:  .text "ТАБЛИЦИ:\\n"\n        .byte 0\n' + SAY, pr)
# called only through tables; three deep; registers; a cycle of procs nobody needs; one that calls itself
HN = '''        ldx #0
@next:  stx i
        lda table,x
        sta q
        lda table+1,x
        sta q+1
        jsr go
        ldx i
        inx
        inx
        cpx #6
        bne @next
        lda #<late              ; taken apart, put together again
        sta q
        lda #>late
        sta q+1
        jsr go
        lda #3
        ldx #'X'
        ldy #'Y'
        jsr deep
        stx p
        sty p+1
        jsr putc
        lda p
        jsr putc
        lda p+1
        jsr putc
        jsr chooser
        rts
go:     jmp (q)
i       = $20
q       = $21
table:  .word alpha, beta, gamma
hello:  .text "ДОЛУ\\n"
        .byte 0
'''
DEEP = '''        cmp #0
        beq bottom
        pha
        txa
        pha
        tya
        pha
        point p, sign
        jsr say
        pla
        tay
        pla
        tax
        pla
        sec
        sbc #1
        jsr deeper              ; and that one comes back here
        rts
bottom: lda #'!'
        inx
        iny
        rts
'''
pr = [far('alpha', 5000, SHOW + '        jsr beta\n        rts\n'), far('beta', 5100, SHOW + '        rts\n'), far('gamma', 5200, SHOW + '        jmp alpha\n'), far('late', 2900, SHOW + '        rts\n'), far('deep', 2800, DEEP), far('deeper', 4000, '        jmp deep\n'), far('ghost', 1500, SHOW + '        jsr phantom\n        rts\n'), far('phantom', 1600, SHOW + '        jsr ghost\n        lda spectre\n        rts\n'), far('spectre', 700, '        .word ghost, alpha\n'),
      far('chooser', 600, SHOW + '        lda list+2\n        sta q\n        lda list+3\n        sta q+1\n        jmp go\nlist:   .word nobody, hidden\n'), far('nobody', 500, SHOW + '        rts\n'), far('hidden', 400, SHOW + '        rts\n')]
EXTRA['check_inputs/s6/handlers.s'] = 'go: rts\nq = $21\n'; program('check_inputs/s6/handlers.s', HEAD + HN + SAY, pr)
for f, n in (('samples/examples/rooms.s', 3), ('samples/examples/tables.s', 2), ('check_inputs/s6/handlers.s', 4)):
    b = asm(f); assert b[:2] == b'MB' and b[6] == n, (f, b[6]); t = run(b); print(t.replace('\n', '|')); w(f'truth/s6/{os.path.basename(f)[:-2]}.txt', t)
w('check_inputs/s6/two_a.s', DEFS + '        .import draw, tally, say\n        .export start, home\nstart:  jsr draw\n        lda #<tally\n        sta p\n        lda #>tally\n        sta p+1\n        jmp (p)\n        .farproc home\n        print sign\n        rts\nsign:   .text "=HOME=\\n"\n        .byte 0\n        .fill 5000, 0\n        .endproc\n        .farproc draft\n        rts\n        .endproc\n')
w('check_inputs/s6/two_b.s', DEFS + '        .import home\n        .export draw, tally, say\n        .farproc draw\n        print sign\n        jsr home\n        jmp home\nsign:   .text "=DRAW=\\n"\n        .byte 0\n        .fill 5000, 0\n        .endproc\n        .farproc tally\n        ldx #4\n@l:     lda home,x\n        dex\n        bne @l\n        print sign\n        rts\nsign:   .text "=TALLY=\\n"\n        .byte 0\n        .endproc\n        .farproc draft\n        jsr other\n        rts\n        .endproc\n        .farproc other\n        rts\n        .endproc\n' + SAY)
b, d = objs('check_inputs/s6', ['two_a.s', 'two_b.s'], 10, '--dead'); w('truth/s6/two.txt', run(b)); d = ''.join(re.sub(r'^.*/', '', l) + '\n' for l in d.splitlines()); w('truth/s6/dead.txt', d); print(d, b[6]); assert d == 'two_a.s: draft\ntwo_b.s: draft\ntwo_b.s: other\n'
for n, t, l in (('reads', 'start:  jsr table\n        lda table,x\n        rts\n        .farproc table\n        rts\n        .endproc\n', '2'), ('leaves', 'start:  jsr a\n        rts\n        .farproc a\n        bne b\n        bne start\n        rts\n        .endproc\n        .farproc b\n        rts\n        .endproc\n', '4 5'), ('large', 'start:  jsr a\n        rts\n        .farproc a\n        lda b\n        .fill 4200,0\n        .endproc\n        .farproc b\n        .fill 4200,0\n        .endproc\n', '')):
    w(f'check_inputs/s6/{n}.s', t); e = lines(f'check_inputs/s6/{n}.s'); assert not l or e == ' '.join(f'{n}.s:{x}' for x in l.split()), (n, e); w(f'truth/s6/{n}.txt', f'exit 2: {e}\n' if l else 'exit 2\n')
w('check_inputs/s6/none.s', 'start:  rts\n        .farproc a\n        jsr a\n        .endproc\n'); w('truth/s6/none.txt', hx(asm('check_inputs/s6/none.s')))

# ---- s7
w('check_inputs/s7/penka.s', DEFS + '''        .tails on
start:  lda #'A'
        sta keys
        jsr room
        lda #0
        sta keys
        jsr room
        print bye
        rts
room:   print enter
        jsr inside
        print leave
        rts
inside: jsr need_key
        rts
need_key: lda keys
        bne @have
        pla                     ; no key: back to whoever called the room
        pla
@have:  rts
keys:   .byte 0
enter:  .text "ВРАТА "
        .byte 0
leave:  .text "ПАК\\n"
        .byte 0
bye:    .text "КРАЙ\\n"
        .byte 0
''' .replace('''inside: jsr need_key
        rts
need_key: lda keys
        bne @have
        pla                     ; no key: back to whoever called the room
        pla
@have:  rts
''', '''inside: jsr third               ; the third room
        print gold
        rts
third:  jsr need_key
        rts
need_key: lda keys
        bne @have
        pla                     ; no key: back to whoever called the room,
        pla                     ; not to the room
@have:  rts
gold:   .text "ЗЛАТО "
        .byte 0
''') + SAY); a, b = run(asm('check_inputs/s7/penka.s')), run(asm('check_inputs/s7/penka.s', 4)); print(repr(a), repr(b)); assert a != b; w('truth/s7/penka.txt', a)
w('check_inputs/s7/wrong.s', '        .tails on\n        .tails maybe\n        .tails off\n        rts\n'); w('check_inputs/s7/where.s', DEFS + '        .include "where_more.s"\nstart:  jsr say\n        rts\n        .macro quit to\n        jsr \\to\n        rts\n        .endmacro\n        quit say\n        .tails on\n        jsr over ; x\n\n        rts\n        jsr over\nhere:   rts\n        jsr start\n        .byte 1\n        rts\n' + SAY); w('check_inputs/s7/where_more.s', 'x:      JSR say\n        RTS\n'); l = ref('tails', p('check_inputs/s7/where.s')); w('truth/s7/where.txt', ''.join(re.sub(r'^.*/', '', x) + '\n' for x in l.splitlines())); print(open(p('truth/s7/where.txt')).read())

# ---- s8 and on: the game
PLACE = 'ВХОДЪТ ПОД НЕБЕТ ТЕПЕ|ТЕСНИЯТ ПРОХОД|КЛАДЕНЕЦЪТ|ЗАЛАТА НА МОЗАЙКАТА|СТЪЛБАТА НА ХАДЖИЯТА|ВИНАРСКАТА ИЗБА|ПЕЩТА НА ГРЪНЧАРЯ|СТАДИОНЪТ|МАЛКИЯТ ПАРАКЛИС|КАМЕРАТА С ПРИЛЕПИТЕ|ЗАБРАВЕНИЯТ СКЛАД|ВОДОСТОКЪТ|ЗЕЛЕНАТА ВРАТА|БИБЛИОТЕКАТА|ПОДЗЕМНАТА РЕКА|ТЪРГЪТ НА СЕНКИТЕ|КАЗАРМАТА|ИЗХОДЪТ КЪМ МАРИЦА'.split('|')
WHO = 'Някой|Вятърът|Старият пазач|Гласът на баба ти|Една котка|Търговецът|Сянката|Войникът|Капката|Ехото'.split('|'); DO = 'шепне зад стената|брои стъпките ти|чака от сто години|мирише на тамян и мокър камък|не те поглежда|знае пътя, но мълчи|пита за една монета|гаси свещта|рисува с тебешир по пода|се смее тихо'.split('|'); SEE = 'На север има светлина|Подът е мокър|Таванът е нисък и черен от сажди|В ъгъла лежи счупена амфора|По стената тече вода|Тук някой е палил огън вчера|На камъка пише: ФИЛИПОПОЛ|Чуваш камбана, много далече|Вратата на изток е заяла|Под плочата звъни кухо'.split('|')
def words(n): return [f'{R.choice(WHO)} {R.choice(DO)}. ' if R.random() < .55 else f'{R.choice(SEE)}. ' for _ in range(n)]
def picture(k, rows):
    o = []
    for y in range(rows): o.append(''.join('█' if (x - 20) ** 2 * (3 + k % 4) + (y - rows) ** 2 * (9 + k % 5) > 900 + 60 * (k % 7) and (x * (k + 3) + y * 7) % (5 + k % 3) else '.' if (x * x + y * (k + 1)) % 17 == 0 else ' ' for x in range(38)))
    return o
def text(ls): return ''.join(f'        .text "{l}"\n' for l in ls)
N = 18
def room(i, kind='.farproc', defs='defs.s'):
    n = f'room{i:02d}'; go = {k: max(1, min(N, i + d)) for k, d in (('N', 1), ('S', -1), ('E', 3), ('W', -4))}; extra = {3: '        jsr coin\n', 7: '        jsr coin\n', 11: '        lda #2\n        jsr ring\n', 15: '        jsr coin\n'}.get(i, '')
    return f'; {PLACE[i - 1]}\n        .include "{defs}"\n' + ('        .include "bell.s"\n' if i in (11, 14) else '') + f'        .import say, coin, ring\n        .export {n}\n\n        {kind} {n}\n        print name\n        print picture\n        print story\n{extra}ask:    jsr getk\n        cmp #0\n        beq leave\n' + ''.join(f"        cmp #'{k}'\n        beq go_{k}\n" for k in 'NSEW') + '        bne ask\n' + ('leave:  ldx #0\n        rts\n' if i % 2 else '') + ''.join(f'go_{k}:   ldx #{v}\n        rts\n' for k, v in go.items()) + f'name:   .text "\\n* {PLACE[i - 1]} *\\n"\n        .byte 0\npicture:\n' + text(l + '\\n' for l in picture(i, 14 + i * 5 % 17)) + '        .byte 0\nstory:\n' + text(words(6 + i * 7 % 9)) + '        .text "\\n"\n        .byte 0\n' + ('' if i % 2 else 'leave:  ldx #0\n        rts\n') + '        .endproc\n'
G = 'samples/game/'
w(G + 'src/defs.s', DEFS + 'rooms   = 18\n'); w(G + 'src/bell.s', "; how the bell sounds\nbell    = '#'\n")
w(G + 'src/main.s', '''; ПОДЗЕМИЯТА НА ФИЛИПОПОЛ
        .include "defs.s"
        .import PRNUMB
        .import ''' + ', '.join(f'room{i:02d}' for i in range(1, N + 1)) + '''
        .export say
room    = $14
where   = $15

start:  lda #0
        sta score
        print title
        ldx #1
next:   stx room
        txa
        beq end
        asl
        tax
        lda table-2,x
        sta where
        lda table-1,x
        sta where+1
        jsr enter
        jmp next
enter:  jmp (where)
end:    print points
        lda score
        jsr PRNUMB
        lda #13
        jmp putc
table:  .word ''' + '\n        .word '.join(', '.join(f'room{i:02d}' for i in range(k, k + 6)) for k in (1, 7, 13)) + '''
title:  .incbin "title.bin"
        .byte 0
points: .text "\\nТочки: "
        .byte 0
''' + SAY)
w(G + 'src/title.bin', bytes([13]) + bytes(0x60 + 'АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЬЮЯ'.index(c) if c != ' ' else 32 for c in 'ПОДЗЕМИЯТА НА ФИЛИПОПОЛ') + bytes([13]))
w(G + 'src/items.s', '''        .include "defs.s"
        .include "bell.s"
        .import say
        .export coin, ring, oldmap
        .farproc coin           ; what a coin is worth depends on how many there were
        ldx score
        lda worth,x
        clc
        adc score
        sta score
        print found
        rts
found:  .text "Монета!\\n"
        .byte 0
        .endproc
        .farproc worth
        .byte ''' + ', '.join(str(1 + i % 5) for i in range(40)) + '''
        .endproc
        .farproc ring           ; A times
        tax
@again: lda #bell
        jsr putc
        dex
        bne @again
        lda #13
        jsr putc
        rts
        .endproc
        .farproc oldmap         ; was a nice idea
''' + text(l + '\\n' for l in picture(99, 22)) + '        .endproc\n')
w(G + 'src/PRINT.A65', open(p('samples/disk14/PRINT.A65'), 'rb').read())
for i in range(1, N + 1): w(G + f'src/room{i:02d}.s', room(i))
w(G + 'game.proj', '# ПОДЗЕМИЯТА НА ФИЛИПОПОЛ\nout game.m8b\nsource src/main.s\nsource src/items.s\n' + ''.join(f'source src/room{i:02d}.s\n' for i in range(1, N + 1)) + 'source src/PRINT.A65\n')
g = TMP + '/g'; shutil.copytree(p(G), g); KEYS = 'NNNSENNNEWENNE'; print(ref('build', g + '/game.proj', '--stats').strip()); b = open(g + '/game.m8b', 'rb').read(); t = run(b, KEYS); w('truth/s8/played.txt', t); print(len(b), b[6], t[:60], t[-80:]); w('check_inputs/s9/game_lines.txt', ref('_lines', g + '/game.proj')); print(ref('map', g + '/game.proj')[-400:])
# a second, small program for the map: macros with long branches in both directions
MAPS = '        .macro leap where\n        beq \\where\n        lda #1\n        bne \\where\n        .endmacro\n'
w('check_inputs/s9/small/a.s', MAPS + '        .import b\n        .byte 1\nstart:  leap end\n        .fill 120, $EA\nmid:    bcs end\n@x:     jsr b\n        .fill 30, $EA\nend:    leap start\n        leap mid\n        lda #<table\n        .include "inc/more.s"\n        rts\n'); w('check_inputs/s9/small/inc/more.s', 'table:  .word b, start   ; in here\n        .macro both\n        .byte 3\n        nop\n        .text "X"\n        .endmacro\n        both\n        .macro only\n        .byte 4\n        .word table\n        .endmacro\n        only\n'); w('check_inputs/s9/small/b.s', MAPS + '        .export b\n        .farproc b\n        leap b2\n        .fill 125, 0\nb2:     jsr c\n        rts\n        .endproc\n        .farproc c\n        bne c2\n        .fill 8100, 0\nc2:     leap c2\n        rts\n        .endproc\n        .farproc gone\n        rts\n        .endproc\n'); w('check_inputs/s9/small/small.proj', 'out small.m8b\nsource a.s\nsource b.s\n'.replace('c2:', 'c2:'))
g2 = TMP + '/g2'; shutil.copytree(p('check_inputs/s9/small'), g2); w('check_inputs/s9/small_lines.txt', ref('_lines', g2 + '/small.proj')); print(ref('map', g2 + '/small.proj'))
w('truth/s8/why.txt', 'src/items.s: src/bell.s changed\nsrc/room05.s: changed\nsrc/room11.s: src/bell.s changed\nsrc/room14.s: changed\n')

# ---- s10. Tapes
def story(n): return ''.join(words(n))
ST = DEFS + 'start:  print text\n        rts\n' + SAY
def wrap(t): return [t[i:i + 60] for i in range(0, len(t), 60)]
w('x.s', ST + 'text:\n' + text(wrap(story(170))) + '        .byte 0\n'); w('samples/tape/story.m8', asm('x.s'))
w('x.s', ST + 'text:\n' + text(l + '\\n' for k in range(7) for l in picture(k * 3 + 1, 26)) + '        .byte 0\n'); w('samples/tape/pictures.m8', asm('x.s'))
G8 = DEFS + open(p(G + 'src/main.s')).read().split('"defs.s"\n')[1]
def flat(ids):
    t = open(p(G + 'src/main.s')).read().replace('        .include "defs.s"\n', DEFS + "bell = '#'\n").replace('        .export say\n', '').replace('        .incbin "title.bin"\n', '        .text "ПОДЗЕМИЯТА"\n').replace('title:  .incbin "title.bin"', 'title:  .text "ПОДЗЕМИЯТА"').replace('        jsr PRNUMB\n', "        clc\n        adc #'0'\n        jsr putc\n"); t = re.sub(r'        \.import.*\n', '', t); t = re.sub(r'\.word room01[^"]*?title:', lambda m: '.word ' + ', '.join(f'room{(i if i in ids else ids[0]):02d}' for i in range(1, N + 1)) + '\ntitle:', t)
    it = open(p(G + 'src/items.s')).read().split('.farproc oldmap')[0].rsplit('\n', 1)[0] + '\n'; rs = it + ''.join(open(p(G + f'src/room{i:02d}.s')).read() for i in ids); rs = re.sub(r'        \.(import|export|include).*\n', '', rs).replace('.farproc', '.proc'); return t + rs
w('x.s', flat([1, 2, 3, 4, 5, 6, 7, 8])); w('samples/tape/cellar.m8', asm('x.s')); w('x.s', flat([1, 4, 9, 13])); w('check_inputs/s10/other.m8', asm('x.s')); w('x.s', ST.replace('start:', '        .org $2345\nstart:') + 'text:   .text "ABC"\n        .byte 0\n'); w('check_inputs/s10/tiny.m8', asm('x.s'))
w('check_inputs/s10/zeros.m8', b'M8' + bytes((0, 2)) + (9000).to_bytes(2, 'little') + b'\xa9\x41\x20\x00\xf0\x60' + bytes(8994)); w('check_inputs/s10/noise.m8', b'M8' + bytes((0, 0x40)) + (3000).to_bytes(2, 'little') + b'\xa9\x42\x20\x00\xf0\x60' + bytes(R.randrange(256) for _ in range(2994))); os.remove(p('x.s'))
LIMITS = {'story.m8': 1325, 'pictures.m8': 1250, 'cellar.m8': 2725}     # gen/plain_squeeze.py, two plain methods: at most 1252, 1178, 2587 bytes; 5 percent more
tab = []
for f in ('samples/tape/story.m8', 'samples/tape/pictures.m8', 'samples/tape/cellar.m8', 'check_inputs/s10/other.m8', 'check_inputs/s10/tiny.m8', 'check_inputs/s10/zeros.m8', 'check_inputs/s10/noise.m8'):
    o = TMP + '/q.m8'; ref('squeeze', p(f), '-o', o); a, b = open(p(f), 'rb').read(), open(o, 'rb').read(); k = 'NNNSEE' ; ta, tb = run(a, k), run(b, k, 20000000); assert ta == tb, f; assert len(b) <= LIMITS.get(os.path.basename(f), 9999); import zlib; print(f, len(a), len(b), len(zlib.compress(a, 9))); w(f'truth/s10/{os.path.basename(f)[:-3]}.txt', ta)
    if f.startswith('samples'): tab.append((os.path.basename(f), len(a), LIMITS[os.path.basename(f)]))
D_ = p('samples/docs/squeeze/SQUEEZE.md'); t = open(D_).read(); T = '| | has | at most |\n|---|---|---|\n' + ''.join(f'| {a} | {b} | {c} |\n' for a, b, c in tab) + '\n'; t = t.replace('%T%\n', T) if '%T%' in t else re.sub(r'(?s)\| \| has.*?\n\n', lambda m: T, t); open(D_, 'w').write(t); print(tab)
shutil.rmtree(TMP)
