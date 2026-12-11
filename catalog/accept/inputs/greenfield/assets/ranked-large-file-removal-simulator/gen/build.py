#!/usr/bin/env python3
"""reclaim asset generator (Python 3 stdlib only, seeded, deterministic).

Writes Bram's `vaultmeta/` folder (copies of chunkvault metadata: VAULT, catalog, chunks.idx, manifests/*.mf; never
chunk data) into samples/, the check-only inputs into check_inputs/ and the answers into truth/.
Run from the assets folder:   python3 -I gen/build.py          (committed set, ~5 s)
                              python3 -I gen/build.py --big    (also samples/vaultmeta/projects/, the s9 store, ~140 MB,
                                                                gitignored, and truth/big.json; ~60 s)

Every number in truth/ is computed here by reference implementations of the rules Bram states in the idea file
(`evaluate` = plan / holds / buckets / missing-manifest range, `refcounts`, `orphans`, `curve`).
"""
import hashlib
import json
import os
import random
import shutil
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "samples", "vaultmeta")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
UTC = timezone.utc
KiB, MiB, GiB = 1 << 10, 1 << 20, 1 << 30
TRUTH = {}

RATIO = {"rvt": 0.55, "rfa": 0.52, "png": 0.99, "jpg": 0.995, "exr": 0.71, "pdf": 0.88, "rcs": 0.63, "e57": 0.66,
         "dwg": 0.38, "docx": 0.97, "xlsx": 0.96, "zip": 1.0, "mp4": 0.999, "txt": 0.31, "ifc": 0.24, "skp": 0.72,
         "3dm": 0.61, "bin": 0.02, "max": 0.58, "psd": 0.83, "indd": 0.79}


def wfile(path, text, crlf=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if crlf:
        text = text.replace("\n", "\r\n")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def ext_of(path):
    return path.rsplit(".", 1)[-1].lower() if "." in path.rsplit("/", 1)[-1] else "bin"


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------ store model
class Store:
    """Chunk table of one vault. A chunk = [sha256, raw, stored, born]. File version = (mode, owner, mtime, size,
    chunk-index tuple)."""

    def __init__(self, tag, rng):
        self.tag, self.rng, self.chunks = tag, rng, []
        self.zero = None

    def chunk(self, raw, ext, born):
        sha = hashlib.sha256(("chunkvault:%s:%d" % (self.tag, len(self.chunks))).encode()).hexdigest()
        r = RATIO.get(ext, 0.8)
        stored = int(raw * r * self.rng.uniform(0.965, 1.025)) if r < 0.99 else raw + self.rng.randint(40, 400)
        self.chunks.append([sha, raw, max(stored, 96), born])
        return len(self.chunks) - 1

    def split(self, size):
        if size <= 24 * MiB:
            return [size]
        out, rem = [], size
        while rem > 128 * MiB:
            c = int(self.rng.triangular(16, 112, 32) * MiB) + self.rng.randint(0, 4095)
            out.append(c)
            rem -= c
        out.append(rem)
        return out

    def new_file(self, owner, mtime, size, path, born, mode="0660", zeros=0):
        ext = ext_of(path)
        ch = [self.chunk(s, ext, born) for s in self.split(size)]
        if zeros:
            if self.zero is None:
                self.zero = self.chunk(128 * MiB, "bin", born)
            at = self.rng.randrange(1, len(ch))
            ch[at:at] = [self.zero] * zeros
        return (mode, owner, iso(mtime), sum(self.chunks[c][1] for c in ch), tuple(ch))

    def edit(self, fv, owner, mtime, path, born, n=None, grow=0.3):
        ch = list(fv[4])
        ext = ext_of(path)
        for _ in range(n or self.rng.choice([1, 1, 2, 3])):
            i = self.rng.randrange(len(ch))
            if ch[i] == self.zero:
                continue
            raw = self.chunks[ch[i]][1]
            ch[i] = self.chunk(max(MiB, int(raw * self.rng.uniform(0.9, 1.12))), ext, born)
        if self.rng.random() < grow:
            ch.append(self.chunk(int(self.rng.uniform(2, 40) * MiB), ext, born))
        return (fv[0], owner, iso(mtime), sum(self.chunks[c][1] for c in ch), tuple(ch))


def run_id(dt):
    return dt.strftime("%Y-%m-%d_%H%M")


def next_run(t, nightly=False):
    """chunkvault run that wrote a change made at t: archive vault runs at 02:00 on the 1st and every Sunday;
    the projects vault nightly at 02:00."""
    d = datetime(t.year, t.month, t.day, 2, 0, tzinfo=UTC)
    if d <= t:
        d += timedelta(days=1)
    while not nightly and not (d.day == 1 or d.weekday() == 6):
        d += timedelta(days=1)
    return run_id(d)


# ------------------------------------------------------------------------------------------------ writers
def manifest_text(sid, created, source, kind, parent, files, removed=()):
    head = ["chunkvault-manifest 2", "snapshot " + sid, "created " + iso(created), "source " + source,
            "kind " + kind, "parent " + (parent or "-")]
    if kind == "full":
        head.append("files %d" % len(files))
    else:
        head.append("changed %d" % len(files))
        head.append("removed %d" % len(removed))
    out = head + ["---"]
    for path in sorted(files, key=lambda p: p.encode()):
        mode, owner, mtime, size, ch = files[path]
        out.append("F %s %s %s %d %s" % (mode, owner, mtime, size, path))
        out.extend("c " + CH[c][0] for c in ch)
    for path in sorted(removed, key=lambda p: p.encode()):
        out.append("X " + path)
    return "\n".join(out) + "\n"


CH = None  # current store chunk table (set before writing)


def index_text(store, dup_after=(), extra_note=None, only=None):
    order = sorted((i for i in range(len(store.chunks)) if only is None or i in only),
                   key=lambda i: (store.chunks[i][3], i))
    lines = ["# chunkvault chunk index v2", "# sha256 stored raw pack born"]
    if extra_note:
        lines.append("# " + extra_note)
    packs, cur, n_in = {}, None, 0
    for i in order:
        born = store.chunks[i][3]
        if born != cur:
            cur, seq, n_in = born, 0, 0
        if n_in == 32:
            seq, n_in = seq + 1, 0
        n_in += 1
        packs[i] = "pk%s-%02d" % (born.replace("-", "").replace("_", ""), seq)
    for i in order:
        sha, raw, stored, born = store.chunks[i]
        ln = "%s %d %d %s %s" % (sha, stored, raw, packs[i], born)
        lines.append(ln)
        if i in dup_after:
            lines.append(ln)
    return "\n".join(lines) + "\n", packs


def write_vault(root, name, source, created, store, snaps, missing=(), dup=(), note=None, only=None):
    """snaps: list of (sid, created_dt, files). Full manifests only (archive / trio)."""
    global CH
    CH = store.chunks
    if os.path.isdir(root):
        shutil.rmtree(root)
    wfile(os.path.join(root, "VAULT"), "chunkvault 2\nname %s\nsource %s\ncreated %s\nchunker cdc min=16M avg=48M "
          "max=128M\ncompression zstd-6\nmanifest-format 2\n" % (name, source, iso(created)))
    cat = ["# chunkvault catalog v2: snapshot created kind parent"]
    for sid, cdt, files in snaps:
        cat.append("%s %s full -" % (sid, iso(cdt)))
        if sid not in missing:
            wfile(os.path.join(root, "manifests", sid + ".mf"), manifest_text(sid, cdt, source, "full", None, files))
    wfile(os.path.join(root, "catalog"), "\n".join(cat) + "\n")
    txt, packs = index_text(store, dup, note, only)
    wfile(os.path.join(root, "chunks.idx"), txt)
    return packs


# ------------------------------------------------------------------------------------------------ reference rules
def under(path, prefix):
    p = prefix.rstrip("/") + "/"
    return path.startswith(p)


def refcounts(snaps):
    refs, nsnap = {}, {}
    for sid, files in snaps:
        if files is None:
            continue
        seen = set()
        for fv in files.values():
            for c in fv[4]:
                refs[c] = refs.get(c, 0) + 1
                seen.add(c)
        for c in seen:
            nsnap[c] = nsnap.get(c, 0) + 1
    return refs, nsnap


def evaluate(snaps, created, store, drop_snaps=(), before=None, keep=(), paths=(), owners=(), holds=(),
             unknown_mode=None):
    """Bram's rules. A reference = one chunk line of one file in one snapshot. The plan selects references (whole
    snapshots, drop-before date, keep exceptions, subtrees, owners). Holds keep selected references (snapshot hold:
    the whole snapshot; path hold: that subtree in every snapshot). For the chunks the plan touches:
      freed  = no reference left at all;  held = only held references left;  shared = some unselected reference left.
    Orphans are never touched. Unknown snapshots (catalog line, no manifest): upper bound = they reference only the
    chunks the known snapshots show (it adds nothing); lower bound = it also references everything its catalog
    neighbours (previous and next snapshot with a manifest) reference. Chunks only an unknown snapshot wrote and no
    known snapshot references are 'unaccounted' (reported apart, never in freed)."""
    sel_touch, plain, holdk, apparent = set(), set(), {}, set()
    for i, (sid, files) in enumerate(snaps):
        if files is None:
            continue
        snap_sel = (sid in drop_snaps or (before is not None and created[sid] < before)) and sid not in keep
        snap_holds = [h for h in holds if h[1] == "snapshot" and h[2] == sid]
        for path, fv in files.items():
            sel = snap_sel or any(under(path, p) for p in paths) or fv[1] in owners
            if not sel:
                plain.update(fv[4])
                continue
            sel_touch.update(fv[4])
            apparent.add((path, fv[3], fv[2]))
            hh = [h[0] for h in snap_holds] + [h[0] for h in holds if h[1] == "path" and under(path, h[2])]
            if hh:
                for c in fv[4]:
                    holdk.setdefault(c, set()).update(hh)
    if unknown_mode:
        for i, (sid, files) in enumerate(snaps):
            if files is not None:
                continue
            if unknown_mode == "lower":
                for j in (i - 1, i + 1):
                    if 0 <= j < len(snaps) and snaps[j][1] is not None:
                        for fv in snaps[j][1].values():
                            plain.update(fv[4])
    freed = {c for c in sel_touch if c not in plain and c not in holdk}
    held = {c for c in sel_touch if c not in plain and c in holdk}
    shared = {c for c in sel_touch if c in plain}
    st = lambda cs: sum(store.chunks[c][2] for c in cs)
    per_hold = {}
    for c in held:
        for h in holdk[c]:
            per_hold[h] = per_hold.get(h, 0) + store.chunks[c][2]
    return {"freed_bytes": st(freed), "freed_chunks": len(freed), "held_bytes": st(held), "held_chunks": len(held),
            "shared_bytes": st(shared), "shared_chunks": len(shared), "touched_bytes": st(sel_touch),
            "touched_chunks": len(sel_touch), "apparent_bytes": sum(a[1] for a in apparent),
            "per_hold": per_hold, "_freed": freed, "_held": held, "_shared": shared, "_holdk": holdk}


def public(r):
    return {k: v for k, v in r.items() if not k.startswith("_")}


# ------------------------------------------------------------------------------------------------ trio (s1)
def build_trio():
    rng = random.Random(1605)
    st = Store("trio", rng)
    mk = lambda raw, ext, born: st.chunk(raw, ext, born)
    b1, b2, b3 = "2016-05-02_0200", "2016-05-03_0200", "2016-05-04_0200"
    A = mk(1048576, "dwg", b1)
    B = mk(734211, "dwg", b1)
    Z = mk(262144, "bin", b1)
    R1 = mk(1048576, "png", b1)
    R2 = mk(388001, "png", b1)
    C = mk(802113, "dwg", b2)
    N = mk(5120, "txt", b3)
    f = lambda owner, mt, ch: ("0640", owner, mt, sum(st.chunks[c][1] for c in ch), tuple(ch))
    plan1 = f("pieter", "2016-04-29T15:02:11Z", [A, B])
    plan2 = f("pieter", "2016-05-02T16:40:03Z", [A, C])
    zeros = f("pieter", "2016-04-29T15:05:40Z", [Z, Z, Z])
    render = f("pieter", "2016-04-29T15:07:19Z", [R1, R2])
    s1 = {"test/plan.dwg": plan1, "test/zeros.bin": zeros, "test/render.png": render}
    s2 = {"test/plan.dwg": plan2, "test/zeros.bin": zeros, "test/render.png": render,
          "test/copy of render.png": ("0640", "pieter", "2016-05-02T17:12:55Z", render[3], render[4])}
    s3 = {"test/plan.dwg": plan2, "test/zeros.bin": zeros, "test/render.png": render,
          "test/notes.txt": f("pieter", "2016-05-03T09:30:00Z", [N])}
    snaps = [(b1, datetime(2016, 5, 2, 2, 0, 3, tzinfo=UTC), s1), (b2, datetime(2016, 5, 3, 2, 0, 2, tzinfo=UTC), s2),
             (b3, datetime(2016, 5, 4, 2, 0, 4, tzinfo=UTC), s3)]
    write_vault(os.path.join(S, "trio"), "trio", "testbox:/srv/cvtest", datetime(2016, 5, 1, 21, 3, 0, tzinfo=UTC),
                st, snaps)
    refs, ns = refcounts([(a, c) for a, b, c in snaps])
    TRUTH["s1_trio"] = {"refs_total": sum(refs.values()), "unique_chunks": len(refs),
                        "zero_chunk": st.chunks[Z][0], "zero_refs": refs[Z], "zero_snapshots": ns[Z],
                        "render_chunk": st.chunks[R1][0], "render_refs": refs[R1], "render_snapshots": ns[R1],
                        "edited_chunk": st.chunks[B][0], "edited_refs": refs[B], "edited_snapshots": ns[B],
                        "stored_bytes": sum(st.chunks[c][2] for c in refs)}


# ------------------------------------------------------------------------------------------------ archive vault (s1-s8, s10)
FIRST = ["Kees", "Marieke", "Sanne", "Ruud", "Jia", "Jan", "Pieter", "Amira", "Lotte"]


def archive_catalog():
    out = []
    d = datetime(2025, 1, 1, 2, 0, tzinfo=UTC)
    end = datetime(2026, 12, 6, 2, 0, tzinfo=UTC)
    while d <= end:
        if d.day == 1 or (d >= datetime(2026, 10, 4, tzinfo=UTC) and d.weekday() == 6):
            out.append(d)
        d += timedelta(days=1)
    return out


def build_archive():
    rng = random.Random(20261207)
    st = Store("archive", rng)
    state = {}

    def add(path, owner, mt, size, mode="0660", zeros=0):
        state[path] = st.new_file(owner, mt, size, path, next_run(mt), mode, zeros)

    def copy(src, dst, owner, mt):
        fv = state[src]
        state[dst] = (fv[0], owner, iso(mt), fv[3], fv[4])

    def edit(path, owner, mt, n=None, grow=0.3):
        state[path] = st.edit(state[path], owner, mt, path, next_run(mt), n, grow)

    def dt(y, m, d, h=None, mi=None):
        h = rng.randint(8, 18) if h is None else h
        mi = rng.randint(0, 59) if mi is None else mi
        return datetime(y, m, d, h, mi, rng.randint(0, 59), tzinfo=UTC)

    def rnd(lo, hi):
        return int(rng.uniform(lo, hi) * MiB) + rng.randint(0, MiB - 1)

    # ---- initial share (files from 2016-2024; their chunks were written by runs long since pruned)
    KO = "projects/2017-competitions/Kade Oost/"
    add(KO + "model/central.rvt", "jlee", dt(2017, 5, 30, 17), rnd(400, 430))
    edit_src = state[KO + "model/central.rvt"]
    # the detached copy: same model saved detached -> most chunks shared
    ch = list(edit_src[4])
    for i in rng.sample(range(len(ch)), 3):
        ch[i] = st.chunk(st.chunks[ch[i]][1], "rvt", next_run(dt(2017, 6, 2)))
    state[KO + "model/central_detached.rvt"] = ("0660", "mvandam", iso(dt(2017, 6, 2, 11)),
                                                sum(st.chunks[c][1] for c in ch), tuple(ch))
    add(KO + "model/KO_site.rvt", "jlee", dt(2017, 5, 22), rnd(150, 165))
    for n, (lo, hi) in [("KO_aerial_v6.png", (60, 68)), ("KO_quay_dusk.png", (55, 60)), ("KO_atrium.exr", (270, 300)),
                        ("KO_street.png", (44, 50))]:
        add(KO + "renders/" + n, "jlee", dt(2017, 6, rng.randint(5, 14), 22), rnd(lo, hi))
    for i in range(1, 5):
        add(KO + "boards/KO_board_A1_%02d.pdf" % i, "mvandam", dt(2017, 6, 15, 18), rnd(90, 180))
    add(KO + "pointcloud/KO_quay_scan.rcs", "mvandam", dt(2017, 3, 21, 14), rnd(3700, 3900), zeros=3)
    add(KO + "docs/KO_jury_report.pdf", "mvandam", dt(2017, 9, 12), rnd(3, 5))
    add(KO + "docs/KO_brief.docx", "mvandam", dt(2017, 2, 6), int(1.2 * MiB))
    MK = "projects/2017-competitions/Museumkwartier/"
    add(MK + "model/MK_main.rvt", "sbos", dt(2017, 10, 3), rnd(340, 360))
    for i in range(1, 5):
        add(MK + "renders/MK_render_%02d.png" % i, "sbos", dt(2017, 10, 9, 21), rnd(40, 70))
    for i in range(1, 4):
        add(MK + "boards/MK_A0_%02d.pdf" % i, "sbos", dt(2017, 10, 12), rnd(120, 200))
    SN = "projects/2017-competitions/Sportcampus Noord/"
    add(SN + "model/central.rvt", "rkoster", dt(2017, 11, 20), rnd(270, 290))
    for i in range(1, 4):
        add(SN + "renders/SN_%02d.png" % i, "rkoster", dt(2017, 11, 24), rnd(35, 55))
    for i in range(1, 3):
        add(SN + "boards/SN_A1_%02d.pdf" % i, "rkoster", dt(2017, 11, 27), rnd(80, 130))
    AR = "projects/2017-competitions-archief/"
    for n, sz in [("KO_inzending_2017.zip", 640), ("MK_inzending_2017.zip", 520), ("SN_inzending_2017.zip", 410)]:
        add(AR + n, "admin", dt(2018, 1, 15), rnd(sz, sz + 20), mode="0640")
    HP = "projects/2018-competitions/Havenpoort/"
    add(HP + "model/HP_central.rvt", "jleeuwen", dt(2018, 4, 9), rnd(370, 390))
    for i in range(1, 6):
        add(HP + "renders/HP_%02d.png" % i, "ahaddad", dt(2018, 4, 16), rnd(40, 75))
    for i in range(1, 4):
        add(HP + "boards/HP_A1_%02d.pdf" % i, "ahaddad", dt(2018, 4, 20), rnd(100, 160))
    add(HP + "pointcloud/HP_scan.rcs", "jleeuwen", dt(2018, 2, 27), rnd(2150, 2250), zeros=2)
    copy(KO + "renders/KO_quay_dusk.png", HP + "references/KO_quay_dusk.png", "ahaddad", dt(2018, 3, 12))
    copy(MK + "boards/MK_A0_02.pdf", HP + "references/MK_A0_02.pdf", "ahaddad", dt(2018, 3, 12))
    SP = "projects/2018-competitions/Stationsplein/"
    add(SP + "model/SP_central.rvt", "pdekker", dt(2018, 9, 3), rnd(290, 310))
    for i in range(1, 4):
        add(SP + "renders/SP_%02d.png" % i, "pdekker", dt(2018, 9, 10), rnd(45, 65))
    for i in range(1, 3):
        add(SP + "boards/SP_A1_%02d.pdf" % i, "pdekker", dt(2018, 9, 12), rnd(90, 140))
    add(SP + "pointcloud/SP_scan.rcs", "pdekker", dt(2018, 8, 14), rnd(2850, 2950))
    BZ = "projects/2019-Bibliotheek Zuid/"
    add(BZ + "model/central.rvt", "mvandam", dt(2020, 6, 30), rnd(510, 530))
    add(BZ + "model/BZ_structure.rvt", "jleeuwen", dt(2020, 6, 26), rnd(220, 240))
    for i in range(1, 5):
        add(BZ + "renders/BZ_%02d.png" % i, "mvandam", dt(2020, 5, 11), rnd(45, 70))
    for i in range(1, 4):
        add(BZ + "boards/BZ_A1_%02d.pdf" % i, "mvandam", dt(2019, 11, 4), rnd(90, 150))
    for i in (1, 2):   # nested 2017-competitions folder: copies of two Kade Oost boards as references
        copy(KO + "boards/KO_board_A1_%02d.pdf" % i,
             BZ + "references/2017-competitions/Kade Oost/boards/KO_board_A1_%02d.pdf" % i, "mvandam", dt(2019, 3, 4))
    copy(KO + "renders/KO_street.png", BZ + "references/2017-competitions/Kade Oost/KO_street.png", "mvandam",
         dt(2019, 3, 4))
    for i in range(1, 13):
        add(BZ + "dwg/BZ_GR_%02d.dwg" % i, "jleeuwen", dt(2020, 3, 1 + i), rnd(3, 22))
    SK = "projects/2021-Stadskantoor/"
    add(SK + "model/SK_central.rvt", "pdekker", dt(2024, 12, 18), rnd(660, 690))
    add(SK + "model/SK_MEP.rvt", "pdekker", dt(2024, 12, 11), rnd(300, 330))
    for i in range(1, 6):
        add(SK + "renders/SK_%02d.png" % i, "jlee" if i <= 3 else "pdekker", dt(2024, 10, 2 + i), rnd(50, 80))
    add(SK + "pointcloud/SK_existing.rcs", "pdekker", dt(2022, 1, 19), rnd(5000, 5200), zeros=4)
    for i in range(1, 21):
        add(SK + "dwg/SK_%s_%02d.dwg" % (["GR", "DS", "AZ"][i % 3], i), "pdekker", dt(2024, 11, 1 + i % 28),
            rnd(2, 30))
    for n in ("SK_PvE_v4.docx", "SK_planning.xlsx", "SK_bouwbesluit_toets.pdf"):
        add(SK + "docs/" + n, "pdekker", dt(2024, 9, 20), rnd(1, 6))
    WH = "projects/2022-Woontoren Havenkwartier/"
    add(WH + "model/WH_central.rvt", "jlee", dt(2024, 12, 20), rnd(580, 600))
    for i in range(1, 7):
        add(WH + "renders/WH_%02d.png" % i, "jlee", dt(2024, 11, 4 + i), rnd(55, 85))
    for i in range(1, 4):
        add(WH + "boards/WH_A1_%02d.pdf" % i, "sbos", dt(2024, 6, 3), rnd(100, 150))
    add(WH + "model/WH_site.ifc", "sbos", dt(2024, 3, 3), rnd(140, 150))
    BL = "projects/2020-Brede School Lindenhof/"
    add(BL + "model/BL_central.rvt", "rkoster", dt(2021, 8, 30), rnd(420, 440))
    for i in range(1, 5):
        add(BL + "renders/BL_%02d.png" % i, "rkoster", dt(2021, 7, 1 + i), rnd(40, 60))
    add(BL + "pointcloud/BL_site.e57", "rkoster", dt(2020, 2, 11), rnd(1800, 1900))
    for i in range(1, 9):
        add(BL + "dwg/BL_%02d.dwg" % i, "rkoster", dt(2021, 6, 1 + i), rnd(3, 18))
    ZD = "projects/2024-Zorgcentrum De Linde/"
    add(ZD + "model/ZD_central.rvt", "ahaddad", dt(2024, 12, 19), rnd(380, 400))
    add(ZD + "pointcloud/ZD_existing.rcs", "ahaddad", dt(2024, 5, 14), rnd(2400, 2500), zeros=2)
    for i in range(1, 4):
        add(ZD + "renders/ZD_%02d.png" % i, "ahaddad", dt(2024, 11, 20 + i), rnd(45, 65))
    PF = "projects/2023-Portfolio/"
    for i in range(1, 6):
        add(PF + "spreads/PF_spread_%02d.indd" % i, "pdekker", dt(2023, 9, 1 + i), rnd(30, 90))
    LIB = "library/"
    for i in range(1, 41):
        add(LIB + "families/%s_%02d.rfa" % (rng.choice(["Deur", "Raam", "Kozijn", "Trap", "Gevelpaneel"]), i),
            "admin", dt(2024, 10, 1 + i % 28), rnd(0.4, 8), mode="0644")
    tex = []
    for i in range(1, 31):
        n = LIB + "textures/%s_%02d.jpg" % (rng.choice(["baksteen", "beton", "hout_eiken", "natuursteen", "zink"]), i)
        add(n, "admin", dt(2024, 10, 5 + i % 20), rnd(5, 24), mode="0644")
        tex.append(n)
    for n in tex[:6]:
        copy(n, SK + "textures/" + n.rsplit("/", 1)[1], "pdekker", dt(2024, 10, 30))
    for n in tex[4:9]:
        copy(n, WH + "textures/" + n.rsplit("/", 1)[1], "jlee", dt(2024, 11, 2))
    for i, (nm, sz) in enumerate([("walkthrough_SK_draft.mp4", 1400), ("Zorgcentrum_fly.mp4", 1100),
                                  ("Havenpoort_film_2018.mp4", 1900), ("site_photos_2019.zip", 1250)]):
        add("users/jleeuwen/" + nm, "jleeuwen", dt(2024, 2 + i, 7), rnd(sz, sz + 60))
    for i in range(1, 4):
        add("users/jlee/scratch/WH_massing_%02d.rvt" % i, "jlee", dt(2024, 7, 3 + i), rnd(120, 180))
    add("users/jlee/notes/handover_WH.docx", "jlee", dt(2024, 12, 2), rnd(0.2, 1))
    add("users/mvandam/scratch/BZ_detail_test.rvt", "mvandam", dt(2024, 8, 8), rnd(90, 110))
    add("users/pdekker/portfolio/raw_photos_2023.zip", "pdekker", dt(2023, 12, 1), rnd(800, 860))

    # ---- orphans from a pre-2.4 prune of 2024-11-03: chunks of deleted temp exports, never referenced again
    pr = "2024-11-03_0200"
    orphan_prune = [st.chunk(rnd(16, 100), "mp4", pr) for _ in range(19)]
    # chunks of the same run that are still referenced (library textures written by that run share its packs)
    for i in range(1, 9):
        add(LIB + "textures/natuursteen_extra_%02d.jpg" % i, "admin", datetime(2024, 11, 2, 15, i, 0, tzinfo=UTC),
            rnd(6, 20), mode="0644")

    # ---- events between snapshots
    ev = []
    cat = archive_catalog()
    for d in cat:   # monthly model saves; weekly in the last quarter
        if d.year == 2026 and d.month >= 10 or d.day == 1:
            t = d - timedelta(days=rng.randint(2, 5), hours=rng.randint(3, 9))
            ev.append((t, "edit", SK + "model/SK_central.rvt", "pdekker"))
            if rng.random() < 0.6:
                ev.append((t + timedelta(hours=1), "edit", SK + "dwg/SK_DS_01.dwg", "pdekker"))
        if d.day == 1 and d < datetime(2026, 7, 1, tzinfo=UTC):
            t = d - timedelta(days=rng.randint(3, 9), hours=rng.randint(2, 6))
            ev.append((t, "edit", WH + "model/WH_central.rvt",
                       "jlee" if t < datetime(2025, 8, 15, tzinfo=UTC) else "sbos"))
        if d.day == 1 and d < datetime(2026, 4, 1, tzinfo=UTC):
            ev.append((d - timedelta(days=6, hours=3), "edit", ZD + "model/ZD_central.rvt", "ahaddad"))
    ev += [
        (dt(2025, 3, 10, 16), "add", SK + "renders/SK_06_v2.png", "pdekker", (60, 75)),
        (dt(2025, 5, 20, 11), "del", MK + "renders/", None),
        (dt(2025, 7, 22, 15), "add", "users/jlee/exports/WH_walkthrough_final.mp4", "jlee", (1500, 1600)),
        (dt(2025, 7, 23, 10), "add", "users/jlee/exports/KO_competition_film.mp4", "jlee", (900, 950)),
        (dt(2025, 7, 24, 9), "add", "users/jlee/exports/SK_renders_hires.zip", "jlee", (700, 760)),
        (dt(2025, 9, 15, 14), "del", "users/jlee/", None),
        (dt(2025, 10, 6, 10), "copy", KO + "renders/KO_aerial_v6.png", PF + "images/KO_aerial_v6.png", "pdekker"),
        (dt(2025, 10, 6, 10, 5), "copy", WH + "renders/WH_02.png", PF + "images/WH_02.png", "pdekker"),
        (dt(2025, 10, 6, 10, 9), "copy", WH + "renders/WH_05.png", PF + "images/WH_05.png", "pdekker"),
        (dt(2025, 11, 12, 15), "edit", KO + "renders/KO_quay_dusk.png", "mvandam"),
        (dt(2025, 9, 3, 14), "edit", HP + "renders/HP_03.png", "ahaddad"),
        (dt(2025, 11, 20, 10), "add", HP + "boards/HP_poster_lezing.pdf", "ahaddad", (60, 90)),
        (dt(2026, 2, 10, 9), "del", SP + "pointcloud/", None),
        (dt(2026, 3, 5, 16), "add", KO + "portfolio/KO_portfolio_2026.pdf", "mvandam", (135, 145)),
        (dt(2026, 6, 2, 11), "add", "projects/2025-Sporthal Spoorzone/pointcloud/SS_site.rcs", "rkoster",
         (2600, 2700)),
        (dt(2026, 6, 3, 11), "add", "projects/2025-Sporthal Spoorzone/model/SS_central.rvt", "rkoster", (250, 270)),
        (dt(2026, 10, 28, 17), "add", SN + "renders/SN_aerial_v7.png", "rkoster", (62, 66)),
        (dt(2026, 11, 5, 16), "add", SN + "renders/SN_test_night.png", "rkoster", (50, 56)),
        (dt(2026, 11, 10, 12), "add", SN + "renders/SN_aerial_v8.png", "rkoster", (62, 66)),
        (dt(2026, 11, 10, 12, 30), "del", SN + "renders/SN_aerial_v7.png", None),
        (dt(2026, 11, 12, 9), "del", SN + "renders/SN_test_night.png", None),
        (dt(2026, 11, 19, 13), "edit", "projects/2025-Sporthal Spoorzone/model/SS_central.rvt", "rkoster"),
    ]
    for d in cat:
        if d >= datetime(2026, 7, 1, tzinfo=UTC) and d.day == 1:
            ev.append((d - timedelta(days=4, hours=2), "edit", "projects/2025-Sporthal Spoorzone/model/SS_central.rvt",
                       "rkoster"))
    ev.sort(key=lambda e: (e[0], e[2]))

    def apply(e):
        t, kind = e[0], e[1]
        if kind == "edit":
            edit(e[2], e[3], t)
        elif kind == "add":
            lo, hi = e[4]
            add(e[2], e[3], t, rnd(lo, hi), mode="0660")
        elif kind == "del":
            for p in [p for p in state if p == e[2] or p.startswith(e[2])]:
                del state[p]
        elif kind == "copy":
            copy(e[2], e[3], e[4], t)

    snaps, created = [], {}
    k = 0
    for d in cat:
        while k < len(ev) and ev[k][0] < d:
            apply(ev[k])
            k += 1
        sid = run_id(d)
        cdt = d + timedelta(seconds=rng.randint(2, 9))
        snaps.append((sid, cdt, dict(state)))
        created[sid] = cdt
    # Sunday run 2025-06-15 was interrupted, resumed, later pruned by a pre-2.4 prune: its chunks stay as orphans
    orphan_int = [st.chunk(rnd(20, 110), "png", "2025-06-15_0200") for _ in range(23)]
    # the 2025-07-27 run retried three chunk appends after a NAS hiccup: three duplicate index lines
    aug = [x for x in snaps if x[0] == "2025-08-01_0200"][0][2]
    dup = set(aug["users/jlee/exports/KO_competition_film.mp4"][4][:3])

    # Tuesday 2026-12-08 14:30: manual snapshot before a folder restructure. The municipality came back to the 2017
    # Sportcampus Noord entry; on Monday afternoon rkoster copied it into a new project folder (dedups completely)
    state1208 = dict(state)
    KP = "projects/2026-Sportcampus Noord/"
    t = datetime(2026, 12, 7, 15, 12, 40, tzinfo=UTC)
    for p in ["model/central.rvt", "renders/SN_aerial_v8.png", "renders/SN_01.png", "renders/SN_02.png",
              "boards/SN_A1_01.pdf", "boards/SN_A1_02.pdf"]:
        fv = state1208[SN + p]
        state1208[KP + "competition-2017/" + p] = (fv[0], "rkoster", iso(t), fv[3], fv[4])
    d1208 = datetime(2026, 12, 8, 14, 30, 0, tzinfo=UTC)
    # 2026-12-13 weekly run (only in the copy pulled after the Sunday scrub)
    state1213 = dict(state1208)
    state1213[SK + "model/SK_central.rvt"] = st.edit(state1213[SK + "model/SK_central.rvt"], "pdekker",
                                                       datetime(2026, 12, 10, 16, 20, 0, tzinfo=UTC),
                                                       SK + "model/SK_central.rvt", "2026-12-13_0200")
    d1213 = datetime(2026, 12, 13, 2, 0, 6, tzinfo=UTC)

    src, made = "nas01:/tank/archive", datetime(2016, 2, 8, 11, 42, 10, tzinfo=UTC)
    # all three copies share one chunk table; each index lists only chunks that existed when it was copied
    # chunks of versions that only ever lived in pruned Sunday runs were deleted by those prunes: not in the index
    refd = set()
    for _, _, f in snaps:
        for fv in f.values():
            refd.update(fv[4])
    base = refd | set(orphan_prune) | set(orphan_int)
    later = set(base)
    for f in (state1208, state1213):
        for fv in f.values():
            later.update(fv[4])
    ret = dict(st=st, snaps=snaps, created=created, orphan_prune=orphan_prune, orphan_int=orphan_int, dup=dup,
               indexed=base, indexed1214=later)
    # ---- archive (Monday 7 Dec copy)
    packs = write_vault(os.path.join(S, "archive"), "archive", src, made, st, [(a, b, c) for a, b, c in snaps],
                        dup=dup, only=base)
    ret["packs"] = packs
    # ---- archive-1208 (Tuesday copy: + manual snapshot; copies only, no new chunks)
    s1208 = snaps + [("2026-12-08_1430", d1208, state1208)]
    write_vault(os.path.join(S, "archive-1208"), "archive", src, made, st, s1208, dup=dup, only=base)
    # ---- archive-1214 (after the Sunday scrub: + 13 Dec run, 2026-11-08 manifest lost)
    s1214 = s1208 + [("2026-12-13_0200", d1213, state1213)]
    write_vault(os.path.join(S, "archive-1214"), "archive", src, made, st, s1214, missing={"2026-11-08_0200"},
                dup=dup, only=later)
    created["2026-12-08_1430"] = d1208
    created["2026-12-13_0200"] = d1213
    ret.update(s1208=s1208, s1214=s1214)
    return ret


def archive_truth(a):
    st, snaps, created = a["st"], a["snaps"], a["created"]
    plain = [(s, f) for s, _, f in snaps]
    refs, ns = refcounts(plain)
    idx_chunks = set(a["indexed"])
    orph = sorted(idx_chunks - set(refs))
    st_ = lambda cs: sum(st.chunks[c][2] for c in cs)
    # most-shared chunk and an ordinary one for the s1 per-chunk check
    zero = st.zero
    centr = None
    for c in sorted(refs, key=lambda c: (-ns[c], c)):
        if c != zero and refs[c] > ns[c]:
            centr = c
            break
    newest = snaps[-1][2]
    TRUTH["s1_archive"] = {
        "snapshots": len(snaps), "refs_total": sum(refs.values()), "unique_referenced": len(refs),
        "index_lines": len(idx_chunks) + len(a["dup"]), "index_unique": len(idx_chunks),
        "stored_referenced": st_(refs), "files_newest": len(newest),
        "zero_chunk": st.chunks[zero][0], "zero_refs": refs[zero], "zero_snapshots": ns[zero],
        "zero_stored": st.chunks[zero][2], "copy_chunk": st.chunks[centr][0], "copy_refs": refs[centr],
        "copy_snapshots": ns[centr]}
    # ---- s2 owner jlee
    j = evaluate(plain, created, st, owners={"jlee"})
    jw = evaluate(plain, created, st, owners={"jlee", "jleeuwen"})
    TRUTH["s2"] = {"jlee": public(j), "jlee_with_jleeuwen_freed": jw["freed_bytes"],
                   "jleeuwen": public(evaluate(plain, created, st, owners={"jleeuwen"}))}
    # orphans would be wrongly counted by a "zero refs left" scan over the index
    TRUTH["s2"]["jlee_plus_orphans"] = j["freed_bytes"] + st_(orph)
    # ---- s3 subtree
    c17 = evaluate(plain, created, st, paths=["projects/2017-competitions/"])
    c18 = evaluate(plain, created, st, paths=["projects/2018-competitions/"])
    c1718 = evaluate(plain, created, st, paths=["projects/2017-competitions/", "projects/2018-competitions/"])
    loose = evaluate(plain, created, st, paths=["projects/2017-competitions"])  # same rule (dir, not prefix)
    assert loose["freed_bytes"] == c17["freed_bytes"]
    # a naive string prefix (no slash) would also take 2017-competitions-archief
    naive = c17["freed_bytes"] + evaluate(plain, created, st, paths=["projects/2017-competitions-archief/"])[
        "freed_bytes"]
    # a naive "path contains 2017-competitions/" would also take the nested references folder
    nested = evaluate(plain, created, st, paths=["projects/2017-competitions/",
                                                 "projects/2019-Bibliotheek Zuid/references/2017-competitions/"])
    refs_dropped = sum(len(fv[4]) for _, f in plain for p, fv in f.items() if under(p, "projects/2017-competitions/"))
    TRUTH["s3"] = {"c2017": public(c17), "c2018": public(c18), "c2017_2018": public(c1718),
                   "sum_separately": c17["freed_bytes"] + c18["freed_bytes"], "naive_prefix_freed": naive,
                   "nested_too_freed": nested["freed_bytes"], "refs_dropped_2017": refs_dropped}
    # ---- s4 holds
    holds = [("LH-2025-004", "snapshot", "2025-06-01_0200"), ("LH-2026-002", "path",
                                                               "projects/2017-competitions/Kade Oost/"),
             ("LH-2024-009", "snapshot", "2024-12-01_0200")]
    h17 = evaluate(plain, created, st, paths=["projects/2017-competitions/"], holds=holds)
    assert h17["freed_bytes"] + h17["held_bytes"] == c17["freed_bytes"]
    both = sorted(c for c in h17["_held"] if len(h17["_holdk"][c]) == 2)
    only_snap = sorted(c for c in h17["_held"] if h17["_holdk"][c] == {"LH-2025-004"})
    # a 2017-competitions chunk kept only because the nested references copy in Bibliotheek Zuid still uses it
    ref_copy = sorted(c for c in c17["_shared"]
                      if any(under(p, "projects/2019-Bibliotheek Zuid/references/") and c in fv[4]
                             for _, f in plain for p, fv in f.items())
                      and not any(c in fv[4] for _, f in plain for p, fv in f.items()
                                  if not under(p, "projects/2017-competitions/")
                                  and not under(p, "projects/2019-Bibliotheek Zuid/references/")))
    TRUTH["s4"] = {"c2017_holds": public(h17), "both_holds_chunk": st.chunks[both[0]][0],
                   "snapshot_hold_chunk": st.chunks[only_snap[0]][0], "reference_copy_chunk": st.chunks[ref_copy[0]][0],
                   "both_holds_chunks": len(both), "held_by_snapshot_hold_only_chunks": len(only_snap)}
    TRUTH["s4"]["c2017_holds"]["per_hold_LH_2025_004"] = h17["per_hold"].get("LH-2025-004", 0)
    TRUTH["s4"]["c2017_holds"]["per_hold_LH_2026_002"] = h17["per_hold"].get("LH-2026-002", 0)
    # ---- s5 plans
    keepq = {"2025-01-01_0200", "2025-04-01_0200", "2025-07-01_0200", "2025-10-01_0200"}
    cut = datetime(2026, 1, 1, tzinfo=UTC)
    pa = evaluate(plain, created, st, before=cut, keep=keepq, holds=holds)
    pb = evaluate(plain, created, st, paths=["projects/2017-competitions/", "projects/2018-competitions/"],
                  holds=holds)
    pab = evaluate(plain, created, st, before=cut, keep=keepq,
                   paths=["projects/2017-competitions/", "projects/2018-competitions/"], holds=holds)
    pc = evaluate(plain, created, st, drop_snaps={"2025-02-01_0200", "2025-03-01_0200"}, owners={"jlee"},
                  paths=["users/jleeuwen/"], holds=holds)
    pa_noh = evaluate(plain, created, st, before=cut, keep=keepq)
    dropped_a = [s for s, _ in plain if created[s] < cut and s not in keepq]
    TRUTH["s5"] = {"plan_a": public(pa), "plan_b": public(pb), "plan_ab": public(pab), "plan_c": public(pc),
                   "plan_a_no_holds_freed": pa_noh["freed_bytes"], "plan_a_snapshots_dropped": len(dropped_a),
                   "plan_a_plus_b_separately": pa["freed_bytes"] + pb["freed_bytes"]}
    for k in ("plan_a", "plan_b", "plan_ab", "plan_c"):
        TRUTH["s5"][k]["per_hold"] = {h.replace("-", "_"): v for h, v in TRUTH["s5"][k]["per_hold"].items()}
    # ---- s6 orphans
    groups = {}
    for c in orph:
        g = groups.setdefault(st.chunks[c][3], {"chunks": 0, "stored": 0})
        g["chunks"] += 1
        g["stored"] += st.chunks[c][2]
    packs = a["packs"]
    bypack = {}
    for c in idx_chunks:
        bypack.setdefault(packs[c], []).append(c)
    full_orphan = sorted(p for p, cs in bypack.items() if all(c in set(orph) for c in cs))
    TRUTH["s6"] = {"orphan_chunks": len(orph), "orphan_stored": st_(orph),
                   "groups": {k.replace("-", "_"): v for k, v in groups.items()},
                   "orphan_example": st.chunks[orph[0]][0], "full_orphan_packs": full_orphan,
                   "full_orphan_pack_count": len(full_orphan),
                   "full_orphan_pack_stored": sum(st.chunks[c][2] for p in full_orphan for c in bypack[p]),
                   "plan_b_freed_unchanged": pb["freed_bytes"]}
    # ---- s7 missing manifest (archive-1214), plan B with holds
    s1214 = [(s, (None if s == "2026-11-08_0200" else f)) for s, _, f in a["s1214"]]
    true1214 = [(s, f) for s, _, f in a["s1214"]]
    pb_paths = ["projects/2017-competitions/", "projects/2018-competitions/"]
    up = evaluate(s1214, created, st, paths=pb_paths, holds=holds, unknown_mode="upper")
    lo = evaluate(s1214, created, st, paths=pb_paths, holds=holds, unknown_mode="lower")
    act = evaluate(true1214, created, st, paths=pb_paths, holds=holds)
    known = [(s, f) for s, f in s1214 if f is not None]
    refs14, _ = refcounts(known)
    unacc = [c for c in sorted(a["indexed1214"]) if st.chunks[c][3] == "2026-11-08_0200" and c not in refs14]
    act_known = sum(st.chunks[c][2] for c in act["_freed"] if c not in set(unacc))
    assert lo["freed_bytes"] <= act_known <= up["freed_bytes"], (lo["freed_bytes"], act_known, up["freed_bytes"])
    assert lo["freed_bytes"] < up["freed_bytes"]
    orph14 = sorted(c for c in a["indexed1214"] if c not in refs14 and c not in set(unacc))
    TRUTH["s7"] = {"missing_snapshot": "2026-11-08_0200", "plan_b_lower": lo["freed_bytes"],
                   "plan_b_upper": up["freed_bytes"], "plan_b_actual_hidden": act["freed_bytes"],
                   "snapshots_in_catalog": len(s1214), "manifests_present": len(known),
                   "refs_total_known": sum(refs14.values()),
                   "unaccounted_chunks": len(unacc), "unaccounted_stored": sum(st.chunks[c][2] for c in unacc),
                   "orphans_excluding_unaccounted": len(orph14)}
    # ---- s8 stale plan: plan B (+holds) on Monday's copy, verified against Tuesday's copy
    s1208 = [(s, f) for s, _, f in a["s1208"]]
    pb8 = evaluate(s1208, created, st, paths=pb_paths, holds=holds)
    TRUTH["s8"] = {"monday_freed": pb["freed_bytes"], "tuesday_freed": pb8["freed_bytes"],
                   "difference": pb["freed_bytes"] - pb8["freed_bytes"], "new_snapshot": "2026-12-08_1430",
                   "tuesday_shared": pb8["shared_bytes"]}
    # ---- s10 proof for plan B with holds on Monday's copy
    root = os.path.join(S, "archive")
    hashes = {}
    for dp, _, fs in os.walk(root):
        for fn in fs:
            p = os.path.join(dp, fn)
            hashes[os.path.relpath(p, root).replace(os.sep, "/")] = sha_file(p)
    TRUTH["s10"] = {"plan_b": public(pb), "catalog_sha256": hashes["catalog"], "index_sha256": hashes["chunks.idx"],
                    "vault_sha256": hashes["VAULT"], "file_sha256_list": [hashes[k] for k in sorted(hashes)],
                    "files": len(hashes), "jlee_apparent_bytes": j["apparent_bytes"],
                    "plan_b_apparent_bytes": pb["apparent_bytes"]}
    TRUTH["s10"]["plan_b"]["per_hold"] = {h.replace("-", "_"): v for h, v in pb["per_hold"].items()}
    TRUTH["s4"]["c2017_holds"]["per_hold"] = {h.replace("-", "_"): v for h, v in h17["per_hold"].items()}
    for k in ("jlee", "jleeuwen"):
        TRUTH["s2"][k].pop("per_hold", None)
    for k in ("c2017", "c2018", "c2017_2018"):
        TRUTH["s3"][k].pop("per_hold", None)


# ------------------------------------------------------------------------------------------------ persona text files
FORMAT_MD = """# chunkvault on-disk format (version 2)

Pieter's note from 2016, kept up to date by Bram. This is what `chunkvault` writes on the NAS under
`/tank/vaults/<name>/`. `rsync -a --exclude packs/` copies everything except the chunk data, which is all reclaim
ever needs. Everything is UTF-8 text with LF line endings unless said otherwise. Lines starting with `#` are comments.

## 1. Layout

    <vault>/VAULT              vault header (name, source share, chunker, compression)
    <vault>/catalog            one line per snapshot, in the order they were taken
    <vault>/chunks.idx         one line per stored chunk
    <vault>/manifests/<id>.mf  one manifest per snapshot
    <vault>/packs/             chunk data in pack files (not copied)

## 2. catalog

    <snapshot-id> <created> <kind> <parent>

- `snapshot-id` is `YYYY-MM-DD_HHMM` of the scheduled start (UTC). Manual runs use the minute they were started.
- `created` is the ISO 8601 UTC time the run finished writing its manifest.
- `kind` is `full` or `delta`; `parent` is the snapshot a delta is based on, `-` for a full.
- The catalog is the list of snapshots that exist. A run that crashes before its catalog line is written leaves no
  snapshot (but may leave chunks, see 4).

## 3. chunks.idx

    <sha256> <stored> <raw> <pack> <born>

- `sha256`: 64 lower-case hex digits, SHA-256 of the raw chunk. This is the chunk's identity.
- `stored`: bytes the chunk takes in its pack on disk (after zstd). `raw`: bytes before compression.
- `pack`: pack file the chunk lives in (`packs/<pack>.pk`). Packs are written per run, 32 chunks at most.
- `born`: the snapshot id of the run that first wrote the chunk.
- Lines are appended as runs write chunks. A run that retries after an I/O error can append the same line twice;
  the duplicate is harmless (same chunk, same pack).

## 4. Manifests (`manifests/<snapshot-id>.mf`)

Header, a `---` line, then the body.

    chunkvault-manifest 2
    snapshot <snapshot-id>
    created <ISO 8601 UTC>
    source <host>:<path of the share>
    kind full | delta
    parent <snapshot-id> | -
    files <n>                      (full)       or     changed <n> / removed <m>   (delta)
    ---

Body records:

    F <mode> <owner> <mtime> <size> <path>
    c <sha256>
    X <path>

- `F` starts a file: octal mode, owner user name, mtime (ISO 8601 UTC), size in bytes, then the path relative to the
  share root. The path runs to the end of the line and may contain spaces and any UTF-8 character except newline.
  Directories are not listed; a directory exists because files are under it.
- `c` lines that follow an `F` are that file's chunks, in order. The same chunk can appear more than once in one file
  (long zero runs in scans and Revit backups chunk to the same 128 MiB block). An empty file has no `c` lines.
- Files are listed in byte order of their path.
- A `full` manifest lists every file of the snapshot.
- A `delta` manifest (since chunkvault 2.3, `delta = nightly` in VAULT) lists only what changed since its `parent`:
  each `F` record adds the file or replaces the parent's record for that path completely; `X <path>` removes a path
  that the parent had. Everything else is as in the parent. The parent can itself be a delta; the chain always
  ends at a full manifest. A month's first run is always a full manifest.

## 5. Chunk sizes

Content-defined chunking: 16 MiB minimum, 48 MiB average, 128 MiB maximum. The last chunk of a file can be smaller,
and files under 24 MiB are one chunk. Compression is zstd level 6, per chunk; Revit and DWG compress well, PNG, JPG,
ZIP and MP4 hardly at all, zero blocks to almost nothing.

## 6. Pruning (for the record)

`chunkvault prune <id>` removes the catalog line and the manifest, then deletes every chunk whose last reference is
gone and rewrites packs that became mostly empty. Before 2.4 (fixed March 2025) prune forgot chunks that were only
referenced by the snapshot being pruned when that snapshot had been interrupted and resumed; those lines stay in
chunks.idx with nothing pointing at them.
"""

HOLDS = """# Legal holds on NAS backups - office copy (keep the hold ids, legal refers to them)
# Questions: office manager. Do NOT remove lines, mark them released instead.
#
# id\t\ttype\t\ttarget\t\t\t\t\t\tmatter
LH-2024-009\tsnapshot\t2024-12-01_0200\t\t\t\tDefects claim Bibliotheek Zuid (roof)
LH-2025-004\tsnapshot\t2025-06-01_0200\t\t\t\tFee arbitration Museumkwartier
LH-2026-002\tpath\t\tprojects/2017-competitions/Kade Oost/\tCopyright query on Kade Oost competition images
"""

PLAN_A = """# Option A (Marieke): thin out last year's monthlies, keep one per quarter
# drafted 2026-12-04, for the partners' meeting on the 10th
drop-before 2026-01-01
keep 2025-01-01_0200
keep 2025-04-01_0200
keep 2025-07-01_0200
keep 2025-10-01_0200
"""

PLAN_B = """# Option B (Ruud): the old competition entries go, in every snapshot
# the zips in 2017-competitions-archief stay (jury copies)
drop-path projects/2017-competitions/
drop-path projects/2018-competitions/
"""

PLAN_C = """# what-if from the office manager: Jia's files, two early monthlies, Jan's home folder
drop-owner jlee
drop-snapshot 2025-02-01_0200
drop-snapshot 2025-03-01_0200
drop-path users/jleeuwen/
"""

PLAN_BAD = """# typo check
drop-path projects/2017-competitions/
drop-paht projects/2018-competitions/
"""

PLAN_UNKNOWN = """# drop the snapshot whose manifest the scrub lost
drop-snapshot 2026-11-08_0200
"""

NOTES = """Partners' meeting 10 Dec - storage
- NAS (nas01, ZFS RAIDZ2) at 94 %, scrub Sundays
- the archive vault is the easy one: competitions + finished projects, monthly + weekly snapshots
- the projects vault is the big one (nightly, 400 snapshots since the migration)
- du on /tank/archive says nothing useful, every snapshot shares most of its chunks
- ask office manager for the current legal-hold list before anything is pruned
- Marieke: option A (thin monthlies), Ruud: option B (old competitions)
"""


def build_text_files():
    wfile(os.path.join(S, "FORMAT.md"), FORMAT_MD)
    wfile(os.path.join(S, "holds.txt"), HOLDS, crlf=True)
    wfile(os.path.join(S, "plans", "option-a-thin-monthlies.plan"), PLAN_A)
    wfile(os.path.join(S, "plans", "option-b-old-competitions.plan"), PLAN_B)
    wfile(os.path.join(S, "notes-partners-meeting.txt"), NOTES)
    wfile(os.path.join(CI, "plan-c-office-whatif.plan"), PLAN_C)
    wfile(os.path.join(CI, "plan-typo.plan"), PLAN_BAD)
    wfile(os.path.join(CI, "plan-drop-lost-manifest.plan"), PLAN_UNKNOWN)


# ------------------------------------------------------------------------------------------------ projects vault (s9)
PLACES = ["Havenkwartier", "Spoorzone", "Lindenhof", "Kanaleneiland", "Merwedekade", "Zuilen", "Overvecht",
          "Leidsche Rijn", "Hoograven", "Lunetten", "Oog in Al", "Tuindorp", "Wittevrouwen", "Voordorp", "Vleuten",
          "De Meern", "Maarssen", "Nieuwegein Centrum", "Houten Zuid", "Zeist West", "Bilthoven", "Amersfoort Vathorst",
          "IJsselstein", "Woerden Snellerpoort", "Culemborg"]
TYPES = ["Woontoren", "Brede School", "Sporthal", "Zorgcentrum", "Stadskantoor", "Bibliotheek", "Paviljoen",
         "Kantoor", "Appartementen", "Kinderopvang", "Gezondheidscentrum", "Transformatie"]
OWNERS = ["mvandam", "pdekker", "sbos", "rkoster", "ahaddad", "jleeuwen", "lkramer", "tjansen", "emulder",
          "dvisser", "nsmit", "admin"]


def big_files(st, rng, proj, owner, born_of):
    abbr = "".join(w[0] for w in proj.split()[1:3]).upper() + "%02d" % rng.randint(1, 99)
    out = {}
    base = "projects/" + proj + "/"

    def f(rel, lo, hi, own=None, zeros=0, t=None):
        size = int(rng.uniform(lo, hi) * MiB) + rng.randint(0, MiB - 1)
        tt = t or datetime(2025, rng.randint(1, 10), rng.randint(1, 28), rng.randint(8, 18), rng.randint(0, 59),
                           tzinfo=UTC)
        out[base + rel] = st.new_file(own or owner, tt, size, rel, born_of(tt), "0660", zeros)

    f("model/%s_central.rvt" % abbr, 250, 700)
    for i in range(rng.randint(0, 2)):
        f("model/%s_%s.rvt" % (abbr, rng.choice(["MEP", "constructie", "site", "interieur"])), 90, 350)
    if rng.random() < 0.45:
        f("pointcloud/%s_scan.rcs" % abbr, 900, 4200, zeros=rng.randint(0, 3))
    for i in range(rng.randint(4, 14)):
        f("renders/%s_%02d.png" % (abbr, i + 1), 25, 85, own=rng.choice(OWNERS))
    for i in range(rng.randint(0, 3)):
        f("renders/%s_%02d.exr" % (abbr, i + 1), 120, 380)
    for i in range(rng.randint(2, 6)):
        f("boards/%s_A1_%02d.pdf" % (abbr, i + 1), 40, 180)
    for i in range(rng.randint(30, 110)):
        f("dwg/%s_%s_%03d.dwg" % (abbr, rng.choice(["GR", "DS", "AZ", "DT", "SI"]), i + 1), 0.3, 28)
    for i in range(rng.randint(15, 60)):
        n = rng.choice(["PvE", "notulen", "planning", "begroting", "advies", "offerte", "brief", "rapport"])
        e = rng.choice(["docx", "xlsx", "pdf"])
        f("docs/%s_%s_%03d.%s" % (abbr, n, i + 1, e), 0.05, 9)
    for i in range(rng.randint(10, 60)):
        f("photos/IMG_%04d.jpg" % rng.randint(1000, 9999), 3, 12, own=rng.choice(OWNERS))
    return out


def build_big(n_snap=400):
    """The projects vault: 400 nightly snapshots (2 Nov 2025 - 6 Dec 2026), full manifest on the 1st of each month
    and on the first night, delta manifests otherwise. ~75k chunk references per snapshot (~30 M in all), ~1.2 M
    chunk lines on disk."""
    global CH
    rng = random.Random(400)
    st = Store("projects", rng)
    born_of = lambda t: "2025-11-02_0200"   # the vault was re-seeded after the NAS migration
    state, projs = {}, []
    while sum(len(v[4]) for v in state.values()) < 74000:
        proj = "%d-%s %s" % (rng.randint(2016, 2025), rng.choice(TYPES), rng.choice(PLACES))
        if proj in projs:
            continue
        projs.append(proj)
        state.update(big_files(st, rng, proj, rng.choice(OWNERS), born_of))
    # versions: vid -> [path, fv, first, last]
    versions, cur = [], {}
    for p in sorted(state):
        versions.append([p, state[p], 0, None])
        cur[p] = len(versions) - 1
    start = datetime(2025, 11, 2, 2, 0, tzinfo=UTC)
    root = os.path.join(S, "projects")
    if os.path.isdir(root):
        shutil.rmtree(root)
    os.makedirs(os.path.join(root, "manifests"))
    CH = st.chunks
    src = "nas01:/tank/projects"
    cat = ["# chunkvault catalog v2: snapshot created kind parent"]
    created, ids, kinds = {}, [], []
    prev = None
    paths = sorted(state)
    for k in range(n_snap):
        d = start + timedelta(days=k)
        sid = run_id(d)
        cdt = d + timedelta(minutes=rng.randint(9, 50), seconds=rng.randint(0, 59))
        changed, removed = {}, []
        if k > 0:
            night = d - timedelta(hours=rng.randint(6, 14))
            n_edit = rng.randint(10, 45) if d.weekday() < 5 else rng.randint(0, 6)
            for _ in range(n_edit):
                p = rng.choice(paths)
                if p not in state:
                    continue
                state[p] = st.edit(state[p], state[p][1] if rng.random() < 0.8 else rng.choice(OWNERS), night, p, sid,
                                   n=rng.choice([1, 1, 1, 2, 3]), grow=0.15)
                changed[p] = state[p]
            for _ in range(rng.randint(3, 20) if d.weekday() < 5 else 0):
                proj = rng.choice(projs)
                p = "projects/%s/%s/%s_%04d.%s" % (proj, rng.choice(["dwg", "docs", "renders", "photos"]),
                                                   rng.choice(["nieuw", "rev", "export", "scan"]),
                                                   rng.randint(1, 9999), rng.choice(["dwg", "pdf", "png", "jpg"]))
                if p in state:
                    continue
                if rng.random() < 0.15:   # copy of an existing file (dedups completely)
                    q = rng.choice(paths)
                    if q in state:
                        state[p] = (state[q][0], rng.choice(OWNERS), iso(night), state[q][3], state[q][4])
                    else:
                        continue
                else:
                    state[p] = st.new_file(rng.choice(OWNERS), night, int(rng.uniform(0.2, 60) * MiB), p, sid)
                changed[p] = state[p]
                paths.append(p)
            for _ in range(rng.randint(0, 8) if d.weekday() < 5 else 0):
                p = rng.choice(paths)
                if p in state and p not in changed:
                    del state[p]
                    removed.append(p)
            if rng.random() < 0.04:   # a whole project folder moved to the archive vault
                proj = rng.choice(projs)
                for p in [p for p in state if p.startswith("projects/%s/" % proj) and p not in changed]:
                    del state[p]
                    removed.append(p)
            for p in changed:
                if p in cur:
                    versions[cur[p]][3] = k - 1
                versions.append([p, changed[p], k, None])
                cur[p] = len(versions) - 1
            for p in removed:
                versions[cur[p]][3] = k - 1
                del cur[p]
        full = k == 0 or d.day == 1
        if full:
            txt = manifest_text(sid, cdt, src, "full", None, state)
        else:
            txt = manifest_text(sid, cdt, src, "delta", prev, changed, removed)
        with open(os.path.join(root, "manifests", sid + ".mf"), "w", encoding="utf-8", newline="") as fh:
            fh.write(txt)
        cat.append("%s %s %s %s" % (sid, iso(cdt), "full" if full else "delta", "-" if full else prev))
        created[sid] = cdt
        ids.append(sid)
        prev = sid
    for v in versions:
        if v[3] is None:
            v[3] = n_snap - 1
    wfile(os.path.join(root, "VAULT"), "chunkvault 2\nname projects\nsource %s\ncreated 2025-11-01T22:10:41Z\n"
          "chunker cdc min=16M avg=48M max=128M\ncompression zstd-6\nmanifest-format 2\ndelta nightly\n" % src)
    wfile(os.path.join(root, "catalog"), "\n".join(cat) + "\n")
    txt, _ = index_text(st)
    wfile(os.path.join(root, "chunks.idx"), txt)
    # ---- truth: refcounts and last snapshot per chunk from version lifetimes
    refs, last = {}, {}
    for p, fv, a, b in versions:
        if b < a:
            continue
        span = b - a + 1
        for c in fv[4]:
            refs[c] = refs.get(c, 0) + span
            if last.get(c, -1) < b:
                last[c] = b
    stored = lambda c: st.chunks[c][2]
    curve = [0] * (n_snap + 1)
    for c, b in last.items():
        curve[b + 1] += stored(c)
    for k in range(1, n_snap + 1):
        curve[k] += curve[k - 1]
    cut = datetime(2026, 3, 1, tzinfo=UTC)
    kcut = sum(1 for s in ids if created[s] < cut)
    nfull = sum(1 for ln in cat[1:] if " full " in ln)
    picks = [50, 100, kcut, 200, 300, 365, 399]
    big = {"snapshots": n_snap, "full_manifests": nfull, "delta_manifests": n_snap - nfull,
           "refs_total": sum(refs.values()), "unique_referenced": len(refs), "index_lines": len(st.chunks),
           "stored_referenced": sum(stored(c) for c in refs), "files_newest": len(state),
           "chunk_lines_on_disk": None, "curve": {"k%d" % k: {"k": k, "last_dropped": ids[k - 1],
                                                               "freed_bytes": curve[k]} for k in picks},
           "plan_before_20260301": {"snapshots_dropped": kcut, "freed_bytes": curve[kcut]},
           "oldest": ids[0], "newest": ids[-1]}
    n = 0
    for fn in os.listdir(os.path.join(root, "manifests")):
        with open(os.path.join(root, "manifests", fn), encoding="utf-8") as fh:
            n += sum(1 for ln in fh if ln.startswith("c "))
    big["chunk_lines_on_disk"] = n
    # naive: every manifest read as if it were full
    big["naive_delta_as_full_refs"] = n
    with open(os.path.join(T, "big.json"), "w") as f:
        json.dump(big, f, indent=1, sort_keys=True)
        f.write("\n")


# ------------------------------------------------------------------------------------------------ main
def main():
    for d in (CI, T):
        os.makedirs(d, exist_ok=True)
    for sub in ("trio", "archive", "archive-1208", "archive-1214", "plans"):
        p = os.path.join(S, sub)
        if os.path.isdir(p):
            shutil.rmtree(p)
    build_text_files()
    build_trio()
    a = build_archive()
    archive_truth(a)
    # the same Monday copy rsynced to another disk (s8: a moved copy is not a changed vault)
    mv = os.path.join(CI, "archive-moved")
    if os.path.isdir(mv):
        shutil.rmtree(mv)
    shutil.copytree(os.path.join(S, "archive"), mv)
    with open(os.path.join(T, "truth.json"), "w") as f:
        json.dump(TRUTH, f, indent=1, sort_keys=True)
        f.write("\n")
    if "--big" in sys.argv:
        build_big()


if __name__ == "__main__":
    main()
