#!/usr/bin/env python3
"""Write DIR/inhoud.txt: sha256, size and name of every *.mbox in DIR (the s8 bulk folders), in name order.
    python3 -I gen/bulk_index.py samples/bulk      (after mailgen.py --bulk samples/bulk ...)"""
import hashlib, os, sys
d = sys.argv[1]
out = ["Inhoud van deze map (sha256, bytes, bestand) - kopie van de mailboxen van de andere pc's\n"]
for n in sorted(f for f in os.listdir(d) if f.endswith(".mbox")):
    h = hashlib.sha256()
    with open(os.path.join(d, n), "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    out.append(f"{h.hexdigest()}  {os.path.getsize(os.path.join(d, n))}  {n}\n")
open(os.path.join(d, "inhoud.txt"), "w").write("".join(out))
