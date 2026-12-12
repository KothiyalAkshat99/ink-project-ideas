#!/usr/bin/env python3
"""Two linked pseudo-terminals, like `socat pty,raw pty,raw`, for testing serial code without hardware.

    python3 tools/ptypair.py            prints the two device paths, relays bytes both ways until Ctrl-C

Point one program at the first path and the other at the second. Both ends are put in raw mode (no echo, no line
editing, 8-bit clean). Stdlib only; Linux and macOS.
"""
import os
import pty
import select
import sys
import tty


def main():
    m1, s1 = pty.openpty()
    m2, s2 = pty.openpty()
    for fd in (m1, s1, m2, s2):
        tty.setraw(fd)
    print(os.ttyname(s1))
    print(os.ttyname(s2))
    sys.stdout.flush()
    try:
        while True:
            r, _, _ = select.select([m1, m2], [], [])
            for src, dst in ((m1, m2), (m2, m1)):
                if src in r:
                    try:
                        data = os.read(src, 4096)
                    except OSError:
                        data = b""
                    if data:
                        os.write(dst, data)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
