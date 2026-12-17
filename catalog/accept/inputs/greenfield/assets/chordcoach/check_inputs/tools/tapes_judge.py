"""tapes_judge.py PROGRAM WORKDIR FOLDER NAME:VOICES ... : `tapes FOLDER` gives one file for each song and voice, each the same as from `tape`"""
import sys, os, subprocess
def main(prog, work, folder, *want):
    os.makedirs(work); d = work + '/t'; r = subprocess.run([*prog.split(), 'tapes', folder, '--out', d], capture_output=True, text=True, timeout=300)
    if r.returncode: return f'exit code {r.returncode}: {r.stderr[:200]}'
    W = [(n, v) for x in want for n, vs in [x.split(':')] for v in vs.split(',')]; names = sorted(f'{n}-{v}.wav' for n, v in W); have = sorted(os.listdir(d))
    if have != names: return f'{have}, it should be {names}'
    for n, v in W:
        f = work + '/one.wav'; subprocess.run([*prog.split(), 'tape', f'{folder}/{n}.song', '--voice', v, '--out', f], capture_output=True, timeout=200)
        if open(f, 'rb').read() != open(f'{d}/{n}-{v}.wav', 'rb').read(): return f'{n}-{v}.wav is not what `tape` makes'
    return 'all tapes'
print(main(*sys.argv[1:]))
