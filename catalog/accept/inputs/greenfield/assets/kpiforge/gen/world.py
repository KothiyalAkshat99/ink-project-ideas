"""World model for the kpiforge asset pack (QA side, stdlib only, deterministic).

Kvarta Mobile (fictional Czech operator), RAN performance team in Brno. Two fictional RAN vendors:
  * Valtek  - incumbent LTE vendor; TS 32.435 measCollec files in the older list flavour
              (<measTypes> name list + <measResults> value list), 3GPP TS 32.425 counter names plus VS.* ones,
              timestamps in local time with offset, one gzip file per ROP per OSS subnetwork.
  * Sorana  - swap vendor (LTE + NR NSA); newer flavour (<measType p="n"> + <r p="n">), numeric counter ids
              resolved through Sorana's counter reference, timestamps in UTC, volumes in bytes.
Every value is drawn from a per-file random.Random seeded with a string (stable across Python versions).
"""
import datetime as dt
import math
import random

UTC = dt.timezone.utc
NS = "http://www.3gpp.org/ftp/specs/archive/32_series/32.435#measCollec"


# ---------------------------------------------------------------- time (Europe/Prague rules, no tz database needed)
def _last_sunday(year, month):
    d = dt.date(year, month + 1, 1) - dt.timedelta(days=1) if month < 12 else dt.date(year, 12, 31)
    while d.weekday() != 6:
        d -= dt.timedelta(days=1)
    return d


def prague_offset(t_utc):
    """UTC offset (hours) in force in Prague at UTC instant t_utc (EU rule: 01:00 UTC last Sunday Mar/Oct)."""
    y = t_utc.year
    start = dt.datetime.combine(_last_sunday(y, 3), dt.time(1, 0), UTC)
    end = dt.datetime.combine(_last_sunday(y, 10), dt.time(1, 0), UTC)
    return 2 if start <= t_utc < end else 1


def local(t_utc):
    off = prague_offset(t_utc)
    return (t_utc + dt.timedelta(hours=off)).replace(tzinfo=dt.timezone(dt.timedelta(hours=off)))


def day_rops(day):
    """UTC begin instants of the 15-minute ROPs of one Prague local day (92, 96 or 100 of them)."""
    # local midnight -> UTC: try offsets
    out = []
    t = dt.datetime(day.year, day.month, day.day, tzinfo=UTC) - dt.timedelta(hours=3)
    while True:
        lt = local(t)
        if lt.date() == day:
            out.append(t)
        elif lt.date() > day:
            break
        t += dt.timedelta(minutes=15)
    return out


def iso_local(t_utc):
    return local(t_utc).isoformat()


def iso_z(t_utc):
    return t_utc.strftime("%Y-%m-%dT%H:%M:%SZ")


def fname_stamp(t_begin_utc, use_local=True):
    """TS 32.432 style 'A20261024.0000+0200-0015+0200' (each end with the offset in force at that instant)."""
    e = t_begin_utc + dt.timedelta(minutes=15)
    if use_local:
        b, en = local(t_begin_utc), local(e)
        return "A%s.%s%+03d00-%s%+03d00" % (b.strftime("%Y%m%d"), b.strftime("%H%M"), prague_offset(t_begin_utc),
                                            en.strftime("%H%M"), prague_offset(e))
    return "A%s.%s+0000-%s+0000" % (t_begin_utc.strftime("%Y%m%d"), t_begin_utc.strftime("%H%M"), e.strftime("%H%M"))


# ---------------------------------------------------------------- counters
CAUSES = ["emergency", "highPriorityAccess", "mt-Access", "mo-Signalling", "mo-Data", "mo-VoiceCall"]
CAUSE_W = {"emergency": 0.0015, "highPriorityAccess": 0.004, "mt-Access": 0.13, "mo-Signalling": 0.27,
           "mo-Data": 0.55, "mo-VoiceCall": 0.0445}
QCIS = ["QCI1", "QCI5", "QCI8", "QCI9"]

# Valtek full PM job: (measInfoId, [counters])
VALTEK_INFOS = [
    ("RRC.Estab", ["RRC.ConnEstabAtt.%s" % c for c in CAUSES] + ["RRC.ConnEstabAtt.Sum"]
     + ["RRC.ConnEstabSucc.%s" % c for c in CAUSES] + ["RRC.ConnEstabSucc.Sum", "VS.RRC.ConnEstabAtt.Reatt"]),
    ("RRC.Conn", ["RRC.ConnMean", "RRC.ConnMax"]),
    ("ERAB.Estab", ["ERAB.EstabInitAttNbr.%s" % q for q in QCIS] + ["ERAB.EstabInitAttNbr.Sum"]
     + ["ERAB.EstabInitSuccNbr.%s" % q for q in QCIS] + ["ERAB.EstabInitSuccNbr.Sum"]),
    ("ERAB.Rel", ["ERAB.RelNormalEnb.%s" % q for q in QCIS] + ["ERAB.RelAbnormalEnb.%s" % q for q in QCIS]
     + ["ERAB.RelAbnormalEnbAct.%s" % q for q in QCIS] + ["ERAB.RelMme.%s" % q for q in QCIS]),
    ("DRB", ["DRB.IPVolDl.%s" % q for q in QCIS] + ["DRB.IPTimeDl.%s" % q for q in QCIS]
     + ["DRB.IPVolUl.%s" % q for q in QCIS] + ["DRB.IPTimeUl.%s" % q for q in QCIS] + ["DRB.UEThpDl"]),
    ("RRU", ["RRU.PrbTotDl", "RRU.PrbTotUl"]),
    ("HO", ["HO.ExeAttOutIntraFreq", "HO.ExeSuccOutIntraFreq", "HO.ExeAttOutInterFreq", "HO.ExeSuccOutInterFreq"]),
    ("CellAvail", ["VS.CellUnavailTime.Auto", "VS.CellUnavailTime.Manual"]),
]
VALTEK_COUNTERS = [c for _, cs in VALTEK_INFOS for c in cs]

# counter -> (unit, type, description)
def counter_meta(c):
    if c.startswith("RRC.ConnEstabAtt."):
        return ("count", "CC", "Attempted RRC connection establishments, cause %s" % c.split(".")[-1])
    if c.startswith("RRC.ConnEstabSucc."):
        return ("count", "CC", "Successful RRC connection establishments, cause %s" % c.split(".")[-1])
    if c == "VS.RRC.ConnEstabAtt.Reatt":
        return ("count", "CC", "RRC establishment attempts by a UE that attempted within the last 10 s (vendor specific)")
    if c == "RRC.ConnMean":
        return ("users", "GAUGE", "Mean number of RRC-connected UEs over the period")
    if c == "RRC.ConnMax":
        return ("users", "MAX", "Maximum number of RRC-connected UEs in the period")
    if c.startswith("ERAB.EstabInitAttNbr."):
        return ("count", "CC", "Initial E-RAB setup attempts, %s" % c.split(".")[-1])
    if c.startswith("ERAB.EstabInitSuccNbr."):
        return ("count", "CC", "Initial E-RAB setup successes, %s" % c.split(".")[-1])
    if c.startswith("ERAB.RelNormalEnb."):
        return ("count", "CC", "E-RABs released normally by the eNB, %s" % c.split(".")[-1])
    if c.startswith("ERAB.RelAbnormalEnbAct."):
        return ("count", "CC", "E-RABs released abnormally by the eNB with data in the buffer, %s" % c.split(".")[-1])
    if c.startswith("ERAB.RelAbnormalEnb."):
        return ("count", "CC", "E-RABs released abnormally by the eNB, %s" % c.split(".")[-1])
    if c.startswith("ERAB.RelMme."):
        return ("count", "CC", "E-RABs released on MME request, %s" % c.split(".")[-1])
    if c.startswith("DRB.IPVolDl.") or c.startswith("DRB.IPVolUl."):
        d = "downlink" if "Dl" in c else "uplink"
        return ("kbit", "CC", "IP throughput volume %s excluding the last TTI, %s" % (d, c.split(".")[-1]))
    if c.startswith("DRB.IPTimeDl.") or c.startswith("DRB.IPTimeUl."):
        d = "downlink" if "Dl" in c else "uplink"
        return ("ms", "CC", "IP throughput time %s (buffer non-empty), %s" % (d, c.split(".")[-1]))
    if c == "DRB.UEThpDl":
        return ("kbit/s", "GAUGE", "Average UE downlink throughput over the period (vendor computed)")
    if c in ("RRU.PrbTotDl", "RRU.PrbTotUl"):
        return ("%", "GAUGE", "Mean %s PRB usage" % ("downlink" if c.endswith("Dl") else "uplink"))
    if c.startswith("HO.ExeAtt"):
        return ("count", "CC", "Handover execution attempts, %s" % ("intra-frequency" if "Intra" in c else "inter-frequency"))
    if c.startswith("HO.ExeSucc"):
        return ("count", "CC", "Successful handover executions, %s" % ("intra-frequency" if "Intra" in c else "inter-frequency"))
    if c == "VS.CellUnavailTime.Auto":
        return ("s", "CC", "Cell unavailable time caused by faults (vendor specific)")
    if c == "VS.CellUnavailTime.Manual":
        return ("s", "CC", "Cell unavailable time while administratively locked (vendor specific)")
    raise KeyError(c)


# Sorana: standard name -> (sorana counter name, id, unit, scale std->sorana)
def _sorana_lte():
    rows = []
    base = 1526700000
    n = 0

    def add(std, name, unit, typ, desc, scale=1.0):
        nonlocal n
        n += 1
        rows.append((std, name, base + n * 17, unit, typ, desc, scale))
    cmap = {"emergency": "EMERG", "highPriorityAccess": "HIGHPRIO", "mt-Access": "MT", "mo-Signalling": "MO_SIG",
            "mo-Data": "MO_DATA", "mo-VoiceCall": "MO_VOICE"}
    for c in CAUSES:
        add("RRC.ConnEstabAtt.%s" % c, "RRC_SETUP_ATT_%s" % cmap[c], "count", "CC",
            "RRC setup attempts, cause %s" % c)
    for c in CAUSES:
        add("RRC.ConnEstabSucc.%s" % c, "RRC_SETUP_SUCC_%s" % cmap[c], "count", "CC",
            "RRC setup successes, cause %s" % c)
    add("RRC.ConnMean", "RRC_CONN_USERS_AVG", "users", "GAUGE", "Average RRC connected users")
    add("RRC.ConnMax", "RRC_CONN_USERS_MAX", "users", "MAX", "Peak RRC connected users")
    for q in QCIS:
        add("ERAB.EstabInitAttNbr.%s" % q, "ERAB_INIT_ATT_%s" % q, "count", "CC", "Initial E-RAB setup attempts %s" % q)
    for q in QCIS:
        add("ERAB.EstabInitSuccNbr.%s" % q, "ERAB_INIT_SUCC_%s" % q, "count", "CC", "Initial E-RAB setup successes %s" % q)
    for q in QCIS:
        add("ERAB.RelNormalEnb.%s" % q, "ERAB_REL_NORMAL_ENB_%s" % q, "count", "CC", "Normal eNB E-RAB releases %s" % q)
    for q in QCIS:
        add("ERAB.RelAbnormalEnb.%s" % q, "ERAB_REL_ABN_ENB_%s" % q, "count", "CC", "Abnormal eNB E-RAB releases %s" % q)
    for q in QCIS:
        add("ERAB.RelAbnormalEnbAct.%s" % q, "ERAB_REL_ABN_ENB_ACT_%s" % q, "count", "CC",
            "Abnormal eNB E-RAB releases with buffered data %s" % q)
    for q in QCIS:
        add("ERAB.RelMme.%s" % q, "ERAB_REL_MME_%s" % q, "count", "CC", "MME-initiated E-RAB releases %s" % q)
    for q in QCIS:
        add("DRB.IPVolDl.%s" % q, "DL_IP_VOL_%s_BYTE" % q, "byte", "CC", "DL IP volume excl. last TTI %s" % q, 125.0)
    for q in QCIS:
        add("DRB.IPTimeDl.%s" % q, "DL_IP_TIME_%s_MS" % q, "ms", "CC", "DL IP active time %s" % q)
    for q in QCIS:
        add("DRB.IPVolUl.%s" % q, "UL_IP_VOL_%s_BYTE" % q, "byte", "CC", "UL IP volume excl. last TTI %s" % q, 125.0)
    for q in QCIS:
        add("DRB.IPTimeUl.%s" % q, "UL_IP_TIME_%s_MS" % q, "ms", "CC", "UL IP active time %s" % q)
    add("RRU.PrbTotDl", "PRB_DL_UTIL_PCT", "%", "GAUGE", "Mean DL PRB utilisation")
    add("RRU.PrbTotUl", "PRB_UL_UTIL_PCT", "%", "GAUGE", "Mean UL PRB utilisation")
    add("HO.ExeAttOutIntraFreq", "HO_INTRA_ATT", "count", "CC", "Intra-frequency handover attempts")
    add("HO.ExeSuccOutIntraFreq", "HO_INTRA_SUCC", "count", "CC", "Intra-frequency handover successes")
    add("HO.ExeAttOutInterFreq", "HO_INTER_ATT", "count", "CC", "Inter-frequency handover attempts")
    add("HO.ExeSuccOutInterFreq", "HO_INTER_SUCC", "count", "CC", "Inter-frequency handover successes")
    add("VS.CellUnavailTime.Auto", "CELL_UNAVAIL_FAULT_S", "s", "CC", "Cell unavailable time, faults")
    add("VS.CellUnavailTime.Manual", "CELL_UNAVAIL_ADMIN_S", "s", "CC", "Cell unavailable time, admin locked")
    return rows


SORANA_LTE = _sorana_lte()
SORANA_LTE_INFOS = [
    ("LTE.RRC", [r for r in SORANA_LTE if r[1].startswith("RRC_")]),
    ("LTE.ERAB", [r for r in SORANA_LTE if r[1].startswith("ERAB_")]),
    ("LTE.DRB", [r for r in SORANA_LTE if r[1].startswith(("DL_IP", "UL_IP"))]),
    ("LTE.RES", [r for r in SORANA_LTE if r[1].startswith(("PRB_", "HO_", "CELL_"))]),
]
# NR NSA cells (NRCellDU): Sorana-only counters, no standard mapping
SORANA_NR = [
    ("SGNB_ADD_ATT", 1911000101, "count", "CC", "SgNB addition attempts (EN-DC)"),
    ("SGNB_ADD_SUCC", 1911000102, "count", "CC", "SgNB addition successes (EN-DC)"),
    ("SGNB_REL_ABNORMAL", 1911000103, "count", "CC", "SgNB releases caused by radio link failure"),
    ("SGNB_REL_TOTAL", 1911000104, "count", "CC", "SgNB releases, all causes"),
    ("NR_DL_VOL_BYTE", 1911000201, "byte", "CC", "NR DL MAC SDU volume"),
    ("NR_DL_ACT_TIME_MS", 1911000202, "ms", "CC", "NR DL active transmission time"),
    ("NR_PRB_DL_UTIL_PCT", 1911000301, "%", "GAUGE", "NR DL PRB utilisation"),
    ("NR_CELL_UNAVAIL_FAULT_S", 1911000401, "s", "CC", "NR cell unavailable time, faults"),
    ("NR_CELL_UNAVAIL_ADMIN_S", 1911000402, "s", "CC", "NR cell unavailable time, admin locked"),
]
SORANA_NR_INFOS = [("NR.ENDC", SORANA_NR[:4]), ("NR.DRB", SORANA_NR[4:7]), ("NR.AVAIL", SORANA_NR[7:])]


# ---------------------------------------------------------------- sites and cells
class Cell:
    __slots__ = ("cell", "site", "vendor", "tech", "band", "cluster", "scale", "rrc_fail", "erab_fail",
                 "drop", "thp", "ho_fail", "ldn", "sector")

    def __init__(self, **k):
        for a in self.__slots__:
            setattr(self, a, k.get(a))


def make_cells(vendor, prefix, first, nsites, cluster_of, seed, nr=False, sectors=3, l800=False):
    cells = []
    for s in range(first, first + nsites):
        site = "%s%04d" % (prefix, s)
        r = random.Random("site|%s|%s" % (seed, site))
        site_scale = math.exp(r.gauss(-0.35, 0.75))
        cl = cluster_of(s)
        secs = list(range(1, sectors + 1))
        for k in secs:
            rc = random.Random("cell|%s|%s|%d" % (seed, site, k))
            scale = min(3.0, max(0.02, site_scale * math.exp(rc.gauss(0, 0.35))))
            if vendor == "valtek":
                name = "%s-%d" % (site, k)
                ldn = "ManagedElement=%s,ENodeBFunction=1,EUtranCellFDD=%s" % (site, name)
                band = "L1800"
            else:
                name = "%s-L%d" % (site, k)
                ldn = "ENBFunction=1,EUtranCell=%s" % name
                band = "L800" if (l800 and k == sectors) else "L1800"
            cells.append(Cell(cell=name, site=site, vendor=vendor, tech="LTE", band=band, cluster=cl, scale=scale,
                              rrc_fail=rc.uniform(0.0015, 0.009), erab_fail=rc.uniform(0.001, 0.006),
                              drop=rc.uniform(0.002, 0.009), thp=rc.uniform(18, 55), ho_fail=rc.uniform(0.004, 0.02),
                              ldn=ldn, sector=k))
        if nr:
            for k in secs:
                rc = random.Random("nrcell|%s|%s|%d" % (seed, site, k))
                name = "%s-N%d" % (site, k)
                cells.append(Cell(cell=name, site=site, vendor=vendor, tech="NR", band="n78", cluster=cl,
                                  scale=min(3.0, max(0.05, site_scale * 0.6 * math.exp(rc.gauss(0, 0.3)))),
                                  rrc_fail=rc.uniform(0.01, 0.03), erab_fail=0, drop=rc.uniform(0.004, 0.015),
                                  thp=rc.uniform(120, 340), ho_fail=0,
                                  ldn="GNBDUFunction=1,NRCellDU=%s" % name, sector=k))
    return cells


# ---------------------------------------------------------------- traffic profile
def load_factor(t_utc):
    lt = local(t_utc)
    h = lt.hour + lt.minute / 60.0 + 7.5 / 60
    weekend = lt.weekday() >= 5
    if weekend:
        base = 0.05 + 0.85 * max(0.0, math.sin(math.pi * (h - 7.5) / 16.0)) ** 1.3 if 7.5 < h < 23.5 else 0.05
        evening = 0.15 * math.exp(-((h - 20.5) ** 2) / 4.0)
    else:
        base = 0.05 + 0.80 * max(0.0, math.sin(math.pi * (h - 5.5) / 18.0)) ** 1.2 if 5.5 < h < 23.5 else 0.05
        evening = 0.22 * math.exp(-((h - 20.0) ** 2) / 3.0)
    return base + evening


def _cnt(r, mean):
    """integer count around mean (Poisson-like, normal approx above 20)."""
    if mean <= 0:
        return 0
    if mean < 20:
        L = math.exp(-mean)
        k, p = 0, 1.0
        while True:
            p *= r.random()
            if p <= L:
                return k
            k += 1
    return max(0, int(round(r.gauss(mean, math.sqrt(mean)))))


def _binom(r, n, p):
    if n <= 0 or p <= 0:
        return 0
    m = n * p
    if m < 20:
        return min(n, _cnt(r, m))
    return min(n, max(0, int(round(r.gauss(m, math.sqrt(m * (1 - p)))))))


def lte_values(r, c, lf, mods=None):
    """Standard-named counter values for one LTE cell and one ROP."""
    L = c.scale * lf
    m = mods or {}
    L *= m.get("load", 1.0)
    v = {}
    tot_att = tot_succ = 0
    rf = c.rrc_fail * m.get("rrc_fail_x", 1.0)
    for cause in CAUSES:
        a = _cnt(r, 420 * L * CAUSE_W[cause])
        s = a - _binom(r, a, rf)
        v["RRC.ConnEstabAtt.%s" % cause] = a
        v["RRC.ConnEstabSucc.%s" % cause] = s
        tot_att += a
        tot_succ += s
    other = _cnt(r, 420 * L * 0.012)  # causes Valtek only counts in .Sum (mo-SMS, delayTolerantAccess ...)
    v["RRC.ConnEstabAtt.Sum"] = tot_att + other
    v["RRC.ConnEstabSucc.Sum"] = tot_succ + other - _binom(r, other, rf)
    v["VS.RRC.ConnEstabAtt.Reatt"] = _binom(r, tot_att, 0.018 + rf * 2)
    users = 38 * L * (1 + r.gauss(0, 0.05))
    v["RRC.ConnMean"] = round(max(0.0, users), 2)
    v["RRC.ConnMax"] = int(math.ceil(max(0.0, users) * (1.25 + 0.3 * r.random()))) if users > 0.05 else 0
    mix = {"QCI1": 0.045, "QCI5": 0.09, "QCI8": 0.11, "QCI9": 0.70}
    ef = c.erab_fail * m.get("erab_fail_x", 1.0)
    sa = ss = 0
    for q in QCIS:
        a = _binom(r, tot_succ, mix[q]) if q != "QCI9" else _cnt(r, tot_succ * mix[q])
        s = a - _binom(r, a, ef)
        v["ERAB.EstabInitAttNbr.%s" % q] = a
        v["ERAB.EstabInitSuccNbr.%s" % q] = s
        sa += a
        ss += s
        rel = s + _cnt(r, s * 0.03)
        mme = _binom(r, rel, 0.07)
        dr = c.drop * m.get("drop_x", 1.0) * (1.6 if q == "QCI1" else 1.0)
        abn = _binom(r, rel - mme, dr)
        act = _binom(r, abn, 0.62)
        v["ERAB.RelNormalEnb.%s" % q] = rel - mme - abn
        v["ERAB.RelAbnormalEnb.%s" % q] = abn - act
        v["ERAB.RelAbnormalEnbAct.%s" % q] = act
        v["ERAB.RelMme.%s" % q] = mme
    v["ERAB.EstabInitAttNbr.Sum"] = sa
    v["ERAB.EstabInitSuccNbr.Sum"] = ss
    # throughput: Mbit/s per UE falls with load
    thp = c.thp * m.get("thp_x", 1.0) / (1 + 0.9 * min(lf * c.scale, 2.5)) * (1 + r.gauss(0, 0.06))
    thp = max(1.5, thp)
    vshare = {"QCI1": 0.0015, "QCI5": 0.0007, "QCI8": 0.14, "QCI9": 0.8578}
    dl_total = 700000 * L * (1 + r.gauss(0, 0.08)) if L > 0 else 0
    tv = tt = 0
    for q in QCIS:
        vol = int(max(0, dl_total * vshare[q]))
        if q in ("QCI1", "QCI5"):
            t = int(vol / 0.06) if vol else 0
        else:
            t = int(vol / (thp * (1.0 if q == "QCI9" else 1.15))) if vol else 0
        v["DRB.IPVolDl.%s" % q] = vol
        v["DRB.IPTimeDl.%s" % q] = t
        if q not in ("QCI1", "QCI5"):
            tv += vol
            tt += t
        uvol = int(vol * (0.09 if q in ("QCI8", "QCI9") else 0.95))
        v["DRB.IPVolUl.%s" % q] = uvol
        v["DRB.IPTimeUl.%s" % q] = int(uvol / max(0.5, thp * 0.22)) if uvol else 0
    v["DRB.UEThpDl"] = int(round((tv / tt if tt else 0) * 1000 * (1.0 + 0.35 * r.random()))) if tt else 0
    prb = 72 * min(1.35, lf * c.scale) + r.gauss(0, 2.5)
    v["RRU.PrbTotDl"] = int(min(100, max(0, round(prb * m.get("prb_x", 1.0)))))
    v["RRU.PrbTotUl"] = int(min(100, max(0, round(prb * 0.45 + r.gauss(0, 1.5)))))
    ha = _cnt(r, 75 * L)
    hi = _cnt(r, 14 * L)
    v["HO.ExeAttOutIntraFreq"] = ha
    v["HO.ExeSuccOutIntraFreq"] = ha - _binom(r, ha, c.ho_fail)
    v["HO.ExeAttOutInterFreq"] = hi
    v["HO.ExeSuccOutInterFreq"] = hi - _binom(r, hi, c.ho_fail * 1.8)
    v["VS.CellUnavailTime.Auto"] = 0
    v["VS.CellUnavailTime.Manual"] = 0
    if "unavail_auto" in m:
        frac = m["unavail_auto"]
        v["VS.CellUnavailTime.Auto"] = int(round(900 * frac))
        for k in list(v):
            if not k.startswith("VS.CellUnavail") and isinstance(v[k], int):
                v[k] = int(v[k] * (1 - frac))
            elif isinstance(v[k], float):
                v[k] = round(v[k] * (1 - frac), 2)
    if m.get("locked"):
        for k in v:
            v[k] = 0 if isinstance(v[k], int) else 0.0
        v["VS.CellUnavailTime.Manual"] = 900
    return v


def nr_values(r, c, lf, mods=None):
    m = mods or {}
    L = c.scale * lf * m.get("load", 1.0)
    v = {}
    a = _cnt(r, 160 * L)
    sf = c.rrc_fail * m.get("sgnb_fail_x", 1.0)
    s = a - _binom(r, a, sf)
    v["SGNB_ADD_ATT"] = a
    v["SGNB_ADD_SUCC"] = s
    tot = s + _cnt(r, s * 0.02)
    v["SGNB_REL_ABNORMAL"] = _binom(r, tot, c.drop)
    v["SGNB_REL_TOTAL"] = tot
    thp = c.thp / (1 + 0.7 * min(lf * c.scale, 2.5)) * (1 + r.gauss(0, 0.07))
    vol = int(max(0, 2.6e6 * L * (1 + r.gauss(0, 0.1))))  # kbit
    v["NR_DL_VOL_BYTE"] = vol * 125
    v["NR_DL_ACT_TIME_MS"] = int(vol / max(5.0, thp)) if vol else 0
    v["NR_PRB_DL_UTIL_PCT"] = int(min(100, max(0, round(55 * min(1.4, lf * c.scale) + r.gauss(0, 2)))))
    v["NR_CELL_UNAVAIL_FAULT_S"] = 0
    v["NR_CELL_UNAVAIL_ADMIN_S"] = 0
    return v


def fmt(x):
    if isinstance(x, float):
        s = "%.2f" % x
        return s
    return str(x)
