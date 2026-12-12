"""QA reference reader for TS 32.435 measCollec files (both flavours), stdlib only.

Yields one record per (measValue): dict(vendor, site, cell, tech, begin (aware UTC datetime), info, values
{name: float|None}, suspect, file). Sorana numeric ids are resolved through the Sorana counter reference CSV and the
persona's mapping draft (standard name, factor) when given.
"""
import csv
import datetime as dt
import gzip
import io
import os
import re
import tarfile
import xml.etree.ElementTree as ET

NS = "{http://www.3gpp.org/ftp/specs/archive/32_series/32.435#measCollec}"
UTC = dt.timezone.utc


def parse_time(s):
    s = s.replace("Z", "+00:00")
    return dt.datetime.fromisoformat(s).astimezone(UTC)


def load_sorana_dictionary(path):
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            out[row["counter_id"]] = row
    return out


def load_mapping(path):
    """sorana counter name -> (standard name, factor)."""
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        rows = [l for l in f if not l.startswith("#")]
    for row in csv.DictReader(rows, delimiter=";"):
        if row.get("sorana_counter", "").strip():
            out[row["sorana_counter"].strip()] = (row["standard_counter"].strip(), float(row["factor"] or 1))
    return out


def _num(t):
    t = t.strip()
    if t == "NIL" or t == "":
        return None
    return float(t)


def read_bytes(data, name, sor_dict=None, mapping=None):
    if name.endswith(".gz"):
        data = gzip.decompress(data)
    root = ET.fromstring(data)
    hdr = root.find(NS + "fileHeader")
    vendor = hdr.get("vendorName")
    for md in root.findall(NS + "measData"):
        me = md.find(NS + "managedElement").get("localDn")
        site = me.split("=", 1)[1]
        for mi in md.findall(NS + "measInfo"):
            gp = mi.find(NS + "granPeriod")
            end = parse_time(gp.get("endTime"))
            dur = int(re.match(r"PT(\d+)S", gp.get("duration")).group(1))
            begin = end - dt.timedelta(seconds=dur)
            info = mi.get("measInfoId")
            lst = mi.find(NS + "measTypes")
            if lst is not None:
                types = lst.text.split()
                ptypes = None
            else:
                ptypes = {mt.get("p"): mt.text.strip() for mt in mi.findall(NS + "measType")}
            for mv in mi.findall(NS + "measValue"):
                ldn = mv.get("measObjLdn")
                cell = ldn.split(",")[-1].split("=", 1)[1]
                tech = "NR" if "NRCell" in ldn else "LTE"
                sus = mv.find(NS + "suspect")
                suspect = sus is not None and sus.text.strip() == "true"
                vals = {}
                if ptypes is None:
                    res = mv.find(NS + "measResults").text.split()
                    for n, x in zip(types, res):
                        vals[n] = _num(x)
                else:
                    for rr in mv.findall(NS + "r"):
                        cid = ptypes[rr.get("p")]
                        x = _num(rr.text or "")
                        name_ = cid
                        if sor_dict is not None and cid in sor_dict:
                            name_ = sor_dict[cid]["counter_name"]
                        if mapping is not None and name_ in mapping:
                            std, f = mapping[name_]
                            vals[std] = None if x is None else x * f
                        else:
                            vals[name_] = x
                yield {"vendor": vendor, "site": site, "cell": cell, "tech": tech, "begin": begin, "info": info,
                       "values": vals, "suspect": suspect, "file": name}


def read_path(path, sor_dict=None, mapping=None):
    with open(path, "rb") as f:
        data = f.read()
    yield from read_bytes(data, os.path.basename(path), sor_dict, mapping)


def read_tar(path, sor_dict=None, mapping=None):
    with tarfile.open(path) as tf:
        for m in tf.getmembers():
            if m.isfile() and (m.name.endswith(".xml") or m.name.endswith(".xml.gz")):
                yield from read_bytes(tf.extractfile(m).read(), os.path.basename(m.name), sor_dict, mapping)


def pm_files(folder):
    out = []
    for dp, dn, fn in os.walk(folder):
        for f in fn:
            if f.startswith("A") and (f.endswith(".xml") or f.endswith(".xml.gz")):
                out.append(os.path.join(dp, f))
    return sorted(out)
