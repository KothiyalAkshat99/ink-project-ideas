"""One-time (network) step, already done 2026-12-12: turn the public downloads into the committed _sources/ tree.

Expects RAW_DIR with exactly these downloads (sha256 checked; see ASSETS.md for URLs, licences, attribution):
  skadi/N43W091.hgt.gz N43W092.hgt.gz N44W091.hgt.gz N44W092.hgt.gz   (AWS Terrain Tiles, 1 arc-second, 3601x3601)
  l_micro.zip                                                         (FCC ULS weekly complete microwave file)
  daily/l_mw_sun.zip .. l_mw_fri.zip                                   (FCC ULS daily microwave transaction files)
Writes:
  _sources/srtm3/<tile>.hgt.gz   SRTM3 grid (1201x1201) by the standard SRTM3 subsampling: every third row and column of
                                 the 1" grid (rows/cols 0,3,...,3600, so tile edges are kept and adjacent tiles share them)
  _sources/uls/wi_2026-12-06/<T>.dat.gz   Wisconsin-and-margins cut of the weekly file, personal fields stripped (uls_strip.py),
                                 then call signs / system ids / file numbers made fictional (fictional_ids.py)
  _sources/uls/daily/<date>_<day>/<T>.dat.gz   the six daily files after the weekly file, same cut and stripping
Usage: python3 -I gen/fetch_sources.py RAW_DIR --out .   (run from the assets dir; needs ~2 GB free scratch)
"""
import gzip, hashlib, shutil, sys, tempfile, zipfile, array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uls_strip  # noqa: E402
import fictional_ids  # noqa: E402

SHA = {
    "skadi/N43W091.hgt.gz": "1fb5f701c47d5a63eafd05b4453eed693b04fa6f5a6454fd091a111b8649c8f5",
    "skadi/N43W092.hgt.gz": "6856c722069e425b54844d5b508e587b4748e00ede5b0903af9d2277f746b809",
    "skadi/N44W091.hgt.gz": "9a94dc9fa6c8cbe100596f6650abc57acc75043c8cccda5a61f4840a77f1619b",
    "skadi/N44W092.hgt.gz": "17086cf88b1878e488509a75f99a2c7ae25492bc1c3f79bbc61a4b352a5ee5ca",
    "l_micro.zip": "a60a4bda599d789d90cf9a33fe7811e6c8bb58b7bc6a3356c04a04ee44427a93",
    "daily/l_mw_sun.zip": "b976dad2a4a33e5b17c76bf7714729e16eca67ac0baca0e876b3b0a495222d0a",
    "daily/l_mw_mon.zip": "d4666219974cc2e1c029e83f71cfda3e55bdf666f790253bf027beb399bc8502",
    "daily/l_mw_tue.zip": "a439efbf015e2e7c640c04f0eeefbfae4fa0513edbae2b43a0dc12968db82c59",
    "daily/l_mw_wed.zip": "4b22713c20600d0e9ac528b8a90c6fa18b9817b9331a2c7faaa14f46dabce94c",
    "daily/l_mw_thu.zip": "1f5ee002b73ffdd5e0bd0bb6996ce6373389a16e8940d0f9ebf4961473900de7",
    "daily/l_mw_fri.zip": "a61f8a00c5f8831647e137c0c3e7253517f83cf20fc68752e15627948d5d7fb0",
}
# data date of each daily file (the last-action date inside it)
DAILY = [("sun", "2026-12-06"), ("mon", "2026-12-07"), ("tue", "2026-12-08"), ("wed", "2026-12-09"),
         ("thu", "2026-12-10"), ("fri", "2026-12-11")]
BOX = (42.4, 47.1, -93.0, -86.7)  # S N W E: Wisconsin plus margins


def gz_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f, gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0, compresslevel=9) as g:
        g.write(data)


def fictional(data):
    """real call signs, system ids and file numbers -> fictional ones (fictional_ids.py), CRLF latin-1 kept"""
    lines = data.decode("latin-1").split("\r\n")
    return "\r\n".join("|".join(fictional_ids.record(l.split("|"))) if l else l for l in lines).encode("latin-1")


def main():
    raw = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[sys.argv.index("--out") + 1]).resolve() / "_sources"
    for rel, h in SHA.items():
        got = hashlib.sha256((raw / rel).read_bytes()).hexdigest()
        if got != h:
            sys.exit(f"{rel}: sha256 {got} != {h}")
    for rel in [k for k in SHA if k.startswith("skadi/")]:
        tile = Path(rel).name[:7]
        a = array.array("h"); a.frombytes(gzip.decompress((raw / rel).read_bytes()))
        assert len(a) == 3601 * 3601
        b = array.array("h", (a[r * 3601 + c] for r in range(0, 3601, 3) for c in range(0, 3601, 3)))
        gz_write(out / "srtm3" / f"{tile}.hgt.gz", b.tobytes())  # big-endian bytes kept as they were
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        with zipfile.ZipFile(raw / "l_micro.zip") as z:
            for t in uls_strip.TYPES:
                z.extract(f"{t}.dat", td / "weekly")
        uls_strip.cut(td / "weekly", td / "wi", BOX)
        for t in uls_strip.TYPES:
            gz_write(out / "uls" / "wi_2026-12-06" / f"{t}.dat.gz", fictional((td / "wi" / f"{t}.dat").read_bytes()))
        shutil.rmtree(td / "weekly")
        for day, date in DAILY:
            with zipfile.ZipFile(raw / "daily" / f"l_mw_{day}.zip") as z:
                for t in uls_strip.TYPES:
                    if f"{t}.dat" in z.namelist():
                        z.extract(f"{t}.dat", td / day)
            uls_strip.cut(td / day, td / f"cut_{day}", BOX, daily_base=td / "wi")
            for t in uls_strip.TYPES:
                gz_write(out / "uls" / "daily" / f"{date}_{day}" / f"{t}.dat.gz",
                         fictional((td / f"cut_{day}" / f"{t}.dat").read_bytes()))


if __name__ == "__main__":
    main()
