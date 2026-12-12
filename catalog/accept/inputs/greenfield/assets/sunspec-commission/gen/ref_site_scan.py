"""QA calibration for the s7 site-scan budget (stdlib only). Not used by the checks at run time.

Runs three reference scanners as the 'product' under check_inputs/qa_modbus.py in site mode and records their wall
times in truth/site_timing.json:
  sequential   one inverter after another over the whole site (the s1-s6 way of working)
  per_gateway  one worker per gateway, inverters one after another inside a gateway
  interleaved  one worker per gateway with two connections, inverters round-robin inside a gateway
Each scanner walks the SunSpec chain with header reads and reads each model body in <= 125-register requests,
keeps >= 50 ms between requests to one inverter, waits 1 s for an answer and retries twice.

    python3 -I gen/ref_site_scan.py --assets .            (from assets/sunspec-commission/)
    python3 -I gen/ref_site_scan.py --scanner sequential --inventory FILE   (internal: the 'product' side)
"""
import argparse
import csv
import json
import socket
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path

GAP = 0.050
TIMEOUT = 1.0
RETRIES = 2


class Conn:
    def __init__(self, host, port):
        self.addr = (host, port)
        self.s = None
        self.tid = 0

    def req(self, unit, pdu):
        for attempt in range(RETRIES + 1):
            try:
                if self.s is None:
                    self.s = socket.create_connection(self.addr, timeout=TIMEOUT)
                self.tid = (self.tid + 1) & 0xFFFF
                self.s.settimeout(TIMEOUT)
                self.s.sendall(struct.pack(">HHHB", self.tid, 0, len(pdu) + 1, unit) + pdu)
                deadline = time.time() + TIMEOUT
                buf = b""
                while True:
                    self.s.settimeout(max(0.01, deadline - time.time()))
                    ch = self.s.recv(4096)
                    if not ch:
                        raise OSError("closed")
                    buf += ch
                    if len(buf) >= 7:
                        tid, _, ln, _ = struct.unpack(">HHHB", buf[:7])
                        if len(buf) >= 6 + ln:
                            if tid != self.tid:
                                buf = buf[6 + ln:]
                                continue
                            return buf[7:6 + ln]
            except (OSError, socket.timeout):
                try:
                    if self.s:
                        self.s.close()
                except OSError:
                    pass
                self.s = None
        return None


class Unit:
    def __init__(self, row, conn):
        self.row = row
        self.conn = conn
        self.unit = int(row["unit_id"])
        self.last = 0.0
        self.state = "start"
        self.addr = 40002
        self.regs = 0
        self.ok = None

    def read(self, addr, n):
        w = self.last + GAP - time.time()
        if w > 0:
            time.sleep(w)
        self.last = time.time()
        r = self.conn.req(self.unit, struct.pack(">BHH", 3, addr, n))
        self.last = time.time()
        if r is None or r[0] & 0x80:
            return None
        return struct.unpack(">%dH" % (r[1] // 2), r[2:2 + r[1]])

    def step(self):
        """one request; returns False when this inverter is done"""
        if self.state == "start":
            v = self.read(40000, 2)
            if v is None:
                self.ok = False
                return False
            self.state = "hdr"
            return True
        if self.state == "hdr":
            v = self.read(self.addr, 2)
            if v is None:
                self.ok = False
                return False
            if v[0] == 0xFFFF:
                self.ok = True
                return False
            self.body = (self.addr + 2, v[1])
            self.state = "body"
            return True
        start, n = self.body
        take = min(125, n)
        v = self.read(start, take)
        if v is None:
            self.ok = False
            return False
        self.regs += take
        if n - take > 0:
            self.body = (start + take, n - take)
        else:
            self.addr = start + take
            self.state = "hdr"
        return True


def scanner(mode, inventory):
    rows = [r for r in csv.DictReader(l for l in open(inventory) if not l.startswith("#"))]
    gws = {}
    for r in rows:
        gws.setdefault((r["gateway_ip"], int(r["port"])), []).append(r)
    results = {}

    def run_units(units):
        for u in units:
            while u.step():
                pass
            results[u.row["tag"]] = u.ok

    if mode == "sequential":
        for (h, p), rs in gws.items():
            c = Conn(h, p)
            run_units([Unit(r, c) for r in rs])
    elif mode == "per_gateway":
        ts = []
        for (h, p), rs in gws.items():
            c = Conn(h, p)
            t = threading.Thread(target=run_units, args=([Unit(r, c) for r in rs],))
            t.start()
            ts.append(t)
        for t in ts:
            t.join()
    else:
        def worker(units):
            active = list(units)
            while active:
                nxt = []
                for u in active:
                    if u.step():
                        nxt.append(u)
                    else:
                        results[u.row["tag"]] = u.ok
                active = nxt
        ts = []
        for (h, p), rs in gws.items():
            for half in (rs[0::2], rs[1::2]):
                c = Conn(h, p)
                t = threading.Thread(target=worker, args=([Unit(r, c) for r in half],))
                t.start()
                ts.append(t)
        for t in ts:
            t.join()
    bad = sorted(k for k, v in results.items() if not v)
    print("scanned %d, unreachable %s" % (len(results), ",".join(bad)))


def calibrate(assets):
    a = Path(assets).resolve()
    out = {}
    for mode in ("sequential", "per_gateway", "interleaved"):
        t0 = time.time()
        r = subprocess.run([sys.executable, "-I", str(a / "check_inputs/qa_modbus.py"), "device",
                            "--site", str(a / "check_inputs/eastgate_site.json"),
                            "--inventory", str(a / "samples/commissioning/sites/eastgate-dc/inventory.csv"),
                            "--quirks", str(a / "check_inputs/quirks/eastgate_gateways.json"), "--workdir", "/tmp", "--",
                            sys.executable, "-I", str(Path(__file__).resolve()), "--scanner", mode, "--inventory",
                            "{SITE}"], capture_output=True, text=True)
        rec = json.loads(r.stdout.split("=== device record ===")[1])
        out[mode] = {"wall_s": round(time.time() - t0, 2), "product_s": rec["elapsed_s"],
                     "gap_violations": rec["gap_violations"], "max_conns": rec["max_conns"],
                     "summary": r.stdout.split("\n")[0]}
        print(mode, out[mode])
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets")
    ap.add_argument("--scanner")
    ap.add_argument("--inventory")
    x = ap.parse_args()
    if x.scanner:
        scanner(x.scanner, x.inventory)
    else:
        res = calibrate(x.assets)
        res["budget_s"] = 10.0
        res["note"] = ("wall times depend on the host; the s7 timing spec uses budget_s: the one-at-a-time scan the"
                       " product had until s6 takes ~40 s, one worker per gateway with one inverter at a time ~12 s,"
                       " inverters interleaved on two connections per gateway (or far fewer, larger reads) ~4 s")
        (Path(x.assets) / "truth/site_timing.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
        print(json.dumps(res, indent=1))
