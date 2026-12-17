"""A script of SQL through Python's sqlite3 with the extension: ask.py WORKSPAN.SO SCRIPT [DB] [ro]
One line per row, columns with |, NULL as NULL; an error is a line that begins with `error: `, and the script goes on.
`.fails`: the next statement has to fail, whatever it says. `.reopen` closes the database and opens it again; `.plain` goes on without the extension."""
import re
import sqlite3
import sys

so, script, *rest = sys.argv[1:]
db = rest[0] if rest else ":memory:"
ro = "ro" in rest[1:]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def connect(ext=True):
    c = sqlite3.connect(f"file:{db}?mode=ro" if ro else db, uri=ro, isolation_level=None)
    if ext:
        c.enable_load_extension(True)
        c.load_extension(so)
        c.enable_load_extension(False)
    return c


def show(x):
    if x is None:
        return "NULL"
    if isinstance(x, float):
        return f"{x:.6f}".rstrip("0").rstrip(".") + ("" if x != int(x) else ".0")
    if isinstance(x, bytes):
        return "x'" + x.hex() + "'"
    return str(x)


c = connect()
part = ""
fails = False
for ln in open(script, encoding="utf-8"):
    if not part and ln.strip() in (".reopen", ".plain"):
        c.close()
        c = connect(ln.strip() == ".reopen")
        continue
    if not part and ln.strip() == ".fails":
        fails = True
        continue
    if not part and (not ln.strip() or ln.startswith("--")):
        if ln.startswith("-- "):
            print(ln.strip())
        continue
    part += ln
    if not sqlite3.complete_statement(part):
        continue
    try:
        for r in c.execute(part):
            print("|".join(map(show, r)))
    except sqlite3.Error as e:
        print("an error, as it should be" if fails else "error: " + re.sub(r"\s+", " ", str(e)))
    except UnicodeEncodeError:
        print("error: not a text")
    else:
        if fails:
            print("that should not have worked")
    part, fails = "", False
if part.strip():
    print("error: the script ends in the middle")
c.close()
