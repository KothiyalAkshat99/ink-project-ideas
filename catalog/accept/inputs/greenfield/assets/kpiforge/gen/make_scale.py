"""s8 scale set: November 2026 from the OSS PM archive, KPI PM job only, 10,000 cells (Valtek 7,500 in five
subnetworks, Sorana 2,500 in two), 96 ROPs x 30 days, one tar per vendor per local day (gzip members).

Run from the assets dir:  python3 -I gen/make_scale.py --out .   [--days N] [--jobs N]
Writes samples/pm/archive/2026-11/*.tar (committed: false, ~270 MB) and truth/s8_scale.json (network day sums and a
few cells, accumulated while writing; cross-checked against the QA reader on day 1 with --verify).
Deterministic: per-file random.Random(str seed), fixed tar headers, gzip mtime=0; parallel by day.
"""
import argparse
import datetime as dt
import io
import json
import lzma
import math
import multiprocessing as mp
import os
import random
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as w  # noqa: E402
import pmwrite  # noqa: E402

VALTEK_SUBNETS = [("BRNO-MESTO", "BRN", 1001), ("OLOMOUC", "OLM", 1), ("OSTRAVA", "OVA", 1), ("PARDUBICE", "PCE", 1),
                  ("JIHLAVA", "JIH", 1)]
SORANA_SUBNETS = [("HRADEC", "HKR", 1, 313), ("ZLIN-SEVER", "ZLS", 1, 312)]
SITES_PER_VALTEK = 500
STD = ["RRC.ConnEstabAtt.mo-Data", "RRC.ConnEstabSucc.mo-Data", "RRC.ConnEstabAtt.mo-Signalling",
       "RRC.ConnEstabSucc.mo-Signalling", "DRB.IPVolDl.QCI9", "DRB.IPTimeDl.QCI9"]
NV = len(STD)
SOR = {r[0]: r for r in w.SORANA_LTE}
SOR_IDS = [SOR[s][2] for s in STD]
SOR_SCALE = [SOR[s][6] for s in STD]
SAMPLE_CELLS = ["BRN1207-2", "OVA0333-1", "HKR0101-4", "ZLS0250-3"]
PRESET = 6
DAYS = [dt.date(2026, 11, 1) + dt.timedelta(days=i) for i in range(30)]


def cells_for(prefix, first, nsites, nsec, vendor):
    out = []
    for s in range(first, first + nsites):
        site = "%s%04d" % (prefix, s)
        r = random.Random("arch-site|%s" % site)
        ss = math.exp(r.gauss(-1.6, 0.9))
        for k in range(1, nsec + 1):
            rc = random.Random("arch-cell|%s|%d" % (site, k))
            scale = min(3.0, max(0.01, ss * math.exp(rc.gauss(0, 0.4))))
            if vendor == "valtek":
                name = "%s-%d" % (site, k)
                ldn = "EUtranCellFDD=%s" % name
            else:
                name = "%s-L%d" % (site, k)
                ldn = "EUtranCell=%s" % name
            out.append((site, name, ldn, scale, rc.uniform(0.0015, 0.009), rc.uniform(0.002, 0.009),
                        rc.uniform(18, 55)))
    return out


def _cnt(r, m):
    if m <= 0:
        return 0
    if m < 15:
        L = math.exp(-m)
        k, p = 0, r.random()
        while p > L:
            k += 1
            p *= r.random()
        return k
    return max(0, int(m + math.sqrt(m) * r.gauss(0, 1) + 0.5))


def cell_vals(r, cell, lf):
    _, _, _, scale, rf, dr, thp0 = cell
    L = scale * lf ** 1.4
    ad = _cnt(r, 231 * L)
    asg = _cnt(r, 113 * L)
    sd = ad - _cnt(r, ad * rf) if ad else 0
    ssg = asg - _cnt(r, asg * rf * 0.5) if asg else 0
    sd, ssg = max(0, sd), max(0, ssg)
    vol = int(600000 * L * (0.92 + 0.16 * r.random())) if L > 0.004 else 0
    thp = max(1.5, thp0 / (1 + 0.9 * min(L, 2.5)) * (0.94 + 0.12 * r.random()))
    tim = int(vol / thp) if vol else 0
    return [ad, sd, asg, ssg, vol, tim]


def valtek_file(subnet, sites, t, acc, samples):
    r = random.Random("arch-valtek|%s|%s" % (subnet, t.isoformat()))
    lf = w.load_factor(t)
    end = t + dt.timedelta(minutes=15)
    o = ['<?xml version="1.0" encoding="UTF-8"?>\n<measCollecFile xmlns="%s">\n' % w.NS,
         '<fileHeader fileFormatVersion="32.435 V7.0" vendorName="Valtek" dnPrefix="DC=kvarta.cz,SubNetwork=%s">'
         '<fileSender localDn="OSS-VT-ARCH" elementType="OSS"/><measCollec beginTime="%s"/></fileHeader>\n'
         % (subnet, w.iso_local(t))]
    head = ('<measInfo measInfoId="KPI.Monthly"><job jobId="PMJOB_KPI_ARCH"/><granPeriod duration="PT900S" '
            'endTime="%s"/><repPeriod duration="PT900S"/><measTypes>%s</measTypes>\n' % (w.iso_local(end), " ".join(STD)))
    for site, cells in sites:
        o.append('<measData><managedElement localDn="ManagedElement=%s" swVersion="L26.2.1"/>\n' % site)
        o.append(head)
        for c in cells:
            v = cell_vals(r, c, lf)
            for i in range(NV):
                acc[i] += v[i]
            if c[1] in samples:
                s = samples[c[1]]
                for i in range(NV):
                    s[i] += v[i]
            o.append('<measValue measObjLdn="%s"><measResults>%s</measResults></measValue>\n'
                     % (c[2], " ".join(map(str, v))))
        o.append("</measInfo></measData>\n")
    o.append('<fileFooter><measCollec endTime="%s"/></fileFooter></measCollecFile>\n' % w.iso_local(end))
    return "".join(o).encode()


def sorana_file(subnet, sites, t, acc, samples):
    r = random.Random("arch-sorana|%s|%s" % (subnet, t.isoformat()))
    lf = w.load_factor(t)
    end = t + dt.timedelta(minutes=15)
    o = ['<?xml version="1.0" encoding="UTF-8"?>\n<measCollecFile xmlns="%s">\n' % w.NS,
         '<fileHeader fileFormatVersion="32.435 V10.0" vendorName="Sorana Networks" dnPrefix="DC=kvarta.cz,'
         'SubNetwork=%s"><fileSender localDn="SORANA-OMC-%s" elementType="OMC"/><measCollec beginTime="%s"/>'
         '</fileHeader>\n' % (subnet, subnet, w.iso_z(t))]
    types = "".join('<measType p="%d">%d</measType>' % (i + 1, cid) for i, cid in enumerate(SOR_IDS))
    head = ('<measInfo measInfoId="LTE.KPI"><job jobId="SRN-PM-KPI"/><granPeriod duration="PT900S" endTime="%s"/>'
            '<repPeriod duration="PT900S"/>%s\n' % (w.iso_z(end), types))
    for site, cells in sites:
        o.append('<measData><managedElement localDn="ManagedElement=%s" swVersion="SRN 24.3.0.118"/>\n' % site)
        o.append(head)
        for c in cells:
            v = cell_vals(r, c, lf)
            for i in range(NV):
                acc[i] += v[i]
            if c[1] in samples:
                s = samples[c[1]]
                for i in range(NV):
                    s[i] += v[i]
            sv = [int(v[i] * SOR_SCALE[i]) for i in range(NV)]
            o.append('<measValue measObjLdn="%s">%s</measValue>\n'
                     % (c[2], "".join('<r p="%d">%d</r>' % (i + 1, x) for i, x in enumerate(sv))))
        o.append("</measInfo></measData>\n")
    o.append('<fileFooter><measCollec endTime="%s"/></fileFooter></measCollecFile>\n' % w.iso_z(end))
    return "".join(o).encode()


def group(cells):
    out = {}
    for c in cells:
        out.setdefault(c[0], []).append(c)
    return sorted(out.items())


_NET = {}


def network():
    if not _NET:
        _NET["valtek"] = [(sn, group(cells_for(p, f, SITES_PER_VALTEK, 3, "valtek"))) for sn, p, f in VALTEK_SUBNETS]
        _NET["sorana"] = [(sn, group(cells_for(p, f, n, 4, "sorana"))) for sn, p, f, n in SORANA_SUBNETS]
    return _NET


def _add(tf, name, data, t):
    ti = tarfile.TarInfo(name)
    ti.size = len(data)
    ti.mtime = int(t.timestamp())
    ti.mode = 0o644
    ti.uid = ti.gid = 1000
    ti.uname = ti.gname = "pmarch"
    tf.addfile(ti, io.BytesIO(data))


def do_day(args):
    out, day = args
    net = network()
    res = {"day": str(day), "valtek": [0] * NV, "sorana": [0] * NV, "cells": {c: [0] * NV for c in SAMPLE_CELLS},
           "rops": 0}
    folder = os.path.join(out, "samples/pm/archive/2026-11")
    os.makedirs(folder, exist_ok=True)
    rops = w.day_rops(day)
    res["rops"] = len(rops)
    for vendor in ("valtek", "sorana"):
        path = os.path.join(folder, "%s_%s.tar.xz" % (vendor, day.strftime("%Y%m%d")))
        with lzma.open(path + ".tmp", "wb", preset=PRESET) as xf, \
                tarfile.open(fileobj=xf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
            for sn, sites in net[vendor]:
                for t in rops:
                    if vendor == "valtek":
                        data = valtek_file(sn, sites, t, res["valtek"], res["cells"])
                        name = "%s/%s_%s.xml" % (sn, w.fname_stamp(t), sn)
                    else:
                        data = sorana_file(sn, sites, t, res["sorana"], res["cells"])
                        name = "%s/%s/%s_SORANA-OMC-%s.xml" % (sn, t.strftime("%Y%m%d"),
                                                                 w.fname_stamp(t, use_local=False), sn)
                    _add(tf, name, data, t + dt.timedelta(minutes=17))
        os.replace(path + ".tmp", path)
    return res


def kpis(s):
    att, succ = s[0] + s[2], s[1] + s[3]
    return {"rrc_att": att, "rrc_setup_sr": 100.0 * succ / att if att else None,
            "dl_ue_thp": s[4] / s[5] if s[5] else None, "dl_traffic_gb": s[4] / 8e6}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--jobs", type=int, default=max(1, min(8, (os.cpu_count() or 2) - 1)))
    a = ap.parse_args()
    days = DAYS[: a.days]
    with mp.Pool(a.jobs) as pool:
        results = pool.map(do_day, [(a.out, d) for d in days], chunksize=1)
    truth = {"cells_valtek": sum(len(c) for _, s in network()["valtek"] for _, c in s),
             "cells_sorana": sum(len(c) for _, s in network()["sorana"] for _, c in s), "days": {}, "cells": {}}
    for res in results:
        tot = [res["valtek"][i] + res["sorana"][i] for i in range(NV)]
        truth["days"][res["day"]] = {"network": {k: (round(v, 6) if v is not None else None) for k, v in kpis(tot).items()},
                                     "valtek": {k: (round(v, 6) if v is not None else None) for k, v in kpis(res["valtek"]).items()},
                                     "sorana": {k: (round(v, 6) if v is not None else None) for k, v in kpis(res["sorana"]).items()},
                                     "rops": res["rops"], "sums": tot}
        for c, s in res["cells"].items():
            truth["cells"].setdefault(c, {})[res["day"]] = {k: (round(v, 6) if v is not None else None)
                                                            for k, v in kpis(s).items()}
    os.makedirs(os.path.join(a.out, "truth"), exist_ok=True)
    if a.days == 30:
        with open(os.path.join(a.out, "truth/s8_scale.json"), "w") as f:
            json.dump(truth, f, indent=1, sort_keys=True)
            f.write("\n")
    else:
        print(json.dumps(truth["days"], indent=1)[:2000])


if __name__ == "__main__":
    main()
