"""What a telephone makes of it: ics.py WORKSPAN.SO SCRIPT NAME START STOP: runs the script, takes calendar_ics(...) apart. One line per event."""
import re
import sqlite3
import sys

so, script, *args = sys.argv[1:]
sys.stdout.reconfigure(encoding="utf-8")


def get():
    c = sqlite3.connect(":memory:", isolation_level=None)
    c.enable_load_extension(True)
    c.load_extension(so)
    c.execute(open(script, encoding="utf-8").read())
    return c.execute("SELECT calendar_ics(?, ?, ?)", args).fetchone()[0]


s = get()
bad = []
if s != get():
    bad.append("the second time it is another file")
if not s.endswith("\r\n") or "\n" in s.replace("\r\n", ""):
    bad.append("ends of lines")
raw = s.split("\r\n")[:-1]
if any(len(x.encode()) > 75 for x in raw):
    bad.append("a line longer than 75 bytes")
lines = []
for x in raw:
    if x[:1] in (" ", "\t"):
        lines[-1] += x[1:]
    else:
        lines.append(x)
if lines[0] != "BEGIN:VCALENDAR" or lines[-1] != "END:VCALENDAR" or "VERSION:2.0" not in lines or not any(x.startswith("PRODID:") and len(x) > 7 for x in lines):
    bad.append("the frame")
ev, uid, cur = [], [], None
for x in lines:
    k, _, v = x.partition(":")
    if x == "BEGIN:VEVENT":
        cur = {}
    elif x == "END:VEVENT":
        ev.append(cur)
        cur = None
    elif cur is not None:
        if k in cur:
            bad.append(f"{k} twice")
        cur[k] = v
for e in ev:
    uid.append(e.get("UID"))
    t = e.get("DTSTART") or e.get("DTSTART;VALUE=DATE", "") + "T000000"
    if e.get("DTSTAMP") != t + "Z":
        bad.append(f"DTSTAMP {e.get('DTSTAMP')}")
    name = re.sub(r"\\(.)", lambda m: "\n" if m[1] in "nN" else m[1], e.get("SUMMARY", ""))
    if re.search(r"(?<!\\)(?:\\\\)*[,;]", e.get("SUMMARY", "")):
        bad.append("a comma without a backslash")
    print(e.get("DTSTART") or e.get("DTSTART;VALUE=DATE"), e.get("DTEND", "all day"), name, sep=" | ")
if None in uid or len(set(uid)) != len(uid):
    bad.append("UID")
print("events", len(ev), "problems", "; ".join(sorted(set(bad))) or "none")
