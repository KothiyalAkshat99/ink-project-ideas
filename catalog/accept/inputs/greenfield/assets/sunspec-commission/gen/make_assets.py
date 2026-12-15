"""Builds the persona's register dumps, sheets, site inventory and map file (samples/), the QA-only device images and
quirk files (check_inputs/), and every truth file (truth/) for sunspec-commission. Stdlib only, deterministic.

    python3 -I gen/make_assets.py --out .        (run from assets/sunspec-commission/)

The SunSpec model JSON (samples/commissioning/sunspec-models/) is real material, fetched once and committed; this
script only reads it. Hand-written persona notes (samples/commissioning/notes/, tools/ptypair.py, the sheets'
comments) are committed files and are not touched here except where listed below.
"""
import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sunspec_ref as R   # noqa: E402

NI = R.NI
SEED = 2318


def defaults_factory(seed):
    def d(mid, key, p):
        t = p["type"]
        if t == "sunssf":
            return 0
        if t == "string":
            raise KeyError("string point needs a value: %d.%s" % (mid, key))
        if t.startswith("acc"):
            rnd = random.Random("%s/%d/%s" % (seed, mid, key))
            return rnd.randint(1000, 900000)
        if t.startswith("enum") and p.get("symbols"):
            return p["symbols"][0]["value"]
        return 0
    return d


# ------------------------------------------------------------------ device personalities
def common(mn, md, opt, vr, sn, da=1):
    return {"Mn": mn, "Md": md, "Opt": opt, "Vr": vr, "SN": sn, "DA": da}


def ax20_bench():
    return [
        {"id": 1, "values": common("Arvenko", "AX20-TL", "EU-G99", "2.8.1", "AX20T2318K0457")},
        {"id": 103, "values": {
            "A_SF": -2, "A": 21.03, "AphA": 21.10, "AphB": 20.95, "AphC": 21.04,
            "V_SF": -1, "PPVphAB": 401.2, "PPVphBC": 400.8, "PPVphCA": 401.5, "PhVphA": 231.6, "PhVphB": 231.2,
            "PhVphC": 232.0, "W_SF": 1, "W": 14520, "Hz_SF": -2, "Hz": 50.02, "VA_SF": 1, "VA": 14560,
            "VAr_SF": 1, "VAr": -1080, "PF_SF": -1, "PF": 99.7, "WH_SF": 1, "WH": 48213700,
            "DCA_SF": -2, "DCA": 23.41, "DCV_SF": -1, "DCV": 640.3, "DCW_SF": 1, "DCW": 14990,
            "Tmp_SF": -1, "TmpCab": 41.5, "TmpSnk": 52.3, "TmpTrns": 38.0, "TmpOt": 35.2, "St": 4, "StVnd": 0}},
        {"id": 120, "values": {
            "DERTyp": 4, "WRtg_SF": 0, "WRtg": 20000, "VARtg_SF": 0, "VARtg": 20000, "VArRtg_SF": 0,
            "VArRtgQ1": 12000, "VArRtgQ2": 12000, "VArRtgQ3": -12000, "VArRtgQ4": -12000, "ARtg_SF": -1,
            "ARtg": 29.0, "PFRtg_SF": -2, "PFRtgQ1": 0.80, "PFRtgQ2": -0.80, "PFRtgQ3": 0.80, "PFRtgQ4": -0.80}},
        {"id": 121, "values": {
            "WMax_SF": 0, "WMax": 20000, "VRef_SF": -1, "VRef": 230.0, "VRefOfs_SF": -1, "VRefOfs": 0.0,
            "VMinMax_SF": -1, "VMax": 253.0, "VMin": 207.0, "VAMax_SF": 0, "VAMax": 20000, "VArMax_SF": 0,
            "VArMaxQ1": 12000, "VArMaxQ2": 12000, "VArMaxQ3": -12000, "VArMaxQ4": -12000, "WGra_SF": -1,
            "WGra": 10.0, "PFMin_SF": -2, "PFMinQ1": -0.80, "PFMinQ2": 0.80, "PFMinQ3": -0.80, "PFMinQ4": 0.80,
            "VArAct": "SWITCH", "ClcTotVA": "VECTOR", "MaxRmpRte_SF": 0, "MaxRmpRte": 100,
            "ECPNomHz_SF": -2, "ECPNomHz": 50.00, "ConnPh": "A"}},
        {"id": 122, "values": {
            "PVConn": 7, "StorConn": 0, "ECPConn": 1, "ActWh": 48213700, "ActVAh": 48410200,
            "ActVArhQ1": 2103400, "ActVArhQ2": 1050, "ActVArhQ3": 310, "ActVArhQ4": 3891200,
            "VArAval_SF": 0, "VArAval": 12000, "WAval_SF": 0, "WAval": 20000, "TmSrc": "NTP",
            "Tms": 841046400, "Ris_SF": 0, "Ris": 1500}},
        {"id": 123, "values": {
            "Conn": "CONNECT", "WMaxLimPct_SF": -1, "WMaxLimPct": 100.0, "WMaxLim_Ena": "DISABLED",
            "OutPFSet_SF": -3, "OutPFSet": 1.000, "OutPFSet_Ena": "DISABLED", "VArPct_SF": -1,
            "VArWMaxPct": 0.0, "VArMaxPct": 0.0, "VArAvalPct": 0.0, "VArPct_Mod": "NONE", "VArPct_Ena": "DISABLED"}},
        {"id": 64110, "vendor_words": [0x0102, 0x0300, 0x1A2B, 0x0000, 0x0001, 0x0064, 0x0000, 0x0000,
                                       0x4158, 0x3230, 0x0000, 0x0007]},
    ]


def ax10_office():
    return [
        {"id": 1, "L": 65, "values": common("Arvenko", "AX10-S", "UK", "1.9.4", "AX10S1907K0112")},
        {"id": 101, "values": {
            "A_SF": -2, "A": 18.32, "AphA": 18.32, "AphB": 0, "AphC": 0, "V_SF": -1, "PhVphA": 239.4,
            "W_SF": 0, "W": 4380, "Hz_SF": -2, "Hz": 49.98, "VA_SF": 0, "VA": 4390, "VAr_SF": 0, "VAr": 120,
            "PF_SF": -1, "PF": 99.8, "WH_SF": 0, "WH": 21934100, "DCA_SF": -2, "DCA": 11.20, "DCV_SF": -1,
            "DCV": 398.7, "DCW_SF": 0, "DCW": 4460, "Tmp_SF": -1, "TmpCab": 33.0, "TmpSnk": 39.4,
            "TmpTrns": 30.1, "TmpOt": 29.9, "St": 4}},
        {"id": 120, "values": {"DERTyp": 4, "WRtg": 4600, "VARtg": 4600, "VArRtgQ1": 2760, "VArRtgQ2": 2760,
                               "VArRtgQ3": -2760, "VArRtgQ4": -2760, "ARtg_SF": -1, "ARtg": 20.0,
                               "PFRtg_SF": -2, "PFRtgQ1": 0.80, "PFRtgQ2": -0.80, "PFRtgQ3": 0.80,
                               "PFRtgQ4": -0.80}},
    ]


def wm3_meter():
    v = {"A_SF": -2, "A": 63.40, "AphA": 21.30, "AphB": 20.90, "AphC": 21.20, "V_SF": -1, "PhV": 231.0,
         "PhVphA": 230.8, "PhVphB": 231.3, "PhVphC": 230.9, "PPV": 400.1, "PhVphAB": 399.8, "PhVphBC": 400.6,
         "PhVphCA": 399.9, "Hz_SF": -2, "Hz": 50.01, "W_SF": 0, "W": -11250, "WphA": -3760, "WphB": -3720,
         "WphC": -3770, "VA_SF": 0, "VA": 11320, "VAphA": 3780, "VAphB": 3760, "VAphC": 3780, "VAR_SF": 0,
         "VAR": 1240, "VARphA": 410, "VARphB": 420, "VARphC": 410, "PF_SF": -1, "PF": -99.4, "PFphA": -99.4,
         "PFphB": -99.3, "PFphC": -99.5, "TotWh_SF": 1, "TotWhExp": 31234800, "TotWhExpPhA": 10411600,
         "TotWhExpPhB": 10398700, "TotWhExpPhC": 10424500, "TotWhImp": 1873450, "TotWhImpPhA": 624480,
         "TotWhImpPhB": 625110, "TotWhImpPhC": 623860, "TotVAh_SF": 1, "TotVArh_SF": 1}
    return [{"id": 1, "values": common("Wendmark", "WM3-CT", "3P4W", "4.02", "WM3C2209-01877")},
            {"id": 203, "values": v}]


AX33_FW32_NI = {
    1: ["Opt", "DA"],
    103: ["TmpTrns", "TmpOt", "StVnd", "EvtVnd1", "EvtVnd2", "EvtVnd3", "EvtVnd4", "DCA_SF"],
    120: ["VArRtgQ1", "VArRtgQ2", "VArRtgQ3", "VArRtgQ4", "VArRtg_SF", "WHRtg", "WHRtg_SF", "AhrRtg",
          "AhrRtg_SF", "MaxChaRte", "MaxChaRte_SF", "MaxDisChaRte", "MaxDisChaRte_SF", "PFRtgQ2", "PFRtgQ4"],
    121: ["VRefOfs", "ECPNomHz", "ConnPh", "VArMaxQ2", "VArMaxQ3", "VArMaxQ4", "MaxRmpRte"],
    122: ["ActVAh", "ActVArhQ1", "ActVArhQ2", "ActVArhQ3", "ActVArhQ4", "TmSrc", "Tms", "Ris", "Ris_SF",
          "StSetLimMsk", "RtSt"],
    123: ["VArWMaxPct", "VArMaxPct", "VArAvalPct", "VArPct_SF", "VArPct_Mod", "VArPct_Ena"],
}


def ax33(sn, fw, rnd, overrides=None, ni=None, raw=None):
    """AX33-TL three-phase 33 kW. ni: {model: [points]} set to not-implemented; raw: {(model, point): raw}"""
    w = rnd.randint(18000, 26000) // 10 * 10
    hz = round(49.95 + rnd.random() * 0.1, 2)
    v = round(229.5 + rnd.random() * 4, 1)
    models = [
        {"id": 1, "values": common("Arvenko", "AX33-TL", "EU-G99", fw, sn)},
        {"id": 103, "values": {
            "A_SF": -2, "A": round(w / (3 * v), 2), "AphA": round(w / (3 * v), 2), "AphB": round(w / (3 * v) - 0.05, 2),
            "AphC": round(w / (3 * v) + 0.04, 2), "V_SF": -1, "PPVphAB": round(v * 1.732, 1),
            "PPVphBC": round(v * 1.732 - 0.4, 1), "PPVphCA": round(v * 1.732 + 0.3, 1), "PhVphA": v,
            "PhVphB": round(v - 0.3, 1), "PhVphC": round(v + 0.4, 1), "W_SF": 1, "W": w, "Hz_SF": -2, "Hz": hz,
            "VA_SF": 1, "VA": w + 60, "VAr_SF": 1, "VAr": -rnd.randint(50, 150) * 10, "PF_SF": -1, "PF": 99.6,
            "WH_SF": 1, "WH": rnd.randint(2000000, 9000000) * 10, "DCA": 2341, "DCV_SF": -1,
            "DCV": round(620 + rnd.random() * 60, 1), "DCW_SF": 1, "DCW": w + 450, "Tmp_SF": -1,
            "TmpCab": round(35 + rnd.random() * 10, 1), "TmpSnk": round(45 + rnd.random() * 12, 1), "St": 4}},
        {"id": 120, "values": {"DERTyp": 4, "WRtg": 33000, "VARtg": 33000, "ARtg_SF": -1, "ARtg": 48.0,
                               "PFRtg_SF": -2, "PFRtgQ1": 0.80, "PFRtgQ3": 0.80}},
        {"id": 121, "values": {
            "WMax": 33000, "VRef_SF": -1, "VRef": 230.0, "VRefOfs_SF": -1, "VMinMax_SF": -1, "VMax": 253.0,
            "VMin": 207.0, "VAMax": 33000, "VArMaxQ1": 19800, "WGra_SF": -1, "WGra": 10.0, "PFMin_SF": -2,
            "PFMinQ1": -0.80, "PFMinQ2": 0.80, "PFMinQ3": -0.80, "PFMinQ4": 0.80, "VArAct": "SWITCH",
            "ClcTotVA": "VECTOR", "ECPNomHz_SF": -2, "ECPNomHz": 50.00, "ConnPh": "A"}},
        {"id": 122, "values": {
            "PVConn": 7, "ECPConn": 1, "ActWh": rnd.randint(20000000, 90000000), "VArAval": 19800,
            "WAval": 33000, "TmSrc": "NTP", "Tms": 841046400 + rnd.randint(0, 5000), "Ris": 1800}},
        {"id": 123, "values": {
            "Conn": "CONNECT", "WMaxLimPct_SF": -1, "WMaxLimPct": 100.0, "WMaxLim_Ena": "DISABLED",
            "OutPFSet_SF": -3, "OutPFSet": 1.000, "OutPFSet_Ena": "DISABLED", "VArPct_SF": -1,
            "VArPct_Mod": "NONE", "VArPct_Ena": "DISABLED"}},
        {"id": 64110, "vendor_words": [0x0102, 0x0300, 0x1A2B, 0, 1, 100, 0, 0, 0x4158, 0x3333, 0, 7]},
    ]
    if "DCA_SF" not in (ni or {}).get(103, []):
        models[1]["values"]["DCA_SF"] = -2
        models[1]["values"]["DCA"] = 23.41
    else:
        models[1]["values"]["DCA"] = ("raw", 2341)   # looks like a reading, but its scale factor is not implemented
    for (mid, pt), val in (overrides or {}).items():
        for m in models:
            if m["id"] == mid:
                m["values"][pt] = val
    for mid, pts in (ni or {}).items():
        for m in models:
            if m["id"] == mid:
                for pt in pts:
                    m["values"][pt] = NI
    for (mid, pt), val in (raw or {}).items():
        for m in models:
            if m["id"] == mid:
                m["values"][pt] = ("raw", val)
    return models


def wm3f_meter():
    nan = float("nan")
    v = {"A": 105.25, "AphA": 35.10, "AphB": 34.95, "AphC": 35.20, "PhV": 232.4, "PhVphA": 232.1, "PhVphB": 232.6,
         "PhVphC": 232.5, "PPV": 402.5, "PPVphAB": 402.3, "PPVphBC": 402.9, "PPVphCA": 402.4, "Hz": 50.03,
         "W": -24180.5, "WphA": -8061.0, "WphB": -8050.25, "WphC": -8069.25, "VA": 24402.0, "VAphA": 8134.0,
         "VAphB": 8128.0, "VAphC": 8140.0, "VAR": 3290.0, "PF": -0.991, "TotWhExp": 9812345.0,
         "TotWhImp": 1204411.0, "TotWhExpPhA": 3270781.0, "TotWhExpPhB": 3270779.0, "TotWhExpPhC": 3270785.0,
         "TotWhImpPhA": 401470.0, "TotWhImpPhB": 401471.0, "TotWhImpPhC": 401470.0}
    for k in ["VARphA", "VARphB", "VARphC", "PFphA", "PFphB", "PFphC"]:
        v[k] = NI
    md = R.ModelDefs(MODELS).get(213)
    for p in md["group"]["points"]:
        if p["name"].startswith("TotVAh") or p["name"].startswith("TotVArh"):
            v[p["name"]] = NI
    return [{"id": 1, "values": common("Wendmark", "WM3-F", "3P4W-RS", "5.1.0", "WM3F2402-00342")},
            {"id": 213, "values": v}]


def solvane(md_name, fw, sn, ncrv, npt, nmod, extra702, curves, rnd, with703=True):
    v705 = {"Ena": "ENABLED", "AdptCrvReq": 0, "AdptCrvRslt": "COMPLETED", "NPt": npt, "NCrv": ncrv,
            "RvrtTms": 0, "RvrtRem": 0, "RvrtCrv": 0, "V_SF": -1, "DeptRef_SF": -1, "RspTms_SF": 0}
    for i in range(1, ncrv + 1):
        pts = curves.get(i, [])
        v705["Crv[%d].ActPt" % i] = len(pts)
        v705["Crv[%d].DeptRef" % i] = "VAR_MAX_PCT"
        v705["Crv[%d].Pri" % i] = "REACTIVE"
        v705["Crv[%d].VRef" % i] = 100.0
        v705["Crv[%d].VRefAuto" % i] = 100.0
        v705["Crv[%d].VRefAutoEna" % i] = "DISABLED"
        v705["Crv[%d].VRefAutoTms" % i] = 0
        v705["Crv[%d].RspTms" % i] = 10
        v705["Crv[%d].ReadOnly" % i] = "R" if i == 1 else "RW"
        for j in range(1, npt + 1):
            V, Var = pts[j - 1] if j <= len(pts) else (0.0, 0.0)
            v705["Crv[%d].Pt[%d].V" % (i, j)] = V
            v705["Crv[%d].Pt[%d].Var" % (i, j)] = Var
    w = 6234
    v701 = {"ACType": "THREE_PHASE", "St": "ON", "InvSt": "RUNNING", "ConnSt": "CONNECTED", "W_SF": 0, "W": w,
            "VA_SF": 0, "VA": 6250, "Var_SF": 0, "Var": -420, "PF_SF": -3, "PF": 0.997, "A_SF": -2, "A": 9.02,
            "V_SF": -1, "LLV": 400.2, "LNV": 231.1, "Hz_SF": -3, "Hz": 50.012, "TotWh_SF": 0,
            "TotWhInj": 23891450, "TotWhAbs": 1211870, "TotVarh_SF": 0, "TotVarhInj": 412000, "TotVarhAbs": 88000,
            "Tmp_SF": -1, "TmpAmb": 19.5, "TmpCab": 31.2, "TmpSnk": 38.7, "TmpTrns": NI, "TmpSw": 40.1,
            "TmpOt": NI, "WL1": 2080, "VAL1": 2085, "VarL1": -140, "PFL1": 0.997, "AL1": 3.01, "VL1L2": 400.1,
            "VL1": 231.0, "WL2": 2075, "VAL2": 2080, "VarL2": -140, "PFL2": 0.997, "AL2": 3.00, "VL2L3": 400.4,
            "VL2": 231.2, "WL3": 2079, "VAL3": 2085, "VarL3": -140, "PFL3": 0.997, "AL3": 3.01, "VL3L1": 400.0,
            "VL3": 231.1, "ThrotPct": 0, "MnAlrmInfo": NI}
    for ph in ("L1", "L2", "L3"):
        for k in ("TotWhInj", "TotWhAbs", "TotVarhInj", "TotVarhAbs"):
            v701[k + ph] = NI
    v702 = {"W_SF": 0, "PF_SF": -3, "VA_SF": 0, "Var_SF": 0, "V_SF": -1, "A_SF": -1, "S_SF": 0,
            "WMaxRtg": 10000, "WOvrExtRtg": 10000, "WOvrExtRtgPF": 0.8, "WUndExtRtg": 10000, "WUndExtRtgPF": 0.8,
            "VAMaxRtg": 10000, "VarMaxInjRtg": 6000, "VarMaxAbsRtg": 6000, "WChaRteMaxRtg": 5000,
            "WDisChaRteMaxRtg": 5000, "VAChaRteMaxRtg": 5000, "VADisChaRteMaxRtg": 5000, "VNomRtg": 230.0,
            "VMaxRtg": 264.5, "VMinRtg": 184.0, "AMaxRtg": 16.0, "PFOvrExtRtg": 0.8, "PFUndExtRtg": 0.8,
            "ReactSusceptRtg": NI, "NorOpCatRtg": "CAT_B", "AbnOpCatRtg": "CAT_2", "CtrlModes": 0x1F,
            "IntIslandCatRtg": NI, "WMax": 10000, "WMaxOvrExt": 10000, "WOvrExtPF": 0.8, "WMaxUndExt": 10000,
            "WUndExtPF": 0.8, "VAMax": 10000, "VarMaxInj": 6000, "VarMaxAbs": 6000, "WChaRteMax": 5000,
            "WDisChaRteMax": 5000, "VAChaRteMax": 5000, "VADisChaRteMax": 5000, "VNom": 230.0, "VMax": 253.0,
            "VMin": 207.0, "AMax": 16.0, "PFOvrExt": 0.8, "PFUndExt": 0.8, "IntIslandCat": NI}
    v704 = {"PF_SF": -3, "WMaxLimPct_SF": 0, "WSet_SF": 0, "WSetPct_SF": 0, "VarSet_SF": 0, "VarSetPct_SF": 0,
            "PFWInjEna": "DISABLED", "PFWInj.PF": 1.000, "PFWInj.Ext": "OVER_EXCITED", "PFWInjRvrt.PF": 1.000,
            "PFWAbsEna": "DISABLED", "PFWAbs.PF": 1.000, "PFWAbsRvrt.PF": 1.000, "WMaxLimPctEna": "ENABLED",
            "WMaxLimPct": 100, "WMaxLimPctRvrt": 100, "WSetEna": "DISABLED", "WSetMod": "WATTS", "WSet": 0,
            "VarSetEna": "DISABLED", "VarSetMod": "VAR_MAX_PCT", "VarSetPri": "REACTIVE", "WRmp": 100,
            "WRmpRef": "W_MAX", "VarRmp": 100, "AntiIslEna": "ENABLED"}
    v713 = {"WH_SF": 0, "Pct_SF": -1, "WHRtg": 10000, "WHAvail": 9500, "SoC": 64.5, "SoH": 98.0, "Sta": "OK"}
    v160 = {"DCA_SF": -2, "DCV_SF": -1, "DCW_SF": 0, "DCWH_SF": 1, "Evt": 0, "N": nmod, "TmsPer": 0}
    for i in range(1, nmod + 1):
        dcv = round(405 + 4.3 * i + rnd.random(), 1)
        dca = round(9.4 + 0.21 * i, 2)
        v160["module[%d].ID" % i] = i
        v160["module[%d].IDStr" % i] = "MPPT%d" % i
        v160["module[%d].DCA" % i] = dca
        v160["module[%d].DCV" % i] = dcv
        v160["module[%d].DCW" % i] = int(round(dca * dcv))
        v160["module[%d].DCWH" % i] = 4100000 + 123450 * i
        v160["module[%d].Tms" % i] = 841046400
        v160["module[%d].Tmp" % i] = 36 + i
        v160["module[%d].DCSt" % i] = "MPPT"
        v160["module[%d].DCEvt" % i] = 0
    v703 = {"ES": 1, "V_SF": -1, "Hz_SF": -2, "ESVHi": 253.0, "ESVLo": 207.0, "ESHzHi": 50.20, "ESHzLo": 47.50,
            "ESDlyTms": 20, "ESRndTms": 0, "ESRmpTms": 300, "ESDlyRemTms": 0}
    models = [{"id": 1, "values": common("Solvane", md_name, "BAT", fw, sn)},
              {"id": 701, "values": v701},
              {"id": 702, "values": v702, "extra": extra702}]
    if with703:
        models.append({"id": 703, "values": v703})
    models += [{"id": 704, "values": v704}, {"id": 705, "values": v705}, {"id": 713, "values": v713},
               {"id": 160, "values": v160, "counts": {"module": nmod}}]
    return models


# ------------------------------------------------------------------ helpers
MODELS = None


def decode_truth(image, defs):
    dec = R.decode_device(image, defs)
    pts = {}
    for p in dec["points"]:
        if p["type"] in ("pad",):
            continue
        pts[p["path"]] = {"value": R.show(p), "addr": p["addr"], "type": p["type"],
                          "impl": p.get("value") is not None, "raw": ("0x%X" % p["raw"]) if isinstance(p["raw"], int) else p["raw"],
                          "units": p["units"]}
        if p["type"] != "string" and p.get("value") is not None and not p.get("symbol"):
            pts[p["path"]]["num"] = p["value"]
    chain = [{"id": c["id"], "L": c["L"], "start": c["start"], "known": c["known"], "extra": c["extra"]}
             for c in dec["chain"]]
    return {"base": dec["base"], "chain": chain, "points": pts}, dec


def flat(image):
    return {a: v for a, v in image.items()}


def to_tabled(image):
    return {("holding", a): v for a, v in image.items()}


def write_dump_csv(image, path, header):
    R.write_csv_dump(image, path, header)


def main():
    global MODELS
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    root = Path(a.out).resolve()
    S = root / "samples" / "commissioning"
    T = root / "truth"
    C = root / "check_inputs"
    for d in (S / "dumps" / "bench", S / "dumps" / "datasheet", S / "dumps" / "site" / "oakfield-cold-store",
              S / "dumps" / "site" / "eastgate-dc", S / "dumps" / "site" / "mill-lane", S / "sites" / "eastgate-dc",
              T, C / "quirks", C / "probes"):
        d.mkdir(parents=True, exist_ok=True)
    MODELS = S / "sunspec-models"
    defs = R.ModelDefs(MODELS)
    dflt = defaults_factory(SEED)
    truth = {}

    # ---- s1/s2: bench AX20 (CSV dump + modpoll capture of the first 125 registers), office AX10, WM3 meter
    ax20 = R.build_image(defs, 40000, ax20_bench(), dflt)
    write_dump_csv(ax20, S / "dumps/bench/ax20_bench_2026-09-03.csv",
                   ["Arvenko AX20-TL bench unit (office rack), SN AX20T2318K0457, fw 2.8.1",
                    "exported with the Arvenko service tool 'Register export' on 2026-09-03",
                    "address = Modbus protocol address (0-based), value = 16-bit register, hex"])
    first = {k: v for k, v in ax20.items() if k < 40125}
    R.write_modpoll(first, S / "dumps/bench/ax20_bench_modpoll.txt", "192.168.1.50", 1, "2026-09-03 10:42")
    ax10 = R.build_image(defs, 40000, ax10_office(), dflt)
    write_dump_csv(ax10, S / "dumps/bench/ax10_training_rig.csv",
                   ["Arvenko AX10-S on the training rig (2019 unit, fw 1.9.4)",
                    "exported with the Arvenko service tool 'Register export' on 2026-09-04",
                    "address = Modbus protocol address (0-based), value = 16-bit register, hex"])
    wm3 = R.build_image(defs, 0, wm3_meter(), dflt)
    write_dump_csv(wm3, S / "dumps/datasheet/wendmark_wm3ct.csv",
                   ["Wendmark WM3-CT three-phase CT meter, SunSpec map built from the datasheet register table",
                    "(Wendmark puts the SunSpec block at register 0, see datasheet section 7.2)",
                    "address = Modbus protocol address (0-based), value = 16-bit register, hex"])
    for name, img in (("ax20_bench", ax20), ("ax10_rig", ax10), ("wm3ct", wm3)):
        truth[name], _ = decode_truth(img, defs)

    # ---- s3: the bench unit's behaviour (QA quirks; the persona's description is in notes/bench-ax20.md)
    (C / "quirks/bench_ax20.json").write_text(json.dumps(
        {"max_regs": 64, "delay_ms": 120, "close_after": 12, "stale_at": 4, "stale_delay_ms": 2600}, indent=1) + "\n")
    (C / "quirks/bench_ax20_clamp.json").write_text(json.dumps(
        {"max_regs": 64, "delay_ms": 60, "clamp": {str(truth["ax20_bench"]["points"]["121.WMax"]["addr"]): [0, 20000]},
         "read_only": []}, indent=1) + "\n")
    (C / "quirks/plain.json").write_text("{}\n")

    # ---- s4/s5: sheets are hand-written in samples/commissioning/sheets; truth from comparing
    sheets = {}
    for sh in sorted((S / "sheets").glob("*.yaml")):
        sheets[sh.stem] = R.parse_yaml_subset(sh.read_text())

    def cmp(sheet_name, dec):
        rows, verdict = R.compare_sheet(sheets[sheet_name], R.point_map(dec))
        return {"verdict": verdict, "rows": [{k: (v if k != "expected" else json.dumps(v, sort_keys=True))
                                              for k, v in r.items()} for r in rows]}

    _, ax20dec = decode_truth(ax20, defs)
    truth["sheet_haverleigh_on_bench"] = cmp("haverleigh-farm-shop", ax20dec)
    # guarded writes: register addresses and raw values the device must receive
    p = truth["ax20_bench"]["points"]
    truth["writes_s5"] = {
        "WMaxLimPct_70": {"addr": p["123.WMaxLimPct"]["addr"], "raw": 700},
        "WMaxLim_Ena_ENABLED": {"addr": p["123.WMaxLim_Ena"]["addr"], "raw": 1},
        "VRef_230.25_refused_neighbours": ["230.2", "230.3"],
        "WMax_clamped": {"addr": p["121.WMax"]["addr"], "asked": 25000, "device_keeps": 20000},
        "apply_haverleigh": sorted([p["123.WMaxLimPct"]["addr"], p["123.WMaxLim_Ena"]["addr"]]),
        "OutPFSet_0.95": {"addr": p["123.OutPFSet"]["addr"], "raw": 950},
    }

    # ---- s6: Oakfield Cold Store (first real site), captured with modpoll -t 4:hex in 125-register polls
    rnd = random.Random(SEED + 6)
    oak = {}
    for i in range(1, 7):
        sn = "AX33T2405K%04d" % (1180 + i)
        ni = {k: list(v) for k, v in AX33_FW32_NI.items()}
        raw = {}
        over = {}
        if i == 4:
            ni.setdefault(103, []).append("WH")            # comms board swapped in March: energy counter reads 0
        if i == 5:
            over[(121, "VMax")] = 264.5                    # left on the factory value
        models = ax33(sn, "3.2.0", rnd, overrides=over, ni=ni, raw=raw)
        img = R.build_image(defs, 40000, models, dflt)
        oak["INV%02d" % i] = img
        R.write_modpoll(img, S / ("dumps/site/oakfield-cold-store/INV%02d.modpoll.txt" % i), "10.40.7.%d" % (30 + i),
                        1, "2026-10-14 13:%02d" % (5 + 2 * i))
    meter = R.build_image(defs, 40000, wm3f_meter(), dflt)
    R.write_modpoll(meter, S / "dumps/site/oakfield-cold-store/METER.modpoll.txt", "10.40.7.40", 1,
                    "2026-10-14 13:25")
    oak_truth = {}
    for k, img in list(oak.items()) + [("METER", meter)]:
        oak_truth[k], dec = decode_truth(img, defs)
        if k != "METER":
            oak_truth[k]["sheet"] = cmp("oakfield-cold-store", dec)
    truth["oakfield"] = oak_truth
    truth["writes_s6"] = {"ECPNomHz_addr": oak_truth["INV02"]["points"]["121.ECPNomHz"]["addr"]}

    # ---- s7: Eastgate DC, 40 inverters behind 4 RS-485 gateways (fw 3.4.1 implements ECPNomHz)
    rnd = random.Random(SEED + 7)
    gws = [("A", "10.20.1.21"), ("B", "10.20.1.22"), ("C", "10.20.1.23"), ("D", "10.20.1.24")]
    inv_lines = ["# Eastgate DC (roof blocks A-D) - from the O&M asset register, exported 2026-11-02",
                 "# each roof block: one Modbus TCP to RS-485 gateway, inverters daisy-chained, unit id = position",
                 "tag,block,gateway_ip,port,unit_id,make,model,serial"]
    site = {"gateways": []}
    east_truth = {}
    fw34_ni = {k: [x for x in v if x not in ("ECPNomHz", "ConnPh")] for k, v in AX33_FW32_NI.items()}
    for g, ip in gws:
        gw = {"name": "gw-" + g.lower(), "ip": ip, "units": []}
        for u in range(1, 11):
            tag = "%s%02d" % (g, u)
            sn = "AX33T2511K%04d" % (2000 + (ord(g) - 65) * 10 + u)
            over = {}
            fw = "3.4.1"
            if tag == "A04":
                over[(123, "WMaxLimPct")] = 100.0
                over[(123, "WMaxLim_Ena")] = "DISABLED"
            else:
                over[(123, "WMaxLimPct")] = 80.0
                over[(123, "WMaxLim_Ena")] = "ENABLED"
            if tag == "B09":
                over[(121, "ECPNomHz")] = 60.00
            if tag == "C03":
                fw = "3.3.9"
            models = ax33(sn, fw, rnd, overrides=over, ni={k: list(v) for k, v in fw34_ni.items()})
            img = R.build_image(defs, 40000, models, dflt)
            write_dump_csv(img, S / ("dumps/site/eastgate-dc/%s.csv" % tag),
                           ["Eastgate DC inverter %s (%s), from the Arvenko factory acceptance export" % (tag, sn),
                            "address = Modbus protocol address (0-based), value = 16-bit register, hex"])
            inv_lines.append("%s,%s,%s,502,%d,Arvenko,AX33-TL,%s" % (tag, g, ip, u, sn))
            gw["units"].append({"unit": u, "tag": tag, "image": sorted([[a2, v2] for a2, v2 in img.items()])})
            dt, dec = decode_truth(img, defs)
            east_truth[tag] = {"sheet": cmp("eastgate-dc", dec), "W": dt["points"]["103.W"]["value"]}
        site["gateways"].append(gw)
    (S / "sites/eastgate-dc/inventory.csv").write_text("\n".join(inv_lines) + "\n")
    (C / "eastgate_site.json").write_text(json.dumps(site, separators=(",", ":")) + "\n")
    (C / "quirks/eastgate_gateways.json").write_text(json.dumps(
        {"min_gap_ms": 50, "serial_ms_per_req": 6, "serial_ms_per_reg": 0.55, "max_conns": 2,
         "flaky": {"gw-c/7": 2}, "offline": ["gw-d/10"], "offline_after_ms": 400}, indent=1) + "\n")
    east_truth["C07"]["note"] = "drops its first two requests, answers after a retry"
    east_truth["D10"] = {"sheet": None, "unreachable": True, "note": "gateway answers exception 0x0B"}
    counts = {"PASS": 0, "FAIL": 0}
    for tag, t in east_truth.items():
        if t.get("sheet"):
            counts[t["sheet"]["verdict"]] = counts.get(t["sheet"]["verdict"], 0) + 1
    truth["eastgate"] = {"units": east_truth, "counts": counts, "unreachable": ["D10"],
                         "fail": sorted(k for k, t in east_truth.items() if t.get("sheet") and t["sheet"]["verdict"] == "FAIL")}
    # the s7 time budget is calibrated separately by gen/ref_site_scan.py (truth/site_timing.json)
    truth["eastgate"]["registers_per_inverter"] = len(site["gateways"][0]["units"][0]["image"])

    # ---- s8: Solvane hybrids (7xx DER models, repeating groups, a longer 702 on fw 2.4)
    rnd = random.Random(SEED + 8)
    c24 = {1: [(92.0, 30.0), (97.0, 0.0), (103.3, 0.0), (108.0, -30.0)],
           2: [(90.0, 44.0), (95.0, 0.0), (105.0, 0.0), (110.0, -44.0)],
           3: [(93.0, 20.0), (107.0, -20.0)]}
    hx10 = R.build_image(defs, 40000, solvane("HX10-H", "2.4.0", "SVH10A24-000318", 3, 4, 3, 4, c24, rnd), dflt)
    write_dump_csv(hx10, S / "dumps/datasheet/solvane_hx10_fw240.csv",
                   ["Solvane HX10-H hybrid, fw 2.4.0, register export from the Solvane installer app",
                    "address = Modbus protocol address (0-based), value = 16-bit register, hex"])
    c17 = {1: [(92.0, 30.0), (96.7, 0.0), (103.3, 0.0), (108.0, -30.0)],
           2: [(88.0, 40.0), (92.0, 20.0), (96.0, 0.0), (104.0, 0.0), (108.0, -20.0), (112.0, -40.0)]}
    hx6 = R.build_image(defs, 40000, solvane("HX6-H", "1.7.2", "SVH06A19-004471", 2, 6, 2, 0, c17, rnd,
                                             with703=False), dflt)
    write_dump_csv(hx6, S / "dumps/datasheet/solvane_hx6_fw172.csv",
                   ["Solvane HX6-H hybrid, fw 1.7.2 (2023 stock), register export from the Solvane installer app",
                    "address = Modbus protocol address (0-based), value = 16-bit register, hex"])
    for name, img in (("hx10", hx10), ("hx6", hx6)):
        truth[name], dec = decode_truth(img, defs)
        truth[name]["sheet"] = cmp("solvane-hybrid", dec)
    truth["writes_s8"] = {"Crv2_Pt3_Var": {"addr": truth["hx10"]["points"]["705.Crv[2].Pt[3].Var"]["addr"],
                                            "value": -20.0, "raw": (-200) & 0xFFFF},
                          "Crv1_ReadOnly": truth["hx10"]["points"]["705.Crv[1].ReadOnly"]["value"]}

    # ---- s9: Kingsway Primary (the near miss) - the sheet still carries the template's power limit
    _, d9 = decode_truth(ax20, defs)
    truth["sheet_kingsway_on_bench"] = cmp("kingsway-primary", d9)

    # ---- s10: Pellam PS-8 on RS-485 (non-SunSpec, map file), three units
    mapdoc = R.parse_yaml_subset((S / "maps/pellam-ps8.yaml").read_text())
    rnd = random.Random(SEED + 10)
    pel = {}
    for u in (1, 2, 3):
        img = {}
        sn = "PS8-23%05d" % (11870 + u)
        b = sn.encode() + b"\x00" * (12 - len(sn))

        def put(ref, words):
            t = "input" if ref < 40001 else "holding"
            a0 = ref - (30001 if t == "input" else 40001)
            for i, w in enumerate(words):
                img[(t, a0 + i)] = w & 0xFFFF
        put(30001, [int.from_bytes(b[i:i + 2], "big") for i in range(0, 12, 2)])
        put(30007, [412 if u != 3 else 398])
        put(30008, [0, 0, 0])
        put(30011, [1])
        put(30012, [0])
        put(30013, [int(round((560 + 10 * u + rnd.random() * 5) * 10)), int(round((5.5 + u * 0.2) * 100))])
        put(30015, [0] * 6)
        w = 5800 + 230 * u + rnd.randint(0, 50)
        put(30021, [w & 0xFFFF, w >> 16])
        put(30023, [int(round((21.4 + u) * 10))])
        put(30024, [0])
        e = 412137 + 70011 * u
        put(30025, [e & 0xFFFF, e >> 16])
        put(30027, [0] * 4)
        put(30031, [int(round((239.8 + 0.3 * u) * 10)), int(round(w / 240.0 * 100))])
        put(30033, [0, 0])
        put(30035, [5001])
        put(30036, [0] * 5)
        put(30041, [(-35 + 8 * u) & 0xFFFF])
        put(30042, [0, 0, 0])
        put(30045, [998 if u != 2 else 995])
        put(40001, [60 if u != 3 else 100])
        put(40002, [1000])
        put(40003, [0] * 7)
        put(40010, [3 if u != 2 else 1])
        pel[u] = img
        R.write_csv_dump(img, S / ("dumps/site/mill-lane/pellam_u%d.csv" % u),
                         ["Mill Lane Garage, Pellam PS-8 on the RS-485 chain, unit %d, SN %s" % (u, sn),
                          "read with the Pellam service tool over USB-RS485 on 2026-11-20 and saved as CSV",
                          "table = input (FC4) or holding (FC3); address = protocol address (0-based); hex"],
                         table=True)
    pt = {}
    for u, img in pel.items():
        pt[str(u)] = {k: (v if v is None or isinstance(v, str) else round(v, 4)) for k, v in R.decode_map(mapdoc, img).items()}
    msheet = R.parse_yaml_subset((S / "sheets/mill-lane-pellam.yaml").read_text())
    pel_sheet = {}
    for u in pel:
        rows = []
        for key, spec in msheet["settings"].items():  # noqa
            act = pt[str(u)].get(key)
            ok = True
            if "expect" in spec:
                ok = abs(float(act) - float(spec["expect"])) <= float(spec.get("tol", 0)) + 1e-9
            if "min" in spec:
                ok = ok and float(act) >= float(spec["min"]) - 1e-9
            rows.append({"point": key, "actual": act, "result": "PASS" if ok else "FAIL"})
        pel_sheet[str(u)] = {"rows": rows, "verdict": "FAIL" if any(r["result"] == "FAIL" for r in rows) else "PASS"}
    truth["pellam"] = {"points": pt, "sheet": pel_sheet,
                       "writes": {"WMaxLimPct_u3_60": {"table": "holding", "addr": 0, "raw": 60}}}
    (C / "quirks/pellam_bus.json").write_text(json.dumps({"bad_crc_first": True, "delay_ms": 15}, indent=1) + "\n")
    (C / "quirks/pellam_bus_clean.json").write_text(json.dumps({"delay_ms": 15}, indent=1) + "\n")

    # ---- probes for the persona's own simulator (s1 TCP, s6 replay of a capture, s10 RTU)
    b = truth["ax20_bench"]
    (C / "probes/s1_sim_bench.txt").write_text("\n".join([
        "# the AX20 bench dump served by her simulator: SunS marker, common model header, exceptions, writes",
        "read 3 1 40000 4",
        "read 3 1 %d 2" % (b["points"]["1.SN"]["addr"]),
        "read 3 1 39990 4         # below the map: illegal data address",
        "read 3 1 40000 126       # over 125 registers: illegal data value",
        "raw 1 0100000008         # read coils: illegal function",
        "write6 1 %d 700" % b["points"]["123.WMaxLimPct"]["addr"],
        "read 3 1 %d 1" % b["points"]["123.WMaxLimPct"]["addr"],
        "write16 1 %d 20000 2301" % b["points"]["121.WMax"]["addr"],
        "read 3 1 %d 2" % b["points"]["121.WMax"]["addr"],
        "pipeline",
        "read 3 1 40002 2",
        "second_client read 3 1 40000 2",
        "read 3 1 40268 2         # the end marker",
    ]) + "\n")
    (C / "probes/s1_sim_modpoll.txt").write_text("\n".join([
        "# the modpoll capture ([40001] = protocol address 40000) served by her simulator",
        "read 3 1 40000 2",
        "read 3 1 40002 2",
        "read 3 1 40124 1",
        "read 3 1 40125 1         # past the capture: illegal data address",
    ]) + "\n")
    o3 = oak_truth["INV03"]["points"]
    (C / "probes/s6_sim_inv03.txt").write_text("\n".join([
        "# INV03's modpoll capture replayed by her simulator: not-implemented registers must come back raw",
        "read 3 1 %d 1" % o3["103.TmpTrns"]["addr"],
        "read 3 1 %d 1" % o3["121.ECPNomHz"]["addr"],
        "read 3 1 %d 4" % o3["122.ActVAh"]["addr"],
        "read 3 1 %d 2" % o3["122.Tms"]["addr"],
        "read 3 1 %d 1" % o3["103.DCA_SF"]["addr"],
        "read 3 1 40000 2",
    ]) + "\n")
    (C / "probes/s10_sim_rtu.txt").write_text("\n".join([
        "# her simulator answering RTU on a serial path, serving Pellam unit 1's dump",
        "read 4 1 20 2            # 30021 W, low word first",
        "read 3 1 0 1             # 40001 power limit",
        "write6 1 0 55",
        "read 3 1 0 1",
        "read 4 1 4000 1          # not in the map: illegal data address",
    ]) + "\n")
    truth["probes"] = {
        "s1_bench_sn_words": " ".join("%04X" % ax20[a] for a in (b["points"]["1.SN"]["addr"], b["points"]["1.SN"]["addr"] + 1)),
        "s6_raw": {"TmpTrns": "8000", "ECPNomHz": "FFFF", "ActVAh": "0000 0000 0000 0000", "Tms": "FFFF FFFF",
                   "DCA_SF": "8000"},
        "s10_u1_W_words": "%04X %04X" % (pel[1][("input", 20)], pel[1][("input", 21)]),
    }

    # ---- flat keys for the check specs (the spec runner splits truth keys on dots)
    def pv(dev, path, field="value"):
        return dev["points"][path][field]
    b, o, h10, h6 = truth["ax20_bench"], truth["oakfield"], truth["hx10"], truth["hx6"]
    checks = {
        "s1_suns_words": "5375 6E53 0001 0042",
        "s1_sn_words": truth["probes"]["s1_bench_sn_words"],
        "s1_write_addr": b["points"]["123.WMaxLimPct"]["addr"],
        "s2_W": pv(b, "103.W"), "s2_Hz": pv(b, "103.Hz"), "s2_A": pv(b, "103.A"), "s2_WH": pv(b, "103.WH"),
        "s2_VRef": pv(b, "121.VRef"), "s2_OutPFSet": pv(b, "123.OutPFSet"), "s2_SN": pv(b, "1.SN"),
        "s2_Ena": pv(b, "123.WMaxLim_Ena"),
        "s2_meter_W": pv(truth["wm3ct"], "203.W"), "s2_meter_PhVphA": pv(truth["wm3ct"], "203.PhVphA"),
        "s2_meter_TotWhExp": pv(truth["wm3ct"], "203.TotWhExp"),
        "s2_rig_W": pv(truth["ax10_rig"], "101.W"), "s2_rig_Hz": pv(truth["ax10_rig"], "101.Hz"),
        "s3_ECPNomHz": pv(b, "121.ECPNomHz"),
        "s6_inv03_W": pv(o["INV03"], "103.W"), "s6_meter_W": pv(o["METER"], "213.W"),
        "s6_meter_TotWhExp": pv(o["METER"], "213.TotWhExp"),
        "s8_c2p3_V": pv(h10, "705.Crv[2].Pt[3].V"), "s8_c3p2_Var": pv(h10, "705.Crv[3].Pt[2].Var"),
        "s8_mod3_DCV": pv(h10, "160.module[3].DCV"), "s8_Hz": pv(h10, "701.Hz"), "s8_SoC": pv(h10, "713.SoC"),
        "s8_hx6_c2p6_V": pv(h6, "705.Crv[2].Pt[6].V"), "s8_c1p2_V": pv(h10, "705.Crv[1].Pt[2].V"),
        "s8_write_addr": truth["writes_s8"]["Crv2_Pt3_Var"]["addr"],
        "s10_u1_W": truth["pellam"]["points"]["1"]["W"], "s10_u1_EnergyTotal": truth["pellam"]["points"]["1"]["EnergyTotal"],
        "s10_u1_TmpCab": truth["pellam"]["points"]["1"]["TmpCab"], "s10_u1_Fw": truth["pellam"]["points"]["1"]["FwVersion"],
        "s10_u1_SN": truth["pellam"]["points"]["1"]["SerialNo"],
    }
    (T / "checks.json").write_text(json.dumps(checks, indent=1, sort_keys=True) + "\n")

    # ---- summary truth for the checks
    (T / "truth.json").write_text(json.dumps(truth, indent=1, sort_keys=True, default=str) + "\n")
    print("ok: truth keys", sorted(truth))


if __name__ == "__main__":
    main()
