"""The light goes before the k-th change on the disk: light.py KIMERGE merge BASE OURS THEIRS | light.py KIMERGE settle FILE (with FILE.conflicts)"""
import os
import shutil
import subprocess
import sys
import tempfile

exe, what, *files = sys.argv[1:]
BAD = 0


def rd(p):
    return open(p, "rb").read() if os.path.exists(p) else None


def once(k, again):
    d = tempfile.mkdtemp()
    f = os.path.join(d, "board.kicad_pcb")
    shutil.copyfile(files[1] if what == "merge" else files[0], f)
    if what == "settle":
        shutil.copyfile(files[0] + ".conflicts", f + ".conflicts")
        cmd = [exe, "settle", f]
    else:
        cmd = [exe, "merge", files[0], f, files[2], "board.kicad_pcb"]
    env = {**os.environ, **({"KIMERGE_LIGHT": str(k)} if k else {})}
    r = subprocess.run(cmd, cwd=d, env=env, capture_output=True)
    st = r.returncode, rd(f), rd(f + ".conflicts"), rd(os.path.join(d, "kimerge.settled"))
    end = None
    if again and r.returncode == 99:
        if what == "settle" and st[2] is None:
            end = (st[1], None)                     # nothing left to settle
        else:
            e = subprocess.run(cmd, cwd=d, env=dict(os.environ), capture_output=True)
            end = rd(f), rd(f + ".conflicts")
            if e.returncode != done[0]:
                end = e.returncode
    shutil.rmtree(d, ignore_errors=True)
    return st, end


done, _ = once(0, False)
old = (rd(files[1]), None) if what == "merge" else (rd(files[0]), rd(files[0] + ".conflicts"))
k = 0
while True:
    k += 1
    st, end = once(k, True)
    if st[0] != 99:
        break
    if st[1] not in (old[0], done[1]) or st[2] not in (old[1], done[2]) or st[3] not in (None, done[3]):
        BAD += 1
        print(f"k={k}: half a file")
    elif what == "merge" and st[1] == done[1] != old[0] and st[2] != done[2]:
        BAD += 1
        print(f"k={k}: a finished board without its conflicts")
    if end != (done[1], done[2]):
        BAD += 1
        print(f"k={k}: the second time it comes to another end")
    if k > 200:
        print("it never ends")
        break
print(f"stopped={'often enough' if k > 2 else 'never'} bad={BAD} end={st[0]} {'same' if st == done else 'other'}")
