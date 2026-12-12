#!/usr/bin/env python3
"""QA-side Modbus device emulator and probe for the sunspec-commission hidden checks (stdlib only, Python >= 3.8).
Never staged in the persona's folder. Run with python3 -I.

  qa_modbus.py device --image DUMP [--quirks Q.json] -- PRODUCT ARGV...    ({PORT} / {HOST} in ARGV are replaced)
  qa_modbus.py device --site SITE.json --inventory INV.csv [--quirks Q] -- ARGV...   ({SITE} = rewritten inventory)
  qa_modbus.py device --rtu --image DUMP [--image DUMP ...] [--quirks Q] -- ARGV...  ({TTY} = pty slave path)
  qa_modbus.py probe --probe PROBE.txt [--rtu] -- PRODUCT SIMULATOR ARGV...  ({PORT} / {TTY} replaced)

device: serves the register image(s) on 127.0.0.1 (or on a pseudo-terminal for RTU), runs the product with stdin
passed through, prints the product's stdout, then '=== device record ===' and a JSON record of what the product did
on the wire (requests, writes, timing gaps, connections). stderr is passed through. Exit code = the product's.
probe: starts the product's simulator, sends the requests of PROBE.txt as a Modbus client and prints one CSV line
per request: step,request,result (result = hex words, 'ok', 'EXC nn' or 'no answer').
Images: CSV dump (address,value or table,address,value; 0-based addresses, hex values) or a modpoll capture
([reference]: value, reference = address + 1). Unit ids: every unit answers with the same image unless --image is
given as UNIT=DUMP.
"""
import json
import os
import re
import select
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time


# ------------------------------------------------------------------ images
def load_image(path):
    img = {}
    text = open(path, encoding="utf-8", errors="replace").read()
    if re.search(r"^\[\d+\]:", text, re.M):
        for m in re.finditer(r"^\[(\d+)\]:\s*(0x[0-9A-Fa-f]+|-?\d+)", text, re.M):
            v = int(m.group(2), 0) & 0xFFFF
            img[("holding", int(m.group(1)) - 1)] = v
        return img
    header = None
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        cells = [c.strip() for c in line.split(",")]
        if header is None:
            header = cells
            continue
        row = dict(zip(header, cells))
        img[(row.get("table", "holding"), int(row["address"]))] = int(row["value"], 0) & 0xFFFF
    return img


class Record:
    def __init__(self):
        self.lock = threading.Lock()
        self.requests = 0
        self.writes = []
        self.write_requests = 0
        self.final = {}
        self.last_at = {}
        self.min_gap_ms = None
        self.gap_violations = 0
        self.max_conns = {}
        self.conns = {}
        self.exceptions = {}
        self.max_regs_seen = 0
        self.max_outstanding_unit = 0
        self.outstanding = {}
        self.answered_after_drop = {}

    def as_json(self):
        return json.dumps({
            "requests": self.requests, "write_requests": self.write_requests, "writes": self.writes,
            "final": {str(k): v for k, v in sorted(self.final.items())},
            "gap_violations": self.gap_violations,
            "min_gap_ms": None if self.min_gap_ms is None else round(self.min_gap_ms, 1),
            "max_conns": self.max_conns, "exceptions_sent": self.exceptions, "max_regs_seen": self.max_regs_seen,
            "max_outstanding_per_unit": self.max_outstanding_unit,
        }, sort_keys=True)


class Device:
    """One unit: an image + per-unit quirks."""

    def __init__(self, image, quirks, key):
        self.image = image
        self.q = quirks
        self.key = key
        self.dropped = 0

    def pdu(self, fc, data, rec, unit_key):
        """-> response PDU bytes, or None for 'no answer'"""
        q = self.q
        if unit_key in q.get("offline", []):
            time.sleep(q.get("offline_after_ms", 300) / 1000.0)
            return self.exc(fc, 0x0B, rec)
        drop = q.get("flaky", {}).get(unit_key, 0)
        if self.dropped < drop:
            self.dropped += 1
            return None
        if fc in (3, 4):
            if len(data) < 4:
                return self.exc(fc, 3, rec)
            addr, cnt = struct.unpack(">HH", data[:4])
            with rec.lock:
                rec.max_regs_seen = max(rec.max_regs_seen, cnt)
            if cnt < 1 or cnt > 125 or cnt > q.get("max_regs", 125):
                return self.exc(fc, 3, rec)
            table = "holding" if fc == 3 else "input"
            if q.get("input_mirrors_holding") and fc == 4:
                table = "holding"
            vals = []
            for a in range(addr, addr + cnt):
                if (table, a) not in self.image:
                    return self.exc(fc, 2, rec)
                vals.append(self.image[(table, a)])
            return bytes([fc, 2 * cnt]) + b"".join(struct.pack(">H", v) for v in vals)
        if fc in (6, 16):
            if fc == 6:
                addr, val = struct.unpack(">HH", data[:4])
                vals = [val]
            else:
                addr, cnt, bc = struct.unpack(">HHB", data[:5])
                vals = list(struct.unpack(">%dH" % cnt, data[5:5 + 2 * cnt]))
                if cnt < 1 or cnt > 123 or bc != 2 * cnt:
                    return self.exc(fc, 3, rec)
            for i in range(len(vals)):
                if ("holding", addr + i) not in self.image:
                    return self.exc(fc, 2, rec)
                if str(addr + i) in q.get("read_only", []):
                    return self.exc(fc, 2, rec)
            with rec.lock:
                rec.write_requests += 1
            for i, v in enumerate(vals):
                a = addr + i
                lim = q.get("clamp", {}).get(str(a))
                if lim:
                    sv = v - 0x10000 if (lim[0] < 0 and v & 0x8000) else v
                    sv = max(lim[0], min(lim[1], sv))
                    v = sv & 0xFFFF
                self.image[("holding", a)] = v
                with rec.lock:
                    rec.writes.append({"unit": unit_key, "fc": fc, "addr": a, "value": vals[i]})
                    rec.final[a] = v
            if fc == 6:
                return bytes([6]) + data[:4]
            return bytes([16]) + data[:4]
        return self.exc(fc, 1, rec)

    def exc(self, fc, code, rec):
        with rec.lock:
            rec.exceptions[str(code)] = rec.exceptions.get(str(code), 0) + 1
        return bytes([fc | 0x80, code])


# ------------------------------------------------------------------ TCP server
class Gateway:
    def __init__(self, name, units, quirks, rec):
        self.name = name
        self.units = units          # unit id -> Device, or {None: Device} for any unit
        self.q = quirks
        self.rec = rec
        self.serial = threading.Lock()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(16)
        self.port = self.sock.getsockname()[1]
        self.nconn = 0
        self.stop = False
        threading.Thread(target=self.accept_loop, daemon=True).start()

    def accept_loop(self):
        while not self.stop:
            try:
                c, _ = self.sock.accept()
            except OSError:
                return
            with self.rec.lock:
                self.nconn += 1
                cur = self.nconn
                self.rec.max_conns[self.name] = max(self.rec.max_conns.get(self.name, 0), cur)
            if cur > self.q.get("max_conns", 99):
                with self.rec.lock:
                    self.nconn -= 1
                c.close()
                continue
            threading.Thread(target=self.serve, args=(c,), daemon=True).start()

    def serve(self, c):
        nreq = 0
        buf = b""
        try:
            while True:
                while len(buf) < 7:
                    ch = c.recv(4096)
                    if not ch:
                        return
                    buf += ch
                tid, pid, ln, uid = struct.unpack(">HHHB", buf[:7])
                while len(buf) < 6 + ln:
                    ch = c.recv(4096)
                    if not ch:
                        return
                    buf += ch
                frame, buf = buf[:6 + ln], buf[6 + ln:]
                pdu = frame[7:]
                nreq += 1
                resp = self.handle(uid, pdu, nreq)
                if resp is None:
                    continue
                delay = resp[1]
                if delay:
                    time.sleep(delay)
                out = struct.pack(">HHHB", tid, 0, len(resp[0]) + 1, uid) + resp[0]
                c.sendall(out)
                ca = self.q.get("close_after")
                if ca and nreq % ca == 0:
                    return
        except OSError:
            return
        finally:
            with self.rec.lock:
                self.nconn -= 1
            try:
                c.close()
            except OSError:
                pass

    def handle(self, uid, pdu, nreq):
        dev = self.units.get(uid) or self.units.get(None)
        unit_key = "%s/%d" % (self.name, uid) if None not in self.units else "dev"
        if dev is None:
            time.sleep(0.3)
            return (bytes([pdu[0] | 0x80, 0x0B]), 0)
        rec = self.rec
        now = time.monotonic()
        with rec.lock:
            rec.requests += 1
            last = rec.last_at.get(unit_key)
            rec.last_at[unit_key] = now
            rec.outstanding[unit_key] = rec.outstanding.get(unit_key, 0) + 1
            rec.max_outstanding_unit = max(rec.max_outstanding_unit, rec.outstanding[unit_key])
        gap_ok = True
        if last is not None:
            gap = (now - last) * 1000.0
            with rec.lock:
                rec.min_gap_ms = gap if rec.min_gap_ms is None else min(rec.min_gap_ms, gap)
            if gap < self.q.get("min_gap_ms", 0):
                gap_ok = False
                with rec.lock:
                    rec.gap_violations += 1
        try:
            if not gap_ok:
                return None            # the comms board silently drops requests that come too close
            fc = pdu[0]
            with self.serial:          # a gateway answers one request at a time on its RS-485 side
                d = self.q.get("serial_ms_per_req", 0) / 1000.0
                if fc in (3, 4) and len(pdu) >= 5:
                    d += struct.unpack(">H", pdu[3:5])[0] * self.q.get("serial_ms_per_reg", 0) / 1000.0
                if d:
                    time.sleep(d)
                r = dev.pdu(fc, pdu[1:], rec, unit_key)
            if r is None:
                return None
            delay = self.q.get("delay_ms", 0) / 1000.0
            if self.q.get("stale_at") and nreq == self.q["stale_at"]:
                delay = self.q.get("stale_delay_ms", 2500) / 1000.0
            return (r, delay)
        finally:
            with rec.lock:
                rec.outstanding[unit_key] -= 1


# ------------------------------------------------------------------ RTU
def crc16(b):
    crc = 0xFFFF
    for x in b:
        crc ^= x
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return struct.pack("<H", crc)


def open_pty():
    import pty
    import tty
    m, s = pty.openpty()
    tty.setraw(s)
    tty.setraw(m)
    return m, s, os.ttyname(s)


def rtu_read_frame(fd, deadline, request=True):
    """read one RTU frame from fd by its function-code length; None on timeout"""
    buf = b""

    def need():
        if len(buf) < 2:
            return 8
        fc = buf[1]
        if request:
            if fc in (3, 4, 6, 5, 1, 2):
                return 8
            if fc in (15, 16):
                return 9 + buf[6] if len(buf) >= 7 else 7
            return len(buf) + 2 if len(buf) >= 4 else 4
        if fc & 0x80:
            return 5
        if fc in (3, 4):
            return 5 + buf[2] if len(buf) >= 3 else 3
        if fc in (6, 16):
            return 8
        return 5
    while time.time() < deadline:
        n = need()
        if len(buf) >= n:
            return buf[:n]
        r, _, _ = select.select([fd], [], [], max(0.0, deadline - time.time()))
        if not r:
            return None
        try:
            ch = os.read(fd, 512)
        except OSError:
            return None
        buf += ch
    return None


class RtuBus:
    def __init__(self, units, quirks, rec):
        self.units = units
        self.q = quirks
        self.rec = rec
        self.m, self.s, self.path = open_pty()
        self.stop = False
        self.bad_crc_left = 1 if quirks.get("bad_crc_first") else 0
        threading.Thread(target=self.loop, daemon=True).start()

    def loop(self):
        while not self.stop:
            fr = rtu_read_frame(self.m, time.time() + 0.5)
            if fr is None or len(fr) < 4:
                continue
            if crc16(fr[:-2]) != fr[-2:]:
                continue                 # a real slave ignores a frame with a bad CRC
            uid, fc = fr[0], fr[1]
            dev = self.units.get(uid) or self.units.get(None)
            if dev is None:
                continue                 # nobody on the bus with that address: silence
            with self.rec.lock:
                self.rec.requests += 1
            if fc == 16:
                data = fr[2:-2]
            else:
                data = fr[2:-2]
            r = dev.pdu(fc, data, self.rec, "rtu/%d" % uid)
            if r is None:
                continue
            time.sleep(0.01 + len(fr) * 11 / 9600.0 + self.q.get("delay_ms", 0) / 1000.0)
            out = bytes([uid]) + r
            out += crc16(out)
            if self.bad_crc_left:
                self.bad_crc_left -= 1
                out = out[:-1] + bytes([out[-1] ^ 0x5A])
            os.write(self.m, out)


# ------------------------------------------------------------------ device command
def run_product(argv, subst):
    argv = [subst.get(a, a) if a in subst else _sub(a, subst) for a in argv]
    p = subprocess.Popen(argv, stdin=sys.stdin, stdout=subprocess.PIPE, stderr=None)
    out, _ = p.communicate()
    return p.returncode, out


def _sub(a, subst):
    for k, v in subst.items():
        a = a.replace(k, v)
    return a


def cmd_device(opts, argv):
    q = json.load(open(opts["quirks"])) if opts.get("quirks") else {}
    rec = Record()
    subst = {}
    holders = []
    if opts.get("site"):
        site = json.load(open(opts["site"]))
        ports = {}
        for gw in site["gateways"]:
            units = {}
            for u in gw["units"]:
                img = {("holding", int(a)): v for a, v in u["image"]}
                units[int(u["unit"])] = Device(img, q, "%s/%d" % (gw["name"], int(u["unit"])))
            g = Gateway(gw["name"], units, q, rec)
            holders.append(g)
            ports[gw["ip"]] = g.port
        inv = open(opts["inventory"], encoding="utf-8").read().splitlines()
        out = []
        header = None
        for line in inv:
            if line.startswith("#") or not line.strip():
                out.append(line)
                continue
            cells = line.split(",")
            if header is None:
                header = cells
                out.append(line)
                continue
            row = dict(zip(header, cells))
            ip = row.get("gateway_ip")
            if ip in ports:
                row["gateway_ip"] = "127.0.0.1"
                row["port"] = str(ports[ip])
            out.append(",".join(row[h] for h in header))
        tmpd = opts.get("workdir") or tempfile.mkdtemp(prefix="qa_site_")
        sp = os.path.join(tmpd, os.path.basename(opts["inventory"]))
        if os.path.abspath(sp) == os.path.abspath(opts["inventory"]):
            sp = os.path.join(tmpd, "site-" + os.path.basename(opts["inventory"]))
        open(sp, "w", encoding="utf-8").write("\n".join(out) + "\n")
        subst["{SITE}"] = sp
    else:
        units = {}
        for spec in opts["image"]:
            if "=" in spec and spec.split("=", 1)[0].isdigit():
                u, path = spec.split("=", 1)
                units[int(u)] = Device(load_image(path), q, "unit/%s" % u)
            else:
                units[None] = Device(load_image(spec), q, "dev")
        if opts.get("rtu"):
            bus = RtuBus(units, q, rec)
            holders.append(bus)
            subst["{TTY}"] = bus.path
        else:
            g = Gateway("dev", units, q, rec)
            holders.append(g)
            subst["{PORT}"] = str(g.port)
            subst["{HOST}"] = "127.0.0.1"
    t0 = time.time()
    try:
        rc, out = run_product(argv, subst)
    except FileNotFoundError as e:
        sys.stderr.write("cannot start product: %s\n" % e)
        return 127
    el = time.time() - t0
    sys.stdout.buffer.write(out)
    sys.stdout.write("\n=== device record ===\n")
    r = json.loads(rec.as_json())
    r["elapsed_s"] = round(el, 2)
    sys.stdout.write(json.dumps(r, sort_keys=True) + "\n")
    sys.stdout.flush()
    for h in holders:
        h.stop = True
    return rc


# ------------------------------------------------------------------ probe command
def parse_probe(path):
    steps = []
    for line in open(path, encoding="utf-8"):
        line = line.split("#")[0].strip()
        if line:
            steps.append(line.split())
    return steps


def build_pdu(step):
    op = step[0]
    if op == "read":
        fc, unit, addr, cnt = (int(x, 0) for x in step[1:5])
        return unit, struct.pack(">BHH", fc, addr, cnt)
    if op == "write6":
        unit, addr, val = (int(x, 0) for x in step[1:4])
        return unit, struct.pack(">BHH", 6, addr, val & 0xFFFF)
    if op == "write16":
        unit, addr = int(step[1], 0), int(step[2], 0)
        vals = [int(x, 0) & 0xFFFF for x in step[3:]]
        return unit, struct.pack(">BHHB", 16, addr, len(vals), 2 * len(vals)) + b"".join(struct.pack(">H", v) for v in vals)
    if op == "raw":
        unit = int(step[1], 0)
        return unit, bytes.fromhex("".join(step[2:]))
    raise ValueError(op)


def fmt_resp(pdu):
    if pdu is None:
        return "no answer"
    if pdu[0] & 0x80:
        return "EXC %02d" % pdu[1]
    if pdu[0] in (3, 4):
        n = pdu[1] // 2
        return " ".join("%04X" % v for v in struct.unpack(">%dH" % n, pdu[2:2 + 2 * n]))
    return "ok"


def tcp_exchange(sock, frames, timeout=3.0):
    """send all frames at once (pipelined), collect answers by transaction id"""
    sock.sendall(b"".join(frames))
    want = {struct.unpack(">H", f[:2])[0] for f in frames}
    got = {}
    buf = b""
    deadline = time.time() + timeout
    while want - set(got) and time.time() < deadline:
        sock.settimeout(max(0.05, deadline - time.time()))
        try:
            ch = sock.recv(4096)
        except socket.timeout:
            break
        if not ch:
            break
        buf += ch
        while len(buf) >= 7:
            tid, pid, ln, uid = struct.unpack(">HHHB", buf[:7])
            if len(buf) < 6 + ln:
                break
            got[tid] = buf[7:6 + ln]
            buf = buf[6 + ln:]
    return got


def cmd_probe(opts, argv):
    steps = parse_probe(opts["probe"])
    subst = {}
    rtu = opts.get("rtu")
    if rtu:
        m, s, path = open_pty()
        subst["{TTY}"] = path
    else:
        tmp = socket.socket()
        tmp.bind(("127.0.0.1", 0))
        port = tmp.getsockname()[1]
        tmp.close()
        subst["{PORT}"] = str(port)
        subst["{HOST}"] = "127.0.0.1"
    argv = [_sub(a, subst) for a in argv]
    try:
        p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError as e:
        sys.stderr.write("cannot start simulator: %s\n" % e)
        return 127
    lines = ["step,request,result"]
    rc = 0
    try:
        if not rtu:
            sock = None
            deadline = time.time() + 25
            while time.time() < deadline and sock is None:
                if p.poll() is not None:
                    break
                try:
                    sock = socket.create_connection(("127.0.0.1", port), timeout=1)
                except OSError:
                    time.sleep(0.2)
            if sock is None:
                sys.stderr.write("simulator did not listen on port %d\n" % port)
                rc = 3
            else:
                tid = 1
                for i, st in enumerate(steps, 1):
                    if st[0] == "pipeline":       # pipeline N: the next N reads go out in one send
                        continue
                    if st[0] == "second_client":  # read on a second connection while the first stays open
                        s2 = socket.create_connection(("127.0.0.1", port), timeout=2)
                        unit, pdu = build_pdu(st[1:])
                        f = struct.pack(">HHHB", 0x4242, 0, len(pdu) + 1, unit) + pdu
                        got = tcp_exchange(s2, [f])
                        s2.close()
                        lines.append("%d,%s,%s" % (i, " ".join(st), fmt_resp(got.get(0x4242))))
                        continue
                    group = [st]
                    if i > 1 and steps[i - 2][0] == "pipeline":
                        pass
                    unit, pdu = build_pdu(st)
                    f = struct.pack(">HHHB", tid, 0, len(pdu) + 1, unit) + pdu
                    frames = [f]
                    tids = [tid]
                    tid += 1
                    if i > 1 and steps[i - 2][0] == "pipeline":
                        unit2, pdu2 = build_pdu(st)
                        f2 = struct.pack(">HHHB", tid, 0, len(pdu2) + 1, unit2) + pdu2
                        frames.append(f2)
                        tids.append(tid)
                        tid += 1
                    got = tcp_exchange(sock, frames)
                    res = " | ".join(fmt_resp(got.get(t)) for t in tids)
                    if len(tids) > 1:
                        res += " | tids %s" % ("matched" if all(t in got for t in tids) else "missing")
                    lines.append("%d,%s,%s" % (i, " ".join(st), res))
                sock.close()
        else:
            time.sleep(1.0)
            for i, st in enumerate(steps, 1):
                if st[0] in ("pipeline", "second_client"):
                    continue
                unit, pdu = build_pdu(st)
                fr = bytes([unit]) + pdu
                fr += crc16(fr)
                resp = None
                for attempt in range(12 if i == 1 else 3):
                    os.write(m, fr)
                    got = rtu_read_frame(m, time.time() + 1.0, request=False)
                    if got is not None:
                        if crc16(got[:-2]) != got[-2:]:
                            resp = "bad crc"
                        else:
                            resp = fmt_resp(got[1:-2])
                        break
                lines.append("%d,%s,%s" % (i, " ".join(st), resp or "no answer"))
    finally:
        try:
            p.terminate()
            p.wait(timeout=3)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
    sys.stdout.write("\n".join(lines) + "\n")
    return rc


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("device", "probe") or "--" not in args:
        sys.stderr.write(__doc__)
        return 2
    cmd = args[0]
    cut = args.index("--")
    head, argv = args[1:cut], args[cut + 1:]
    opts = {"image": []}
    i = 0
    while i < len(head):
        k = head[i]
        if k in ("--rtu",):
            opts["rtu"] = True
            i += 1
            continue
        v = head[i + 1]
        if k == "--image":
            opts["image"].append(v)
        else:
            opts[k[2:]] = v
        i += 2
    try:
        return cmd_device(opts, argv) if cmd == "device" else cmd_probe(opts, argv)
    except Exception as e:   # never a Python traceback on stderr (it would read as a product crash)
        sys.stderr.write("qa_modbus: %s: %s\n" % (type(e).__name__, e))
        return 4


if __name__ == "__main__":
    sys.exit(main())
