"""Makes atollgen's check inputs.  python3 -I gen/make.py   (the rules are tested by check_inputs/tools/worldtool.py; there is no truth file with a world in it)"""
import os
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def w(f, t): p = os.path.join(A, f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(t)
W = ['Amber', 'Brisk', 'Copper', 'Dim', 'Even', 'Frost', 'Gilded', 'Hollow', 'Idle']; X = ['Door', 'Mile', 'Well', 'Bridge', 'Field', 'Bench', 'Corner', 'Wall', 'Bend']
for i in range(1, 10): w(f'check_inputs/s8/names/{i}.txt', '# list of the checks\n' + ''.join(f'{W[i - 1]}{X[(i + k) % 9].lower()}\n' for k in range(4 + i % 5)))
