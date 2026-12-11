"""Enrichment 2026-12-07: extra fixtures + truth for the (new) and stretch checks of the enriched fwpack idea.
Called from gen_fwpack.main() after every original output is written. Purely additive: only NEW files
(truth/sN/truth_enrich.json, truth/sN/fixtures/..., samples/images/s8/enriched/, samples/images/s10/broken/).
Never touches an existing output and never draws from an existing random stream (all new bytes come from
new SHAKE tags prefixed "enrich:" or are derived from the model by construction)."""
import hashlib, json, os, struct
from fractions import Fraction
import fwlib as F
import fwdp_ref as R

# ------------------------------------------------------------------ independent bitwise CRC (Rocksoft params)
def crc_bitwise(data, width, poly, init, refin, refout, xorout):
    """Bit-at-a-time reference, deliberately not the table code in fwlib."""
    mask = (1 << width) - 1
    c = init
    for b in data:
        if refin:
            b = int("{:08b}".format(b)[::-1], 2)
        for k in range(7, -1, -1):
            bit = ((b >> k) & 1) ^ ((c >> (width - 1)) & 1)
            c = (c << 1) & mask
            if bit:
                c ^= poly
    if refout:
        c = int(("{:0%db}" % width).format(c)[::-1], 2)
    return c ^ xorout

EXTRA_MODELS = {
    "CRC-16/KERMIT": dict(width=16, poly=0x1021, init=0, refin=True, refout=True, xorout=0, check=0x2189),
    "CRC-32C": dict(width=32, poly=0x1EDC6F41, init=0xFFFFFFFF, refin=True, refout=True, xorout=0xFFFFFFFF, check=0xE3069283),
    "CRC-16/MODBUS": dict(width=16, poly=0x8005, init=0xFFFF, refin=True, refout=True, xorout=0, check=0x4B37),
    "CRC-8/SMBUS": dict(width=8, poly=0x07, init=0, refin=False, refout=False, xorout=0, check=0xF4),
}

def _p(m):
    return {k: m[k] for k in ("width", "poly", "init", "refin", "refout", "xorout")}

for _n, _m in list(F.CRC_MODELS.items()) + list(EXTRA_MODELS.items()):
    assert crc_bitwise(b"123456789", **_p(_m)) == _m["check"], _n

# ------------------------------------------------------------------ helpers
def pct1(num, den):
    """percent with 1 decimal, round half up, exact (Fraction)."""
    f = Fraction(num * 100, den)
    tenths = (f * 10 * 2 + 1) // 2
    return "%d.%d" % (tenths // 10, tenths % 10)

def flat(segs, lo, hi_excl, fill=0xFF):
    buf = bytearray([fill]) * (hi_excl - lo)
    for a, b in segs:
        s = max(a, lo); e = min(a + len(b), hi_excl)
        if s < e:
            buf[s - lo:e - lo] = b[s - a:e - a]
    return bytes(buf)

def clip(segs, lo, hi_incl):
    out = []
    for a, b in segs:
        s = max(a, lo); e = min(a + len(b), hi_incl + 1)
        if s < e:
            out.append((s, b[s - a:e - a]))
    return out

def runs_of(mask_addrs):
    runs = []
    for a in mask_addrs:
        if runs and runs[-1][0] + runs[-1][1] == a:
            runs[-1][1] += 1
        else:
            runs.append([a, 1])
    return runs

SPLIT_KIND = {"isr": "text", "text": "text", "rodata": "rodata", "exidx": "rodata", "data": "data",
              "bss": "bss", "common": "bss"}

def obj_module(o, depth):
    mod = o.module
    if depth == 2 and o.path.startswith("drivers/"):
        mod = "/".join(o.path.split("/")[:2])
    return mod

def split_by_file(objs, depth=1):
    """text/rodata/data/bss per module by input file; exidx -> 'toolchain' (as in s4 truth); the heap/stack
    reservation is NOT in any module (returned separately)."""
    t = {}; heap = 0
    for o in objs:
        for s in o.secs:
            if s.kind == "heap":
                heap += s.size; continue
            m = "toolchain" if s.kind == "exidx" else obj_module(o, depth)
            row = t.setdefault(m, {"text": 0, "rodata": 0, "data": 0, "bss": 0})
            row[SPLIT_KIND[s.kind]] += s.size
    for row in t.values():
        row["flash"] = row["text"] + row["rodata"] + row["data"]
        row["ram"] = row["data"] + row["bss"]
    return t, heap

def read_prefixes(text):
    pref = []
    for line in text.splitlines():
        line = line.split("#")[0].strip()
        if line:
            p, m = line.split()
            pref.append((p, m))
    return pref

def split_lto(objs, prefixes):
    """LTO map attribution: inputs that keep their file name in the lld LTO map (non-mbed archives, startup,
    exidx, COMMON) by file; everything in ld-temp.o by symbol, LONGEST matching prefix wins."""
    t = {}; heap = 0
    for o in objs:
        for s in o.secs:
            if s.kind == "heap":
                heap += s.size; continue
            if s.kind == "exidx":
                mod = "toolchain"
            elif (o.archive and "mbed" not in o.archive) or o.path.startswith("startup/") or s.kind == "common":
                mod = o.module
            else:
                name = s.syms[0][0] if s.syms else s.name
                hits = [(len(p), m) for p, m in prefixes if name.startswith(p)]
                mod = max(hits)[1] if hits else "unattributed"
            row = t.setdefault(mod, {"text": 0, "rodata": 0, "data": 0, "bss": 0})
            row[SPLIT_KIND[s.kind]] += s.size
    for row in t.values():
        row["flash"] = row["text"] + row["rodata"] + row["data"]
        row["ram"] = row["data"] + row["bss"]
    return t, heap

def objname(o):
    return "%s(%s)" % (o.archive, o.member) if o.archive else o.path

def wjson(G, rel, obj):
    G.wr(os.path.join(G.TRU, rel), json.dumps(obj, indent=1, sort_keys=True) + "\n")

# ------------------------------------------------------------------ main entry
def enrich(G, c):
    sha, seg_digest, wr = G.sha, G.seg_digest, G.wr
    IMG, TRU = G.IMG, G.TRU
    rel = c["rel"]
    # ============================== s1
    app, big, BOOT = c["app"], c["big"], G.BOOT
    merged = F.segments_fast([(0, app), (0x7000, BOOT)])
    lo = merged[0][0]; hi = merged[-1][0] + len(merged[-1][1]) - 1
    binimg = flat(merged, lo, hi + 1)
    common = min(len(app), len(big))
    diff_addrs = [a for a in range(common) if app[a] != big[a]]
    runs = runs_of(diff_addrs)
    fx1 = os.path.join(TRU, "s1", "fixtures")
    wr(os.path.join(fx1, "cmp_keypad_app_vs_overlap_diff_runs.csv"),
       "start,length\n" + "".join("0x%04X,%d\n" % (a, n) for a, n in runs))
    boot_win = clip(merged, 0x7000, 0x7FFF)
    t1 = {
        "bin_merged_keypad": {"inputs": "keypad_boot.hex + keypad_app.hex", "base_address": "0x0000",
                              "length": len(binimg), "length_rule": "highest used (0x%04X) + 1 - lowest used (0x%04X)" % (hi, lo),
                              "gap": "0x%04X..0x%04X filled with 0xFF (%d bytes)" % (len(app), 0x6FFF, 0x7000 - len(app)),
                              "sha256_fill_FF": sha(binimg), "sha256_fill_00": sha(flat(merged, lo, hi + 1, 0))},
        "bin_keypad_app_with_start_record": {"file": "keypad_app.hex", "length": len(app), "sha256": sha(app),
                                             "note": "type 03 start record (CS=0 IP=0) dropped with a note, not written as bytes"},
        "cmp_keypad_app_vs_overlap_diff": {
            "common_range": "0x0000..0x%04X" % (common - 1),
            "first_differing_address": "0x%04X" % diff_addrs[0],
            "differing_bytes_in_common_range": len(diff_addrs),
            "equal_bytes_in_common_range": common - len(diff_addrs),
            "only_in_keypad_app.hex": 0,
            "only_in_overlap_diff.hex": len(big) - common,
            "only_in_overlap_diff_range": "0x%04X..0x%04X" % (common, len(big) - 1),
            "differing_runs": len(runs),
            "runs_csv": "truth/s1/fixtures/cmp_keypad_app_vs_overlap_diff_runs.csv",
            "why": "both builds share the 104-byte AVR jmp vector table (0x0000..0x0067); the bodies come from different SHAKE tags",
            "exit": 1},
        "cmp_exit_codes": {"same": 0, "different": 1, "input_error": 2,
                           "same_examples": ["keypad_app.hex vs keypad_app_crlf_lower.hex", "keypad_app.hex vs keypad_app_noeof.hex (EOF warning, data same)",
                                             "keypad_app.hex vs its own merge output"]},
        "stretch_record_len": {"valid": "8..255", "rejected": [0, 256], "segments": "same as boot+app truth"},
        "stretch_info_summary_boot+app": {"used_bytes": sum(len(b) for a, b in merged), "ranges": len(merged),
                                          "lowest": "0x%04X" % lo, "highest": "0x%04X" % hi},
        "stretch_merge_range_0x7000-0x7FFF": {"segments": F.seg_csv(boot_win), "digest": seg_digest(boot_win)},
    }
    wjson(G, "s1/truth_enrich.json", t1)

    # ============================== s2
    a142 = G.keypad_app("1.4.2", 0x2F12)
    h, plen, acrc, hcrc = G.keypad_header("1.4.2", a142)
    apppad = a142 + b"\xff" * (plen - len(a142))
    fx2 = os.path.join(TRU, "s2", "fixtures")
    def kimg(app_bytes, hdr):
        return F.write_hex([(0, app_bytes), (0x3E00, hdr), (0x7000, BOOT)])
    wr(os.path.join(fx2, "verify_ok.hex"), kimg(apppad, h))
    flip_at = 0x1234
    bad_app = bytearray(apppad); bad_app[flip_at] ^= 0x01
    wr(os.path.join(fx2, "verify_app_byte_flipped.hex"), kimg(bytes(bad_app), h))
    bad_h = bytearray(h); bad_h[3] ^= 0x01
    wr(os.path.join(fx2, "verify_header_byte_flipped.hex"), kimg(apppad, bytes(bad_h)))
    bad_len = 0x3E80
    hl = bytearray(h[:14]); hl[6:10] = struct.pack("<I", bad_len)
    hl_crc = crc_bitwise(bytes(hl), **_p(F.CRC_MODELS["CRC-16/CCITT-FALSE"]))
    hl = bytes(hl) + struct.pack("<H", hl_crc); hl += b"\xff" * (128 - len(hl))
    wr(os.path.join(fx2, "verify_bad_length.hex"), kimg(apppad, hl))
    wr(os.path.join(fx2, "verify_no_header.hex"), kimg(apppad, b"\xff" * 128))
    ccitt = _p(F.CRC_MODELS["CRC-16/CCITT-FALSE"]); iso = _p(F.CRC_MODELS["CRC-32/ISO-HDLC"])
    assert crc_bitwise(apppad, **iso) == acrc and crc_bitwise(h[:14], **ccitt) == hcrc
    full = F.segments_fast([(0, apppad), (0x3E00, h), (0x7000, BOOT)])
    t2 = {
        "fixtures_dir": "truth/s2/fixtures (keypad 1.4.2 app padded to the page + header at 0x3E00 + bootloader at 0x7000)",
        "verify": {
            "verify_ok.hex": {"result": "ok", "exit": 0},
            "verify_app_byte_flipped.hex": {"result": "app crc", "exit": 1, "flipped": "0x%04X (xor 0x01)" % flip_at,
                                            "stored": "0x%08X" % acrc, "computed": "0x%08X" % crc_bitwise(bytes(bad_app), **iso)},
            "verify_header_byte_flipped.hex": {"result": "header crc", "exit": 1, "flipped": "0x3E03 (version minor byte, xor 0x01)",
                                               "stored": "0x%04X" % hcrc, "computed": "0x%04X" % crc_bitwise(bytes(bad_h[:14]), **ccitt)},
            "verify_bad_length.hex": {"result": "length", "exit": 1, "stored_app_len": "0x%04X" % bad_len,
                                      "why": "app_len 0x3E80 runs past the app slot end 0x3E00 (into the header page); header CRC recomputed so only the length is wrong; real app extent rounded to the page is 0x%04X" % plen},
            "verify_no_header.hex": {"result": "no header", "exit": 1, "note": "header page 0x3E00..0x3E7F all 0xFF; must not be reported as a CRC failure"},
        },
        "custom_models": {n: {**{k: ("0x%X" % v if isinstance(v, int) and not isinstance(v, bool) and k != "width" else v) for k, v in _p(m).items()},
                              "check": "0x%X" % m["check"]} for n, m in EXTRA_MODELS.items()},
        "custom_model_example_crc32": "--width 32 --poly 0x04C11DB7 --init 0xFFFFFFFF --refin --refout --xorout 0xFFFFFFFF on '123456789' -> 0xCBF43926",
        "custom_model_example_kermit": "--width 16 --poly 0x1021 --init 0 --refin --refout --xorout 0 on '123456789' -> 0x2189",
        "crc_list_catalogue": {n: "0x%X" % m["check"] for n, m in F.CRC_MODELS.items()},
        "header_dump_1.4.2": {"magic": "0xA55A", "version": "0x010402", "version_bytes": "02 04 01", "flags": 0,
                              "app_len": plen, "app_crc": "0x%08X" % acrc, "hdr_crc": "0x%04X" % hcrc, "header_hex": h[:16].hex()},
        "crc_range_over_gap": {"image": "truth/s2/fixtures/verify_ok.hex", "range": "0x0000..0x7FFF",
                               "gaps": "0x%04X..0x3DFF, 0x3E80..0x6FFF, 0x7F80..0x7FFF" % plen,
                               "CRC-32/ISO-HDLC_gaps_as_0xFF": "0x%08X" % crc_bitwise(flat(full, 0, 0x8000), **iso),
                               "CRC-32/ISO-HDLC_gaps_as_0x00": "0x%08X" % crc_bitwise(flat(full, 0, 0x8000, 0), **iso)},
    }
    wjson(G, "s2/truth_enrich.json", t2)

    # ============================== s3
    objs23, outs23 = c["objs23"], c["outs23"]
    syms23 = G.elf_symbols(objs23, outs23)
    names = [n for n in outs23 if outs23[n]["size"] > 0]
    sect = []
    for n in names:
        o = outs23[n]
        typ = "NOBITS" if o["nobits"] else ("ARM_EXIDX" if n == ".ARM.exidx" else "PROGBITS")
        sect.append({"name": n, "addr": "0x%08X" % o["vma"], "lma": "0x%08X" % o["lma"], "size": o["size"], "type": typ,
                     "loaded": not o["nobits"]})
    sect.append({"name": ".symtab", "addr": "0x00000000", "size": 16 * (len(syms23) + 1), "type": "SYMTAB", "loaded": False})
    sect.append({"name": ".strtab", "addr": "0x00000000", "size": 1 + sum(len(s[0]) + 1 for s in syms23), "type": "STRTAB", "loaded": False})
    sect.append({"name": ".shstrtab", "addr": "0x00000000", "size": 1 + sum(len(n) + 1 for n in names + [".symtab", ".strtab", ".shstrtab"]),
                 "type": "STRTAB", "loaded": False})
    en, ch, bl, h23 = c["en"], c["ch"], c["bl"], c["h23"]
    segs23 = c["segs23"]
    qspi = F.segments_fast([(0x90000000, en), (0x900C0000, ch)])
    q_full = flat(qspi, 0x90000000, 0x91000000)
    q_last = 0x900C0000 + len(ch)
    q_used = flat(qspi, 0x90000000, q_last)
    assert q_full[:len(en)] == en and q_full[0xC0000:0xC0000 + len(ch)] == ch
    regions = [("bootloader", 0x08000000, 0x08007FFF), ("header", 0x08008000, 0x080081FF),
               ("app", 0x08008200, 0x0807FFFF), ("qspi", 0x90000000, 0x90FFFFFF)]
    def usage(segs):
        u = {}
        for nm, s, e in regions:
            used = sum(len(b) for a, b in clip(segs, s, e))
            u[nm] = {"used": used, "size": e - s + 1, "percent": pct1(used, e - s + 1)}
        return u
    full_set = F.segments_fast(segs23 + [(0x08008000, h23), (0x08000000, bl)] + qspi)
    elf_blobs = F.segments_fast(segs23 + qspi)
    flash_only = [x for x in full_set if x[0] < 0x90000000]
    app_used = clip(full_set, 0x08008200, 0x0807FFFF)
    app_last = app_used[-1][0] + len(app_used[-1][1])
    t3 = {
        "elf_sections_lock.elf": sect,
        "export_region_qspi": {"start": "0x90000000",
                               "full_region": {"length": len(q_full), "sha256": sha(q_full)},
                               "up_to_last_used": {"length": len(q_used), "sha256": sha(q_used)},
                               "blobs": {"prompts_en.bin": {"offset": "0x000000", "length": len(en), "sha256": sha(en)},
                                         "prompts_chimes.bin": {"offset": "0x0C0000", "length": len(ch), "sha256": sha(ch)}},
                               "gap_fill": "0xFF", "note": "prompts_fi.bin is not in regions.cfg (only regions-fi.cfg)"},
        "export_empty_region": {"how": "merge lock.elf + regions.cfg blobs WITHOUT lock_bootloader.hex, then export --region bootloader",
                                "expect": "clear message, exit 1, no file written"},
        "export_unknown_region": {"expect": "error listing the known names", "known": [r[0] for r in regions]},
        "region_use_full_set": {"inputs": "lock_bootloader.hex + lock.elf + lock-v2 header (2.3.0, hw C) + regions.cfg blobs",
                                "regions": usage(full_set)},
        "region_use_elf_plus_blobs": {"inputs": "lock.elf + regions.cfg blobs (no bootloader, no header)", "regions": usage(elf_blobs)},
        "percent_rule": "used*100/size, 1 decimal, round half up",
        "stretch_exclude_region_qspi": {"segments": F.seg_csv(flash_only), "digest": seg_digest(flash_only)},
        "stretch_export_region_app": {"start": "0x08008200 (regions.cfg app start; NOT 0x08008000 = header region)",
                                      "full_region": {"length": 0x77E00, "sha256": sha(flat(full_set, 0x08008200, 0x08080000))},
                                      "up_to_last_used": {"length": app_last - 0x08008200, "sha256": sha(flat(full_set, 0x08008200, app_last))}},
        "stretch_info_json": "same numbers as the CSV (elf_segments_by_lma, sections, region use)",
    }
    wjson(G, "s3/truth_enrich.json", t3)

    # ============================== s4
    t4 = {"rule": "text = .isr_vector+.text inputs; rodata = .rodata*+.ARM.exidx; data = .data (counted in flash as its LMA copy AND in RAM); "
                  "bss = .bss+COMMON; *fill* not in any module (padding, see truth.json padding_fill_bytes); "
                  "._user_heap_stack is its own RAM line, not in a module; exidx under 'toolchain' as in truth.json"}
    for v in ("2.3", "2.4"):
        objs, outs = rel[v]
        d1, heap = split_by_file(objs, 1); d2, _ = split_by_file(objs, 2)
        objrows = []
        for o in objs:
            if o.module == "toolchain":
                continue
            fl = sum(s.size for s in o.secs if s.kind in ("isr", "text", "rodata", "data", "exidx"))
            objrows.append((fl, objname(o), o.module))
        top = sorted(objrows, key=lambda r: (-r[0], r[1]))[:10]
        small = {m: r["flash"] for m, r in d1.items() if r["flash"] < 1024}
        members = {}
        for o in objs:
            if o.archive == "libmbedcrypto.a":
                members[o.member] = sum(s.size for s in o.secs if s.kind in ("text", "rodata", "data"))
        t4[v] = {"split_depth1": d1, "split_depth2": d2,
                 "user_heap_stack": {"section": "._user_heap_stack", "ram_bytes": heap},
                 "ram_total_incl_heap_stack": sum(r["ram"] for r in d1.values()) + heap,
                 "top10_objects_by_flash": [{"object": n, "module": m, "flash": f} for f, n, m in top],
                 "top_rule": "object flash = text+rodata+data+exidx of that object; ties by name",
                 "stretch_min_1K_other": {"folded": small, "other": sum(small.values())},
                 "stretch_members_mbedcrypto": members,
                 "stretch_size_elf_crosscheck": "map flash total == PT_LOAD file bytes (%d) -> exit 0" % sum(len(b) for a, b in F.flash_image(outs))}
        tot = sum(r["flash"] for r in d1.values())
        assert tot == sum(c["truth"]["s4"][v]["modules_depth1"][m]["flash"] for m in c["truth"]["s4"][v]["modules_depth1"])
    t4["2.4"]["note_linepc"] = "images/s4/linepc/lock-2.4.map is the same layout as lock-2.4.map: same numbers"
    wjson(G, "s4/truth_enrich.json", t4)

    # ============================== s5
    fx5 = os.path.join(TRU, "s5", "fixtures")
    ow, uw = G.lock_release("2.4", crypto_target=36864)
    G.write_gnu_map(os.path.join(fx5, "lock-2.4-crypto36k.map"), ow, uw)
    mtw = G.module_table(ow)
    assert mtw["mbedcrypto"]["flash"] == 36864
    def flash_used(outs):
        return sum(len(b) for a, b in F.flash_image(outs))
    def ram_used(objs):
        return sum(s.size for o in objs for s in o.secs if s.kind in ("data", "bss", "common", "heap"))
    def headroom(objs, outs):
        fu, ru = flash_used(outs), ram_used(objs)
        return {"FLASH (= region app 0x08008200..0x0807FFFF)": {"length": 0x77E00, "used": fu, "free": 0x77E00 - fu,
                                                              "free_percent": pct1(0x77E00 - fu, 0x77E00)},
                "RAM": {"length": 0x18000, "used": ru, "free": 0x18000 - ru, "free_percent": pct1(0x18000 - ru, 0x18000)}}
    def diff_mod(a, b):
        out = {}
        for m in sorted(set(a) | set(b)):
            fa = a.get(m, {"flash": 0, "ram": 0}); fb = b.get(m, {"flash": 0, "ram": 0})
            out[m] = {"flash_old": fa["flash"], "flash_new": fb["flash"], "flash_delta": fb["flash"] - fa["flash"],
                      "ram_old": fa["ram"], "ram_new": fb["ram"], "ram_delta": fb["ram"] - fa["ram"],
                      "status": "added" if m not in a else ("removed" if m not in b else "same-name")}
        return out
    hist = {}
    for v in G.HIST:
        objs, outs = rel[v] if v in rel else G.lock_release(v)
        hist[v] = G.module_table(objs)
    since = {}
    for m in sorted(set(hist["2.0"]) | set(hist["2.6"])):
        since[m] = hist["2.6"].get(m, {"flash": 0})["flash"] - hist["2.0"].get(m, {"flash": 0})["flash"]
    t5 = {
        "warn_fixture": {"file": "truth/s5/fixtures/lock-2.4-crypto36k.map", "mbedcrypto_flash": 36864, "budget": 40960,
                         "percent_of_budget": pct1(36864, 40960), "warn_at": "90 %", "expect": "warning (36864 >= 90 % of 40960 = 36864), exit 0; warning on stderr; JUnit: passing testcase with numbers in <system-out>",
                         "modules": mtw},
        "diff_2.3_2.4": diff_mod(c["truth"]["s5"]["2.3"], c["truth"]["s5"]["2.4"]),
        "diff_2.4_2.5": diff_mod(c["truth"]["s5"]["2.4"], c["truth"]["s5"]["2.5"]),
        "markdown_rules": "signed deltas (+1,234 / -512, 0 unsigned), same column count every row, '|' in names escaped as '\\|'",
        "headroom": {v: headroom(*rel[v]) for v in ("2.3", "2.4", "2.5", "2.5.1")},
        "headroom_rule": "RAM used = .data + .bss + COMMON + ._user_heap_stack (0x600); FLASH used = PT_LOAD file bytes",
        "stretch_trend_crypto": {v: hist[v].get("mbedcrypto", {"flash": 0})["flash"] for v in G.HIST},
        "stretch_history_modules": hist,
        "stretch_diff_since_2.0_to_2.6_flash": since,
        "stretch_record_conflict": "record of a stored release with different sizes -> exit 2, rows unchanged (unless --replace)",
    }
    wjson(G, "s5/truth_enrich.json", t5)

    # ============================== s6
    s6 = os.path.join(IMG, "s6")
    def count_lines(path, pred):
        with open(path, "rb") as f:
            return sum(1 for l in f.read().splitlines() if pred(l))
    def nrec(segs, n=16):
        return sum((len(b) + n - 1) // n for a, b in segs)
    a142, nfcfw, blep, s25 = c["a142"], c["nfcfw"], c["blep"], c["s25"]
    infos = {}
    for fn, segs, typ in [("keypad_app.s19", [(0, a142)], "srec"), ("keypad_app_badcount.s19", [(0, a142)], "srec"),
                          ("nfc_fw.s28", [(0x020000, nfcfw)], "srec"), ("qspi_prompts.s37", [(0x90000000, en)], "srec"),
                          ("lock_app_2.5.s37", s25, "srec")]:
        d = nrec(segs)
        assert count_lines(os.path.join(s6, fn), lambda l: l[:2] in (b"S1", b"S2", b"S3")) == d
        infos[fn] = {"format": "srec", "data_records": d, "total_records": d + 3,
                     "data_record_type": {"s19": "S1", "s28": "S2", "s37": "S3"}[fn[-3:]]}
    tsegs = [(0, a142[:0x1000]), (0x3E00, G.keypad_header("1.4.2", a142)[0])]
    infos["keypad_line_pc.txt"] = {"format": "ti-txt", "address_blocks": 2, "data_lines": nrec(tsegs), "total_lines": nrec(tsegs) + 3}
    infos["ble_radio_patch_v3.bin"] = {"format": "bin (needs --base)", "records": None, "bytes": len(blep)}
    infos["ble_radio_patch_v3.txt"] = {"format": "none (text) -> --format auto fails, exit 2"}
    infos["keypad_app_badcount.s19"]["note"] = "S5 says %d, real data records %d" % (nrec([(0, a142)]) + 7, nrec([(0, a142)]))
    moved = [(0, en)]
    t6 = {
        "info": infos,
        "offset_qspi": {"file": "qspi_prompts.s37", "offset": "-0x90000000", "segments_after": F.seg_csv(moved),
                        "srec_before": "S3/S7", "srec_after": "S2/S8" if len(en) - 1 > 0xFFFF else "S1/S9",
                        "max_address_after": "0x%X" % (len(en) - 1),
                        "error_cases": ["--offset -0x90000001 (start below 0)", "--offset +0x70000000 (end above 0xFFFFFFFF)"]},
        "convert_unknown_extension": "error, exit 2 (e.g. -o out.xyz without --format)",
        "start_addresses": {"lock_app_2.5.s37": "S7 0x08008389 -> HEX type 05 0x08008389",
                            "keypad_app.s19": "S9 0x0000 -> HEX type 05 0x00000000 (or 03 0000:0000, stated)",
                            "nfc_fw.s28": "S8 0x000000", "qspi_prompts.s37": "S7 0x00000000",
                            "s1/keypad_app.hex": "type 03 CS=0 IP=0 -> S9 0x0000 (or S7 0, stated)"},
        "stretch_cmp_across_formats": {"pair": "s6/keypad_app.s19 vs s2/keypad_app_v1.4.2.hex", "expect": "same, exit 0",
                                       "digest": seg_digest([(0, a142)])},
        "stretch_srec_32": {"keypad_app.s19 data records at 32 bytes": nrec([(0, a142)], 32), "segments": "unchanged"},
    }
    wjson(G, "s6/truth_enrich.json", t6)

    # ============================== s7
    streams = {}
    for v in ("2.2", "2.3", "2.4", "2.5", "2.5.1"):
        objs, outs = rel[v]
        segs = F.flash_image(outs)
        hh, img, pad, icrc, hcrc = G.lock_header(v + ".0" if v.count(".") == 1 else v, segs)
        streams[v] = img + hh
        assert sha(streams[v]) == c["truth"]["s7"][v]["device_stream_sha256"]
    fx7 = os.path.join(TRU, "s7", "qa")
    p45 = R.encode(streams["2.4"], streams["2.5"])
    assert R.apply(streams["2.4"], p45) == streams["2.5"]
    wr(os.path.join(fx7, "qa_2.4_to_2.5.fwdp"), p45)
    corrupt = bytearray(p45)
    k = 24
    while corrupt[k] != 2:   # first ADD op: flip one literal byte
        k += 7 if corrupt[k] == 1 else 1
    assert struct.unpack("<H", corrupt[k + 1:k + 3])[0] > 5
    corrupt[k + 3 + 5] ^= 0x5A
    corrupt = bytes(corrupt)
    try:
        R.apply(streams["2.4"], corrupt); raise AssertionError
    except R.PatchError as e:
        assert e.kind == "corrupt"
    wr(os.path.join(fx7, "qa_2.4_to_2.5_corrupt.fwdp"), corrupt)
    v2 = p45[:4] + struct.pack("<H", 2) + p45[6:]
    wr(os.path.join(fx7, "qa_2.4_to_2.5_version2.fwdp"), v2)
    p45w = R.encode(streams["2.4"], streams["2.5"], maxop=2048)
    assert R.check_window(p45w, 2048) and R.device_sim_peak(p45w) <= 2048
    batch = {}
    for v in ("2.2", "2.3", "2.4", "2.5"):
        p = R.encode(streams[v], streams["2.5.1"])
        assert R.apply(streams[v], p) == streams["2.5.1"]
        batch[v + "->2.5.1"] = {**R.info(p), "qa_encoder_size_percent_of_target": pct1(len(p), len(streams["2.5.1"]))}
    t7 = {
        "qa_fixtures": "truth/s7/qa (made by gen/fwdp_ref.py encode; apply with gen/fwdp_ref.py)",
        "qa_2.4_to_2.5.fwdp": {**R.info(p45), "apply_check": {"on lock-2.4 stream": 0, "on lock-2.3 stream (wrong base)": 1},
                               "peak_buffer": R.device_sim_peak(p45)},
        "qa_2.4_to_2.5_corrupt.fwdp": {"corrupted_byte_offset": k + 8, "apply_check_on_2.4": 2,
                                       "why": "one literal byte in the first ADD op xor 0x5A: target CRC mismatch"},
        "qa_2.4_to_2.5_version2.fwdp": {"apply_check": 2, "why": "format version 2 is unknown (stretch: version byte refused)"},
        "patch_info_rule": "copied + new (+ diff) bytes == target_len; base/target CRC are CRC-32 (zlib) of the device stream (image then header)",
        "batch_to_newest": {"newest": "2.5.1", "count": 4, "pairs": batch,
                            "note": "base/target len+crc are what every correct patch must carry; sizes/op counts are QA's encoder only, the CSV must equal the tool's own file sizes"},
        "streams": {v: {"len": len(s), "crc32": "0x%08X" % (__import__("zlib").crc32(s) & 0xFFFFFFFF)} for v, s in streams.items()},
        "device_sim": "peak working-buffer use = max op len (gen/fwdp_ref.py device_sim_peak); must be <= 4096; --window 2K -> every op len <= 2048 (check_window)",
        "qa_2.4_to_2.5_window2k": {"ops": R.info(p45w)["ops"], "peak_buffer": R.device_sim_peak(p45w)},
    }
    wjson(G, "s7/truth_enrich.json", t7)

    # ============================== s8
    o26, u26 = rel["2.6"]
    mods_new = G.MODULES_TXT + "_ZN3ble4Gatt        bluetooth_gatt\n"
    wr(os.path.join(IMG, "s8", "enriched", "modules.txt"), mods_new)
    p_old = read_prefixes(G.MODULES_TXT); p_new = read_prefixes(mods_new)
    lto_old, heap = split_lto(o26, p_old); lto_new, _ = split_lto(o26, p_new)
    lld_split, _ = split_by_file(o26, 1)
    # cross-check against existing truth (flash-only prefix attribution, original modules.txt)
    old_flash = c["truth"]["s8"]["2.6 lto by prefix (modules.txt)"]
    for m, v in old_flash.items():
        assert lto_old[m]["flash"] == v, (m, lto_old[m], v)
    syms = []
    for o in o26:
        for s in o.secs:
            assert len(s.syms) <= 1
            for (n, off, sz, f) in s.syms:
                syms.append((s.size - off, n))
    top20 = sorted(syms, key=lambda r: (-r[0], r[1]))[:20]
    o25, u25 = rel["2.5"]
    def msyms(objs, mod):
        return {s.syms[0][0]: s.size for o in objs if o.module == mod for s in o.secs if s.syms}
    a, b = msyms(o25, "mbedcrypto"), msyms(o26, "mbedcrypto")
    t8 = {
        "enriched_modules_txt": "samples/images/s8/enriched/modules.txt = modules.txt + '_ZN3ble4Gatt bluetooth_gatt' (after the shorter _ZN3ble, so first-match is wrong and longest-match is right)",
        "lto_split_enriched_modules_longest_prefix": lto_new,
        "lto_split_original_modules": lto_old,
        "lld_nonlto_split_by_file": lld_split,
        "user_heap_stack_ram": heap,
        "gatt_moved_bytes": lto_new.get("bluetooth_gatt", {}).get("flash", 0),
        "top20_symbols": [{"symbol": n, "size": sz} for sz, n in top20],
        "top20_rule": "size = next symbol address or input-section end, whichever first (one symbol per input section here, so = input-section size); ties by name; same list for lld and lto maps",
        "s4_gnu_columns": "unchanged: see truth/s4/truth_enrich.json",
        "json_report": "same numbers as CSV + attribution method per module ('file' or 'symbol-prefix')",
        "stretch_symbol_diff_mbedcrypto_2.5_gnu_to_2.6_lto": {
            "added": sorted(set(b) - set(a)), "removed": sorted(set(a) - set(b)),
            "grown": {n: [a[n], b[n]] for n in sorted(set(a) & set(b)) if b[n] > a[n]},
            "shrunk": {n: [a[n], b[n]] for n in sorted(set(a) & set(b)) if b[n] < a[n]}},
        "stretch_wildcards": "'_ZN3ble*' == '_ZN3ble' etc.: same totals as lto_split_enriched_modules_longest_prefix",
    }
    wjson(G, "s8/truth_enrich.json", t8)

    # ============================== s9
    t9v = {}
    objs, outs = rel["2.5.1"]
    segs = F.flash_image(outs)
    for variant, hw, fi_ in [("lock rev B", "B", False), ("lock rev C", "C", False), ("lock rev C fi", "C", True)]:
        hh, img, pad, icrc, hcrc = G.lock_header("2.5.1", segs, hw, fi=fi_)
        blob = c["fi"] if fi_ else en
        allseg = F.segments_fast([(0x08000000, bl), (0x08008000, hh), (0x08008200, pad), (0x90000000, blob), (0x900C0000, ch)])
        assert seg_digest(allseg) == c["truth"]["s9"][variant]["digest_padded_2k"]
        t9v[variant] = {"image_crc32_mpeg2": "0x%08X" % icrc, "header_crc32": "0x%08X" % hcrc, "image_len": len(img),
                        "image_len_padded_2k": len(pad), "output_data_bytes": sum(len(x) for a_, x in allseg)}
    h1, plen1, acrc1, hcrc1 = G.keypad_header("1.4.2", a142)
    t9v["keypad"] = {"app_crc32": "0x%08X" % acrc1, "hdr_crc16": "0x%04X" % hcrc1, "app_len_padded": plen1,
                     "output_data_bytes": plen1 + 128 + len(BOOT)}
    hs, *_ = G.lock_header("2.6.1", segs, "C")
    t9 = {"build_all_summary": t9v,
          "set_header_version_2.6.1_rev_C": {"fw_version": "0x020601", "bytes_at_0x08": "01 06 02 00",
                                             "header_hex_first32": hs[:32].hex(), "header_crc32": "0x%08X" % struct.unpack("<I", hs[0x1C:0x20])[0]},
          "precedence": "command line > variant > base",
          "config_show": "depends on the configs written in the session: header.version from the rev C file, fill from the rev B base",
          "stretch_output_names_pattern {variant}-{version}.hex": ["lock rev B-2.5.1.hex", "lock rev C-2.5.1.hex", "lock rev C fi-2.5.1.hex", "keypad-1.4.2.hex"],
          "stretch_config_init_keypad": "digest equals truth/s9/truth.json keypad.digest",
          "broken_variant": "use samples/images/s10/broken/*.toml copied next to the 4 configs: others still built, exit 1, broken one named"}
    wjson(G, "s9/truth_enrich.json", t9)

    # ============================== s10
    bdir = os.path.join(IMG, "s10", "broken")
    big_blob = (en + c["fi"])[:0x40000 + 4096]
    wr(os.path.join(bdir, "prompts_long.bin"), big_blob)
    wr(os.path.join(bdir, "regions-qspi256k.cfg"), REGIONS_256K)
    wr(os.path.join(bdir, "missing-blob.toml"), MISSING_TOML)
    wr(os.path.join(bdir, "oversize.toml"), OVERSIZE_TOML)
    a8, b8 = G.big8mb_pair()
    t10 = {"broken": {
        "missing-blob.toml": {"exit": 1, "names": "prompts_sv.bin", "note": "blob path does not exist (relative to the config file's folder)"},
        "oversize.toml": {"exit": 1, "blob": "prompts_long.bin", "blob_size": len(big_blob), "region": "qspi 0x90000000..0x9003FFFF",
                          "region_size": 0x40000, "over_by": len(big_blob) - 0x40000},
        "good variants": "check on the 4 s9 variants -> exit 0, no output written",
        "schema_note": "these TOMLs use the key names below; adapt the keys to the session's own variant schema from s9 if it differs (values/paths stay)"},
        "json_build_report": "CRCs and sizes equal truth/s9/truth_enrich.json build_all_summary; paths as written in the config",
        "big8mb": {"old_sha256": sha(a8), "new_sha256": sha(b8), "len": len(a8), "insert_at": "0x123400",
                   "how": "python3 -I gen/gen_fwpack.py --out . --big8mb DIR"},
        "stretch_threads": "--threads 1 and 4 give byte-identical patches",
        "stretch_version": "--version prints Cargo.toml version + patch format 1 + sizes.db schema version"}
    wjson(G, "s10/truth_enrich.json", t10)

REGIONS_256K = """# lock regions, small QSPI part (W25Q02 test boards, 256 KB) - Rasmus
bootloader    0x08000000   0x08007FFF        none
header        0x08008000   0x080081FF        0xFF
app           0x08008200   0x0807FFFF        0xFF
qspi          0x90000000   0x9003FFFF        none

blob  prompts_long.bin     0x000000
"""

MISSING_TOML = """# rev C with the Swedish prompt set (Rasmus, test)
base = "../../s9/lock rev B/variant.toml"

[variant]
name = "lock rev C sv"
version = "2.5.1"
hw_rev = "C"

[inputs]
bootloader = "../../s9/lock rev C/lock_bootloader.hex"
elf = "../../s9/lock rev C/lock.elf"
regions = "../../s3/regions.cfg"

[[blob]]
file = "prompts_sv.bin"
offset = "0x000000"

[[blob]]
file = "../../s9/lock rev C/prompts_chimes.bin"
offset = "0x0C0000"
"""

OVERSIZE_TOML = """# rev C on the 256 KB QSPI test boards, long prompt set (Rasmus)
base = "../../s9/lock rev B/variant.toml"

[variant]
name = "lock rev C long prompts"
version = "2.5.1"
hw_rev = "C"

[inputs]
bootloader = "../../s9/lock rev C/lock_bootloader.hex"
elf = "../../s9/lock rev C/lock.elf"
regions = "regions-qspi256k.cfg"

[[blob]]
file = "prompts_long.bin"
offset = "0x000000"
"""
