"""Cut a region out of FCC ULS microwave files and strip every personal field.

Kept record types: HD, EN, LO, AN, FR, PA, EM (real pipe-delimited ULS layout, field count unchanged).
Blanked (1-based ULS field numbers):
  HD 31-35 certifier first name, middle initial, last name, suffix, title; 36-42 applicant demographic flags.
  EN only entity_type 'L' rows are kept (contact rows CL/CE/... dropped). 7 licensee_id, 9-23 first/mi/last/suffix,
     phone, fax, email, street, city, state, zip, PO box, attention line, SGIN, FRN, 25 applicant_type_other are blanked;
     8 entity_name is replaced by the call sign (field 5).
  LO 12 location_address and 43 location_name blanked (site addresses / site names can name private landowners).
  AN 30 location_name blanked (same reason).
  FR, PA, EM: nothing personal; kept as is.
Licences kept: radio service CF, MG or MW, licence status A (weekly cut) and every licence a daily file touches
that has a location in the box or is already in the baseline cut.
Usage: python3 -I uls_strip.py SRC_DIR OUT_DIR S N W E [--daily BASE_DIR]
"""
import sys
from pathlib import Path

TYPES = ["HD", "EN", "LO", "AN", "FR", "PA", "EM"]
SERVICES = {"CF", "MG", "MW"}


def rows(path):
    if not path.exists():
        return
    with open(path, encoding="latin-1", newline="\n") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line:
                yield line.split("|")


def deg(d, m, s, h):
    try:
        v = float(d) + float(m or 0) / 60 + float(s or 0) / 3600
    except ValueError:
        return None
    return -v if h in ("S", "W") else v


def blank(r, lo, hi):
    for i in range(lo, hi + 1):
        if i - 1 < len(r):
            r[i - 1] = ""


def strip(t, r):
    r = list(r)
    if t == "HD":
        blank(r, 31, 42)
    elif t == "EN":
        cs = r[4]
        blank(r, 7, 7)
        blank(r, 9, 23)
        blank(r, 25, 25)
        r[7] = cs
    elif t == "LO":
        blank(r, 12, 12)
        blank(r, 43, 43)
    elif t == "AN":
        blank(r, 30, 30)
    return r


def cut(src, out, box, daily_base=None):
    s, n, w, e = box
    hd = {r[1]: r for r in rows(src / "HD.dat") if r[6] in SERVICES}
    base_ids = set()
    if daily_base:
        base_ids = {r[1] for r in rows(Path(daily_base) / "HD.dat")}
    keep = set()
    for r in rows(src / "LO.dat"):
        if r[1] not in hd:
            continue
        la, lo = deg(r[19], r[20], r[21], r[22]), deg(r[23], r[24], r[25], r[26])
        if la is not None and lo is not None and s <= la <= n and w <= lo <= e:
            keep.add(r[1])
    if daily_base:
        keep |= {u for u in hd if u in base_ids}
    else:
        keep = {u for u in keep if hd[u][5] == "A"}
    out.mkdir(parents=True, exist_ok=True)
    counts = {}
    for t in TYPES:
        lines = []
        for r in rows(src / f"{t}.dat"):
            if r[1] in keep and (t != "EN" or r[5] == "L"):
                lines.append("|".join(strip(t, r)))
        (out / f"{t}.dat").write_bytes(("\r\n".join(lines) + ("\r\n" if lines else "")).encode("latin-1"))
        counts[t] = len(lines)
    return keep, counts


if __name__ == "__main__":
    a = sys.argv[1:]
    daily = None
    if "--daily" in a:
        i = a.index("--daily"); daily = a[i + 1]; del a[i:i + 2]
    keep, counts = cut(Path(a[0]), Path(a[1]), tuple(float(x) for x in a[2:6]), daily)
    print(len(keep), counts)
