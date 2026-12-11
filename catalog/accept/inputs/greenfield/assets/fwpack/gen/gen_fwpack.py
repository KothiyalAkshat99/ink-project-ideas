"""Generate Mira's images/ folder (s1-s10 inputs) and truth/ for fwpack.
Usage: python3 -I gen_fwpack.py --out ../ [--seed 7] [--big8mb DIR]
Writes OUT/samples/images/sN/... and OUT/truth/sN/...  Deterministic for a given seed."""
import argparse, hashlib, json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fwlib as F

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--big8mb", help="only write the s10 8 MB QSPI pair into this dir and exit")
args = ap.parse_args()
SEED = str(args.seed)
OUT = os.path.abspath(args.out)
IMG = os.path.join(OUT, "samples", "images")
TRU = os.path.join(OUT, "truth")

def H(tag, lo, hi):
    v = int.from_bytes(F.shake(SEED + ":" + tag, 4), "little")
    return lo + v % (hi - lo + 1)

def wr(path, data, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, str):
        with open(path, "w", newline="") as f:
            f.write(data)
    else:
        with open(path, "wb") as f:
            f.write(data)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def seg_digest(segs):
    h = hashlib.sha256()
    for a, b in segs:
        h.update(struct.pack("<II", a, len(b))); h.update(b)
    return h.hexdigest()

# ======================================================================= audio prompts (mu-law)
def mulaw_prompt(tag, seconds, rate=8000):
    import math
    n = int(seconds * rate)
    out = bytearray()
    f0 = 180 + H(tag + "f0", 0, 120)
    for i in range(n):
        t = i / rate
        env = min(1.0, t * 20) * min(1.0, (seconds - t) * 20)
        syl = 0.5 + 0.5 * math.sin(2 * math.pi * 3.1 * t + H(tag, 0, 6))
        x = env * syl * (0.6 * math.sin(2 * math.pi * f0 * t) + 0.25 * math.sin(2 * math.pi * 2.03 * f0 * t)
                         + 0.1 * math.sin(2 * math.pi * 3.1 * f0 * t))
        s = int(max(-1, min(1, x)) * 8000)
        sign = 0x80 if s < 0 else 0
        s = min(abs(s) + 132, 32635)
        exp = 7
        while exp > 0 and not (s & (0x4000 >> (7 - exp))):
            exp -= 1
        mant = (s >> (exp + 3)) & 0x0F
        out.append(~(sign | (exp << 4) | mant) & 0xFF)
    return bytes(out)

def prompt_bank(lang, names, version=0, reseed=()):
    """PRMT container: magic, count, table of (offset,len,name[16]), then mu-law clips, 256-aligned."""
    clips = []
    for nm in names:
        tag = lang + ":" + nm + (":v%d" % version if nm in reseed else "")
        clips.append((nm, mulaw_prompt(tag, 0.6 + H(tag + "len", 0, 140) / 100)))
    hdr_len = 16 + 24 * len(clips)
    hdr_len = (hdr_len + 255) // 256 * 256
    body = bytearray(); table = bytearray()
    off = hdr_len
    for nm, c in clips:
        table += struct.pack("<II16s", off, len(c), nm.encode()[:16])
        body += c
        pad = (-len(c)) % 256
        body += b"\xff" * pad
        off += len(c) + pad
    head = b"PRMT" + struct.pack("<HHII", 1, len(clips), off, F.crc("CRC-32/ISO-HDLC", bytes(body)))
    head = head + table
    head += b"\xff" * (hdr_len - len(head))
    return bytes(head + body)

PROMPTS_EN = ["welcome", "door_open", "door_locked", "battery_low", "code_wrong", "code_ok", "pairing",
              "paired", "update_start", "update_done", "goodbye", "tamper"]
PROMPTS_FI = PROMPTS_EN
CHIMES = ["chime1", "chime2", "chime3", "beep", "alarm"]

# ======================================================================= lock firmware model
HIST = (["1.%d" % k for k in range(17)] + ["1.16.1", "2.0", "2.0.1", "2.1", "2.1.1", "2.2", "2.3", "2.3.1",
        "2.4", "2.4.1", "2.5", "2.5.1", "2.6"])
assert len(HIST) == 30
ORD = {v: i for i, v in enumerate(HIST)}

HAL = ["hal", "hal_cortex", "hal_rcc", "hal_rcc_ex", "hal_gpio", "hal_dma", "hal_flash", "hal_flash_ex",
       "hal_pwr", "hal_pwr_ex", "hal_i2c", "hal_i2c_ex", "hal_spi", "hal_uart", "hal_uart_ex", "hal_tim",
       "hal_tim_ex", "hal_rtc", "hal_rtc_ex", "hal_lptim", "hal_adc", "hal_adc_ex", "hal_qspi", "hal_crc",
       "hal_iwdg", "hal_exti", "hal_sai", "hal_rng", "hal_dac", "hal_comp", "hal_lpuart", "hal_sd"]
MBED = ["aes", "aesni", "gcm", "cipher", "cipher_wrap", "sha256", "sha512", "md", "hmac_drbg", "ctr_drbg",
        "entropy", "ecp", "ecp_curves", "ecdh", "ecdsa", "bignum", "asn1parse", "asn1write", "oid", "pk",
        "pkparse", "pk_wrap", "platform_util", "constant_time", "error", "ccm", "chacha20", "poly1305",
        "chachapoly", "hkdf", "base64", "x509", "x509_crt", "pem", "rsa", "rsa_alt_helpers", "ecjpake",
        "camellia", "des", "md5"]
LIBC = ["lib_a-memcpy-stub", "lib_a-memset", "lib_a-memcmp", "lib_a-strlen", "lib_a-strcmp", "lib_a-strncpy",
        "lib_a-nano-vfprintf", "lib_a-nano-vfprintf_i", "lib_a-snprintf", "lib_a-errno", "lib_a-impure",
        "lib_a-malloc", "lib_a-freer", "lib_a-sbrkr", "lib_a-init", "lib_a-abort", "lib_a-assert",
        "lib_a-memmove", "lib_a-strchr", "lib_a-atoi", "lib_a-strtol", "lib_a-ctype_", "lib_a-locale",
        "lib_a-mbtowc_r", "lib_a-wctomb_r", "lib_a-qsort", "lib_a-rand", "lib_a-signal", "lib_a-lock",
        "lib_a-reent"]
LIBGCC = ["_udivsi3", "_divsi3", "_dvmd_tls", "_aeabi_uldivmod", "_arm_addsubdf3", "_arm_muldivdf3",
          "_arm_cmpdf2", "_arm_fixdfsi", "_clzsi2", "bpabi"]
APP = ["main", "lock_fsm", "audio", "keypad_link", "settings", "power", "log", "ota", "factory",
       "tamper", "battery", "door_sensor", "led", "buzzer", "rtc_alarm", "users", "codes", "events",
       "shell", "selftest", "watchdog", "crc_check", "boot_info", "nfc_app", "fi_locale", "audio_mix",
       "update_check", "metrics", "auto_lock", "night_mode"]
DRV = [("nfc", ["pn7150", "nci", "nfc_hal"]), ("motor", ["drv8833", "motor_ctl", "endstop"]),
       ("flash", ["qspi", "w25q", "flash_layout"]), ("i2c", ["i2c_bus"]), ("sensors", ["lis2dh", "hall", "bat_adc"]),
       ("audio", ["sai_dma", "class_d"]), ("touch", ["cap_touch", "touch_filter"]), ("rtc", ["rv3028"])]
BLE = [("_ZN3ble7Service", ["14handleWriteEv", "13handleReadEv", "5startEv", "4stopEv", "18notifySubscribersEv"]),
       ("_ZN3ble4Gatt", ["8registerEv", "13onConnectionEv", "16onDisconnectionEv", "10dispatchEv"]),
       ("_ZN3ble10Advertiser", ["5startEv", "12buildPayloadEv", "11setIntervalEm"]),
       ("_ZN3ble7Pairing", ["13startPairingEv", "11onPasskeyEm", "9storeBondEv", "12deleteBondsEv"]),
       ("_ZN3ble3Hci", ["4sendEPKhj", "7receiveEv", "5resetEv"]),
       ("_ZN3ble3Ota", ["5beginEv", "5chunkEPKhj", "6commitEv"]),
       ("_ZN3ble6Bonded", ["4loadEv", "4saveEv"]),
       ("_ZN3ble8LockSvc", ["6unlockEv", "4lockEv", "6statusEv", "9setConfigEPKhj"])]

def lock_objects(ver, renamed_ble=None, insert_early=False, crypto_target=None, data_lma_target=None):
    r = ORD[ver]
    if renamed_ble is None:
        renamed_ble = r >= ORD["2.5"]
    blemod = "bluetooth" if renamed_ble else "ble"
    objs = []
    def mkobj(path, module, archive=None, member=None):
        o = F.Obj(path, module, archive, member); objs.append(o); return o
    def addfn(o, fname, size, kind="text", align=2, strings=()):
        sname = (".text." + fname) if kind == "text" else (".rodata." + fname)
        s = F.Sec(o, sname, kind, size, align, [(fname, 0, size, kind == "text")])
        s.ver = ver if H("chg:" + fname + ver, 0, 99) < 12 else ""
        s.strings = strings
        o.secs.append(s); return s
    def grow(tag, base):
        # size grows slowly with release ordinal, small hash-based jitter
        return max(4, (base + (r * base) // 60 + H(tag + ":j" + str(r // 6), 0, 8) * 2) // 2 * 2)
    st = mkobj("startup/startup_stm32l476xx.o", "startup")
    st.secs.append(F.Sec(st, ".isr_vector", "isr", 0x188, 4, [("g_pfnVectors", 0, 0x188, False)]))
    addfn(st, "Reset_Handler", 0x50, align=4); addfn(st, "Default_Handler", 2)
    # app objects (feature growth by release ordinal)
    for k, nm in enumerate(APP):
        if k > 6 + r // 2:
            continue
        o = mkobj("app/%s.o" % nm, "app")
        if insert_early and nm == "main":
            addfn(o, "board_early_init", 200, align=4)   # the 200-byte early insert in 2.5
        nf = 2 + H("nf" + nm, 0, 4)
        for j in range(nf):
            fn = "%s_%s" % (nm, ["init", "task", "handle", "poll", "update", "event", "set"][j % 7]) if nm != "main" or j else "main"
            addfn(o, fn, grow(fn, H("sz" + fn, 40, 420)))
        rs = addfn(o, "%s_strings" % nm, grow(nm + "ro", H("ro" + nm, 16, 260)), "rodata", 4,
                   strings=("%s: init" % nm.upper(), "%s: timeout" % nm.upper()))
        rs.name = ".rodata.str1.4" if H("rostr" + nm, 0, 1) else ".rodata.%s_strings" % nm
        if H("data" + nm, 0, 3) == 0:
            o.secs.append(F.Sec(o, ".data.%s_cfg" % nm, "data", H("ds" + nm, 4, 64) // 4 * 4, 4, [("%s_cfg" % nm, 0, 0, False)]))
        o.secs.append(F.Sec(o, ".bss.%s_state" % nm, "bss", H("bs" + nm, 4, 400) // 4 * 4, 4, [("%s_state" % nm, 0, 0, False)]))
    if data_lma_target is not None:
        pad = F.Sec(objs[1], ".rodata.prompt_index", "rodata", 4, 4, [("prompt_index", 0, 4, False)])
        audio = [o for o in objs if o.path == "app/audio.o"][0]
        audio.secs.append(pad)
    # drivers
    for k, (sub, files) in enumerate(DRV):
        if k > 3 + r // 4:
            continue
        for f in files:
            o = mkobj("drivers/%s/%s.o" % (sub, f), "drivers")
            for j in range(1 + H("dn" + f, 0, 3)):
                fn = "%s_%s" % (f, ["init", "read", "write", "irq", "config"][j])
                addfn(o, fn, grow(fn, H("sz" + fn, 30, 360)))
            o.secs.append(F.Sec(o, ".bss.%s" % f, "bss", H("db" + f, 0, 200) // 4 * 4 + 4, 4, [("%s_ctx" % f, 0, 0, False)]))
    # HAL
    for k, h in enumerate(HAL):
        if k > 14 + r // 2:
            continue
        o = mkobj("Drivers/STM32L4xx_HAL_Driver/Src/stm32l4xx_%s.o" % h, "Drivers")
        for j in range(2 + H("hn" + h, 0, 4)):
            fn = "HAL_%s_%s" % (h.replace("hal_", "").upper(), ["Init", "DeInit", "IRQHandler", "Start", "Stop", "Config", "GetState"][j])
            addfn(o, fn, H("sz" + fn, 20, 380) // 2 * 2)
    # BLE (C++)
    for k, (cls, methods) in enumerate(BLE):
        if k > 2 + r // 3:
            continue
        base = cls.split("ble")[1].lstrip("0123456789").lower() or "ble"
        o = mkobj("%s/%s.o" % (blemod, base), blemod)
        for m in methods:
            fn = cls + m
            addfn(o, fn, grow(fn, H("sz" + fn, 60, 900)), align=4)
        if H("cpprodata" + cls, 0, 1):
            addfn(o, "_ZTVN3ble%s" % base, 8 * H("vt" + cls, 3, 9), "rodata", 4)
    # mbedtls (archive)
    cobjs = []
    for k, m in enumerate(MBED):
        if k > 7 + r // 4:
            continue
        o = mkobj("third_party/mbedtls/library/%s.o" % m, "mbedcrypto", "libmbedcrypto.a", m + ".o")
        cobjs.append(o)
        for j in range(1 + H("mn" + m, 1, 5)):
            fn = "mbedtls_%s_%s" % (m, ["init", "free", "setkey", "update", "finish", "crypt", "starts"][j])
            addfn(o, fn, grow(fn, H("sz" + fn, 60, 900)))
        if H("mro" + m, 0, 2) == 0:
            addfn(o, "%s_tables" % m, H("mt" + m, 64, 1024) // 4 * 4, "rodata", 4)
    # libc / libgcc
    for k, lname in enumerate(LIBC):
        if k > 12 + r:
            continue
        o = mkobj(lname, "libc_nano", "libc_nano.a", lname + ".o")
        fn = lname.replace("lib_a-", "").replace("-stub", "").replace("nano-", "_")
        addfn(o, fn, H("sz" + lname, 16, 700) // 2 * 2)
        if lname == "lib_a-impure":
            o.secs.append(F.Sec(o, ".data._impure_data", "data", 0x60, 4, [("_impure_data", 0, 0x60, False)]))
    for k, g in enumerate(LIBGCC):
        if k > 4 + r // 3:
            continue
        o = mkobj(g, "libgcc", "libgcc.a", g + ".o")
        addfn(o, "__aeabi" + g, H("sz" + g, 4, 400) // 2 * 2, align=4)
        o.secs.append(F.Sec(o, ".ARM.exidx", "exidx", 8, 4, []))
    # COMMON symbols
    co = [o for o in objs if o.path == "app/lock_fsm.o"][0]
    co.secs.append(F.Sec(co, "COMMON", "common", 0x40, 4, [("g_lock_state", 0, 0x40, False)]))
    heap = F.Obj("_user_heap_stack", "toolchain")
    heap.secs.append(F.Sec(heap, "._user_heap_stack", "heap", 0x600, 8, []))
    objs.append(heap)
    # crypto tuning
    if crypto_target is not None:
        cur = sum(s.size for o in cobjs for s in o.secs if s.kind in ("text", "rodata"))
        bn = [o for o in cobjs if o.member == "ecp.o"][0]
        s = bn.secs[0]
        s.size += crypto_target - cur
        s.syms = [(s.syms[0][0], 0, s.size, True)]
        assert s.size > 32, s.size
    return objs

def layout_lock(objs, data_lma_target=None):
    outs = F.output_layout(objs, 0x08008200, 0x20000000)
    if data_lma_target is not None:
        cur = outs[".data"]["lma"]
        pad = [s for o in objs for s in o.secs if s.name == ".rodata.prompt_index"][0]
        pad.size += data_lma_target - cur
        pad.syms = [("prompt_index", 0, pad.size, False)]
        assert pad.size > 0
        outs = F.output_layout(objs, 0x08008200, 0x20000000)
        assert outs[".data"]["lma"] == data_lma_target, hex(outs[".data"]["lma"])
    return outs

def module_table(objs, depth=1, symbol_prefix=None):
    """Truth: flash/ram per module from input sections (fill -> 'padding' handled separately)."""
    t = {}
    for o in objs:
        mod = o.module
        if depth == 2 and o.path.startswith("drivers/"):
            mod = "/".join(o.path.split("/")[:2])
        if o.module == "libgcc" or o.module == "toolchain":
            mod = o.module
        for s in o.secs:
            m = "toolchain" if s.kind in ("exidx", "heap") else mod
            row = t.setdefault(m, {"flash": 0, "ram": 0})
            if s.kind in ("isr", "text", "rodata", "exidx"):
                row["flash"] += s.size
            elif s.kind == "data":
                row["flash"] += s.size; row["ram"] += s.size
            elif s.kind in ("bss", "common", "heap"):
                row["ram"] += s.size
    return t

def fill_total(outs):
    return sum(it[2] for o in outs.values() for it in o["items"] if it[0] == "fill" and not o["nobits"])

def elf_symbols(objs, outs):
    secname = {"isr": ".isr_vector", "text": ".text", "rodata": ".rodata", "data": ".data", "bss": ".bss", "common": ".bss"}
    out = []
    for o in objs:
        for s in o.secs:
            for (n, off, sz, f) in s.syms:
                if s.kind in secname:
                    out.append((n, (s.vma + off) | (1 if f else 0), sz, f, secname[s.kind]))
    return out

LOCK_MEM = [("FLASH", 0x08008200, 0x00077E00, "xr"), ("RAM", 0x20000000, 0x00018000, "xrw"),
            ("RAM2", 0x10000000, 0x00008000, "xrw"), ("QSPI", 0x90000000, 0x01000000, "xr")]

def lock_release(ver, **kw):
    data_lma = kw.pop("data_lma_target", None)
    objs = lock_objects(ver, data_lma_target=data_lma, **kw)
    outs = layout_lock(objs, data_lma)
    return objs, outs

def discarded_for(objs):
    d = []
    for o in objs[:12]:
        if o.path.startswith("app/") or o.path.startswith("drivers/"):
            d.append((".text", 0, o))
            d.append((".text.%s_unused_debug_dump" % o.path.split("/")[-1][:-2], H("dd" + o.path, 8, 120) // 2 * 2, o))
    return d

def write_gnu_map(path, objs, outs, winpaths=False):
    commons = [(s.syms[0][0], s.size, o) for o in objs for s in o.secs if s.kind == "common"]
    text = F.gnu_map(outs, objs, LOCK_MEM, winpaths=winpaths, discarded=discarded_for(objs), commons=commons)
    if winpaths:
        text = text.replace("\n", "\r\n")
    wr(path, text)

def lock_app_segments(outs):
    return F.flash_image(outs)

def lock_header(ver, segs, hw="C", rc=False, fi=False):
    flat_start = 0x08008200
    end = max(a + len(b) for a, b in segs)
    image = bytearray(b"\xff" * (end - flat_start))
    for a, b in segs:
        image[a - flat_start:a - flat_start + len(b)] = b
    image_len = len(image)
    padded = bytes(image) + b"\xff" * ((-image_len) % 2048)
    icrc = F.crc("CRC-32/MPEG-2", padded)
    parts = [int(x) for x in ver.split(".")] + [0, 0]
    fwv = parts[0] << 16 | parts[1] << 8 | parts[2]
    flags = (1 if rc else 0) | (2 if fi else 0)
    h = struct.pack("<IHHIB3sIII", 0x4B434F4C, 2, flags, fwv, ord(hw), b"\xff\xff\xff", flat_start, image_len, icrc)
    hcrc = F.crc("CRC-32/ISO-HDLC", h)
    h += struct.pack("<I", hcrc)
    h += b"\xff" * (0x200 - len(h))
    return h, bytes(image), padded, icrc, hcrc

# ======================================================================= keypad (AVR)
def avr_code(tag, n):
    b = bytearray(F.shake("avr:" + tag, n))
    for i in range(0, min(n, 104), 4):      # vector table: jmp k
        b[i:i + 4] = bytes([0x0C, 0x94]) + struct.pack("<H", 0x34 + i // 2)
    return bytes(b)

def keypad_app(ver, size):
    return avr_code("app" + ver, size)

def keypad_header(ver, app, rc=False):
    plen = (len(app) + 127) // 128 * 128
    padded = app + b"\xff" * (plen - len(app))
    acrc = F.crc("CRC-32/ISO-HDLC", padded)
    parts = [int(x) for x in ver.split(".")]
    v = parts[0] << 16 | parts[1] << 8 | parts[2]
    h = struct.pack("<H", 0xA55A) + v.to_bytes(3, "little") + bytes([1 if rc else 0]) + struct.pack("<II", plen, acrc)
    hcrc = F.crc("CRC-16/CCITT-FALSE", h)
    h += struct.pack("<H", hcrc)
    return h + b"\xff" * (128 - len(h)), plen, acrc, hcrc

BOOT = avr_code("bootloader-optiboot-like", 0xF80)   # 0x7000..0x7F7F

# ======================================================================= write everything
def big8mb_pair():
    a = prompt_bank("en-hq", PROMPTS_EN * 6 + ["intro%02d" % i for i in range(30)], 0)
    while len(a) < 8 * 1024 * 1024:
        a += prompt_bank("en-hq-%d" % len(a), PROMPTS_EN, 0)
    a = a[:8 * 1024 * 1024]
    b = bytearray(a); ins = prompt_bank("en-hq-new", ["update_new"], 0)
    b[0x123400:0x123400] = ins; b = bytes(b[:8 * 1024 * 1024])
    return a, b

def main():
    if args.big8mb:
        a, b = big8mb_pair()
        wr(os.path.join(args.big8mb, "qspi-audio-8mb-old.bin"), a)
        wr(os.path.join(args.big8mb, "qspi-audio-8mb-new.bin"), b)
        print("wrote 8 MB pair", sha(a), sha(b)); return
    truth = {}
    # ---------------- s1
    s1 = os.path.join(IMG, "s1")
    app = keypad_app("1.4.1", 0x2E36)
    t1 = {}
    wr(os.path.join(s1, "keypad_boot.hex"), F.write_hex([(0x7000, BOOT)]))
    wr(os.path.join(s1, "keypad_app.hex"), ":020000040000FA\n" + F.write_hex([(0, app)], start=("03", 0x0000, 0x0000)))
    wr(os.path.join(s1, "old_bootloader_type02.hex"), F.write_hex([(0x7000, BOOT)], mode="segment", reclen=32))
    wr(os.path.join(s1, "broken_checksum.hex"), F.write_hex([(0, app)], corrupt_line=37))
    # overlap_same: app + a copy of the bootloader's version block at 0x7F80 region identical to boot? use boot tail
    vblock = BOOT[0xF00:0xF40]
    wr(os.path.join(s1, "overlap_same.hex"), F.write_hex([(0, app), (0x7F00, vblock)]))
    big = keypad_app("1.4.1-debug", 0x7010)   # debug build overruns into the bootloader
    wr(os.path.join(s1, "overlap_diff.hex"), F.write_hex([(0, big)]))
    wrapdata = F.shake("wrap", 32)
    wr(os.path.join(s1, "wrap.hex"), ":020000021000EC\n:10FFF800" + wrapdata[:16].hex().upper() + "%02X\n" % ((-(sum(bytes([16, 0xFF, 0xF8, 0])) + sum(wrapdata[:16]))) & 0xFF) + ":00000001FF\n")
    wr(os.path.join(s1, "keypad_app_crlf_lower.hex"), F.write_hex([(0, app)], crlf=True, lower=True))
    wr(os.path.join(s1, "keypad_app_noeof.hex"), F.write_hex([(0, app)], eof=False))
    tests = []
    for i in range(40):
        d = F.shake("caltable%d" % i, 64)
        a = 0x6000 + i * 0x40
        wr(os.path.join(s1, "test-fixtures", "cal_%02d.hex" % i), F.write_hex([(a, d)]))
        tests.append((a, d))
    merged = F.segments_fast([(0, app), (0x7000, BOOT)])
    t1["boot+app"] = {"segments": F.seg_csv(merged), "digest": seg_digest(merged)}
    t1["boot+app+fixtures"] = {"digest": seg_digest(F.segments_fast([(0, app), (0x7000, BOOT)] + tests))}
    t1["overlap_diff_first_diff"] = "0x%04X" % next(a for a in range(0x7000, 0x7010) if big[a] != BOOT[a - 0x7000])
    t1["broken_checksum_line"] = 38
    t1["wrap_hex"] = "segment 0x1000 base 0x10000, record at offset 0xFFF8 len 16 crosses 0xFFFF: wraps to 0x10000..0x10007 (warning expected)"
    t1["start_record"] = "type 03 CS=0x0000 IP=0x0000 preserved from keypad_app.hex"
    truth["s1"] = t1
    # ---------------- s2
    s2 = os.path.join(IMG, "s2")
    wr(os.path.join(s2, "boot-header.txt"), KEYPAD_DOC)
    t2 = {"check_values": {n: "0x%X" % m["check"] for n, m in F.CRC_MODELS.items()}}
    log = ["# keypad bootloader UART log, copied from the serial console (115200 8N1)"]
    for ver, size, rc in [("1.4.2", 0x2F12, False), ("1.5.0", 0x3011, True), ("1.3.9", 0x2B80, False)]:
        a = keypad_app(ver, size)
        h, plen, acrc, hcrc = keypad_header(ver, a, rc)
        tag = ver + ("-rc1" if rc else "")
        wr(os.path.join(s2, "keypad_app_v%s.hex" % tag), F.write_hex([(0, a)]))
        img = F.segments_fast([(0, a), (0x3E00, h), (0x7000, BOOT)])
        t2[tag] = {"app_len_padded": plen, "app_crc32": "0x%08X" % acrc, "hdr_crc16": "0x%04X" % hcrc,
                   "header_hex": h[:16].hex(), "merged_digest_with_fill_to_page": seg_digest(img)}
        if ver != "1.3.9":
            log += ["", "[boot] KPYD bootloader 0.9", "[boot] hdr ok magic=A55A ver=%s flags=%02X" % (".".join(str(int(x)) for x in ver.split(".")), 1 if rc else 0),
                    "[boot] app len=%d crc32=0x%08X (calc 0x%08X)" % (plen, acrc, acrc), "[boot] hdr crc16=0x%04X ok" % hcrc, "[boot] jump 0x0000"]
    stale = bytearray(keypad_app("1.4.2-stale", 0x2F12))
    wr(os.path.join(s2, "keypad_app_stale_header.hex"), F.write_hex([(0, bytes(stale)), (0x3E00, F.shake("oldhdr", 16))]))
    wr(os.path.join(s2, "keypad_app_toobig.hex"), F.write_hex([(0, keypad_app("1.6.0-dev", 0x3E40))]))
    t2["toobig"] = "app ends at 0x3E3F, slot is 0x0000-0x3DFF (15872 bytes): error with numbers (16000 > 15872)"
    wr(os.path.join(s2, "uart_log.txt"), "\n".join(log) + "\n")
    truth["s2"] = t2
    # ---------------- s3
    s3 = os.path.join(IMG, "s3")
    objs23, outs23 = lock_release("2.3", data_lma_target=0x080272A0)
    elf23 = F.write_elf32(outs23, 0x08008201 + 0x188 - 0x188 + 0x188, elf_symbols(objs23, outs23))
    wr(os.path.join(s3, "lock.elf"), elf23)
    segs23 = lock_app_segments(outs23)
    bl = F.shake("stm32-bootloader", 0x7A30)
    wr(os.path.join(s3, "lock_bootloader.hex"), F.write_hex([(0x08000000, bl)], start=("05", 0x08000189)))
    en = prompt_bank("en", PROMPTS_EN); ch = prompt_bank("chime", CHIMES); fi = prompt_bank("fi", PROMPTS_FI)
    wr(os.path.join(s3, "prompts_en.bin"), en); wr(os.path.join(s3, "prompts_chimes.bin"), ch)
    wr(os.path.join(s3, "prompts_fi.bin"), fi)
    wr(os.path.join(s3, "regions.cfg"), REGIONS_CFG)
    wr(os.path.join(s3, "regions-fi.cfg"), REGIONS_FI_CFG)
    wr(os.path.join(s3, "lock-header.txt"), LOCK_DOC)
    # full audio set ~6 MB for the L turn
    full = bytearray()
    k = 0
    while len(full) < 6 * 1024 * 1024 - 300000:
        full += prompt_bank("full%d" % k, PROMPTS_EN + ["menu%02d" % i for i in range(20)]); k += 1
    wr(os.path.join(s3, "audio_full", "prompts_full.bin"), bytes(full))
    # odd ELFs
    o64 = F.write_elf32(outs23, 0x08008389, elf_symbols(objs23, outs23)[:50], machine=183, elfclass=2)
    wr(os.path.join(s3, "odd", "lock_sim_aarch64.elf"), o64)
    obe = F.write_elf32(outs23, 0x08008389, elf_symbols(objs23, outs23)[:50], bigendian=True)
    wr(os.path.join(s3, "odd", "lock_be_test.elf"), obe)
    onp = F.write_elf32(outs23, 0x08008389, elf_symbols(objs23, outs23)[:50], drop_phdrs=True)
    wr(os.path.join(s3, "odd", "lock_partial_link.elf"), onp)
    h23, img23, pad23, icrc23, hcrc23 = lock_header("2.3.0", segs23, "C")
    qspi = F.segments_fast([(0x90000000, en), (0x900C0000, ch)])
    full_img = F.segments_fast(segs23 + [(0x08008000, h23), (0x08000000, bl)] + qspi)
    truth["s3"] = {
        "elf_segments_by_lma": F.seg_csv(segs23),
        "data_lma": "0x%08X" % outs23[".data"]["lma"], "data_vma": "0x%08X" % outs23[".data"]["vma"],
        "data_size": outs23[".data"]["size"], "bss_vma": "0x%08X" % outs23[".bss"]["vma"], "bss_size": outs23[".bss"]["size"],
        "image_len": len(img23), "image_crc32_mpeg2_padded_2k": "0x%08X" % icrc23, "header_crc32": "0x%08X" % hcrc23,
        "header_hex_first32": h23[:32].hex(),
        "merged_digest": seg_digest(full_img),
        "merged_segments": F.seg_csv(full_img),
        "regions_fi_cfg": "prompts_fi.bin at offset 0x0C0000 overlaps prompts_chimes.bin (0x0C0000..): error expected",
        "odd": {"lock_sim_aarch64.elf": "ELFCLASS64 EM_AARCH64: clear refusal",
                "lock_be_test.elf": "ELF32 big-endian EM_ARM: handled or clear error (stated)",
                "lock_partial_link.elf": "no program headers (e_phnum 0): sections with SHF_ALLOC only -> warning/refusal (stated)"},
    }
    # ---------------- s4/s5 releases (GNU maps)
    s4 = os.path.join(IMG, "s4"); s5 = os.path.join(IMG, "s5")
    rel = {}
    for v, kw in [("2.3", dict(data_lma_target=0x080272A0)), ("2.4", dict(crypto_target=40960)),
                  ("2.5", dict(crypto_target=41200, insert_early=True)), ("2.5.1", dict(crypto_target=40940, insert_early=True)),
                  ("2.2", {}), ("2.6", dict(crypto_target=41212, insert_early=True))]:
        rel[v] = lock_release(v, **kw)
    t4 = {}
    for v in ("2.3", "2.4"):
        objs, outs = rel[v]
        write_gnu_map(os.path.join(s4, "lock-%s.map" % v), objs, outs)
        t4[v] = {"modules_depth1": module_table(objs), "modules_depth2": module_table(objs, 2),
                 "padding_fill_bytes": fill_total(outs),
                 "pt_load_flash_bytes": sum(len(b) for a, b in F.flash_image(outs))}
    o24, u24 = rel["2.4"]
    wr(os.path.join(s4, "lock-2.4.elf"), F.write_elf32(u24, 0x08008389, elf_symbols(o24, u24)))
    write_gnu_map(os.path.join(s4, "linepc", "lock-2.4.map"), o24, u24, winpaths=True)
    t4["note"] = "flash total (sum of modules + padding) == PT_LOAD file bytes; RAM = .data+.bss+COMMON (+heap/stack reserve under toolchain)"
    truth["s4"] = t4
    t5 = {}
    for v in ("2.3", "2.4", "2.5", "2.5.1"):
        objs, outs = rel[v]
        write_gnu_map(os.path.join(s5, "lock-%s.map" % v), objs, outs)
        t5[v] = module_table(objs)
    wr(os.path.join(s5, "budgets.txt"), BUDGETS)
    t5["budget_expect"] = {"2.4": "crypto 40960 == 40K -> pass (exactly at budget)", "2.5": "crypto 41200 > 40960 -> exit 1",
                           "2.5 ble": "module 'ble' unknown in 2.5 (renamed bluetooth/) -> warning, not silent pass"}
    for i, v in enumerate(HIST):
        if v in rel:
            objs, outs = rel[v]
        else:
            objs, outs = lock_release(v)
        write_gnu_map(os.path.join(s5, "history", "lock-%s.map" % v), objs, outs)
        t5.setdefault("history_flash_total", {})[v] = sum(len(b) for a, b in F.flash_image(outs))
    truth["s5"] = t5
    # ---------------- s6 format zoo
    s6 = os.path.join(IMG, "s6")
    a142 = keypad_app("1.4.2", 0x2F12)
    wr(os.path.join(s6, "keypad_app.s19"), F.write_srec([(0, a142)], header="keypad 1.4.2"))
    wr(os.path.join(s6, "keypad_app_badcount.s19"), F.write_srec([(0, a142)], header="keypad 1.4.2", bad_count=True))
    nfcfw = F.shake("pn7150-fw", 0x5A00)
    wr(os.path.join(s6, "nfc_fw.s28"), F.write_srec([(0x020000, nfcfw)], header="PN7150 FW 12.50.6"))
    wr(os.path.join(s6, "qspi_prompts.s37"), F.write_srec([(0x90000000, en)], header="prompts_en"))
    wr(os.path.join(s6, "keypad_line_pc.txt"), F.write_titxt([(0, a142[:0x1000]), (0x3E00, keypad_header("1.4.2", a142)[0])]))
    blep = F.shake("ble-radio-patch", 0x3C00)
    wr(os.path.join(s6, "ble_radio_patch_v3.bin"), blep)
    wr(os.path.join(s6, "ble_radio_patch_v3.txt"), "BLE radio patch v3 from the module vendor.\r\nLoad address: 0x08070000\r\nSize: 15360 bytes\r\n")
    o25, u25 = rel["2.5"]
    s25 = lock_app_segments(u25)
    wr(os.path.join(s6, "lock_app_2.5.s37"), F.write_srec(s25, header="lock 2.5.0", width=3, start=0x08008389))
    mixed = F.segments_fast(s25 + [(0x08070000, blep), (0x90000000, en)])
    truth["s6"] = {"keypad_app.s19": F.seg_csv([(0, a142)]), "nfc_fw.s28": F.seg_csv([(0x020000, nfcfw)]),
                   "qspi_prompts.s37": F.seg_csv([(0x90000000, en)]), "ble_radio_patch_v3.bin@0x08070000": F.seg_csv([(0x08070000, blep)]),
                   "badcount": "S5 count is n+7: warning", "mixed lock2.5 + ble patch + qspi": seg_digest(mixed),
                   "srec widths": "S1/S9 for keypad, S2/S8 for nfc_fw (0x020000), S3/S7 for QSPI and lock"}
    # ---------------- s7 delta pairs
    s7 = os.path.join(IMG, "s7")
    wr(os.path.join(s7, "device-apply.txt"), DEVICE_DOC)
    t7 = {}
    for v in ("2.2", "2.3", "2.4", "2.5", "2.5.1"):
        objs, outs = rel[v]
        segs = lock_app_segments(outs)
        h, img, pad, icrc, hcrc = lock_header(v + ".0" if v.count(".") == 1 else v, segs)
        padded_img = F.segments_fast([(0x08008000, h), (0x08008200, pad)])
        wr(os.path.join(s7, "lock-%s.hex" % v), F.write_hex(padded_img))
        stream = img + h
        t7[v] = {"image_len": len(img), "device_stream_len": len(stream), "device_stream_crc32": "0x%08X" % F.crc("CRC-32/ISO-HDLC", stream),
                 "device_stream_sha256": sha(stream), "padded_image_crc32_if_wrongly_targeted": "0x%08X" % F.crc("CRC-32/ISO-HDLC", pad + h)}
    t7["pairs"] = [["2.2", "2.3"], ["2.3", "2.4"], ["2.4", "2.5"], ["2.5", "2.5.1"], ["2.2", "2.4"]]
    t7["2.4->2.5"] = "200-byte board_early_init inserted at the start of app/main.o: all later code shifts by ~200 B"
    a_old = prompt_bank("en", PROMPTS_EN) + bytes(full[:5 * 1024 * 1024])
    a_new = bytearray(a_old)
    rec = prompt_bank("en-rerecorded", ["door_locked"]); a_new[0x40000:0x40000] = rec
    wr(os.path.join(s7, "audio", "qspi-audio-2.4.bin"), bytes(a_old))
    wr(os.path.join(s7, "audio", "qspi-audio-2.5.bin"), bytes(a_new))
    t7["audio"] = {"old_sha256": sha(bytes(a_old)), "new_sha256": sha(bytes(a_new)), "insert_at": "0x40000", "insert_len": len(rec)}
    truth["s7"] = t7
    # ---------------- s8 lld maps
    s8 = os.path.join(IMG, "s8")
    o26, u26 = rel["2.6"]
    wr(os.path.join(s8, "lock-2.6-lld.map"), F.lld_map(u26, o26, lto=False))
    wr(os.path.join(s8, "lock-2.6-lto.map"), F.lld_map(u26, o26, lto=True))
    wr(os.path.join(s8, "lock-2.6-lto.elf"), F.write_elf32(u26, 0x08008389, elf_symbols(o26, u26)))
    wr(os.path.join(s8, "modules.txt"), MODULES_TXT)
    truth["s8"] = {"2.6 by input file": module_table(o26),
                   "2.6 lto by prefix (modules.txt)": prefix_attr(o26)}
    # ---------------- s9 variants
    s9 = os.path.join(IMG, "s9")
    t9 = {}
    for variant, ver, hw, fi_ in [("lock rev B", "2.5.1", "B", False), ("lock rev C", "2.5.1", "C", False),
                                  ("lock rev C fi", "2.5.1", "C", True)]:
        objs, outs = rel["2.5.1"]
        d = os.path.join(s9, variant)
        wr(os.path.join(d, "lock.elf"), F.write_elf32(outs, 0x08008389, elf_symbols(objs, outs)))
        wr(os.path.join(d, "lock_bootloader.hex"), F.write_hex([(0x08000000, bl)], start=("05", 0x08000189)))
        wr(os.path.join(d, "prompts.bin"), fi if fi_ else en)
        wr(os.path.join(d, "prompts_chimes.bin"), ch)
        segs = lock_app_segments(outs)
        h, img, pad, icrc, hcrc = lock_header(ver, segs, hw, fi=fi_)
        allseg = F.segments_fast([(0x08000000, bl), (0x08008000, h), (0x08008200, pad), (0x90000000, fi if fi_ else en), (0x900C0000, ch)])
        t9[variant] = {"header_hex_first32": h[:32].hex(), "digest_padded_2k": seg_digest(allseg)}
    kd = os.path.join(s9, "keypad")
    wr(os.path.join(kd, "keypad_boot.hex"), F.write_hex([(0x7000, BOOT)]))
    wr(os.path.join(kd, "keypad_app_v1.4.2.hex"), F.write_hex([(0, a142)]))
    h, plen, acrc, hcrc = keypad_header("1.4.2", a142)
    t9["keypad"] = {"digest": seg_digest(F.segments_fast([(0, a142 + b"\xff" * (plen - len(a142))), (0x3E00, h), (0x7000, BOOT)]))}
    wr(os.path.join(s9, "build_all.bat"), BUILD_BAT.replace("\n", "\r\n"))
    t9["note"] = "digests assume fill 0xFF to the 2 KB page (lock) / 128 B page (keypad), the flags in build_all.bat"
    truth["s9"] = t9
    # ---------------- s10
    wr(os.path.join(IMG, "s10", "issues.txt"), ISSUES_TXT)
    truth["s10"] = {"big_pair": "generate with gen_fwpack.py --big8mb DIR (2 x 8 MiB, deterministic)"}
    os.makedirs(TRU, exist_ok=True)
    for k, v in truth.items():
        wr(os.path.join(TRU, k, "truth.json"), json.dumps(v, indent=1, sort_keys=True) + "\n")
    # enrichment 2026-12-07: new files only (see enrich_fwpack.py)
    import enrich_fwpack
    enrich_fwpack.enrich(sys.modules[__name__], dict(locals()))
    print("ok")

def prefix_attr(objs):
    pref = []
    for line in MODULES_TXT.splitlines():
        line = line.split("#")[0].strip()
        if line:
            p, m = line.split()
            pref.append((p, m))
    t = {}
    for o in objs:
        for s in o.secs:
            if s.kind not in ("text", "rodata", "data", "isr", "exidx"):
                continue
            if o.archive and "mbed" not in o.archive or o.path.startswith("startup/") or s.kind == "exidx":
                mod = "toolchain" if s.kind == "exidx" else o.module   # non-LTO inputs keep file attribution
            else:
                name = s.syms[0][0] if s.syms else s.name
                mod = next((m for p, m in pref if name.startswith(p)), "unattributed")
            t[mod] = t.get(mod, 0) + s.size
    return t

KEYPAD_DOC = """KPYD keypad bootloader - application header (rev 3, 2024-05)
============================================================

The bootloader lives at 0x7000-0x7FFF (4 KB, BOOTSZ=2048 words).
The application slot is 0x0000-0x3DFF. The header page starts at 0x3E00
(one 128-byte flash page). Everything after the header in that page is 0xFF.

Offset  Size  Field
0x00    2     magic        0xA55A (little-endian: 5A A5)
0x02    3     version      major<<16 | minor<<8 | patch, little-endian 24-bit (1.4.2 -> 02 04 01)
0x05    1     flags        bit0 = release candidate build, other bits 0
0x06    4     app_len      length of the app in bytes, rounded UP to a whole 128-byte page
0x0A    4     app_crc      CRC-32 (the zlib/Ethernet one: poly 0x04C11DB7 reflected, init 0xFFFFFFFF,
                           xorout 0xFFFFFFFF) over 0x0000 .. app_len-1. Bytes between the end of the
                           app and app_len are 0xFF and ARE included.
0x0E    2     hdr_crc      CRC-16 CCITT (poly 0x1021, init 0xFFFF, not reflected, no xorout)
                           over header bytes 0x00..0x0D. Its own field is not included.

All multi-byte fields little-endian.
The bootloader refuses to jump if magic, app_crc or hdr_crc do not match and prints the values
on the UART (115200 8N1).
"""

LOCK_DOC = """Lock (STM32L476) application header - layout v2
===============================================

Flash map:  0x08000000-0x08007FFF  bootloader (32 KB, separate hex)
            0x08008000-0x080081FF  application header (512 bytes)
            0x08008200-0x0807FFFF  application image (vector table first, VTOR = 0x08008200)
QSPI:       0x90000000-0x90FFFFFF  audio prompts (external W25Q128), NOT covered by the header CRC

Offset  Size  Field
0x00    4     magic         0x4B434F4C ("LOCK" in memory)
0x04    2     hdr_version   2
0x06    2     flags         bit0 = release candidate, bit1 = Finnish audio set
0x08    4     fw_version    major<<16 | minor<<8 | patch
0x0C    1     hw_rev        ASCII 'B' or 'C'
0x0D    3     reserved      0xFF
0x10    4     image_start   0x08008200
0x14    4     image_len     bytes from image_start to the last byte of the image (incl. .data init values), NOT padded
0x18    4     image_crc     CRC-32/MPEG-2 (STM32 CRC unit default: poly 0x04C11DB7, init 0xFFFFFFFF, no reflection,
                            no xorout) over image_start .. image_start+image_len, then 0xFF up to the next
                            2 KB flash page boundary (erased flash reads 0xFF, the bootloader CRCs whole pages)
0x1C    4     hdr_crc       CRC-32 (zlib) over header bytes 0x00..0x1B
0x20..0x1FF   0xFF

Gaps inside the image (alignment) are 0xFF in the merged hex for the line.
"""

REGIONS_CFG = """# lock regions - Mira 2026-02
# name        start        end (inclusive)   fill
bootloader    0x08000000   0x08007FFF        none
header        0x08008000   0x080081FF        0xFF
app           0x08008200   0x0807FFFF        0xFF
qspi          0x90000000   0x90FFFFFF        none

# audio blobs: file, offset from start of qspi
blob  prompts_en.bin       0x000000
blob  prompts_chimes.bin   0x0C0000
"""

REGIONS_FI_CFG = """# lock regions, Finnish audio (rev C fi) - copied from regions.cfg
bootloader    0x08000000   0x08007FFF        none
header        0x08008000   0x080081FF        0xFF
app           0x08008200   0x0807FFFF        0xFF
qspi          0x90000000   0x90FFFFFF        none

blob  prompts_chimes.bin   0x0C0000
blob  prompts_fi.bin       0x0B0000
"""

BUDGETS = """# flash budgets for CI  (K = 1024 bytes)
# module/region    limit
mbedcrypto         40K
ble                64K
app                60K
drivers            20K
region app         448K
region qspi        75%
"""

MODULES_TXT = """# symbol prefixes per module for the LTO build (Mira)
# prefix            module
mbedtls_            mbedcrypto
_ZN3ble             bluetooth
HAL_                Drivers
main                app
lock_fsm_           app
audio_              app
settings_           app
power_              app
ota_                app
keypad_link_        app
log_                app
pn7150_             drivers
nci_                drivers
drv8833_            drivers
motor_ctl_          drivers
qspi_               drivers
w25q_               drivers
"""

DEVICE_DOC = """Lock OTA delta apply - device side (bootloader team, v1.2)
=========================================================

The device keeps the running image in slot A (0x08008000..) and writes the new image into
slot B, which is erased (all 0xFF) before the update starts. Slot A is NOT modified.

RAM available for the patch engine: one 4096-byte working buffer. Output is written to slot B
strictly sequentially, in 2048-byte pages. The engine may READ slot A at any offset at any time.

Output order: first the new application image (image_start .. image_start+image_len, exactly
image_len bytes, no padding), then the 512-byte header LAST (so a power cut leaves no valid header).
The bootloader then checks image_crc over whole 2 KB pages (erased bytes after the image read 0xFF).

Patch file layout (all little-endian):
  0x00  4  magic "FWDP"
  0x04  2  format version = 1
  0x06  2  reserved 0
  0x08  4  base_len      length of slot A image the patch was made against (image_len + 512)
  0x0C  4  base_crc      CRC-32 (zlib) of slot A in the same order: image bytes then header
  0x10  4  target_len    image_len(new) + 512
  0x14  4  target_crc    CRC-32 (zlib) of the output stream
  0x18  ...ops
Ops:
  0x01 COPY  u32 src_offset  u16 len   -> copy len bytes from slot-A stream at src_offset
  0x02 ADD   u16 len  len bytes        -> literal bytes
  0x03 DIFF  u32 src_offset  u16 len  len bytes -> out[i] = (slotA[src_offset+i] + d[i]) mod 256
  0x00 END
  len <= 4096 for every op (the working buffer).
  The device refuses a patch if base_crc does not match slot A, and discards slot B if the output
  CRC does not match target_crc.
"""

BUILD_BAT = """@echo off
rem line PC build - Rasmus 2026-05
set FW=C:\\line\\images
fwpack merge "%FW%\\lock rev B\\lock_bootloader.hex" "%FW%\\lock rev B\\lock.elf" --region-file "%FW%\\regions.cfg" --fill 0xFF --header lock-v2 --hw-rev B --version 2.5.1 -o out\\lock_revB.hex
fwpack merge "%FW%\\lock rev C\\lock_bootloader.hex" "%FW%\\lock rev C\\lock.elf" --region-file "%FW%\\regions.cfg" --fill 0xFF --header lock-v2 --hw-rev C --version 2.5.1 -o out\\lock_revC.hex
fwpack merge "%FW%\\lock rev C fi\\lock_bootloader.hex" "%FW%\\lock rev C fi\\lock.elf" --region-file "%FW%\\regions-fi.cfg" --fill 0xFF --fill-gaps-all --header lock-v2 --hw-rev C --flags fi --version 2.5.1 -o out\\lock_revC_fi.hex
fwpack merge "%FW%\\keypad\\keypad_boot.hex" "%FW%\\keypad\\keypad_app_v1.4.2.hex" --fill 0xFF --header kpyd --legacy-crc --version 1.4.2 -o out\\keypad.hex
"""

ISSUES_TXT = """Collected since the 2.5.1 rollout (Mira's notes)
- CI: delta for the new 8 MB QSPI audio set takes 70+ s, sometimes times out
- 3 locks in the field (rev B) refused the 2.5.1 patch: "base crc mismatch". They were flashed on the line
  with an old fwpack that wrote the header CRC before .data was appended? check
- Rasmus: build_all.bat works, but the rev C fi output differs from what I built at my desk (same inputs)
- line PC: "fwpack build lock-revC.toml" -> file not found when started from another folder
- the trend CSV shows 2.6 crypto as 0 bytes again on one CI runner (the one with the old modules.txt)
"""

if __name__ == "__main__":
    main()
