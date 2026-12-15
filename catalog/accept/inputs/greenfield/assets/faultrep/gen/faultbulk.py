"""faultrep s9: a decade sample of the recordings archive (6,000 + 40 SEL-751 recordings, ~60 MB, not committed).

Short BINARY recordings (0.3 s) at Elmwood and Harlow Road, 2016-11 .. 2026-10, plus the archive server's file
listings: manifest_2026-10.csv (6,000 files) and manifest_2026-11.csv (the same plus 40 November files).
"""
import csv
import io
import shutil
import tarfile
import datetime as dt
import json
import os
import random
from pathlib import Path


def _epoch(d):
    return int((d - dt.datetime(1970, 1, 1)).total_seconds())


def write_bulk(folder, g, truth=None, write=True):
    Rec, T = g["Rec"], g["T"]
    rng = random.Random(9090)
    folder = Path(folder)
    feeders = [f"{st}-F{k:02d}" for st in ("EWD", "HRD") for k in range(1, 7)]
    types = ["AG", "BG", "CG", "AB", "BC", "CA", "ABC"]
    t0 = dt.datetime(2016, 11, 1)
    span = (dt.datetime(2026, 11, 1) - t0).total_seconds()
    recs = []
    seen = set()
    for k in range(6040):
        if k < 6000:
            x = t0 + dt.timedelta(seconds=rng.uniform(0, span))
        else:
            x = dt.datetime(2026, 11, 1) + dt.timedelta(seconds=rng.uniform(0, 25 * 86400))
        x = x.replace(microsecond=(x.microsecond // 1000) * 1000)
        rid = rng.choice(feeders)
        while (rid, x.strftime("%Y%m%d%H%M")) in seen:
            x += dt.timedelta(minutes=3)
        seen.add((rid, x.strftime("%Y%m%d%H%M")))
        kind = "fault" if rng.random() < 0.8 else "manual"
        st = x.strftime("%Y-%m-%d %H:%M:%S.%f")
        if kind == "fault":
            ft = rng.choice(types)
            i_f = rng.choice([4000, 4500, 5200, 6000])
            r = Rec(f"bk{k:05d}", rid, T(st), "fault", ft, float(i_f), 240.0, 0.1005, 0.1005 + 0.020,
                    round(rng.gauss(0.050, 0.0015), 4), 0.3, "bin1999")
        else:
            r = Rec(f"bk{k:05d}", rid, T(st), "manual", length=0.3, fmt="bin1999", load=240.0)
        r._new = k >= 6000
        recs.append(r)
    listing = []
    tmp = folder / ".build"
    for r in (recs if write else []):
        sub = tmp / "archive_sample" / r.start.strftime("%Y") / r.start.strftime("%m")
        g["write_rec"](r, sub)
        for ext in (".cfg", ".dat"):
            p = sub / f"{r.stem}{ext}"
            mt = r.start + dt.timedelta(minutes=2)
            listing.append((p.relative_to(tmp / "archive_sample").as_posix(), p.stat().st_size,
                            mt.strftime("%Y-%m-%d %H:%M:%S"), r._new, p))
    if write:
        mans = {}
        for name, incl in (("manifest_2026-10.csv", False), ("manifest_2026-11.csv", True)):
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["path", "bytes", "modified"])
            for rel, b, m, new, _ in listing:
                if incl or not new:
                    w.writerow([rel, b, m])
            mans[name] = buf.getvalue().encode()
        folder.mkdir(parents=True, exist_ok=True)
        with tarfile.open(folder / "archive_sample_2016-2026.tar", "w", format=tarfile.GNU_FORMAT) as tf:
            def add(name, data, mtime):
                ti = tarfile.TarInfo("archive_sample/" + name)
                ti.size, ti.mtime, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname = len(data), mtime, 0o644, 0, 0, "", ""
                tf.addfile(ti, io.BytesIO(data))
            base = _epoch(dt.datetime(2026, 11, 26))
            for name, data in mans.items():
                add(name, data, base)
            for rel, b, m, new, p in sorted(listing):
                add(rel, p.read_bytes(), _epoch(dt.datetime.strptime(m, "%Y-%m-%d %H:%M:%S")))
        shutil.rmtree(tmp)
    n_fault = sum(1 for r in recs if r.kind == "fault" and not r._new)
    if truth:
        Path(truth).mkdir(parents=True, exist_ok=True)
        (Path(truth) / "s9_bulk.json").write_text(json.dumps(dict(
            recordings_oct=6000, recordings_nov=6040, new_in_nov=40, fault_recordings_oct=n_fault), indent=1) + "\n")
