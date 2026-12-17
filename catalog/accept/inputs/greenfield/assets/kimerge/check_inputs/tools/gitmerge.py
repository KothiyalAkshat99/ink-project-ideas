"""A real git merge with kimerge as the driver: gitmerge.py KIMERGE BASE OURS THEIRS NAME"""
import os
import shutil
import subprocess
import sys
import tempfile

exe, b, o, t, name = sys.argv[1:6]
d = tempfile.mkdtemp()
env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "HOME": d}


def git(*a, ok=True):
    r = subprocess.run(["git", "-c", "user.name=Seun", "-c", "user.email=seun@example.org", *a], cwd=d, env=env, capture_output=True, text=True)
    if ok and r.returncode:
        raise SystemExit(f"git {a}: {r.stderr}")
    return r


git("init", "-q", "-b", "main")
git("config", "merge.kimerge.name", "kimerge")
git("config", "merge.kimerge.driver", f"'{exe}' merge %O %A %B %P")
open(os.path.join(d, ".gitattributes"), "w").write("*.kicad_pcb merge=kimerge\n*.kicad_sch merge=kimerge\n")
p = os.path.join(d, name)
for src, how in ((b, None), (t, ["-b", "halima"]), (o, ["main"])):
    if how:
        git("checkout", "-q", *how)
    shutil.copyfile(src, p)
    git("add", "-A")
    git("commit", "-q", "--allow-empty", "-m", "x")
r = git("merge", "-q", "-m", "m", "halima", ok=False)
print("merge", "clean" if r.returncode == 0 else "stopped")
print("open:", " ".join(git("diff", "--name-only", "--diff-filter=U").stdout.split()) or "nothing")
c = p + ".conflicts"
print("conflicts file:", open(c, encoding="utf-8").read().count("\nthing ") if os.path.exists(c) else "none")
sys.stdout.flush()
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "km.py"), "dump", p])
shutil.rmtree(d, ignore_errors=True)
