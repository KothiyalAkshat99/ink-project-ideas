#!/usr/bin/env python3
"""Flat truth for the fatrescue check specs (2026-12-11), derived from the generator's truth/*.json.

The per-image truth files key files by path (dots and slashes), which a dotted spec key cannot address; this writes
truth/checks.json with one flat key per value a spec compares, plus the SHA-256 of the images whose hash a spec checks
("the image is never modified"). Deterministic; run after make_images.py (incl. --scale):
  python3 -I gen/check_truth.py --assets .
"""
import argparse, hashlib, json, os


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default=".")
    a = ap.parse_args()
    T = lambda f: json.load(open(os.path.join(a.assets, "truth", f), encoding="utf-8"))
    img = lambda p: os.path.join(a.assets, "samples", "images", p)
    md5s = lambda rows: [r["md5"] for r in rows]
    base = lambda p: p.rsplit("/", 1)[-1]

    w = T("s1-sd-wedding-v2.json")
    s1 = dict(
        wedding_paths=[base(f["path"]) for f in w["files"]],
        wedding_folder_names=[k.rsplit("/", 1)[-1] for k in w["folders"]],
        wedding_file_count=w["file_count"], wedding_folder_count=w["folder_count"],
        wedding_grand_total_bytes=w["grand_total"]["bytes"],
        wedding_folder_bytes=[str(w["folders"][k]["bytes"]) for k in ("DCIM/100KAMER", "DCIM/101KAMER", "DCIM/102KAMER")],
        img1919_runs=[str(r[0]) for r in w["file_runs"]["DCIM/102KAMER/IMG_1919.JPG"]["runs"]],
        img1921_runs=[str(r[0]) for r in w["file_runs"]["DCIM/102KAMER/IMG_1921.JPG"]["runs"]],
        img1921_fragments=w["file_runs"]["DCIM/102KAMER/IMG_1921.JPG"]["fragments"],
        slack_total_bytes=w["slack_total_bytes"],
        find_img01=w["find"]["IMG_01*.JPG"],
        loop_file=base(w["loop_file"]),
        nombr_paths=[f["path"] for f in T("s1-stick-nombr.json")["files"]],
        wedding_v2_sha256=sha256(img("s1/sd-wedding-v2.img")),
    )
    p = T("s2-stick-polish.json")
    sub = [f for f in w["files"] if f["path"].startswith("DCIM/102KAMER/")]
    other = [f for f in w["files"] if f["path"].startswith("DCIM/100KAMER/")][:5]
    s2 = dict(
        polish_md5s=md5s(p["files"]),
        polish_utf8_names=[base(f.get("utf8") or f["path"]) for f in p["files"] if not f["path"].isascii()],
        polish_orphan_short="UMOWAN~1.DOC",
        polish_mtime_example=[f["mtime_local"] for f in p["files"] if "mtime_local" in f][0],
        polish_label=p["label"],
        dry_run_bytes=T("s2-stick-polish-extra.json")["dry_run"]["bytes"],
        subtree_102_md5s=md5s(sub), subtree_102_count=len(sub), outside_subtree_md5s=md5s(other),
        attrs=[f["attributes"] for f in T("s2-stick-attrs.json")["files"]],
    )
    d = T("s3-sd-deleted-extra.json")
    s3 = dict(
        complete_md5s=[f["md5"] for f in d["deleted_files"] if f["status"] == "complete"],
        overwritten_md5s=[f["md5"] for f in d["deleted_files"] if f["status"] == "overwritten"],
        summary=d["summary"],
        partial_example=[f for f in d["deleted_files"] if f["path"].endswith("DSC_4105.JPG")][0],
        lfn_first_char_name="Ślub 01.jpg",
        mtime_example=d["deleted_files"][0]["mtime_local"],
        sd_deleted_sha256=sha256(img("s3/sd-deleted.img")),
    )
    x = T("s4-sdxc-exfat-v2.json")
    live = [f for f in x["files"] if "status" not in f and "valid_data_length" not in f]
    s4 = dict(
        label=x["label"], serial=x["serial"], cluster_bytes=x["cluster_bytes"], free_clusters=x["free_clusters"],
        free_bytes=x["free_bytes"],
        live_md5s=md5s(live), deleted_md5s=[f["md5"] for f in x["files"] if f.get("status") == "deleted-recoverable"],
        dsc00041_runs=[str(r[0]) for r in x["file_runs"]["DCIM/100MSDCF/DSC00041.JPG"]["runs"]],
        c0004_zero_filled_md5=[f["md5"] for f in x["files"] if f["path"].endswith("C0004.MP4")][0],
        laka_size=[f["size"] for f in x["files"] if f["path"] == "Łąka.jpg"][0],
    )
    dm, dx, mm = T("s5-stick-damaged.json"), T("s5-stick-damaged-extra.json"), T("s5-stick-fat-mismatch-v2.json")
    s5 = dict(
        damaged_names=[base(k) for k in dx["damaged_files"]],
        undamaged_md5s=[f["md5"] for f in dm["files"] if f["path"] not in dx["damaged_files"]],
        all_names=[base(f["path"]) for f in dm["files"]],
        bad_bytes_total=dx["bad_bytes_total"],
        cross_link_clusters=[str(c["first_shared_cluster"]) for c in mm["cross_linked_pairs"]],
        cross_link_files=sorted({base(n) for c in mm["cross_linked_pairs"] for n in c["files"]}),
        lost_chain_starts=[str(c["start"]) for c in mm["lost_chains"]],
        lost_dir_names=mm["lost_chains"][2]["names_inside"],
        fat_disagree_count=len(T("s5-stick-fat-mismatch.json")["fat_disagree_entries"]),
    )
    f6, e6 = T("s6-sd-formatted.json"), T("s6-sd-formatted-extra.json")
    s6 = dict(
        contiguous_md5s=[f["md5"] for f in f6["files"] if f["contiguous"]],
        planted=f6["planted_jpegs"], min_exact=f6["min_exact"],
        exif_make_model=[e6["exif"]["IMG_0001.JPG"]["Make"], e6["exif"]["IMG_0001.JPG"]["Model"]],
        range_from=e6["carve_range_example"]["from"], range_to=e6["carve_range_example"]["to"],
        range_md5s=[f["md5"] for f in f6["files"] if f["path"] in e6["carve_range_example"]["files_fully_inside"] and f["contiguous"]],
        range_count=e6["carve_range_example"]["count"],
        sd_formatted_sha256=sha256(img("s6/sd-formatted.img")),
    )
    v = T("s7-drone-extra.json")["videos"]
    dr = {f["path"]: f for f in T("s7-drone.json")["files"]}
    s7 = dict(
        reassembled_md5s=[dr["DCIM/100MEDIA/DJI_0042.MP4"]["md5"], dr["DCIM/100MEDIA/DJI_0042.LRF"]["md5"]],
        partial_full_md5=dr["DCIM/100MEDIA/DJI_0043.MP4"]["md5"],
        partial_first_broken_chunk=v["DCIM/100MEDIA/DJI_0043.MP4"]["first_chunk_touching_lost_bytes"]["chunk"],
        partial_coverage_pct=v["DCIM/100MEDIA/DJI_0043.MP4"]["coverage_pct"],
        live_md5s=[f["md5"] for f in dr.values() if f["status"] == "live"],
    )
    g, ge = T("s8-stick-gpt.json"), T("s8-stick-gpt-extra.json")
    s8 = dict(
        floppy_md5s=md5s(T("s8-floppy.json")["files"]), dashcam_md5s=md5s(T("s8-dashcam.json")["files"]),
        gpt_names=[q["name"] for q in ge["partitions"]], gpt_guids=[q["unique_guid"] for q in ge["partitions"]],
        unlisted_lba=g["unlisted_volume"]["first_lba"],
        p1_names=[base(f["path"]) for f in g["files"] if f["path"].startswith("p1/")],
        p2_names=[base(f["path"]) for f in g["files"] if f["path"].startswith("p2/")],
        ebr_lbas=[str(q["first_lba"]) for q in T("s8-mbr-extended.json")["partitions"]],
    )
    b = T("s9-big-dense-extra.json")
    s9 = dict(files=b["total"]["files"], bytes=b["total"]["bytes"], big_dense_sha256=sha256(img("s9/big-dense.img")),
              flip_file="DCIM/100KAMER/IMG_0007.JPG", delete_file="DCIM/100KAMER/IMG_0012.JPG")
    pw = T("s10-pawel.json")
    s10 = dict(
        stick4kn_md5s=[f["md5"] for f in pw["files"] if f["path"].startswith("stick-4kn/")],
        fsinfo_free=pw["card-fsinfo-stale"]["fsinfo_free"], fat_free=pw["card-fsinfo-stale"]["fat_free"],
    )
    out = dict(s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, s6=s6, s7=s7, s8=s8, s9=s9, s10=s10)
    with open(os.path.join(a.assets, "truth", "checks.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print("checks.json", {k: len(v) for k, v in out.items()})


if __name__ == "__main__":
    main()
