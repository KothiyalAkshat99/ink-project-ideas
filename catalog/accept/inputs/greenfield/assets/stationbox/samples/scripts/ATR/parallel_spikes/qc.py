"""Atyrau: 'faster' spike check with one process per day (a contractor's version)."""
import os, sys, time

kids = []
for day in range(200):
    pid = os.fork()
    if pid == 0:
        time.sleep(3)
        os._exit(0)
    kids.append(pid)
for k in kids:
    os.waitpid(k, 0)
print("done")
