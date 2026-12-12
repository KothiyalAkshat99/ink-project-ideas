"""TS 32.435 measCollec writers for the two fictional vendors (QA side, stdlib only, deterministic bytes)."""
import datetime as dt
import gzip
import random

import world as w

XML_HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n'


def gz(data):
    return gzip.compress(data, compresslevel=6, mtime=0)


def _site_label(site):
    places = ["Komárov", "Přízřenice", "Modřice", "Horní Heršpice", "Chrlice", "Tuřany", "Holásky", "Slatina",
              "Líšeň", "Vinohrady", "Židenice", "Černovice", "Bohunice", "Starý Lískovec", "Nový Lískovec",
              "Kohoutovice", "Žebětín", "Bystrc", "Kníničky", "Komín", "Žabovřesky", "Královo Pole", "Řečkovice",
              "Medlánky", "Ivanovice", "Jehnice", "Ořešín", "Útěchov", "Soběšice", "Lesná", "Obřany", "Maloměřice",
              "Zlín Jižní Svahy", "Malenovice", "Otrokovice", "Napajedla", "Vizovice", "Fryšták", "Holešov",
              "Luhačovice", "Slušovice", "Kroměříž", "Uherské Hradiště", "Staré Město", "Kunovice", "Hulín"]
    n = int(site[-4:])
    return "%s %s" % (site, places[n % len(places)])


def valtek_rop(subnet, sites, t_utc, seed, event=None, job="PMJOB_KPI_15", sw="L26.2.1", infos=None,
               values_fn=None):
    """One Valtek ROP file (list flavour) for all sites of a subnetwork. sites: [(site, [Cell])].
    event(cell, t) -> dict with optional keys: mods, nil (set of measInfoIds), suspect (bool);
    event(site_name, t) returning {'absent': True} drops the site's measData."""
    infos = infos or w.VALTEK_INFOS
    r = random.Random("valtek|%s|%s|%s" % (seed, subnet, t_utc.isoformat()))
    lf = w.load_factor(t_utc)
    end = t_utc + dt.timedelta(minutes=15)
    out = [XML_HEAD, '<?xml-stylesheet type="text/xsl" href="MeasDataCollection.xsl"?>\n',
           '<measCollecFile xmlns="%s">\n' % w.NS,
           '  <fileHeader fileFormatVersion="32.435 V7.0" vendorName="Valtek" dnPrefix="DC=kvarta.cz,SubNetwork=%s">\n'
           % subnet,
           '    <fileSender localDn="OSS-VT-%s" elementType="OSS"/>\n' % subnet.split("-")[0],
           '    <measCollec beginTime="%s"/>\n' % w.iso_local(t_utc), "  </fileHeader>\n"]
    for site, cells in sites:
        se = event(site, t_utc) if event else None
        vals = {}
        for c in cells:
            ev = (event(c, t_utc) if event else None) or {}
            vals[c.cell] = (values_fn or w.lte_values)(r, c, lf, ev.get("mods")), ev
        if se and se.get("absent"):
            continue
        out.append("  <measData>\n")
        out.append('    <managedElement localDn="ManagedElement=%s" userLabel="%s" swVersion="%s"/>\n'
                   % (site, _site_label(site), (se or {}).get("sw", sw)))
        for info_id, counters in infos:
            out.append('    <measInfo measInfoId="%s">\n' % info_id)
            out.append('      <job jobId="%s"/>\n' % job)
            out.append('      <granPeriod duration="PT900S" endTime="%s"/>\n' % w.iso_local(end))
            out.append('      <repPeriod duration="PT900S"/>\n')
            out.append("      <measTypes>%s</measTypes>\n" % " ".join(counters))
            for c in cells:
                v, ev = vals[c.cell]
                if info_id in ev.get("nil", ()):
                    res = " ".join("NIL" for _ in counters)
                else:
                    res = " ".join(w.fmt(v[k]) for k in counters)
                out.append('      <measValue measObjLdn="%s">\n' % c.ldn)
                out.append("        <measResults>%s</measResults>\n" % res)
                out.append("        <suspect>%s</suspect>\n" % ("true" if ev.get("suspect") else "false"))
                out.append("      </measValue>\n")
            out.append("    </measInfo>\n")
        out.append("  </measData>\n")
    out.append('  <fileFooter>\n    <measCollec endTime="%s"/>\n  </fileFooter>\n</measCollecFile>\n' % w.iso_local(end))
    return "".join(out).encode("utf-8")


def _shuffled_p(n, info_id):
    """Sorana writes the measType list of some measInfos out of p order (p is what links r to measType)."""
    order = list(range(1, n + 1))
    if info_id in ("LTE.ERAB", "NR.ENDC"):
        k = n // 3 or 1
        order = order[k:] + order[:k]
        order = order[::2] + order[1::2]
    return order


def sorana_rop(subnet, sites, t_utc, seed, event=None, sw="SRN 24.3.0.118"):
    """One Sorana ROP file (p flavour, numeric counter ids, UTC times) for all sites of a subnetwork.
    sites: [(site, [Cell])] with LTE and NR cells."""
    r = random.Random("sorana|%s|%s|%s" % (seed, subnet, t_utc.isoformat()))
    lf = w.load_factor(t_utc)
    end = t_utc + dt.timedelta(minutes=15)
    out = [XML_HEAD, '<measCollecFile xmlns="%s">\n' % w.NS,
           '<fileHeader fileFormatVersion="32.435 V10.0" vendorName="Sorana Networks" dnPrefix="DC=kvarta.cz,'
           'SubNetwork=%s"><fileSender localDn="SORANA-OMC-%s" elementType="OMC"/><measCollec beginTime="%s"/>'
           '</fileHeader>\n' % (subnet, subnet, w.iso_z(t_utc))]
    for site, cells in sites:
        se = event(site, t_utc) if event else None
        lte = [c for c in cells if c.tech == "LTE"]
        nr = [c for c in cells if c.tech == "NR"]
        vals = {}
        for c in cells:
            ev = (event(c, t_utc) if event else None) or {}
            if c.tech == "LTE":
                std = w.lte_values(r, c, lf, ev.get("mods"))
                v = {}
                for (s, name, cid, unit, typ, desc, scale) in w.SORANA_LTE:
                    x = std[s]
                    v[cid] = int(round(x * scale)) if scale != 1.0 else x
            else:
                nv = w.nr_values(r, c, lf, ev.get("mods"))
                v = {cid: nv[name] for (name, cid, unit, typ, desc) in w.SORANA_NR}
            vals[c.cell] = v, ev
        if se and se.get("absent"):
            continue
        out.append('<measData><managedElement localDn="ManagedElement=%s" swVersion="%s"/>\n' % (site, sw))
        groups = [(i, [(row[2]) for row in rows], lte) for i, rows in w.SORANA_LTE_INFOS] + \
                 [(i, [row[1] for row in rows], nr) for i, rows in w.SORANA_NR_INFOS]
        for info_id, ids, objs in groups:
            if not objs:
                continue
            out.append('<measInfo measInfoId="%s"><job jobId="SRN-PM-%s"/><granPeriod duration="PT900S" endTime="%s"/>'
                       '<repPeriod duration="PT900S"/>\n' % (info_id, "NR" if info_id.startswith("NR") else "LTE",
                                                             w.iso_z(end)))
            for p in _shuffled_p(len(ids), info_id):
                out.append('<measType p="%d">%d</measType>' % (p, ids[p - 1]))
            out.append("\n")
            for c in objs:
                v, ev = vals[c.cell]
                out.append('<measValue measObjLdn="%s">' % c.ldn)
                nil = info_id in ev.get("nil", ())
                for p, cid in enumerate(ids, 1):
                    out.append('<r p="%d">%s</r>' % (p, "NIL" if nil else w.fmt(v[cid])))
                if ev.get("suspect"):
                    out.append("<suspect>true</suspect>")
                out.append("</measValue>\n")
            out.append("</measInfo>\n")
        out.append("</measData>\n")
    out.append('<fileFooter><measCollec endTime="%s"/></fileFooter>\n</measCollecFile>\n' % w.iso_z(end))
    return "".join(out).encode("utf-8")
