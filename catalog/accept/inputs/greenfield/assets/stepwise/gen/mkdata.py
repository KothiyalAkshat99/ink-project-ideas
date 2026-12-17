"""python3 mkdata.py OUTDIR : writes the programs, check_inputs/ and truth/ (not docs/, notes/, words/)."""
import sys, os, subprocess, tempfile, shutil, re, random
O = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'stepref.py'); TMP = tempfile.mkdtemp(); SHOW = '-v' in sys.argv
def wr(p, t): p = os.path.join(O, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='').write(t)
for f in os.listdir(os.path.join(HERE, '../samples/words')):
    if not os.path.exists(os.path.join(O, 'samples/words', f)): wr('samples/words/' + f, open(os.path.join(HERE, '../samples/words', f), encoding='utf-8').read())
def ref(*a, stage=10, rc=0):
    r = subprocess.run([sys.executable, '-I', REF, *a], capture_output=True, text=True, env=dict(os.environ, REF_STAGE=str(stage), REF_BUG=''), cwd=O); assert rc is None or r.returncode == rc, (a, r.returncode, r.stdout[-300:], r.stderr[-1500:]); return r
def truth(n, *a, stage=10, rc=0):
    r = ref(*a, stage=stage, rc=rc); wr('truth/' + n, r.stdout)
    if SHOW: print(f'== {n}: {" ".join(a)}\n' + r.stdout[:1500] + r.stderr)
def out(n, *a, stage=10): ref(*a, '--out', TMP + '/o', stage=stage); t = open(TMP + '/o', encoding='utf-8').read(); wr('truth/' + n, t); SHOW and print(f'== {n}\n{t}'); return t
L = 'samples/lessons/'; P = 'samples/pupils/'; C = 'check_inputs/'
# ---------- s1
wr(L + 'milk.step', '# three tins of milk\nset price to 12.50\nset total to 0\nrepeat 3 times\n  set total to total + price\nend\nsay "You pay", total, "cedis"\n')
wr(L + 'trotro.step', '# who sits in the trotro to Kpando?\nset seats to 15\nask "How many are waiting?" into waiting\nif waiting <= seats\n  say "Everybody gets in,", seats - waiting, "seats are free"\notherwise if waiting <= 2 * seats\n  say "The second one takes", waiting - seats\notherwise\n  say "Go by foot"\nend\n'); wr(L + 'trotro.txt', '22\n')
wr(L + 'basket.step', '# market day\nset basket to ["yam", "gari", "beans"]\nset prices to [18, 7.5, 12.25]\nadd "okro" to basket\nadd 4 to prices\nset i to 1\nset total to 0\nfor each thing in basket\n  say i, thing, prices[i]\n  set total to total + prices[i]\n  set i to i + 1\nend\nsay "All together", total, "for", length of basket, "things"\n')
wr(C + 's1/numbers.step', '''say 0.1 + 0.2, 1 / 3, 2 / 3, -2 / 3, 10 / 4
say 7 remainder 3, -7 remainder 3, 7 remainder -3
say 2 + 3 * 4 - 6 / 2, (2 + 3) * 4, -(2 + 3), - 2 * 3
say 0.000001 * 0.5, 0.000001 * 0.4, -0.000001 * 0.5, 1.5 * 1.5
say 999999999999999, 999999999999999.999999, 00012.500
say 100 - 99.99, 3.0, 12.50 * 2, 1 / 3 * 3
say 24 / 2 / 3, 24 / (2 / 3), 10 - 3 - 2, 17 remainder 5 * 2
set gari_1 to 4
set Gari_1 to 5
set größe to 1.75
say gari_1 + Gari_1, größe # two names
say "#", "no # note" # a note "with" quotes
''')
wr(C + 's1/truth.step', '''set a to 5
set b to "5"
say a is b, a is 5, a is 5.0, b is "5", a is not b
say yes is yes, yes is "yes", [1, "x"] is [1, "x"], [1] is [1, 1], [] is []
say not a is 5, not yes or yes, yes or no and no, not (yes or yes)
say a > 4 and a < 6, a >= 5, a <= 4.999999, not a < 2 and yes
say a is 5 or a / 0 is 1, a is 4 and a / 0 is 1
set c to a > 3
say c, c is yes, [c, "t", 3, [2]]
if c and not (b is 5)
  say "good"
end
''')
wr(C + 's1/loops.step', '''set n to 3
repeat n times
  set n to n + 1
end
say n
repeat 0 times
  say "never"
end
set l to [1, 2, 3]
for each x in l
  add x * 10 to l
  set l[1] to x
end
say l, x
set m to l
set m[2] to ["a", "b"]
add l to m
set l[2] to "changed"
set town to "Kpando"
set none to []
say m, length of m, length of town, length of none
for each x in []
  say "nothing"
end
say x
set k to 27
set rounds to 0
while k is not 1
  if k remainder 2 is 0
    set k to k / 2
  otherwise
    set k to 3 * k + 1
  end
  set rounds to rounds + 1
end
say "27 needs", rounds
set w to "Ho"
set w to w + "ho" + "e"
say w
''')
wr(C + 's1/asks.step', 'ask "Name?" into name\nask "Age?" into age\nask "And" into more\nsay name, age + 1, more is 7, more\nask "x" into a\nask "y" into b\nask "z" into c\nsay [a, b, c]\n'); wr(C + 's1/asks.txt', 'Esi Mawuli\n13\n 7.50 \n-3\n1,000\n')
truth('s1_milk.txt', 'run', L + 'milk.step'); truth('s1_trotro.txt', 'run', L + 'trotro.step', '--input', L + 'trotro.txt'); truth('s1_basket.txt', 'run', L + 'basket.step')
for n in ('numbers', 'truth', 'loops'): truth(f's1_{n}.txt', 'run', f'{C}s1/{n}.step')
truth('s1_asks.txt', 'run', C + 's1/asks.step', '--input', C + 's1/asks.txt')
wr(C + 's1/zero.step', 'repeat 4 times\n  set sum to sum + 2.5\nend\nsay sum, other\nset other to 1\n'); truth('s1_zero.txt', 'run', C + 's1/zero.step', stage=1)
wr(C + 's1/form.step', 'say "first"\nsay "second"\nset total 5\n'); wr(C + 's1/stop.step', 'say "one"\nset l to [4, 5]\nsay "two"\nsay l[3]\nsay "three"\n'); ref('run', C + 's1/form.step', rc=1, stage=1); ref('run', C + 's1/stop.step', rc=1, stage=1)
# ---------- s2
for n, a in (('milk', [L + 'milk.step']), ('trotro', [L + 'trotro.step', '--input', L + 'trotro.txt']), ('basket', [L + 'basket.step']), ('loops', [C + 's1/loops.step']), ('asks', [C + 's1/asks.step', '--input', C + 's1/asks.txt'])): truth(f's2_{n}.txt', 'steps', *a)
wr(C + 's2/long.step', 'set l to []\nset t to "0123456789"\nrepeat 5 times\n  set t to t + t\n  add t to l\n  say length of t, t\nend\nsay l\nif l is l\n  set l[2] to "x"\nend\n'); truth('s2_long.txt', 'steps', C + 's2/long.step'); truth('s2_stop.txt', 'steps', C + 's1/stop.step', rc=1)
# ---------- s3: the mistakes, with the place that was found by hand
M = [('milk1', 'p', '# Elorm\nset price to 12.50\nset total to 0\nrepeat 3 times\n  set total to total + prise\nend\nsay total\n', 5, 24, 'price'), ('hello', 'p', '# Dela\nsay "Hello"\nsya "My name is Dela"\n', 3, 1, 'say'), ('phone', 'p', '# Yayra, typed at home\nset x to 4\n  say “I have”, x\n', 3, 7, '"'), ('market', 'p', '# Selorm\nset price to 1,250\nset pieces to 3\nsay price * pieces\n', 2, 15, '1250'), ('loop', 'p', '# Kekeli\nset n to 1\nrepeat 5\n  say n\n  set n to n * 2\nend\n', 3, 9, 'times'), ('name', 'p', '# Afi\nset total price to 20\nsay total price\n', 2, 11, 'total_price'),
 ('test', 'p', '# Kwame\nset mark to 71\nif mark = 71\n  say "pass"\nend\n', 3, 9, 'is'), ('house', 'p', '# Mawuena\nset i to 0\nwhile i < 3\n  set i to i + 1\n  if i is 2\n    say "two"\nend\nsay "ready"\n', 5, 3, 'end'), ('sum', 'p', '# Esi\nset a = 5\nset b to 6\nsay a + b\n', 2, 7, 'to'), ('age', 'p', '# Senam\nset age to 13\nset next to age + 1\nsay "Next year " + next\n', 4, 18, None),
 ('cap', 'c', 'Say "hi"\n', 1, 1, 'say'), ('quote', 'c', 'set x to 1\nsay "a", "b\n', 2, 10, '"'), ('bracket', 'c', 'set x to 2\nset y to (x * 4) - [1, 2\n', 2, 20, ']'), ('bracket2', 'c', 'set x to ((3 + 4) * 2\nsay x\n', 1, 10, ')'), ('reserved', 'c', 'set x to 1\nset end to 5\n', 2, 5, 'end'), ('stray', 'c', 'set x to 1\nif x is 1\n  say x\nend\nend\nsay y\n', 5, 1, None), ('stray2', 'c', 'repeat 2 times\n  say "a"\notherwise\n  say "b"\nend\n', 3, 1, None), ('half', 'c', 'set x to 4 +\nsay x\n', 1, 13, None),
 ('divide', 'c', 'set a to 10\nset b to a - 10\nsay "go"\nsay 5 + (a + 1) / b\n', 4, 17, None), ('rest', 'c', 'say 7 remainder 0\n', 1, 7, None), ('item', 'c', 'set basket to [1, 2, 3]\nset i to 7\nsay "x", basket[i - 1]\n', 3, 16, '3'), ('item0', 'c', 'set basket to [1, 2, 3, 4]\nset basket[0] to 5\n', 2, 11, '4'), ('cond', 'c', 'set x to 3\nset y to 2\nif x + y\n  say "x"\nend\n', 3, 4, None), ('cond2', 'c', 'set x to 3\nif x > 1 and x\n  say "x"\nend\n', 2, 14, None), ('rep', 'c', 'set x to 5\nrepeat x / 2 times\n  say "x"\nend\n', 2, 8, None),
 ('each', 'c', 'set x to 5\nfor each y in x\n  say "x"\nend\n', 2, 15, None), ('deepend', 'c', 'set a to 1\nrepeat 2 times\n  repeat 3 times\n    if a > 0\n      set a to a + 1\n    end\n  while a > 100\n    set a to a - 1\n  end\nend\nsay a\n', 3, 3, 'end'), ('flat', 'c', 'set a to 1\nrepeat 2 times\nif a > 0\nset a to 2\nend\nsay a\n', 2, 1, 'end'), ('ened', 'c', 'set a to 1\nif a is 1\n  say a\nened\nsay "x"\n', 4, 1, 'end'), ('whlie', 'c', 'set a to 1\nwhlie a < 3\n  set a to a + 1\nend\n', 2, 1, 'while'), ('swap', 'c', 'set amount to 1\nset count to 2\nsay amuont, cont\n', 3, 5, 'amount'), ('none', 'c', 'set amount to 1\nsay xyz\n', 2, 5, None), ('short', 'c', 'set abc to 1\nset xbd to 2\nsay abx\n', 3, 5, 'abc'), ('big', 'c', 'set million to 1\nset money to 1,000,000 + 5\n', 2, 15, '1000000'), ('first', 'c', 'set a to 1\nsay b\nrepeat 3\n  set c = 4\nend\n', 2, 5, 'a'), ('two', 'c', 'set a to 1\nif 1 < a < 3\n  say a\nend\n', 2, 10, None), ('compare', 'c', 'set a to "x"\nif a < 3\n  say a\nend\n', 2, 6, None)]
table = {}; RUNS = {'divide', 'rest', 'item', 'item0', 'cond', 'cond2', 'rep', 'each', 'compare', 'age'}; BLOCKS = {'stray', 'stray2', 'deepend', 'flat', 'ened', 'whlie', 'house'}
for n, w, t, ln, col, hint in M:
    p = (P if w == 'p' else C + 's3/') + n + '.step'; wr(p, t); r = ref('run', p, rc=1); g = re.match(r'(.*?):(\d+):(\d+):', r.stderr); table.setdefault('pupils' if w == 'p' else 'running' if n in RUNS else 'blocks' if n in BLOCKS else 'form', []).append(f'{n}\t{ln}\t{col}\t{hint or ""}'); ok = g and (int(g[2]), int(g[3])) == (ln, col) and (hint is None) == ('`' not in r.stderr.split('\n', 1)[1].split('Did you')[-1] if 'Did you' in r.stderr else hint is None) and (not hint or f'`{hint}`' in r.stderr)
    if not ok or SHOW: print('OK' if ok else 'WRONG', n, (ln, col, hint), r.stderr)
for k, v in table.items(): wr(f'{C}s3/{k}.txt', '\n'.join(v) + '\n')
# ---------- s4
wr(L + 'room.step', '# how many tiles\nto area(w, h)\n  give back w * h\nend\n\nset tiles to area(3, 4) + area(2.5, 2)\nsay "We need", tiles\ngreet("Esi", 2)\n\nto greet(name, often)\n  repeat often times\n    say "Good morning", name\n  end\nend\n')
wr(C + 's4/words.step', '''to fact(n)
  if n <= 1
    give back 1
  end
  give back n * fact(n - 1)
end
to change(l)
  set l[1] to "mine"
  set other to 5
  add other to l
  give back l
  say "never"
end
to line()
  say "----"
end
to even(n)
  if n is 0
    give back yes
  end
  give back odd(n - 1)
end
to odd(n)
  if n is 0
    give back no
  end
  give back even(n - 1)
end
to find(l, x)
  set i to 1
  for each y in l
    while y is x
      give back i
    end
    set i to i + 1
  end
  give back 0
end
set list1 to [1, 2]
set list2 to change(list1)
say list1, list2
line()
say fact(15), fact(fact(3)) - 1
say even(9), odd(9)
say find([4, 5, 6], 6) * 10 + find(list2, 2), find([], 1)
change(list1)
say list1
''')
wr(C + 's4/ludo.step', 'set square to 0\nset throws to 0\nwhile square < 30\n  set d to dice(6)\n  set throws to throws + 1\n  if square + d <= 30\n    set square to square + d\n  end\n  if d is 6 and square < 30\n    say "again"\n  end\nend\nsay throws, square, dice(100), [dice(2), dice(2), dice(2)]\n')
truth('s4_room.txt', 'run', L + 'room.step'); truth('s4_words.txt', 'run', C + 's4/words.step'); truth('s4_room_steps.txt', 'steps', L + 'room.step'); wr(C + 's4/small.step', 'to f(a, b)\n  if a > b\n    give back f(b, a)\n  end\n  give back [a, b]\nend\nto hello()\n  say "hello"\nend\nsay f(f(2, 1), 3) is 3 or yes\n'.replace('f(f(2, 1), 3) is 3 or yes', '[f(1 + 1, 1), f(2, 3)]') + 'hello()\n'); truth('s4_small_steps.txt', 'steps', C + 's4/small.step'); truth('s4_ludo.txt', 'run', C + 's4/ludo.step', '--dice', '42'); truth('s4_ludo1.txt', 'run', C + 's4/ludo.step')
for n, t in (('count', 'to f(a, b)\n  give back a\nend\nsay f(1)\n'), ('outside', 'give back 4\n'), ('nothing', 'to f(a)\n  say a\nend\nset x to 1 + f(3)\n'), ('outer', 'set rate to 4\nto f(a)\n  give back a * rate\nend\nsay f(3)\n'), ('unknown', 'to area(a)\n  give back a\nend\nsay aera(3)\n')): wr(f'{C}s4/{n}.step', t); r = ref('run', f'{C}s4/{n}.step', rc=1); SHOW and print(n, r.stderr)
# ---------- s5
wr(C + 's5/sort.step', '''# Kwame: put them in order
set numbers to []
set x to 7
repeat 2000 times
  set x to (x * 171 + 11213) remainder 53125
  add x to numbers
end
set i to 2
while i <= length of numbers
  set this to numbers[i]
  set j to i - 1
  while j > 0 and numbers[j] > this
    set numbers[j + 1] to numbers[j]
    set j to j - 1
  end
  set numbers[j + 1] to this
  set i to i + 1
end
say "smallest", numbers[1], "biggest", numbers[2000]
''')
wr(C + 's5/sort.go', 'last\nback 1\nback 1\nto 1500000\nback 1\nback 1\nback 70000\nback 1\nforward 2\nto 2999999\nback 900000\nback 1\nto 4001\nback 1\nto 2500000\nback 1\nback 1\nback 1\nfirst\nforward 1\n'); truth('s5_sort.txt', 'tour', C + 's5/sort.step', '--go', C + 's5/sort.go', stage=5)
wr(L + 'milk.go', 'last\nback 1\nback 1\nto 5\nback 2\nforward 100\nfirst\nback 1\nforward 3\n'); truth('s5_milk.txt', 'tour', L + 'milk.step', '--go', L + 'milk.go')
wr(C + 's5/asks.go', 'to 2\nto 5\nback 3\nlast\nback 1\nto 1\n'); truth('s5_asks.txt', 'tour', C + 's1/asks.step', '--go', C + 's5/asks.go', '--input', C + 's1/asks.txt')
wr(C + 's5/deep.go', 'to 20\nback 5\nforward 30\nback 1\nlast\nback 7\n'); wr(C + 's5/deep.step', 'to sum(l, i)\n  if i > length of l\n    give back 0\n  end\n  set rest to sum(l, i + 1)\n  give back l[i] + rest\nend\nset l to [3, 1, 4, 1, 5, 9, 2, 6]\nsay "sum", sum(l, 1)\n'); truth('s5_deep.txt', 'tour', C + 's5/deep.step', '--go', C + 's5/deep.go')
wr(C + 's5/stop.go', 'last\nback 1\n'); truth('s5_stop.txt', 'tour', C + 's1/stop.step', '--go', C + 's5/stop.go')
wr(C + 's5/backto.go', 'last\nback to total\nback to total\nback to i\nback to basket\nback to basket\nback to basket\nback to thing\n'); truth('s5_backto.txt', 'tour', L + 'basket.step', '--go', C + 's5/backto.go'); wr(C + 's5/sortback.go', 'last\nback to x\nback to this\nto 2000000\nback to i\n'); truth('s5_sortback.txt', 'tour', C + 's5/sort.step', '--go', C + 's5/sortback.go', stage=5)
# ---------- s6
wr(P + 'selorm.step', '# Selorm\nset price to 12.50\nrepeat 3 times\n  set totl to total + price\nend\nset total to totl\nsay "You pay", total\n')
wr(C + 's6/old1.step', '# my sums\n\nrepeat 4 times\n  set sum to sum + 2.5 # again\nend\nif sum > 5\n  set big to yes\nend\nsay sum, big, other\nset other to 1\n   say other, last\nwhile n < 3\n\tset n to n + 1\n\tset last to n\nend\n')
wr(C + 's6/old2.step', 'set a to 1\nif a is 1\n  set b to 2\notherwise if a is 2\n  set b to 3\notherwise\n  set b to 4\nend\nsay b\nfor each q in [1, 2]\n  set c to q\nend\nsay c, q\n  to f(x)\n    if x > 0\n      give back 1\n    otherwise\n      set y to 4\n    end\n    set z to z + y\n    give back z\n  end\nsay f(0), f(1)\n')
out('s6_old1.step', 'zeros', C + 's6/old1.step'); out('s6_old2.step', 'zeros', C + 's6/old2.step'); out('s6_milk.step', 'zeros', L + 'milk.step')
for n in ('old1', 'old2'): wr(f'truth/s6_{n}_out.txt', ref('run', f'{C}s6/{n}.step', stage=5).stdout)
for p, w in ((P + 'selorm.step', '4:15 6'), (C + 's6/old1.step', '4:14')): r = ref('run', p, rc=1); SHOW and print(w, r.stderr)
wr(C + 's6/itself.step', 'say "a"\nset n to n + 1\n'); wr(C + 's6/list.step', 'set x to 4\nif x > 5\n  set basket to []\nend\nadd x to basket\n'); wr(C + 's6/inword.step', 'to f(a)\n  if a > 1\n    set b to 3\n  end\n  give back a + b\nend\nsay f(2)\nsay f(1)\n')
for n in ('itself', 'list', 'inword'): r = ref('run', f'{C}s6/{n}.step', rc=1); SHOW and print(n, r.stderr)
# ---------- s7
Y = lambda n, *a: truth(f's7_{n}.txt', 'why', *a)
wr(C + 's7/mix.step', '''set rate to 4
set free to 3
set hours to [2, 5, 1]
set bill to 0
to cost(h, r)
  set h to h - 1
  if h < 0 or h is 0
    give back 1
  otherwise if h > r
    give back 100
  otherwise
    set c to h * r
  end
  give back c
end
for each h in hours
  if h > free and rate is 4
    set bill to bill + cost(h, rate)
  otherwise
    set bill to bill + h
  end
end
set copy to hours
set copy[2] to copy[1] + copy[length of copy]
set hours[1] to 9
set sum to copy[1] + copy[2] + copy[3] + copy[1]
ask "More than " + "two?" into more
set lucky to 2 + more
if lucky > 100 or bill > 1000
  set bill to 0
  say "reset"
end
repeat 0 times
  say "hm"
end
say bill, sum
''')
X = C + 's7/mix.step'; wr(C + 's7/mix.txt', '4\n'); I = ['--input', C + 's7/mix.txt']
Y('milk', L + 'milk.step', 'total'); Y('milk6', L + 'milk.step', 'total', '--at', '6'); Y('bill', X, 'bill', *I); Y('c', X, 'c', *I, '--at', '14'); Y('h', X, 'h', *I, '--at', '14'); Y('copy2', X, 'copy[2]', *I); Y('copy3', X, 'copy[3]', *I); Y('copy', X, 'copy', *I); Y('sum', X, 'sum', *I); Y('more', X, 'more', *I); Y('each', X, 'h', *I)
Y('deeper', X, 'bill', *I, '--deeper', '2'); Y('deeper9', L + 'milk.step', 'total', '--deeper', '9')
for n in (31, 34, 10, 18, 14, 25): Y(f'line{n}', X, 'line', str(n), *I)
wr(C + 's7/left.step', 'to f(a)\n  if a > 0\n    give back a\n    say "after"\n  end\n  say "low"\nend\nto g()\n  say "g"\nend\nset x to f(4)\nset l to [1]\nset y to l[2]\nsay y\n')
for n in (4, 6, 9, 8, 14): Y(f'left{n}', C + 's7/left.step', 'line', str(n))
# ---------- s8
wr(L + 'susu.step', '# three friends save together, one takes it home\nset paid to []\nset pot to 0\nfor each p in [5, 5, 7.5]\n  set pot to pot + p\n  add p to paid\n  if pot > 9\n    say "pot", pot\n  end\nend\n')
for n, p, *a in (('milk', L + 'milk.step'), ('susu', L + 'susu.step'), ('room', L + 'room.step'), ('trotro', L + 'trotro.step', '--input', L + 'trotro.txt')): out(f's8_{n}.txt', 'sheet', p, *a); out(f's8_{n}_answers.txt', 'sheet', p, '--answers', *a)
for p in (C + 's1/loops.step', L + 'basket.step'): r = ref('sheet', p, '--out', TMP + '/no', rc=1); print(p, r.stderr.strip()); assert not os.path.exists(TMP + '/no')
# ---------- s9
E = {'forget': 'set x to 3\nset y to 0\nwhile x > 0\n  set y to y + 1\n  if y is 4\n    set y to 0\n  end\nend\nsay "ready"\n', 'outer': 'set x to 8\nto half(n)\n  while n > 1\n    set n to n / 2\n  end\n  give back n\nend\nwhile yes\n  set x to half(x)\n  say x\nend\n', 'grows': 'set x to 1\nset y to 5\nset z to [1, 1]\nwhile x > 0\n  set x to x + 1\n  set z[2] to x * 2\nend\n', 'long': 'set x to 0\nset rounds to 0\nwhile rounds < 1\n  set x to (x + 1) remainder 150\nend\n', 'long99': 'set x to 0\nwhile yes\n  set x to (x + 1) remainder 100\nend\n', 'fine': 'set k to 0\nset i to 5\nrepeat 3 times\n  set i to 0\n  while i < 2\n    set i to i + 1\n  end\nend\nfor each q in [1, 1, 1]\n  set n to 1\n  while n > 5\n    say "no"\n  end\n  while n < 2\n    set n to n + 1\n  end\nend\nset a to 1\nwhile a is 1\n  ask "Again?" into a\nend\nsay "ready", i, n, a\n', 'count': '# Dela counts down\nto count(n)\n  say n\n  say count(n - 1)\nend\nsay "go"\ncount(5)\n', 'ping': 'to ping(n)\n  set m to n + 1\n  pong(m)\nend\nto pong(n)\n  ping(n)\nend\nrepeat 2 times\n  ping(1)\nend\n', 'deepok': 'to down(n)\n  if n is 0\n    give back 0\n  end\n  give back 1 + down(n - 1)\nend\nsay down(999)\nsay down(1000)\n', 'inner': 'set t to 0\nto work(l)\n  set i to 1\n  while i <= length of l\n    add i to l\n    set i to i + 1\n  end\nend\nwhile t < 4\n  set t to t + 1\n  work([t])\nend\n'}
for n, t in E.items(): wr(f'{C}s9/{n}.step', t)
wr(C + 's9/again.txt', '1\n1\n1\n1\n'); T = lambda n, *a, rc=1: truth(f's9_{n}.txt', *a, rc=rc); S = lambda n: f'{C}s9/{n}.step'
T('forget', 'run', S('forget')); T('outer', 'run', S('outer')); T('grows', 'run', S('grows'), '--most', '20002'); T('long', 'run', S('long'), '--most', '5000'); T('long99', 'run', S('long99')); T('fine', 'run', S('fine'), '--input', C + 's9/again.txt', rc=0); T('count', 'run', S('count')); T('ping', 'run', S('ping')); T('deepok', 'run', S('deepok')); T('inner', 'run', S('inner'), '--most', '3001'); T('default', 'run', S('grows'))
wr(C + 's9/end.go', 'last\nback 1\nback 1\nto 10\nlast\n')
for n in ('forget', 'count', 'ping'): T('tour_' + n, 'tour', S(n), '--go', C + 's9/end.go', rc=0)
T('tour_inner', 'tour', S('inner'), '--go', C + 's9/end.go', '--most', '3001', rc=0); T('why_grows', 'why', S('grows'), 'x', '--most', '2001', rc=0); T('why_count', 'why', S('count'), 'n', rc=0); T('why_line', 'why', S('forget'), 'line', '9', rc=0); T('steps', 'steps', S('forget')); wr(C + 's9/far.go', 'last\nback 1\nback 1\nback 100000\nback 1\n'); T('tour_default', 'tour', S('grows'), '--go', C + 's9/far.go', rc=0)
# ---------- s10
W1 = '../words/ewe.words'; wr(L + 'milk_ewe.step', 'words ' + W1 + '\n# three tins of milk\nset price to 12.50\nset total to 0\nrepeat 3 zi\n  set total to total + price\nnuwuwu\ngblɔ "You pay", total, "cedis"\n')
truth('s10_milk.txt', 'run', L + 'milk_ewe.step'); truth('s10_milk_steps.txt', 'steps', L + 'milk_ewe.step')
wr(C + 's10/fr.step', 'words ../../samples/words/french.words\n# Afi: le marché\nmettre panier à ["igname", "gari"] # deux\nmettre if à 3\nà double(n)\n  si n est pas 4 et n > 0\n    rendre valeur n * 2\n  sinon si n est 4\n    rendre valeur oui\n  sinon\n    dire "if", n\n  fin\n  rendre valeur non\nfin\npour chaque x de panier\n  dire x, longueur du panier\nfin\ntantque if > 0\n  mettre if à if - 1\nfin\ndire double(4), double(3), double(0)\n')
truth('s10_fr.txt', 'run', C + 's10/fr.step'); truth('s10_fr_steps.txt', 'steps', C + 's10/fr.step'); truth('s10_why.txt', 'why', C + 's10/fr.step', 'if')
wr(C + 's10/typo.step', 'words ../../samples/words/ewe.words\nset a to 1\nne a is 1\n  gblo a\nnuwuwu\n'); wr(C + 's10/old.step', 'words ../../samples/words/ewe.words\nset a to 1\nset say to 2\ngblɔ say\nif a is 1\nnuwuwu\n'); wr(C + 's10/clash.step', 'set a to 1\nset zi to 3\nsay a, zi\n'); wr(C + 's10/twice.words', '# x\nsay = dire\nask = dire\n'); wr(C + 's10/twice.step', 'words twice.words\ndire 1\n'); 
for n in ('typo', 'old', 'twice'): r = ref('run', f'{C}s10/{n}.step', rc=1); SHOW and print(n, r.stderr)
def tr(n, p, w):
    q = os.path.join(O, 'truth', n); os.makedirs(os.path.dirname(q), exist_ok=True); ref('translate', p, '--words', w, '--out', q); SHOW and print('==', n, open(q, encoding='utf-8').read()[:900])
tr('s10_room_fr.step', L + 'room.step', 'samples/words/french.words'); tr('s10_words_ewe.step', C + 's4/words.step', 'samples/words/ewe.words'); truth('s10_words_run.txt', 'run', 'truth/s10_words_ewe.step'); truth('s10_room_steps.txt', 'steps', 'truth/s10_room_fr.step'); tr('s10_fr_en.step', C + 's10/fr.step', 'english') if 0 else None
tr('s10_milk_en.step', L + 'milk_ewe.step', 'english'); wr(C + 's10/back.step', re.sub(r'\bif\b(?= >| à|$)', 'n', open(os.path.join(O, C + 's10/fr.step'), encoding='utf-8').read()).replace('à if - 1', 'à n - 1')); tr('s10_back_en.step', C + 's10/back.step', 'english'); r = ref('translate', C + 's10/clash.step', '--words', 'samples/words/ewe.words', '--out', TMP + '/q', rc=1); SHOW and print(r.stderr); r = ref('translate', C + 's10/fr.step', '--words', 'english', '--out', TMP + '/q', rc=1); SHOW and print(r.stderr)
shutil.rmtree(TMP)
