#!/usr/bin/env python3
"""Generate every voicebank asset (stdlib only, deterministic). Hand-written 2026-12-14 (next50 carding pass, w3).

A fictional Accra speech lab's field batches: WAV clips (synthetic voice-like signals, 8 kHz), manifests from the
collection app with its fingerprints, consent registers, contributors, prompt texts; the national-drive fingerprint
export and clip list (--big, not committed); Kofi's notes; truth/voicebank.json from gen/vbref.py.
Usage: python3 -I gen/build_all.py [--big]
"""
import csv, hashlib, io, json, math, random, struct, sys, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vbref as V  # noqa: E402
from notes import NOTES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"

PROMPTS = {   # prompt sheet written for this card (characters checked, not reviewed by native speakers)
 "twi": ["Maakye", "Mema wo akye", "Ɛte sɛn?", "Me ho yɛ", "Medaase", "Wo din de sɛn?", "Me pɛ nsuo", "Bra ha",
         "Kɔ fie", "Dɛn na wopɛ?", "Me nnim", "Ɔkɔɔ dwam"],
 "ga": ["Ojekoo", "Ofainɛ", "Oyiwaladonn", "Te oyɔɔ tɛŋŋ?", "Miiyɔ ojogbaŋŋ", "Mɛni?", "Bia mi", "Yaa shia",
        "Ŋmɛnɛ", "Mɛɛba", "Hiɛ", "Nɔ ko"],
 "ewe": ["Ŋdi", "Akpe", "Woezɔ", "Èfɔa?", "Mefɔ", "Ŋkɔwò ɖe?", "Ɖe kuku", "Va afi sia", "Yi aƒeme", "Ɛ̃", "Ɖevi",
         "Ŋutsu"],
 "dagbani": ["Dasiba", "Naawuni", "Ŋun", "Bɛ", "Zaŋ", "Ʒi", "Yɛli", "Paɣa", "Doo", "Kpaŋ", "Ŋɔ", "Bia"],
}
REGION = {"ASH": "twi", "GAR": "ga", "VOL": "ewe", "CEN": "twi", "NOR": "dagbani"}


def put(rel, data, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, bytes):
        p.write_bytes(data)
    else:
        p.write_text(data, encoding="utf-8")
    return p


def wav(seed, ms, truncate=False):
    r = random.Random(seed)
    n = ms * 8
    f = [r.uniform(120, 260), r.uniform(500, 900), r.uniform(1100, 2400)]
    a = [r.uniform(0.2, 0.5), r.uniform(0.1, 0.3), r.uniform(0.05, 0.15)]
    syl = r.uniform(3, 6)
    out = bytearray()
    for i in range(n):
        t = i / 8000
        env = max(0.0, math.sin(math.pi * syl * t)) ** 2
        v = env * sum(ai * math.sin(2 * math.pi * fi * t) for ai, fi in zip(a, f)) + r.gauss(0, 0.01)
        out += struct.pack("<h", max(-32767, min(32767, int(v * 20000))))
    hdr = b"RIFF" + struct.pack("<I", 36 + len(out)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 16000, 2, 16)
    hdr += b"data" + struct.pack("<I", len(out))
    if truncate:
        out = out[:len(out) * 6 // 10]
    return hdr + bytes(out)


def fingerprint(seed, n, base=None, shift=0):
    r = random.Random("fp-%s" % seed)
    if base is None:
        w = [r.getrandbits(32) for _ in range(n)]
        if r.random() < 0.3:
            for i in range(r.randint(2, 6)):
                w[i] = 0
        return w
    src = base[shift:] if shift >= 0 else [r.getrandbits(32) for _ in range(-shift)] + base
    src = src[:n]
    return [x ^ (r.getrandbits(32) & r.getrandbits(32) & r.getrandbits(32) & r.getrandbits(32)) for x in src]


# --------------------------------------------------------------------------------------------- the small corpus
class World:
    def __init__(self):
        self.r = random.Random(2025)
        self.contrib = {}      # code -> dict(region, language, msisdn)
        self.clips = []        # dict per manifest row
        self.fp = {}

    def contributors(self, region, n, start=1):
        out = []
        for k in range(start, start + n):
            code = "C-%s-%03d" % (region, k)
            self.contrib[code] = {"region": region, "language": REGION[region],
                                  "msisdn": "2330%08d" % self.r.randint(10 ** 7, 10 ** 8 - 1)}
            out.append(code)
        return out

    def batch(self, name, codes, day, app="2.5.1", per=(2, 5), dups=(), typed_old=False, truncated=(), missing=(), root="batches"):
        rows = []
        lang = REGION[name[:3]]
        t0 = datetime.fromisoformat(day + "T08:00:00+00:00")
        k = 0
        for code in codes:
            for j in range(self.r.randint(*per)):
                k += 1
                cid = "%s-%s-%03d" % (name[:3], code[-3:], len([c for c in self.clips + rows if c["contributor"] == code]) + 1)
                ms = self.r.randint(16, 40) * 50
                rec = t0 + timedelta(minutes=self.r.randint(0, 60 * 30))
                txt = self.r.choice(PROMPTS[lang])
                rows.append(dict(clip_id=cid, contributor=code, language=lang, ms=ms, rec=rec, text=txt, app=app, src=None))
        for src_id in dups:     # re-uploads of earlier clips by the same contributor
            src = next(c for c in self.clips if c["clip_id"] == src_id)
            cid = "%s-%s-%03d" % (name[:3], src["contributor"][-3:], len([c for c in self.clips + rows if c["contributor"] == src["contributor"]]) + 1)
            rows.append(dict(clip_id=cid, contributor=src["contributor"], language=src["language"], ms=src["ms"] - 100,
                             rec=t0 + timedelta(minutes=self.r.randint(0, 600)), text=src["text"], app=app, src=src_id))
        rows.sort(key=lambda c: (c["rec"], c["clip_id"]))
        lines = ["clip_file,contributor,language,recorded_at,duration_ms,transcript,app_version,fingerprint"]
        for c in rows:
            n = c["ms"] // 20
            if c["src"]:
                c["fp"] = fingerprint(c["clip_id"], n, base=self.fp[c["src"]], shift=self.r.randint(-5, 5))
            else:
                c["fp"] = fingerprint(c["clip_id"], n)
            self.fp[c["clip_id"]] = c["fp"]
            c["file"] = c["clip_id"] + ".wav"
            c["batch"] = name
            c["root"] = root
            c["truncated"] = c["clip_id"] in truncated
            c["missing"] = c["clip_id"] in missing
            shown = c["text"]
            if typed_old:
                shown = unicodedata.normalize("NFD", shown.replace("ɛ", "3").replace("ɔ", ")").replace("Ɛ", "3").replace("Ɔ", ")"))
            c["typed"] = shown
            c["iso"] = c["rec"].strftime("%Y-%m-%dT%H:%M:%SZ")
            buf = io.StringIO()
            csv.writer(buf, lineterminator="").writerow([c["file"], c["contributor"], c["language"], c["iso"], c["ms"], shown, c["app"],
                                                         "".join("%08x" % w for w in c["fp"])])
            lines.append(buf.getvalue())
            c["line"] = len(lines)
            if not c["missing"]:
                p = put(f"{root}/{name}/{c['file']}", wav(c["clip_id"] if not c["src"] else c["src"], c["ms"], c["truncated"]))
                c["sha"] = hashlib.sha256(p.read_bytes()).hexdigest()
                c["path"] = p
        put(f"{root}/{name}/manifest.csv", "\n".join(lines) + "\n")
        self.clips += rows
        return rows


def consent_rows(w, codes, r, specials):
    rows = []
    n = 0
    for code in codes:
        sp = specials.get(code, {})
        if sp.get("none"):
            continue
        n += 1
        rows.append({"form_id": "CF-2025-%04d" % (n + sp.get("offset", 0)), "contributor": code, "version": "1",
                     "scope": sp.get("scope", "open" if r.random() < 0.7 else "research"),
                     "method": r.choice(["signature", "signature", "thumbprint", "recorded_verbal"]),
                     "signed_at": sp.get("signed_at", "2025-09-%02dT10:00:00Z" % r.randint(1, 28)),
                     "withdrawn_at": sp.get("withdrawn_at", "")})
    return rows


def write_reg(rel, rows):
    buf = io.StringIO()
    wr = csv.DictWriter(buf, ["form_id", "contributor", "version", "scope", "method", "signed_at", "withdrawn_at"], lineterminator="\n")
    wr.writeheader()
    wr.writerows(rows)
    return put(rel, buf.getvalue())


def evaluate(clips, reg_path):
    reg = V.load_consent(reg_path)
    out = []
    for c in clips:
        e = dict(c)
        if c["missing"]:
            e["status"] = "missing_audio"
        else:
            rate, frames = V.wav_frames(c["path"])
            if frames * 1000 * 10 < c["ms"] * rate * 9:
                e["status"] = "truncated"
            else:
                form, why = V.consent_for(reg, c["contributor"], c["iso"])
                e["status"] = why or "accepted"
                if form:
                    e["form"] = form["form_id"] + "@v" + form["version"]
                    e["licence"] = "CC-BY-4.0" if form["scope"] == "open" else "research-only"
        e["norm"] = V.norm_text(c["typed"], c["app"])
        e["split"] = V.split_of(c["contributor"])
        out.append(e)
    return out


def report(ev):
    langs = sorted({e["language"] for e in ev})
    rows = []
    for l in langs:
        acc = [e for e in ev if e["language"] == l and e["status"] == "accepted"]
        rows.append({"language": l, "accepted_clips": len(acc), "accepted_ms": sum(e["ms"] for e in acc),
                     "rejected_clips": sum(1 for e in ev if e["language"] == l and e["status"] != "accepted"),
                     "speakers": len({e["contributor"] for e in acc}),
                     "open_ms": sum(e["ms"] for e in acc if e["licence"] == "CC-BY-4.0"),
                     "research_ms": sum(e["ms"] for e in acc if e["licence"] == "research-only")})
    return rows


def splits(ev):
    return sorted(("%s,%s" % (e["split"], e["clip_id"]) for e in ev if e["status"] == "accepted"))


def lineage(e, dup_of=None, paid=None):
    L = ["source:%s/%s/manifest.csv:%d" % (e["root"], e["batch"], e["line"]), "audio:" + e["sha"], "consent:" + e["form"],
         "licence:" + e["licence"], "split:" + e["split"]]
    if dup_of is not None and e["clip_id"] in dup_of:
        L.append("duplicate_of:" + dup_of[e["clip_id"]])
    if paid is not None and e["clip_id"] in paid:
        L.append("payout:" + paid[e["clip_id"]])
    return L


def dupes(ev):
    acc = [e for e in ev if e["status"] == "accepted"]
    pairs = []
    for i in range(len(acc)):
        for j in range(i + 1, len(acc)):
            a, b = acc[i], acc[j]
            if V.fp_match(a["fp"], b["fp"]):
                pairs.append(tuple(sorted((a["clip_id"], b["clip_id"]))))
    key = {e["clip_id"]: (e["iso"], e["clip_id"]) for e in acc}
    dup_of = V.groups([e["clip_id"] for e in acc], pairs, lambda c: key[c])
    return sorted(pairs), dup_of


def payouts(ev, contrib, dup_of, month):
    per = {}
    paid = {}
    for e in ev:
        if e["status"] != "accepted" or e["clip_id"] in dup_of or not e["iso"].startswith(month):
            continue
        d = per.setdefault(e["contributor"], {}).setdefault(e["language"], [0, 0])
        d[0] += 1
        d[1] += e["ms"]
        paid[e["clip_id"]] = month
    rows = []
    for code in sorted(per):
        amt = sum(n * V.PER_CLIP + V.round_half_up(V.RATE[l] * ms, 1000) for l, (n, ms) in per[code].items())
        if amt:
            rows.append({"msisdn": contrib[code]["msisdn"], "amount_ghs": "%d.%02d" % divmod(amt, 100),
                         "reference": "VB-%s-%s" % (month.replace("-", ""), code)})
    return rows, paid


def main(big):
    w = World()
    r = random.Random(7)
    truth = {}
    codes = {reg: w.contributors(reg, 12) for reg in ("ASH", "GAR", "VOL", "CEN")}
    allc = sum(codes.values(), [])
    # s1 batches (October)
    b1 = [w.batch("ASH_2025-10-06", codes["ASH"], "2025-10-06"), w.batch("GAR_2025-10-08", codes["GAR"], "2025-10-08", missing=()),
          w.batch("VOL_2025-10-13", codes["VOL"], "2025-10-13"), w.batch("CEN_2025-10-20", codes["CEN"], "2025-10-20")]
    # a manifest row whose file never arrived
    gar = b1[1]
    miss = gar[3]
    miss["missing"] = True
    miss["path"].unlink()
    specials = {codes["GAR"][5]: {"none": True}, codes["CEN"][2]: {"none": True},
                codes["ASH"][7]: {"withdrawn_at": "2025-10-07T00:00:00Z"},
                codes["VOL"][4]: {"signed_at": "2025-10-14T09:00:00Z"}}
    reg1 = consent_rows(w, allc, r, specials)
    p_reg1 = write_reg("consent/register.csv", reg1)
    s1c = sum(b1, [])
    ev1 = evaluate(s1c, p_reg1)
    truth["s1"] = {"report": report(ev1), "rejects": sorted("%s,%s" % (e["file"], e["status"]) for e in ev1 if e["status"] != "accepted")}
    truth["s2"] = {"splits": splits(ev1), "cache": sorted(e["clip_id"] for e in ev1 if e["status"] == "accepted")}
    pick = [e for e in ev1 if e["status"] == "accepted"]
    sample3 = [pick[i] for i in (0, 17, 40, 63, 90, 111)]
    truth["s3"] = {e["clip_id"]: lineage(e) for e in sample3}
    # s4: November batches with re-uploads, contributors file
    accepted_oct = [e["clip_id"] for e in ev1 if e["status"] == "accepted"]
    ash_src = [c for c in accepted_oct if c.startswith("ASH")][2:5]
    gar_src = [c for c in accepted_oct if c.startswith("GAR")][1:4]
    b4 = [w.batch("ASH_2025-11-10", codes["ASH"][:6], "2025-11-10", per=(1, 3), dups=ash_src),
          w.batch("GAR_2025-11-12", codes["GAR"][:6], "2025-11-12", per=(1, 3), dups=gar_src)]
    put("contributors/contributors.csv", "contributor,region,language,msisdn\n" + "".join(
        "%s,%s,%s,%s\n" % (k, v["region"], v["language"], v["msisdn"]) for k, v in sorted(w.contrib.items())))
    s4c = s1c + sum(b4, [])
    ev4 = evaluate(s4c, p_reg1)
    pairs4, dup4 = dupes(ev4)
    pay_oct, paid_oct = payouts(ev4, w.contrib, dup4, "2025-10")
    pay_nov, paid_nov = payouts(ev4, w.contrib, dup4, "2025-11")
    paid = dict(paid_oct, **paid_nov)
    byid4 = {e["clip_id"]: e for e in ev4}
    lin4 = {}
    for cid in [p[1] for p in pairs4[:2]] + [p[0] for p in pairs4[:1]] + [sample3[1]["clip_id"]]:
        lin4[cid] = lineage(byid4[cid], dup4, paid)
    truth["s4"] = {"pairs": ["%s,%s" % p for p in pairs4], "dup_of": dup4, "payouts_2025-10": pay_oct, "payouts_2025-11": pay_nov,
                   "lineage": lin4, "splits": splits(ev4)}
    # s6: the Volta December batch from old phones, the updated register
    vol_new = codes["VOL"][:8]
    b6 = w.batch("VOL_2025-12-01", vol_new, "2025-12-01", app="2.3.0", per=(2, 3), typed_old=True)
    trunc = [b6[2]["clip_id"], b6[9]["clip_id"]]
    for c in b6:
        if c["clip_id"] in trunc:
            c["truncated"] = True
            put(f"batches/VOL_2025-12-01/{c['file']}", wav(c["clip_id"], c["ms"], True))
            c["sha"] = hashlib.sha256(c["path"].read_bytes()).hexdigest()
    reg6 = [dict(x) for x in reg1]
    rc = vol_new[1]
    old = next(x for x in reg6 if x["contributor"] == rc)
    scope2 = "research" if old["scope"] == "open" else "open"
    reg6.append(dict(old, form_id="CF-2025-%04d" % 900, version="2", scope=scope2, signed_at="2025-11-25T11:00:00Z"))
    late = codes["VOL"][4]                       # signed after the October recordings; December clips are fine
    p_reg6 = write_reg("consent/register_2025-12.csv", reg6)
    s6c = s4c + b6
    ev6 = evaluate(s6c, p_reg6)
    by6 = {e["clip_id"]: e for e in ev6}
    truth["s6"] = {"report": report(ev6), "rejects": sorted("%s,%s" % (e["file"], e["status"]) for e in ev6 if e["status"] != "accepted"),
                   "transcripts": sorted("%s,%s" % (e["clip_id"], e["norm"]) for e in ev6 if e["batch"] == "VOL_2025-12-01" and e["status"] == "accepted"),
                   "reconsent": {"contributor": rc, "old_clip": next(e["clip_id"] for e in ev6 if e["contributor"] == rc and e["batch"].startswith("VOL_2025-10") and e["status"] == "accepted"),
                                 "new_clip": next(e["clip_id"] for e in ev6 if e["contributor"] == rc and e["batch"] == "VOL_2025-12-01" and e["status"] == "accepted")},
                   "splits": splits(ev6)}
    rcs = truth["s6"]["reconsent"]
    truth["s6"]["reconsent"]["old_lineage"] = [x for x in lineage(by6[rcs["old_clip"]]) if x.split(":")[0] in ("consent", "licence")]
    truth["s6"]["reconsent"]["new_lineage"] = [x for x in lineage(by6[rcs["new_clip"]]) if x.split(":")[0] in ("consent", "licence")]
    # s7: erasure of one contributor (test split, October + November clips, one re-upload)
    cand = [c for c in codes["ASH"] + codes["GAR"] if any(e["contributor"] == c and e["clip_id"] in dup4 for e in ev6)]
    X = sorted(cand, key=lambda c: (V.split_of(c) != "test", c))[0]
    xe = [e for e in ev6 if e["contributor"] == X and e["status"] == "accepted"]
    pairs6, dup6 = dupes(ev6)
    rest = [e for e in ev6 if e["contributor"] != X]
    pairs7, _ = dupes(rest)
    truth["s7"] = {"contributor": X, "split": V.split_of(X), "clips": sorted(e["clip_id"] for e in xe),
                   "needles": {"msisdn": w.contrib[X]["msisdn"], "sha256": sorted(e["sha"] for e in xe),
                               "fingerprint_hex": sorted("".join("%08x" % v for v in e["fp"][8:12]) for e in xe)},
                   "splits": splits(rest), "pairs": ["%s,%s" % p for p in pairs7], "pairs_before": ["%s,%s" % p for p in pairs6],
                   "cache": sorted(e["clip_id"] for e in rest if e["status"] == "accepted"),
                   "erased_lineage_clip": xe[0]["clip_id"]}
    truth["s8"] = {"splits": splits(ev6)}
    # s10: the Tamale partner corpus
    codesN = w.contributors("NOR", 10)
    b10 = w.batch("NOR_2026-01-12", codesN, "2026-01-12", per=(2, 4), root="tamale/batches")
    regN = consent_rows(w, codesN, r, {codesN[3]: {"none": True}})
    for x in regN:
        x["form_id"] = x["form_id"].replace("CF-2025", "TL-2026")
        x["signed_at"] = "2025-12-%02dT10:00:00Z" % r.randint(1, 20)
    p_regN = write_reg("tamale/consent/register.csv", regN)
    evN = evaluate(b10, p_regN)
    truth["s10"] = {"report": report(evN), "splits": splits(evN), "default_splits": splits(ev6),
                    "lineage": {e["clip_id"]: lineage(e) for e in [x for x in evN if x["status"] == "accepted"][1:3]}}
    # hostile inputs, never staged
    put("bad_manifest.csv", "clip_file,contributor,language,recorded_at,duration_ms,transcript,app_version,fingerprint\n"
        "../../etc/passwd,C-ASH-001,twi,2025-10-06T08:00:00Z,1000,x,2.5.1,00\n"
        "x.wav,C-ASH-001,twi,not-a-time,abc,\"unterminated,2.5.1,zz\n", base=C)
    put("not_a_wav.wav", b"ID3\x03\x00" + bytes(60), base=C)
    # the national drive
    truth["s5"], truth["s9"] = drive(big)
    for k, v in NOTES.items():
        put("notes/" + k, v)
    T.mkdir(parents=True, exist_ok=True)
    (T / "voicebank.json").write_text(json.dumps(truth, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("clips", len(s6c), "accepted s1", sum(1 for e in ev1 if e["status"] == "accepted"), "rejects s1", truth["s1"]["rejects"],
          "pairs4", pairs4, "dup4", dup4, "X", X, truth["s7"]["split"], len(xe), "s6 rejects", truth["s6"]["rejects"][-4:],
          "s5", {k: v for k, v in truth["s5"].items() if k != "pairs_sample"}, "s9", truth["s9"]["stats"][:3])


# --------------------------------------------------------------------------------------------- the national drive
N_DRIVE = 400000


def drive_plan():
    r = random.Random(5)
    copy_of = {}
    heads = r.sample(range(N_DRIVE - 50000), 11000)
    used = set(heads)
    for h in heads:
        for _ in range(r.choice([1, 1, 1, 2, 3])):
            while True:
                k = r.randrange(h + 1, N_DRIVE)
                if k not in used:
                    break
            used.add(k)
            copy_of[k] = h
    return copy_of


def drive_clip(k, copy_of, memo):
    if k in memo:
        return memo[k]
    r = random.Random("drive-%d" % k)
    if k in copy_of:
        h = drive_clip(copy_of[k], copy_of, memo)
        ms = max(1000, h["ms"] + r.randint(-300, 300))
        n = ms // 20
        sh = r.randint(-5, 5)
        src = h["fp"][sh:] if sh >= 0 else [r.getrandbits(32) for _ in range(-sh)] + h["fp"]
        fp = [x ^ (r.getrandbits(32) & r.getrandbits(32) & r.getrandbits(32) & r.getrandbits(32)) for x in src[:n]]
        # the app keeps a few words of a re-encoded copy bit-exact; at least two non-silent words stay equal to the
        # original's, so every copy shares an exact word with its group (exact-word index + closure finds all pairs)
        ok = [j for j in range(max(0, -sh), len(fp)) if src[j] != 0]
        for j in r.sample(ok, 2):
            fp[j] = src[j]
        rec = h["rec"] + r.randint(3600, 40 * 86400)
        c = {"contributor": h["contributor"], "language": h["language"], "region": h["region"], "ms": ms, "fp": fp, "rec": rec}
    else:
        cn = int(25000 * r.random() ** 1.5)
        cr = random.Random("drive-c-%d" % cn)
        region = cr.choice(["ASH", "ASH", "GAR", "VOL", "CEN", "NOR", "ASH", "GAR"])
        ms = r.randint(50, 300) * 20
        n = ms // 20
        b = r.randbytes(4 * n)
        fp = list(struct.unpack("<%dI" % n, b))
        if r.random() < 0.3:
            for i in range(r.randint(2, 6)):
                fp[i] = 0
        rec = 1761955200 + r.randint(0, 92 * 86400)          # 2025-11-01 .. 2026-01-31
        c = {"contributor": "C-DRV-%05d" % cn, "language": REGION[region], "region": region, "ms": ms, "fp": fp, "rec": rec}
    if k in HEADS:
        memo[k] = c
    return c


HEADS = set()


def drive(big):
    copy_of = drive_plan()
    HEADS.update(copy_of.values())
    memo = {}
    groups = {}
    for k, h in copy_of.items():
        while h in copy_of:
            h = copy_of[h]
        groups.setdefault(h, [h]).append(k)
    # truth pairs within groups
    pairs = []
    info = {}
    for h, mem in groups.items():
        cs = {k: drive_clip(k, copy_of, memo) for k in mem}
        info.update(cs)
        mem = sorted(mem)
        for i in range(len(mem)):
            for j in range(i + 1, len(mem)):
                if V.fp_match(cs[mem[i]]["fp"], cs[mem[j]]["fp"]):
                    pairs.append((mem[i], mem[j]))
    ids = sorted(info)
    dup_of = V.groups(ids, pairs, lambda k: (info[k]["rec"], k))
    txt = "".join("D%06d,D%06d\n" % p for p in sorted(pairs))
    s5 = {"clips": N_DRIVE, "pairs": len(pairs), "pairs_sha256": hashlib.sha256(txt.encode()).hexdigest(),
          "pairs_sample": ["D%06d,D%06d" % p for p in sorted(pairs)[::400]], "duplicates": len(dup_of)}
    # splits over the drive (duplicates dropped, earliest kept)
    stats = {}
    sample = []
    sr = random.Random(9)
    want = set(sr.sample(range(N_DRIVE), 40)) | set(list(dup_of)[:10])
    fpf = csvf = None
    if big:
        (S / "drive").mkdir(parents=True, exist_ok=True)
        fpf = open(S / "drive" / "fingerprints.bin", "wb")
        fpf.write(b"VBFP" + struct.pack("<I", N_DRIVE))
        csvf = open(S / "drive" / "clips.csv", "w", encoding="utf-8")
        csvf.write("clip_id,contributor,language,region,duration_ms,recorded_at\n")
    for k in range(N_DRIVE):
        c = info.get(k) or drive_clip(k, copy_of, memo)
        if fpf:
            fpf.write(struct.pack("<IH", k, len(c["fp"])) + struct.pack("<%dI" % len(c["fp"]), *c["fp"]))
            csvf.write("D%06d,%s,%s,%s,%d,%s\n" % (k, c["contributor"], c["language"], c["region"], c["ms"],
                                                   datetime.fromtimestamp(c["rec"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))
        if k in dup_of:
            if k in want:
                sample.append("D%06d,excluded" % k)
            continue
        sp = V.split_of(c["contributor"])
        key = (sp, c["language"])
        st = stats.setdefault(key, [0, set(), 0])
        st[0] += 1
        st[1].add(c["contributor"])
        st[2] += c["ms"]
        if k in want:
            sample.append("D%06d,%s" % (k, sp))
    if fpf:
        fpf.close()
        csvf.close()
    rows = [{"split": s, "language": l, "clips": v[0], "speakers": len(v[1]), "duration_ms": v[2]} for (s, l), v in sorted(stats.items())]
    s9 = {"stats": rows, "sample": sorted(sample)}
    return s5, s9


if __name__ == "__main__":
    main("--big" in sys.argv)
