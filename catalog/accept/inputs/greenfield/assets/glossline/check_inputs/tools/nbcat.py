"""nbcat.py NOTEBOOK : all the files a person would look at, one after the other"""
import sys, os
d = sys.argv[1]; names = [n for n in ('notebook.txt', 'dictionary.txt') if os.path.exists(os.path.join(d, n))]
if os.path.isdir(os.path.join(d, 'texts')): names += sorted('texts/' + n for n in os.listdir(os.path.join(d, 'texts')) if n.endswith('.txt'))
for n in names: sys.stdout.write(f'== {n}\n' + open(os.path.join(d, n), encoding='utf-8', newline='').read())
