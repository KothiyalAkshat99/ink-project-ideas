"""Regenerates generated samples, check inputs, stroke lists and truth of plotfern.  python3 -I gen/make.py   (standard library)"""
import os, sys, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fernmodel as M, refcli as R
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def p(x): q = os.path.join(A, x); os.makedirs(os.path.dirname(q), exist_ok=True); return q
def w(x, s): open(p(x), 'w', encoding='utf-8').write(s)
def L(st): return ''.join(f'{q["pen"]} ' + ' '.join(f'{x / 1000:.4f},{y / 1000:.4f}' for x, y in q['pts']) + '\n' for q in st)
def lst(name, f, **k): sk = M.Sketch(p(f)); st = R.build(sk, **k); w('check_inputs/lists/' + name, L(st)); return sk, st
# ---- s1
w('check_inputs/s1/nested.fern', '''paper 180, 90
let s = 3   # outside all blocks
shape cross(a) { line -a, 0, a, 0
  line 0, -a, 0, a }
repeat 4 as i {
  at 20 + i * 40, 30 {
    turn 30 * i { size 1 + i / 2 {
      close 0,0, 8,0, 8,5
      at 0, 12 { turn -15 { cross(s) } }
    } }
  }
}
repeat 7 as k { if k % 3 == 0 { line k * 10, 80, k * 10 + 6, 84 } else { ring 10 * k, 80, 2.5, 3 + k } }
at 150, 70 { path 0,0,
  min(4, 9), -sqrt(9),
  max(2, 10), abs(-3) + floor(2.9) }
''')
w('check_inputs/s1/leaf.fern', '''paper 100, 100
shape branch(l) { line 0,0, 0,-l
  if l > 6 { at 0, -l { turn -28 { branch(l * 0.7) }
    turn 33 { branch(l * 0.62) } } } }
at 50, 95 { branch(28) }
''')
w('check_inputs/s1/plain.fern', 'paper 120, 60\nlet a = 5\nrepeat 3 {\n  at a, a { line 0,0, 10,0\n    turn 90 { line 0,0, 10,0 } }\n}\nrepeat 6 as i { at 20 + i * 15, 30 { turn i * 60 { path 0,0, 4,1, 8,-1 } } }\nclose 100,10, 110,10, 110,50, 100,50\n')
w('check_inputs/s1/round.fern', 'circle 60, 40, 33\n'); w('check_inputs/s1/round-big.fern', 'paper 900, 900\nat 450, 450 { size 12 { circle 0, 0, 35 } }\n')
for n, t in {'name': 'line 1,1, 2,2\nlyne 3,3, 4,4\n', 'number': 'paper 100, 100\n\nrepeat 3 as i {\n  line i, 2, , 4\n}\n', 'unclosed': 'line 1,1, 5,5\nrepeat 4 {\n  line 0,0, 1,1\n', 'variable': 'let a = 3\nline a, a, b, 4\n'}.items(): w(f'check_inputs/s1/bad/{n}.fern', t)
lst('milpa.txt', 'samples/sketches/01-first/milpa.fern'); lst('greca.txt', 'samples/sketches/01-first/greca.fern')
for n in ('nested', 'leaf', 'plain'): lst(f's1_{n}.txt', f'check_inputs/s1/{n}.fern')
# ---- s2
w('check_inputs/s2/chance.fern', 'paper 50, 50\nseed 3\nrepeat 400 { line rand(1, 49), rand(1, 49), rand(1, 49), rand(1, 49) }\n')
w('check_inputs/s2/fern.fern', open(p('samples/sketches/02-grown/helecho.fern'), encoding='utf-8').read().replace('rand(2, 9)', '5').replace('+ rand(-6, 6)', ''))
w('check_inputs/s2/endless.fern', 'shape again(x) { line 0,0, x,1\n  again(x + 1) }\nline 1,1, 2,2\nagain(1)\n')
w('check_inputs/s2/fit.fern', 'paper 148, 210\nfit 10\nshape b(l, d) { line 0,0, l,0\n  if d > 0 { at l, 0 { turn 20 { b(l * 0.8, d - 1) }\n    turn -35 { b(l * 0.6, d - 1) } } } }\nat 300, -40 { turn -90 { b(70, 6) } }\n')
lst('s2_fern.txt', 'check_inputs/s2/fern.fern'); M.AS_OF = 4; lst('s2_fit.txt', 'check_inputs/s2/fit.fern')
# ---- s3
sk, st = lst('s3_agaves_sheet.txt', 'samples/sketches/02-grown/agaves.fern'); w('check_inputs/lists/s3_agaves_cut.txt', L(M.clip(st, sk.paper)))
w('check_inputs/s3/inside.fern', 'paper 200, 100\npen 2\nline 5,5, 195,5\nring 100, 50, 40, 400\npen 1\nclose 10,20, 30,20, 30,40.0375, 10,40.0375\nrepeat 3 as i { pen 3\n  line 50, 60 + i, 70, 60 + i }\npath 150,90, 160,80, 170,90\n')
lst('s3_inside.txt', 'check_inputs/s3/inside.fern')
w('check_inputs/s3/over.fern', 'paper 100, 60\npath -10,30, 20,-15, 50,30, 80,75, 110,30\nline -5,-5, -1,70\nline 0,0, 100,0\nclose 90,50, 130,50, 130,58, 90,58\n')
sk, st = lst('s3_over_sheet.txt', 'check_inputs/s3/over.fern'); w('check_inputs/lists/s3_over.txt', L(M.clip(st, sk.paper)))
# ---- s4 large drawings
H = lambda a, b: f'((i * i * {a} + i * {b}) % 10007) / 10007'
w('samples/sketches/04-field/lluvia.fern', f'# rain over the valley, 20000 short strokes. no rand, so that everybody gets the same\npaper 420, 297\nrepeat 20000 as i {{\n  at 12 + 396 * {H(31, 17)}, 12 + 273 * {H(53, 101)} {{\n    turn 70 + (i * 13) % 35 {{ line 0,0, 1 + (i % 7) * 0.3, 0 }}\n  }}\n}}\n')
w('samples/sketches/04-field/surcos.fern', '# furrows, drawn the way I think of them: always from the left\npaper 420, 297\nrepeat 900 as i {\n  pen 1 + floor(i / 450) * 2\n  let y = 15 + (i % 450) * 0.6\n  let a = 20 + 8 * sin(i * 7)\n  line a, y, 180 + 12 * cos(i * 3), y\n  line 200 + 9 * sin(i * 5), y, 400 - a / 2, y\n}\n')
w('check_inputs/s4/grid.fern', f'paper 300, 300\nrepeat 9000 as i {{\n  at 10 + 280 * {H(7, 3)}, 10 + 280 * {H(11, 5)} {{ turn (i * 77) % 360 {{ path 0,0, 1,0.5, 2,0 }} }}\n}}\n')
tab = []
for n, f in (('lluvia', 'samples/sketches/04-field/lluvia.fern'), ('surcos', 'samples/sketches/04-field/surcos.fern'), ('grid', 'check_inputs/s4/grid.fern'), ('milpa', 'samples/sketches/01-first/milpa.fern')):
    sk, st = lst(f's4_{n}.txt', f); t0 = M.travel(st); M.LOOK[0] = 0; t = M.travel(M.plan(st)); tab.append(f'{n} strokes={len(st)} as_written={t0:.1f} planned={t:.2f} looked_per_stroke={M.LOOK[0] / len(st):.0f}')
w('truth/s4_reference.txt', '\n'.join(tab) + '\n')
# ---- s5
for n, b in (('left', 'repeat 9 as i { line 60 + i * 4, 143, 60 + i * 4 + 3, 143 - 14 - i * 2 }\n'), ('middle', 'at 100, 143 { turn -90 { repeat 5 as i { line 0, i * 3, 60 - i * 8, i * 4 } } }\n'), ('right', 'repeat 14 as i { ring 150 - i * 3, 120, 22 - i, 5 }\n')):
    w(f'samples/sketches/05-triptych/{n}.fern', f'# triptych, {n} sheet. the horizon must run through all three\npaper 148, 210\nfit 12\nline 20, 143, 168, 143\n{b}')
    M.AS_OF = 4; lst(f's5_{n}.txt', f'samples/sketches/05-triptych/{n}.fern')
M.AS_OF = 10
# ---- s6 solids
w('samples/sketches/06-blocks/pueblo.fern', '''# houses on a hill, from the back row to the front. 2 to 1, so every corner is a round number
paper 210, 148
shape cube(a, h) {
  solid 0,0, a,a/2, 0,a, -a,a/2                       # roof
  solid -a,a/2, 0,a, 0,a+h, -a,a/2+h                  # left wall
  solid 0,a, a,a/2, a,a/2+h, 0,a+h                    # right wall
}
repeat 7 as s {
  repeat s + 1 as k {
    at 105 + (2 * k - s) * 11, 20 + s * 5.5 + ((k * 5 + s * 3) % 4) * 3 { cube(11, 22 + ((k + s) % 3) * 6) }
  }
}
''')
w('check_inputs/s6/walls.fern', '''paper 120, 100
line 5,10, 115,10
line 5,20, 115,20
path 10,5, 10,95, 60,95, 60,50
line 0,50, 120,50
line 30,30, 30,60
pen 2
solid 20,20, 50,20, 50,50, 20,50
solid 50,20, 80,20, 80,50, 50,50
pen 1
line 35,35, 65,35
solid 60,30, 100,30, 100,80, 90,80, 90,45, 75,45, 75,80, 60,80
solid 60,30, 100,30, 100,80, 90,80, 90,45, 75,45, 75,80, 60,80
line 70,60, 95,60
solid 20.03,50, 49.97,50, 49.97,55, 20.03,55
''')
w('check_inputs/s6/crumbs.fern', 'paper 100, 60\nrepeat 20 as i { line 5 + i * 4, 5, 5 + i * 4, 55 }\nsolid 4.98,10, 45.01,10, 45.01,49.98, 4.98,49.98\nsolid 45.01,4.97, 90,4.97, 90,55.02, 45.01,55.02\nline 2,30, 98,30\nsolid 2.01,29, 97.98,29, 97.98,31, 2.01,31\n')
HS = lambda a, b: f'((i * i * {a} + i * {b}) % 1009) / 1009'
w('check_inputs/s6/pile.fern', f'paper 200, 200\nrepeat 160 as i {{\n  at 20 + 150 * {HS(13, 31)}, 20 + 150 * {HS(41, 7)} {{ turn (i * 47) % 360 {{\n    if i % 3 == 0 {{ path -18,0, 0,5, 18,0 }} else {{ if i % 3 == 1 {{ solid -8,-6, 9,-5, 7,8, 0,1, -7,7 }} else {{ ring 0,0, 6, 5\n line -20,1, 20,-2 }} }}\n  }} }}\n}}\n')
for n, f in (('pueblo', 'samples/sketches/06-blocks/pueblo.fern'), ('walls', 'check_inputs/s6/walls.fern'), ('crumbs', 'check_inputs/s6/crumbs.fern'), ('pile', 'check_inputs/s6/pile.fern')):
    M.CRUMB = 45; a = len(R.build(M.Sketch(p(f)))); M.CRUMB = 55; b = len(R.build(M.Sketch(p(f)))); M.CRUMB = 50; assert a == b, n     # no piece near the limit
    sk, st = lst(f's6_{n}.txt', f); w(f'check_inputs/lists/s6_{n}_once.txt', L([q for q in R.build(M.Sketch(p(f)), do_once=True)]))
# ---- s7 parts
w('check_inputs/s7/parts.fern', 'paper 100, 100\nline 0,99, 100,99\npart front pen 2 { solid 20,20, 60,20, 60,60, 20,60\n  pen 3\n  line 30,30, 50,50 }\nline 10,40, 90,40\npart back { repeat 5 as i { line 5, 10 + i * 10, 45.5, 10 + i * 10 } }\npart front { line 40,10, 40,70 }\n')
noche = open(p('samples/sketches/07-parts/noche.fern'), encoding='utf-8').read()
w('check_inputs/s7/noche-more.fern', noche.replace('repeat 130 {', 'repeat 131 {').replace('part hills', 'part moon pen 2 { circle 170 + rand(-9, 9), 28, 11 }\npart hills'))
for n, f in (('s7_parts', 'check_inputs/s7/parts.fern'),): lst(f'{n}.txt', f); lst(f'{n}_back.txt', f, only=['back', 'rest'])
sys.stdout = open(p('truth/s7_parts.txt'), 'w'); R.a[:] = ['parts', p('check_inputs/s7/parts.fern')]; R.main(); sys.stdout.close(); sys.stdout = sys.__stdout__
# ---- s8 a job
w('samples/sketches/08-night/espiral.fern', '# 1200 points in one line, and what stands around it\npaper 210, 148\nshape arm(n) { repeat n as i { line 60 + i * 2, 10 + i, 62 + i * 2, 12 + i } }\npen 2\nring 105, 74, 52, 600\nring 105, 74, 44, 600\npen 1\narm(30)\n')
w('check_inputs/s8/job.fern', 'paper 200, 120\npen 2\nline 10,10, 60,10\nline 10,15, 60,15\npen 1\nring 120, 60, 40, 120\npath 10,100, 20,90, 30,100, 40,90\nline 10,110, 190,110\npen 3\nclose 70,20, 90,20, 80,35\nline 5,5, 5,60\n')
lst('s8_job.txt', 'check_inputs/s8/job.fern'); lst('s8_espiral.txt', 'samples/sketches/08-night/espiral.fern')
# ---- s9 studio
w('check_inputs/s9/taller.fern', 'paper 160, 120\nseed 2\npart ground pen 1 { repeat 6 as i { line 5, 60 + i * 9, 155, 60 + i * 9 } }\npart house pen 2 { solid 40,40, 80,40, 80,90, 40,90\n  line 60,60, 60,90 }\npart cloud pen 1 { repeat 12 { let x = rand(90, 150)\n line x, rand(8, 30), x + rand(2, 8), 20 } }\npart tree pen 3 { solid 100,50, 116,90, 84,90 }\n')
w('check_inputs/s9/plain.fern', re.sub(r'repeat 12 \{ let x.*?\} \}', 'repeat 12 as i { line 90 + i * 5, 8 + i, 94 + i * 5, 20 } }', open(p('check_inputs/s9/taller.fern')).read(), flags=re.S))
w('check_inputs/s9/plain.txt', '''# only things that do not depend on chance
save 0.svg
move house 12 -3.5
turn tree 15 100 70     # in front of the house now
save 1.svg
pen house 3
copy tree second
move second -60 4
front house
save 2.svg
drop ground 2
drop ground 2
drop ground 9
list
save 3.svg
undo
undo
save 4.svg
undo
save 5.svg
redo
save 6.svg
delete second
redo
save 7.svg
undo
undo
undo
undo
undo
undo
undo
undo
save 8.svg
redo
redo
save 9.svg
move castle 1 1
frobnicate
''')
w('check_inputs/s9/grown.txt', '''drop cloud 3
drop cloud 5
move cloud -4 2
pen cloud 2
save a.svg
reseed cloud 8
list
save b.svg
drop cloud 1
save c.svg
undo
save d.svg
undo
list
save e.svg
redo
save f.svg
reseed cloud 9
save g.svg
reseed cloud 8
save h.svg
undo
undo
undo
undo
undo
undo
undo
save i.svg
undo
''')
w('check_inputs/s9/start.txt', 'save z.svg\n')
for sc in ('plain', 'grown'):
    s = 0; SK = p('check_inputs/s9/plain.fern' if sc == 'plain' else 'check_inputs/s9/taller.fern'); import io, contextlib, tempfile; t = tempfile.mkdtemp(); b = io.StringIO()
    R.a[:] = ['studio', SK, '--script', p(f'check_inputs/s9/{sc}.txt'), '--out-dir', t]
    with contextlib.redirect_stdout(b): R.main()
    w(f'truth/s9_{sc}_log.txt', re.sub(r'(?m)refused.*$', 'refused', b.getvalue()))
    if sc == 'plain':
        sys.path.insert(0, p('check_inputs/tools'))
        for n in '0 1 2 3 4 8 9'.split():
            rows = []; pen = 0
            for l in open(f'{t}/{n}.svg'):
                m = re.search(r'id="pen-(\d+)"', l); pen = m[1] if m else pen; m = re.search(r' d="M ([^"]*)"', l)
                if m: rows.append(f'{pen} ' + ' '.join(q.replace(' ', ',') for q in m[1].split(' L ')))
            w(f'check_inputs/lists/s9_{n}.txt', '\n'.join(rows) + '\n')
    import shutil; shutil.rmtree(t)
w('samples/docs/studio/noche-steps.txt', '# what I would do to noche tonight\nreseed stars 9\ndrop agaves 4\nmove hills 0 3\nsave one.svg\nundo\nfront stars\nsave two.svg\nundo\nundo\nsave three.svg\n')
# ---- s10
w('samples/sketches/10-edition/cempasuchil.fern', '# for the Day of the Dead fair. twelve of them, no two the same\npaper 148, 148\nseed 101\npart flowers pen 2 {\n  repeat 9 {\n    at rand(25, 123), rand(25, 110) {\n      let r = rand(6, 13)\n      let n = 9 + floor(rand(0, 6))\n      repeat 3 as k { repeat n as i { turn 360 / n * (i + k / 2) { solid r * (1 - k * 0.22), 0, r * (0.8 - k * 0.2), r * 0.16, r * (0.2 - k * 0.04), 0, r * (0.8 - k * 0.2), -r * 0.16 } } }\n    }\n  }\n}\npart frame pen 1 { close 8,8, 140,8, 140,128, 8,128 }\n')
