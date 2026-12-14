#!/usr/bin/env python3
"""usage: lineclient.py HOST PORT FILE -- sends FILE line by line to a labelspool control port, one reply line per
request line, and prints the replies (never staged in the project)."""
import socket, sys, time
host, port, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
for _ in range(100):
    try:
        s = socket.create_connection((host, port), timeout=5)
        break
    except OSError:
        time.sleep(0.1)
else:
    sys.exit("cannot connect")
s.settimeout(60)
f = s.makefile("rwb")
for line in open(path, "rb").read().splitlines():
    if not line.strip():
        continue
    f.write(line + b"\n"); f.flush()
    r = f.readline()
    if not r:
        break
    sys.stdout.write(r.decode("utf-8", "replace").rstrip("\r\n") + "\n")
