"""Builds gen/k61.cpp once and runs it, to run the hidden checks against the reference (never shipped). REF_BUG picks a wrong variant, REF_S an earlier session."""
import sys, os, hashlib, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); src = os.path.join(H, 'k61.cpp'); exe = os.path.join(tempfile.gettempdir(), 'k61ref-' + hashlib.sha256(open(src, 'rb').read()).hexdigest()[:16])
if not os.path.exists(exe): t = exe + str(os.getpid()); subprocess.run(['g++', '-std=c++20', '-O2', '-o', t, src], check=True); os.replace(t, exe)
if 'REF_WARM' in os.environ: sys.exit(0)
os.execv(exe, [exe] + sys.argv[1:])
