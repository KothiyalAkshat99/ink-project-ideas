"""Build Maren's folder (samples/paths/...) and the check-only inputs from the committed _sources/ (offline, seeded).
Usage (from the assets dir): python3 -I gen/make_samples.py --out .
Real material: SRTM3 tiles (_sources/srtm3, derived from AWS Terrain Tiles) and the stripped FCC ULS cuts
(_sources/uls). Everything else (sites, plans, configs, notes) is generated here, seed 3030.
"""
import gzip, math, random, sys, shutil, array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import linkref as L  # noqa: E402
import plan_data as P  # noqa: E402

SEED = 3030


def write(path, text, crlf=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    if crlf:
        text = text.replace("\n", "\r\n")
    path.write_bytes(text.encode("utf-8"))


def gunzip_to(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(gzip.decompress(src.read_bytes()))


def stamp_voids(raw, voids):
    a = array.array("h"); a.frombytes(raw)  # big-endian bytes, byteswap symmetric
    a.byteswap()
    for r0, r1, c0, c1 in voids:
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                a[r * 1201 + c] = L.VOID
    a.byteswap()
    return a.tobytes()


def scattered_voids(seed, n, avoid):
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        r, c = rng.randrange(20, 1180), rng.randrange(20, 1180)
        h, w = rng.choice([(0, 0), (0, 1), (1, 0), (1, 1)])
        if any(abs(r - ar) < 25 and abs(c - ac) < 25 for ar, ac in avoid):
            continue
        out.append((r, r + h, c, c + w))
    return out


def uls_region(src_dir, dst_dir, box):
    """box cut of an already stripped cut (same rule as uls_strip: any location in the box)"""
    s, n, w, e = box
    rows = {t: (src_dir / f"{t}.dat.gz") for t in ["HD", "EN", "LO", "AN", "FR", "PA", "EM"]}
    lo_lines = gzip.decompress(rows["LO"].read_bytes()).decode("latin-1").split("\r\n")
    keep = set()
    for l in lo_lines:
        if not l:
            continue
        r = l.split("|")
        la, lo = L.parse_dms(r[19], r[20], r[21], r[22]), L.parse_dms(r[23], r[24], r[25], r[26])
        if s <= la <= n and w <= lo <= e:
            keep.add(r[1])
    dst_dir.mkdir(parents=True, exist_ok=True)
    for t, p in rows.items():
        lines = [l for l in gzip.decompress(p.read_bytes()).decode("latin-1").split("\r\n") if l and l.split("|")[1] in keep]
        (dst_dir / f"{t}.dat").write_bytes(("\r\n".join(lines) + "\r\n").encode("latin-1"))
    return keep


def main():
    root = Path(sys.argv[sys.argv.index("--out") + 1]).resolve()
    src = root / "_sources"
    S = root / "samples" / "paths"
    CI = root / "check_inputs"
    # ---- terrain: s1 tile clean (filled release); s3 tiles from the old unfilled set (voids)
    gunzip_to(src / "srtm3" / "N43W091.hgt.gz", S / "srtm" / "N43W091.hgt")
    for t in ("N43W092", "N44W091", "N44W092"):
        raw = gzip.decompress((src / "srtm3" / f"{t}.hgt.gz").read_bytes())
        voids = list(P.VOIDS.get(t, []))
        voids += scattered_voids(SEED + int(t[1:3]) * 1000 + int(t[4:7]), P.SCATTER.get(t, 0), P.VOID_AVOID.get(t, []))
        (S / "srtm").mkdir(parents=True, exist_ok=True)
        (S / "srtm" / f"{t}.hgt").write_bytes(stamp_voids(raw, voids))
    # ---- ULS: the area cut (s5), the state cut (s8), the daily files (s9)
    uls_region(src / "uls" / "wi_2026-12-06", S / "uls" / "swwi_2026-12-06", P.AREA_BOX)
    for p in sorted((src / "uls" / "wi_2026-12-06").glob("*.dat.gz")):
        gunzip_to(p, S / "uls" / "wi_2026-12-06" / p.name[:-3])
    for d in sorted((src / "uls" / "daily").iterdir()):
        for p in sorted(d.glob("*.dat.gz")):
            gunzip_to(p, S / "uls" / "daily" / d.name / p.name[:-3])
    # ---- persona's own files
    for rel, text in P.text_files().items():
        crlf = rel.endswith(".csv") and "towerco" in rel
        write(S / rel, text, crlf=crlf)
    for rel, text in P.check_input_files().items():
        (CI / rel).parent.mkdir(parents=True, exist_ok=True)
        (CI / rel).write_bytes(text.encode("latin-1" if rel.startswith(("uls_messy", "daily_extra")) else "utf-8"))


if __name__ == "__main__":
    main()
