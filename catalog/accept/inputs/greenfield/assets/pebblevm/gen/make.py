"""Makes pebblevm's check inputs and truth.  python3 -I gen/make.py   (standard library + g++ for gen/pebble.cpp; Pip truth comes from gen/pipwalk.py and must agree with the compiled programs)"""
import os, random, subprocess, sys, re, shutil, tempfile, struct
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from pipwalk import W
A = os.path.dirname(H); R = random.Random(17); CI = os.path.join(A, 'check_inputs')
def w(f, t): p = os.path.join(A, f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='\n').write(t)
def ref(*a, s=10, ok=(0,)):
    r = subprocess.run([sys.executable, '-I', os.path.join(H, 'refcli.py')] + [str(x) for x in a], capture_output=True, text=True, env={**os.environ, 'REF_S': str(s), 'REF_BUG': ''}); assert r.returncode in ok, (a, r.returncode, r.stderr[:500]); return r.stdout
def p(f): return os.path.join(A, f)
TMP = tempfile.mkdtemp()
def screen(*a, **k): f = TMP + '/scr'; o = ref('run', *a, '--screen', f, **k); return o, open(f).read()

# s1: every instruction, sources with every way to write them
w('check_inputs/s1/letters.s', '''; ways to write things
.org 0x0110
  JMP   Start      ; case
        .byte 1
        .org 0x0100
''')
w('check_inputs/s1/letters.s', '''; ways to write things
   JMP Start                       ; upper case, and a label that comes later
text: .text "A;b, \\"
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
''')
w('check_inputs/s1/stack.s', '''        set r0, 3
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
''')
w('check_inputs/s1/fault.s', 'set r0, 9\n set r1, 0xE005\n stb r0, [r1]\nwait\nhere: mod r0, r6\n set r0, 1\n halt\n')
w('check_inputs/s1/holes.s', '; numbers that are not in the table\n        set r0, 5\n        .byte 0x0F, 0x01, 7, 7\n        .byte 0x61, 0x10, 0xFF, 0xFF\n        .byte 0x45, 0x01, 0x00, 0x00\n        .byte 0xFF, 0, 0, 0\n        addi r0, 1\n        .byte 4, 0x33, 1, 2\n')
w('check_inputs/s1/picture.s', '''        set r0, 0xE000
l:      rnd r1
        stb r1, [r0]
        addi r0, 1
        set r2, 0xE301
        jne r0, r2, l
        set r3, 0xE210
        set r4, 0x00A5
        fill r3, r4, 40
        wait
        wait
m:      jmp m
''')
RR = [f'r{i}' for i in range(7)]
def noise(n, seed, v=1, loops=0):
    """a program of random instructions; results go into memory"""
    R = random.Random(seed); o = ['.console 2'] * (v == 2); o += [f'set {r}, {R.randrange(65536)}' for r in RR]
    for k in range(n):
        x = R.random(); a, b = R.choice(RR), R.choice(RR)
        if x < .35: o.append(f'{R.choice("add sub and or xor shl shr mul".split())} {a}, {b}')
        elif x < .65: q = R.choice('addi subi andi ori xori shli shri muli divi modi'.split()); o.append(f'{q} {a}, {R.randrange(1, 20) if q[:2] == "sh" else R.choice([1, 2, 7, 255, 256, 999, 40000, 65535])}')
        elif x < .72: o.append(f'rnd {a}')
        elif x < .84: o += [f'andi {a}, 0x00ff', f'{R.choice(["stb", "stw"])} {b}, [{a}+0x{R.choice([0x8000, 0x8001, 0x8100]):04X}]', f'{R.choice(["ldb", "ldw"])} {R.choice(RR)}, [{a}+0x{R.choice([0x8000, 0x7fff]):04x}]']
        elif x < .95: q = R.choice(['jeq', 'jne', 'jlt', 'jge'] + ['jls'] * 3 * (v == 2)); o += [f'{q} {a}, {b}, n{k}', f'xori {b}, {R.randrange(65536)}', f'n{k}:']
        elif v == 2: o += [f'{R.choice(["div", "mod"])} {a}, {b}'] if x < .975 else [f'andi {a}, 0x00ff', f'ori {a}, 0x8000', f'andi {b}, 0x0fff', f'ori {b}, 0x8000', f'copy {a}, {b}, {R.randrange(1, 200)}']
        else: o += [f'push {a}', f'ori {b}, 1', f'div {a}, {b}', f'pop {b}']
    if loops: o = o[:(v == 2) + 7] + ['stw r0, [r0]'] * 0 + ['push r6', 'again:'] + o[(v == 2) + 7:] + ['ldw r6, [sp]', 'addi r6, 1', 'stw r6, [sp]', f'set r5, {loops}', 'jge r6, r5, done', 'jmp again', 'done:']
    sm = ['set r6, 0x8000', 'sum:', 'ldw r5, [r6]', 'add r4, r5', 'muli r4, 31', 'addi r6, 2', 'set r5, 0x8200', 'jlt r6, r5, sum', 'halt']; return '\n'.join(o + sm) + '\n'
for k in (1, 2, 3): w(f'check_inputs/s1/noise{k}.s', noise(250, k))
def state(f, n, t, *a, s=10, ok=(0,)): o, sc = screen(p(f), '--frames', n, '--state', *a, s=s, ok=ok); w(t, o + sc)
for f, n in (('letters', 5), ('stack', 5), ('holes', 1), ('picture', 2), ('noise1', 9), ('noise2', 9), ('noise3', 9)): state(f'check_inputs/s1/{f}.s', n, f'truth/s1/{f}.txt', *(['--stats'] * 0))
state('check_inputs/s1/fault.s', 5, 'truth/s1/fault.txt', ok=(3,))
bad = ['  set r0, 1', ' sat r0, 1', ' set r7, 1', ' set r0', ' set r0, 1, 2', ' add r0, 5', 'x: nop', 'x: nop', ' jmp nowhere', ' set r0, 65536', ' .byte 256', ' ldb r0, r1', ' ldb r0, [5]', '; all right', ' .text "open', ' .wrd 5', ' jmp r3', ' set r0, 0x1G', ' stw r0, [sp+x]', ' set r0, -32769', ' .org 0x0080', ' halt', ' .org 0xDFFE', ' set r0, 1']
w('check_inputs/s1/mistakes.s', '\n'.join(bad) + '\n')
r = subprocess.run([sys.executable, '-I', H + '/refcli.py', 'run', p('check_inputs/s1/mistakes.s'), '--frames', '1'], capture_output=True, text=True, env={**os.environ, 'REF_S': '10', 'REF_BUG': ''}); L = re.findall(r'(?m)\.s:(\d+):', r.stderr); want = '2 3 4 5 6 8 9 10 11 12 13 15 16 17 18 20 21 24'.split(); assert L == want, L; w('truth/s1/mistakes.txt', ' '.join(L) + '\n')

# a player for surf: follows the wave, late, sometimes asleep
def surf(n, lag, seed, sleepy=0.0):
    R = random.Random(seed); rng = 1; b = v = 30; way = 1; T = ['0']; held = None; hist = []
    for f in range(n):
        hist.append(v); t = hist[max(0, f - lag)]; k = '-' if R.random() < sleepy else 'left' if t < b - 1 else 'right' if t > b + 1 else '-'
        if R.random() < .05 and k != '-': k += ' a'
        if k != held and f: T.append(f'{f} {k}' if k != '-' or R.random() < .5 else str(f)); held = k
        k = held or '-'; b = max(0, b - ('left' in k)); b += 'right' in k and b < 60
        rng ^= rng << 7 & 65535; rng ^= rng >> 9; rng ^= rng << 8 & 65535
        if rng % 23 == 0: way = -way
        if 0 <= v + way < 60: v += way
        else: way = -way
        if abs(v - b) >= 6: b = v
    return '\n'.join(T) + '\n'
S, DT = 'samples/games/surf.s', 'samples/games/dot.s'
w('check_inputs/s2/good.txt', '# a good player\n' + surf(1500, 2, 5)); w('check_inputs/s2/walk.txt', '# all six, and several at once\n0 right down\n20 left   # back\n31 up right a b\n55 -\n60 down left right\n90\n')
w('check_inputs/s2/keys.s', 'l: ldb r0, [r6+0xEF00]\n add r1, r0\n muli r1, 3\n xori r0, 0x55\n stb r0, [r6+0xEF00]\n wait\n jmp l\n'); w('check_inputs/s2/wrong.txt', '0 left\n5 right\n5 jump\n'); w('check_inputs/s2/back.txt', '0 left\n9 right\n\n7 up\n')
for g, t, n in ((S, 'check_inputs/s2/good.txt', 1500), (DT, 'check_inputs/s2/walk.txt', 120), ('check_inputs/s2/keys.s', 'check_inputs/s2/walk.txt', 100)): state(g, n, f'truth/s2/{os.path.basename(g)[:-2]}.txt', '--keys', p(t))
ref('pack', p(S), '--title', 'SURF (Durban)', '--out', p('check_inputs/s2/surf.cart')); ref('pack', p('check_inputs/s1/letters.s'), '--title', 'Ünï', '--out', TMP + '/l.cart')
for n, f in (('surf', p('check_inputs/s2/surf.cart')), ('letters', TMP + '/l.cart')): w(f'truth/s2/{n}.hex', open(f, 'rb').read().hex() + '\n')
b = bytearray(open(p('check_inputs/s2/surf.cart'), 'rb').read()); b[60] ^= 4; open(p('check_inputs/s2/bent.cart'), 'wb').write(b)

# s3: the clock
w('check_inputs/s3/edge.s', '\n'.join(['; one frame that uses exactly 8000 with its wait, one that the instruction before uses up, one over it by a fill'] + ['set r1, 2665', 'a: subi r1, 1', 'jne r1, r6, a'] + ['nop'] * 4 + ['wait'] + ['set r1, 1998', 'b: subi r1, 1', 'jne r1, r6, b', 'addi r2, 1', 'push r2', 'nop', 'wait', 'addi r2, 1', 'set r3, 0x4000', 'c: fill r3, r2, 4000', 'fill r3, r2, 1', 'addi r4, 1', 'set r5, 20', 'jne r4, r5, c', 'wait', 'fill r3, r2, 0x7FFF', 'fill r3, r2, 0x7fff', 'fill r3, r2, 0x4001', 'wait', 'halt']) + '\n')
w('check_inputs/s3/flood.s', '; fills that cost several frames, and keys that go by meanwhile\nset r0, 0x3000\nset r1, 1\nl: fill r0, r1, 0xFFFF\nldb r2, [r6+0xEF00]\nadd r3, r2\nmuli r3, 5\naddi r4, 1\nset r5, 30\nset r0, 0x1000\nfill r0, r4, 0xA000\nset r0, 0x3000\nset r1, 0\nfill r0, r1, 0x8000\njne r4, r5, m\nhalt\nm: rnd r1\njmp l\n')
w('check_inputs/s3/flood.s', '; fills that cost several frames, and keys that go by meanwhile\n        set r0, 0x3000\nl:      set r5, 12\ni:      fill r0, r4, 0x9000\n        subi r5, 1\n        jne r5, r6, i\n        ldb r2, [r6+0xEF00]\n        add r3, r2\n        muli r3, 5\n        addi r4, 1\n        set r5, 30\n        jne r4, r5, l\n        halt\n'); w('check_inputs/s3/many.txt', ''.join(f'{k * 3} {R.choice(["left", "right a", "up", "down b", "-", "a b", "up left"])}\n' for k in range(80)))
for k in (4, 5): w(f'check_inputs/s3/heavy{k}.s', noise(180, k, loops=150))
for f, n, *t in (('edge', 60), ('flood', 400, '--keys', p('check_inputs/s3/many.txt')), ('heavy4', 10000), ('heavy5', 17)): state(f'check_inputs/s3/{f}.s', n, f'truth/s3/{f}.txt', '--stats', *t)
state(S, 1500, 'truth/s3/surf.txt', '--stats', '--keys', p('check_inputs/s2/good.txt')); w('truth/s3/profile.txt', ref('profile', p(S), '--frames', 900, '--keys', p('check_inputs/s2/good.txt'))); w('truth/s3/profile_start.txt', ref('profile', p('check_inputs/s3/heavy5.s'), '--frames', 30))

# s4-s6: scripts for the debugger
def dbg(g, sc, t, *a, s=10, text=None):
    if text: w(sc, text)
    w(t, ref('debug', p(g), '--script', p(sc), *a, s=s))
K = ('--keys', p('check_inputs/s2/good.txt'))
dbg(S, 'check_inputs/s4/surf.dbg', 'truth/s4/surf.txt', *K, text='; looking at the score\nwhere\nstep 3\nregs\nbreak judge\nrun\nrun\nregs\nstep 1\nmem 0x0400 22\nclear judge\nframe 2\nbreak fall\nrun\nwhere\nfram 2\nstep\nmem lives 2\nbreak 0x0118\nrun\nrun\nclear 0x0118\nbreak nosuch\nrun\nframe 10\nrun\nwhere\nstep 5\nregs\n')
dbg('check_inputs/s1/letters.s', 'check_inputs/s4/letters.dbg', 'truth/s4/letters.txt', text='where\nstep 1\nstep 1\nstep 1\nstep 1\nstep 1\nstep 2\nmem text 33\nmem 0xFFF8 20\nstep 1\nstep 1\nstep 100\nwhere\n')
w('check_inputs/s4/table.s', '; every instruction once, only to be read\nt: ' + '\n'.join(['nop', 'set r0, 5', 'mov sp, r0', 'mov r1, sp', 'rnd r2', 'add r0, r1', 'sub r1, r2', 'and r1, r1', 'or r3, r4', 'xor r5, r5', 'shl r0, r2', 'shr r0, r2', 'mul r0, r1', 'ori r1, 1', 'div r0, r1', 'mod r0, r1', 'addi r0, -1', 'subi r0, 1', 'andi r0, 255', 'xori r0, 9', 'shli r0, 3', 'shri r0, 1', 'muli r0, 3', 'divi r0, 2', 'modi r0, 10', 'ldb r0, [r1]', 'ldw r0, [r1+6]', 'stb r0, [r6+0x3000]', 'stw r0, [sp-2]', 'jmp u', 'u: jeq r0, r1, t', 'jne r0, r0, t', 'jlt r0, r0, t', 'push r1', 'pop r2', 'call v', 'v: pop r0', 'fill r6, r6, 0', '.byte 0x0B, 0x12, 3, 4', '.byte 0x61, 0x12, 3, 0', 'wait', 'jge r0, r0, z', 'z: divi r0, 0']) + '\n')
dbg('check_inputs/s4/table.s', 'check_inputs/s4/table.dbg', 'truth/s4/table.txt', text='where\n' + 'step 1\n' * 46)
dbg('check_inputs/s3/heavy5.s', 'check_inputs/s4/heavy.dbg', 'truth/s4/heavy.txt', text='frame 3\nframe 1\nbreak again\nrun\nrun\nframe 40\nstep 7\nrun\nregs\nclear again\nrun\nregs\n')
w('check_inputs/s4/set.dbg', 'frame 4\nset r0 12\nset [0x0412] 9\nset sp 0xD000\nregs\nmem lives 2\nset pc loop\nwhere\nframe 1\nmem lives 2\n'); dbg(S, 'check_inputs/s4/set.dbg', 'truth/s4/set.txt', s=5); dbg(S, 'check_inputs/s4/set.dbg', 'truth/s6/set.txt')
w('check_inputs/s5/long.s', '; runs for a long time, writes here and there, and looks at the keys\n        set r0, 1\nl:      rnd r1\n        mov r2, r1\n        andi r2, 0x3FFF\n        stb r1, [r2+0x4000]\n        ldw r3, [r2+0x4001]\n        add r4, r3\n        xor r4, r1\n        ldb r5, [r6+0xEF00]\n        add r4, r5\n        addi r0, 1\n        jne r0, r6, l\n        addi r6, 1\n        stw r6, [r2+0x3000]\n        ori r2, 0x8000\n        fill r2, r0, 3000\n        subi r6, 1\nrare:   jmp l\n')
LK = ('--keys', p('check_inputs/s3/many.txt'))
dbg(S, 'check_inputs/s5/surf.dbg', 'truth/s5/surf.txt', *K, text='back 1\nback frame\nstep 200\nregs\nback 1\nback 1\nregs\nstep 2\nregs\nback frame\nback frame\nframe 60\nstep 11\nmem 0xE640 64\nback frame\nback frame\nback 777\nmem 0x0400 20\nmem 0xEF00 1\ngoto 5000\nregs\nbreak judge\nback run\nback run\nregs\nstep 3\nback run\nrun\nrun\nback run\nclear judge\nback run\ngoto 40000\nregs\nmem 0xE000 3072\ngoto 40001\ngoto 39999\nback 100000\nrun\nback 1\nback frame\nregs\n')
dbg('check_inputs/s5/long.s', 'check_inputs/s5/long.dbg', 'truth/s5/long.txt', *LK, text='goto 20000000\nregs\nback 1\nregs\nback 3000000\nregs\nmem 0x4000 64\ngoto 12345678\nregs\nback frame\nback frame\nregs\nstep 1000000\nregs\ngoto 7\nregs\ngoto 19999999\nmem 0x7000 32\nregs\n')
dbg('check_inputs/s5/long.s', 'check_inputs/s5/rare.dbg', 'truth/s5/rare.txt', text='goto 6000000\nbreak rare\nback run\nback run\nregs\nrun\nback run\nback run\n')
dbg(S, 'check_inputs/s5/who.dbg', 'truth/s5/who.txt', *K, text='frame 200\nwho 0x0410\nregs\nwho 0x0410\ngoto 30000\nwho 0xE640\nwho 0xE000\nwho 0xDFFE\nwho 0x5000\nwho 0x0411\nwho 0xEF00\n')
w('check_inputs/s6/poked.txt', '0 right\n5 poke 0x0412 9\n30 poke 1040 250\n30 left\n30 poke 0x0411 1\n31 poke 0xEF00 8\n44 -\n60 poke 0x0400 0\n'); state(S, 100, 'truth/s6/poked.txt', '--keys', p('check_inputs/s6/poked.txt'))
dbg(S, 'check_inputs/s6/poked.dbg', 'truth/s6/poked_dbg.txt', '--keys', p('check_inputs/s6/poked.txt'), text='frame 31\nmem 0x0410 4\nback 1\nmem 0x0410 4\nstep 1\nmem 0x0410 4\nframe 40\nback frame\nmem 0x0400 1\ngoto 900\nregs\nwho 0x0411\n')

# s7, s8: Pip
P = {}
P['order'] = '''# what comes first
var log[40]
var n
const A = 3
const B = A * 7 + (2 << 4 | 1)   # 54
var first = B - 60
var r1
var r2

fn note(v)
  log[n] = v
  n = n + 1
  return v
end

fn twice(a, b)
  return a * 100 + b
end

fn n2()
end

fn main()
  r1 = note(1) + note(2) * note(3) - twice(note(4), note(5))
  log[note(20)] = note(6)
  if note(0) && note(7) || note(8)
    note(9)
  end
  r2 = !note(5) + ~0 + -note(1) + (note(0) || 0)
  r2 = r2 * 2 + (3 > 2) + (65535 > 1) * 2 + (1 == 1 != 0) * 4
  r1 = r1 ^ 0xFF00 & 0x0FF0 | 5 + 3 << 2 & 60 - 8
  note(1 << 15 >> 15 << 16)
  note(n2())
  note(twice(twice(1, 2), twice(3, twice(4, 5))) % 1000 / 7)
end
'''
P['scope'] = '''var x = 1
var seen[12]
var i

fn rec(n, x)
  if n == 0
    return x
  end
  var y = x + n
  if n % 2
    var x = y * 2
    y = rec(n - 1, x)
    seen[n] = x
  else
    var x
    seen[n + 5] = x + 7
    x = n
    y = y + rec(n - 1, y)
  end
  return y + x
end

fn back()
  return
  x = 99
end

fn main()
  var total = rec(5, 3)
  while i < 9
    i = i + 1
    var k = i * i
    if k % 3 == 0
      continue
    else if k > 40
      break
    else
      total = total + k
    end
    while 1
      k = k / 2
      if !k
        break
      end
      x = x + k
    end
  end
  seen[0] = total
  back()
  while 0
  end
end
'''
P['pads'] = '''# keys, dots, peek and poke
var x = 30
var y = 20
var presses
var old
var sum

fn main()
  clear(2)
  while frame() < 150
    var k = key()
    if k & 8 && x < 80
      x = x + 1
    end
    if k & 4
      x = x - 1
    end
    if k & 2
      y = y + 1
    end
    if k & 1
      y = y - 1
    end
    if k != old
      presses = presses + 1
    end
    old = k
    dot(x, y, 9)
    dot(x + 1, y + 47, 300)
    wait()
  end
  poke(0x9000, 0x1FF)
  sum = peek(0x9000) + peek(0xE000)
  var j = 0
  while j < 3072
    sum = sum + peek(0xE000 + j)
    j = j + 1
  end
  halt()
  sum = 0
end
'''
P['fault'] = 'var a = 10\nvar b\n\nfn half(v)\n  var h = v / 2\n  return 60 / h\nend\n\nfn main()\n  while a\n    a = a - 3\n    b = b +\\\n    half(a)\n  end\nend\n'.replace('+\\\n    ', '+ ')
def keys(f):
    K = {'up': 1, 'down': 2, 'left': 4, 'right': 8, 'a': 16, 'b': 32}; T = [(int(x[0]), sum(K.get(y, 0) for y in x[1:])) for x in (l.split('#')[0].split() for l in open(p(f))) if x]; return lambda fr: next((k for a, k in reversed(T) if a <= fr), 0)
def pip(n, src, t, kf=None, plain=False):
    a = ['--keys', p(kf)] if kf else []; m = W(open(p(src)).read(), keys=keys(kf) if kf else lambda f: 0).go(); ok = (3,) if m.end.startswith('fault') else (0,); o, sc = screen(p(src), '--vars', *a, ok=ok); assert o == m.vars(), (n, o, m.vars()); w(t, o + sc); return m
def walked(src, sc, t, stops, kf=None):
    """stops: list of line numbers for `break`, or a number of `next`; the truth is written by pipwalk, not by the console"""
    m = W(open(p(src)).read(), 40000, keys(kf) if kf else lambda f: 0).go(); N = os.path.basename(src); o = []; i = -1; S_ = []; line = lambda i: f'{N}:{m.out[i][0]}: {m.out[i][1]}' if i < len(m.out) else m.end; br = set()
    for c in stops:
        if c == 'vars' and i >= len(m.out): continue
        S_.append(c); o.append('> ' + c)
        if c == 'next': i = min(i + 1, len(m.out)); o.append(line(i))
        elif c.startswith('break'):
            n = int(c.split()[1])
            if any(x[0] == n for x in ALL(src)): br.add(n)
            else: o.append('?')
        elif c.startswith('clear'): br.discard(int(c.split()[1]))
        elif c == 'run':
            i += 1
            while i < len(m.out) and m.out[i][0] not in br: i += 1
            o.append(line(min(i, len(m.out))))
        elif c == 'line': o.append(line(i))
        elif c == 'vars': o += [n + ''.join(f' {v}' for v in (x if isinstance(x, list) else [x])) for n, x in m.out[i][2]]
    w(sc, '\n'.join(S_) + '\n'); w(t, '\n'.join(o) + '\n'); g = ref('debug', p(src), '--script', p(sc), *(['--keys', p(kf)] if kf else [])); assert g == '\n'.join(o) + '\n', (src, [x for x in zip(g.split('\n'), o) if x[0] != x[1]][:3])
def ALL(src): return [(i + 1,) for i, l in enumerate(open(p(src)).read().split('\n')) if (l[:1] in ' ' and l.split('#')[0].split()[:1] not in ([], ['end'], ['fn']) and l.split('#')[0].split() != ['else'])]
for n, t in P.items(): w(f'check_inputs/s7/{n}.pip', t)
for n in P: pip(n, f'check_inputs/s7/{n}.pip', f'truth/s7/{n}.txt', 'check_inputs/s2/walk.txt' if n == 'pads' else None)
pip('bounce', 'samples/games/bounce.pip', 'truth/s7/bounce.txt')
walked('check_inputs/s7/scope.pip', 'check_inputs/s7/scope.dbg', 'truth/s7/scope_dbg.txt', ['next', 'vars'] * 34 + ['break 41', 'break 37', 'break 9', 'run', 'vars', 'run', 'vars', 'line', 'clear 41', 'run', 'vars', 'next', 'next', 'run', 'next', 'next', 'vars', 'run', 'run', 'run', 'next'])
walked('check_inputs/s7/order.pip', 'check_inputs/s7/order.dbg', 'truth/s7/order_dbg.txt', ['break 12', 'run', 'vars', 'run', 'vars', 'clear 12', 'break 28', 'run', 'vars', 'next', 'next', 'next', 'next', 'vars'] + ['next'] * 60)
walked('check_inputs/s7/fault.pip', 'check_inputs/s7/fault.dbg', 'truth/s7/fault_dbg.txt', ['break 5', 'run', 'vars', 'run', 'run', 'vars', 'next', 'vars', 'next', 'next', 'next', 'next', 'next', 'next', 'line'])
walked('check_inputs/s7/pads.pip', 'check_inputs/s7/pads.dbg', 'truth/s7/pads_dbg.txt', ['break 27', 'run', 'vars', 'run', 'run', 'vars', 'next', 'next', 'vars'], 'check_inputs/s2/walk.txt')
M = [('const A = 1', 0), ('const A = 2', 1), ('var v = A + w', 1), ('var list[3]', 0), ('x = 5', 1), ('', 0), ('fn f(a, b)', 0), ('  var a = 1', 1), ('  if a >', 1), ('    b = 1', 0), ('  end', 0), ('  A = 5', 1), ('  list = 3', 1), ('  v[2] = 1', 1), ('  f(1)', 1), ('  g(1, 2)', 1), ('  break', 1), ('  return f(a, b)', 0), ('end', 0), ('end', 1), ('', 0), ('fn main()', 0), ('  var q = nobody + 1', 1), ('  q = q + 1', 0), ('  while q < 70000', 1), ('    if q', 0), ('      var z = 3 $ 4', 1), ('      z = z + 1', 0), ('    end', 0), ('    z = 1', 1), ('    continue', 0), ('  end', 0), ('  dot(1, 2)', 1), ('  q = (1 + 2', 1), ('  q = 3 4', 1), ('  f = 1', 1), ('  while q', 1), ('    wait()', 0), ('end', 0), ('# the end of main is missing', 0)]
M[21] = ('fn main()', 0); M[36] = ('  while q', 0); w('check_inputs/s7/mistakes.pip', '\n'.join(a for a, _ in M) + '\n'); w('check_inputs/s7/nomain.pip', 'var a\nfn mian()\n  a = 1\nend\n')
def lines_of(f): r = subprocess.run([sys.executable, '-I', H + '/refcli.py', 'run', p(f), '--frames', '1'], capture_output=True, text=True, env={**os.environ, 'REF_S': '10', 'REF_BUG': ''}); assert r.returncode == 2; return re.findall(r'(?m)\.pip:(\d+):', r.stderr)
want = [str(i + 1) for i, (_, b) in enumerate(M) if b] + ['22']; want.sort(key=int); assert lines_of('check_inputs/s7/mistakes.pip') == want, (lines_of('check_inputs/s7/mistakes.pip'), want); w('truth/s7/mistakes.txt', ' '.join(want) + '\n'); assert lines_of('check_inputs/s7/nomain.pip') == ['1']; w('truth/s7/nomain.txt', '1\n')
for n in ('stars', 'sieve', 'fib', 'life', 'sort'): pip(n, f'samples/docs/fast/{n}.pip', f'truth/s8/{n}.txt')
w('check_inputs/s8/queens.pip', '# other code than hers: eight queens\nvar row[8]\nvar found\nvar tries\n\nfn free(c, r)\n  var k = 0\n  while k < c\n    tries = tries + 1\n    if row[k] == r || row[k] + c - k == r || row[k] == r + c - k\n      return 0\n    end\n    k = k + 1\n  end\n  return 1\nend\n\nfn put(c)\n  if c == 6\n    found = found + 1\n    return 0\n  end\n  var r = 0\n  while r < 6\n    if free(c, r)\n      row[c] = r\n      put(c + 1)\n    end\n    r = r + 1\n  end\nend\n\nfn main()\n  put(0)\nend\n')
pip('queens', 'check_inputs/s8/queens.pip', 'truth/s8/queens.txt')
walked('samples/docs/fast/sieve.pip', 'check_inputs/s8/sieve.dbg', 'truth/s8/sieve_dbg.txt', ['next', 'vars'] * 14 + ['break 17', 'break 16', 'run', 'run', 'vars', 'run', 'vars', 'clear 16', 'break 21', 'run', 'run', 'vars', 'next', 'next', 'next', 'vars'])
walked('samples/docs/fast/life.pip', 'check_inputs/s8/life.dbg', 'truth/s8/life_dbg.txt', ['break 8', 'break 29', 'run', 'vars', 'run', 'vars', 'run', 'run', 'run', 'run', 'run', 'run', 'run', 'next', 'next', 'vars', 'clear 8', 'run', 'next', 'next', 'vars'])
w('truth/s8/lines_sort.txt', ' '.join(str(x[0]) for x in ALL('samples/docs/fast/sort.pip')) + '\n')

# s9: the old ones as before, and the new console
G = {'odd': '; an old game that does things that were never meant\n        set r0, 0x9000\n        set r1, 0x0100\n        set r3, 300\nl:      .byte 0x61, 0x01, 64, 0       ; copy on the new one\n        .byte 0x45, 0x63, 0x00, 0x01  ; jls on the new one\n        rnd r2\n        mul r2, r3\n        stb r2, [r0+0x5000]\n        fill r0, r2, 900\n        addi r0, 1\n        ldw r5, [r0-1]\n        add r4, r5\n        subi r3, 1\n        jne r3, r6, l\n        push r4\n        .byte 0x99, 1, 2, 3\n        wait\n        stb r4, [r6+0xD010]\n        divi r4, 0\n        halt\n'}
w('check_inputs/s9/odd.s', G['odd'])
def pack(src, t, o, title): ref('pack', p(src), '--title', title, '--out', p(o)); state(o, 5000, t, '--stats', ok=(0, 3))
pack('check_inputs/s9/odd.s', 'truth/s9/odd.txt', 'check_inputs/s9/odd.cart', 'ODD 1'); pack('check_inputs/s3/heavy5.s', 'truth/s9/heavy.txt', 'check_inputs/s9/heavy.cart', 'heavy')
pack('check_inputs/s3/edge.s', 'truth/s9/edge.txt', 'check_inputs/s9/edge.cart', 'edge'); state('check_inputs/s2/surf.cart', 1500, 'truth/s9/surf.txt', '--stats', *K)
w('truth/s9/habits.txt', ref('habits', p('check_inputs/s9/odd.cart'), '--frames', 5000))
for k in (6, 7): w(f'check_inputs/s9/new{k}.s', noise(220, k, v=2, loops=40)); state(f'check_inputs/s9/new{k}.s', 3000, f'truth/s9/new{k}.txt', '--stats')
w('check_inputs/s9/screen2.s', '''; the large screen: a slope, copied down, and numbers with a sign
        .console 2
        set r0, 0xD000
        set r1, 95
a:      mov r2, r1
        divi r2, 6
        mov r3, r0
        add r3, r1
        stb r2, [r3]
        subi r1, 1
        set r4, -1
        jls r4, r1, a
        set r1, 63
b:      mov r3, r0
        addi r3, 97
        copy r3, r0, 95
        addi r0, 96
        subi r1, 1
        jne r1, r6, b
        set r3, 0xD000
        set r4, 0xD001
        copy r4, r3, 300        ; over itself
        set r5, 0x8000
        divi r5, 0
        set r0, 77
        mod r0, r6
        push r5
        wait
        halt
'''); state('check_inputs/s9/screen2.s', 50, 'truth/s9/screen2.txt', '--stats'); ref('pack', p('check_inputs/s9/screen2.s'), '--title', 'two', '--out', TMP + '/t.cart'); w('truth/s9/pack2.hex', open(TMP + '/t.cart', 'rb').read().hex() + '\n')
w('check_inputs/s9/words.s', ' nop\n jls r0, r1, 5\n copy r0, r1, 5\n halt\n'); w('truth/s9/words.txt', '2 3\n')
b = bytearray(open(p('check_inputs/s9/odd.cart'), 'rb').read()); b[4] = 3; open(p('check_inputs/s9/three.cart'), 'wb').write(b)

# s10: the contest
D = 'check_inputs/s10/contest/'
w(D + 'contest.txt', '# two games this year\nsurf.cart score 0x0410\ndrops.cart score 768   # decimal is all right too\nlost.cart score 0x0300\n'); shutil.copy(p('check_inputs/s2/surf.cart'), p(D + 'surf.cart'))
w('check_inputs/s10/drops.s', '; catch the drops: the score is at 0x0300, the cup moves with left and right. Up makes it fault.\n        set r0, 30\nnew:    rnd r1\n        andi r1, 63\n        set r2, 0\nl:      ldb r3, [r6+0xEF00]\n        mov r4, r3\n        andi r4, 4\n        shri r4, 2\n        sub r0, r4\n        mov r4, r3\n        andi r4, 8\n        shri r4, 3\n        add r0, r4\n        andi r0, 63\n        andi r3, 1\n        jeq r3, r6, ok\n        div r3, r6\nok:     wait\n        addi r2, 1\n        set r4, 47\n        jne r2, r4, l\n        mov r4, r1\n        sub r4, r0\n        addi r4, 4\n        set r5, 9\n        jge r4, r5, new\n        ldw r4, [r6+0x0300]\n        addi r4, 1\n        stw r4, [r6+0x0300]\n        jmp new\n'); ref('pack', p('check_inputs/s10/drops.s'), '--title', 'DROPS', '--out', p(D + 'drops.cart'))
def rec(n, pl, cart, frames, tape, claim=None, head=None):
    f = TMP + '/t'; open(f, 'w').write(tape); o = {'surf.cart': 0x410, 'drops.cart': 0x300}.get(cart, 0x410)
    if claim is None: q = TMP + '/s'; open(q, 'w').write(f'frame {frames}\nmem {o} 2\n'); x = ref('debug', p(D + cart), '--keys', f, '--script', q).split('\n')[-2].split(); claim = int(x[1], 16) + 256 * int(x[2], 16)
    w(D + n + '.rec', head if head is not None else f'player {pl}\ncart {cart}\nclaim {claim}\nframes {frames}\ntape\n{tape}'); return claim
def drops(n, good, seed):
    R = random.Random(seed); rng = 1; x = 30; T = ['0']; held = '-'
    for d in range(n // 47):
        rng ^= rng << 7 & 65535; rng ^= rng >> 9; rng ^= rng << 8 & 65535; t = rng & 63; t = t if R.random() < good else R.randrange(64); f = d * 47
        for k in range(47):
            q = 'left' if t < x else 'right' if t > x else '-'
            if q != held and f + k: T.append(f'{f + k} {q}'); held = q
            x += (held == 'right') - (held == 'left')
    return '\n'.join(T) + '\n'
a = rec('01', 'Ayanda M.', 'surf.cart', 1800, surf(1800, 2, 1)); rec('02', 'Ayanda M.', 'surf.cart', 1800, surf(1800, 5, 2, .3)); c = rec('03', 'Sipho', 'surf.cart', 1800, surf(1800, 7, 3, .4)); rec('04', 'Sipho', 'surf.cart', 1800, surf(1800, 7, 3, .4), c + 1000)
rec('05', 'Thandeka', 'surf.cart', 1800, surf(1800, 7, 3, .4)); rec('06', 'Musa', 'surf.cart', 1800, '0 left\n'); rec('07', 'Musa', 'surf.cart', 1800, '0 left\n400 poke 0x0410 200\n' + '500\n', 999); rec('08', 'Lindiwe', 'drops.cart', 3000, drops(3000, .8, 4)); rec('09', 'Musa', 'drops.cart', 3000, drops(3000, .5, 5)); rec('10', 'Bongani', 'drops.cart', 3000, drops(1000, .9, 6) + '1200 up\n', 21)
rec('11', 'Bongani', 'lost.cart', 100, '0\n', 5); rec('12', '', '', 0, '', 0, head='cart surf.cart\nclaim 8\nframes 60\ntape\n0\n'); rec('13', 'Nomsa', 'surf.cart', 1800, '0 left\n50 jump\n', 40); rec('14', 'Nomsa', 'surf.cart', 36001, '0\n', 40); rec('15', 'Nomsa', 'surf.cart', 36000, '0\n'); rec('16', 'Nomsa', 'drops.cart', 4700, drops(4700, .8, 4)); rec('17', 'Zama', '', 0, '', 0, head='# on my phone\nframes 500\nclaim 7\nplayer Zama\ncart surf.cart\n'); rec('18', 'Lindiwe', 'drops.cart', 200, '0 poke 0 0\n5 up\n', 1)
w('truth/s10/list.txt', ref('contest', p(D))); w('truth/s10/table.txt', ref('contest', p(D), '--table'))
shutil.rmtree(TMP)
