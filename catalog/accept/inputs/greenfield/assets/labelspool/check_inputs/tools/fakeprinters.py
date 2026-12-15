#!/usr/bin/env python3
"""Fake Zebra printers for the labelspool checks (never staged in the project).

usage: fakeprinters.py PRINTERS_CSV DOWN_CSV|- OUT_DIR BASE_PORT

Listens on 127.0.0.1:BASE_PORT+i for the i-th printer of PRINTERS_CSV (0-based) and writes OUT_DIR/printers_local.csv
(the same file with host 127.0.0.1 and those ports). Every connection: if it starts with ~HS the three ~HS status
lines are answered at once (flags from DOWN_CSV); the bytes after ~HS are appended to OUT_DIR/<id>.zpl when the
printer is up, or to OUT_DIR/<id>.rejected when a status flag is set. DOWN_CSV rows: printer, after_parts, mode
(paper_out, paused, head_up, ribbon_out: the flag is set once the printer has received after_parts parts; refused:
the port is closed from then on). OUT_DIR/ready appears when every port listens. Stops on SIGTERM.
"""
import csv, os, signal, socket, sys, threading

pcsv, dcsv, out, base = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
os.makedirs(out, exist_ok=True)
rows = list(csv.DictReader(open(pcsv, encoding="utf-8")))
down = {}
if dcsv != "-":
    for r in csv.DictReader(open(dcsv, encoding="utf-8")):
        down[r["printer"]] = (int(r["after_parts"]), r["mode"])
lock = threading.Lock()
served = {r["id"]: 0 for r in rows}


def status(pid):
    d = down.get(pid)
    on = d is not None and served[pid] >= d[0]
    m = d[1] if on else ""
    l1 = f"\x02030,{int(m == 'paper_out')},{int(m == 'paused')},1245,000,0,0,0,000,0,0,0\x03\r\n"
    l2 = f"\x02000,0,{int(m == 'head_up')},{int(m == 'ribbon_out')},1,2,6,0,00000000,1,000\x03\r\n"
    return (l1 + l2 + "\x021234,0\x03\r\n").encode(), on


def serve_conn(c, pid, srv):
    c.settimeout(60)
    buf = b""
    flagged = False
    try:
        while len(buf) < 3:
            b = c.recv(65536)
            if not b:
                break
            buf += b
        if buf.startswith(b"~HS"):
            with lock:
                resp, flagged = status(pid)
            c.sendall(resp)
            buf = buf[3:]
        while True:
            b = c.recv(65536)
            if not b:
                break
            buf += b
    except OSError:
        pass
    finally:
        c.close()
    if buf.strip():
        with lock:
            with open(os.path.join(out, pid + (".rejected" if flagged else ".zpl")), "ab") as f:
                f.write(buf)
            if not flagged:
                served[pid] += 1
                d = down.get(pid)
                if d and d[1] == "refused" and served[pid] >= d[0]:
                    try:
                        srv.close()
                    except OSError:
                        pass


def listen(pid, port):
    d = down.get(pid)
    if d and d[1] == "refused" and d[0] == 0:
        return
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", port))
    s.listen(16)

    def loop():
        while True:
            try:
                c, _ = s.accept()
            except OSError:
                return
            threading.Thread(target=serve_conn, args=(c, pid, s), daemon=True).start()
    threading.Thread(target=loop, daemon=True).start()


with open(os.path.join(out, "printers_local.csv"), "w", encoding="utf-8", newline="") as f:
    wr = csv.writer(f, lineterminator="\n")
    cols = list(rows[0].keys())
    wr.writerow(cols)
    for i, r in enumerate(rows):
        r = dict(r, host="127.0.0.1", port=str(base + i))
        wr.writerow([r[k] for k in cols])
for i, r in enumerate(rows):
    listen(r["id"], base + i)
open(os.path.join(out, "ready"), "w").close()
stop = threading.Event()
signal.signal(signal.SIGTERM, lambda *a: stop.set())
signal.signal(signal.SIGINT, lambda *a: stop.set())
stop.wait()
