"""flipboot asset generator: release images, hostile corpora, simulator scripts, returned units' boot-log dumps, the fleet
list and rollout files, and every truth file. Seeded and stdlib only: `python3 -I gen/flipgen.py` from the assets folder
(or with --out DIR). Signs with keys derived from fixed seeds (pure-Python Ed25519, RFC 8032); private keys are never
written. Hand-written docs and notes (samples/docs, samples/notes, samples/vendor) are not touched."""
import os
import random
import shutil
import struct
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fbmodel as M  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if "--out" in sys.argv:
    ROOT = sys.argv[sys.argv.index("--out") + 1]
S, C, T = (os.path.join(ROOT, d) for d in ("samples", "check_inputs", "truth"))

KEYS = {name: M.keypair(f"flipboot demo seed {name}".encode().ljust(32, b".")[:32])
        for name in ("fleet-2025", "fleet-2026", "stranger")}
PUB = {1: KEYS["fleet-2025"][1], 2: KEYS["fleet-2026"][1]}
EPOCH = int(datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp())


def w(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb" if isinstance(data, bytes) else "w") as f:
        f.write(data)


def payload(seed, size):
    r = random.Random(seed)
    b = bytearray(r.randbytes(size))
    struct.pack_into("<II", b, 0, 0x20010000, 0x08020101)   # stack top and reset vector, like a real app image
    b[64:96] = f"CX8 irrigation app seed {seed}".encode().ljust(32, b"\0")[:32]
    return bytes(b)


def v1(ver, counter, size, board="B2", key="fleet-2025", seed=None, t=0):
    return M.build_v1(payload(seed or f"app-{ver}", size), tuple(int(x) for x in ver.split(".")), counter, board,
                      EPOCH + t, KEYS, key)


def v2(ver, counter, size, boards=("B2", "C3"), key="fleet-2026", key_id=2, tlvs=None, seed=None, t=0, hs=None):
    tl = tlvs if tlvs is not None else [(0x0001, f"cx8-app {ver}".encode()), (0x8002, bytes([1, 1]))]
    return M.build_v2(payload(seed or f"app-{ver}", size), tuple(int(x) for x in ver.split(".")), counter, list(boards),
                      EPOCH + t, KEYS, key, key_id, tl, hs)


def resign_v1(h, key="fleet-2025"):
    h = bytearray(h)
    sk, pk = KEYS[key]
    h[128:192] = M.sign(sk, pk, bytes(h[:128]))
    return bytes(h)


def resign_v2(h, key="fleet-2026"):
    h = bytearray(h)
    hs = struct.unpack_from("<H", h, 6)[0]
    sk, pk = KEYS[key]
    h[hs - 64:hs] = M.sign(sk, pk, bytes(h[:hs - 64]))
    return bytes(h)


# ---------------------------------------------------------------------------------------------------------- releases
REL = {
    "1.4.2": v1("1.4.2", 1, 47104, t=-200 * 86400),
    "1.5.0": v1("1.5.0", 1, 49920, t=-120 * 86400),
    "1.5.1": v1("1.5.1", 2, 50432, t=-60 * 86400),
    "1.6.0": v1("1.6.0", 3, 52736, t=-10 * 86400),
    "1.6.1": v1("1.6.1", 3, 53248, t=20 * 86400),
}
REL2 = {
    "2.0.0": v2("2.0.0", 4, 58368, t=150 * 86400),
    "2.0.1": v2("2.0.1", 4, 58880, t=170 * 86400),
}
C1IMG = v1("1.4.2", 1, 47104, board="C1", seed="app-1.4.2-c1")


def flip(b, off):
    b = bytearray(b)
    b[off] ^= 0x01
    return bytes(b)


def setf(b, fmt, off, *vals):
    b = bytearray(b)
    struct.pack_into(fmt, b, off, *vals)
    return bytes(b)


# ---------------------------------------------------------------------------------------------------------- sim folder
SIM = os.path.join(C, "sim")
IMGS = {
    "v142.fbi": REL["1.4.2"], "v150.fbi": REL["1.5.0"], "v151.fbi": REL["1.5.1"], "v160.fbi": REL["1.6.0"],
    "v161.fbi": REL["1.6.1"], "v200.fbi": REL2["2.0.0"], "v201.fbi": REL2["2.0.1"], "v142-c1.fbi": C1IMG,
    "v150-badhash.fbi": flip(REL["1.5.0"], 256 + 30000),
    "v150-trunc.fbi": REL["1.5.0"][:40000],
    "v150-junk.fbi": REL["1.5.0"] + b"\0" * 512,
    "v150-magic.fbi": setf(REL["1.5.0"], "<4s", 0, b"FBIX"),
    "v150-c3only.fbi": v1("1.5.0", 1, 49920, board="C3", seed="app-1.5.0"),
    "v150-c1.fbi": v1("1.5.0", 1, 49920, board="C1", seed="app-1.5.0"),
}
SCHED = {
    "souss.sched": "# Ferme Ait Melloul, Chtouka: night drip and dawn fertigation, canal turn Wed and Sat evening\n"
                   "offset +01:00\nwindow nuit daily 02:30 90\nwindow aube daily 05:45 60\nwindow tour wed,sat 21:00 300\n",
    "gharb.sched": "# Gharb citrus, Sidi Slimane: one long night window\noffset +01:00\nwindow nuit daily 23:00 240\n",
    "souss-ramadan-2026.sched": "# Ferme Ait Melloul with the 2026 legal-time changes\noffset +01:00\n"
                                "change 2026-02-15T02:00Z +00:00\nchange 2026-03-22T02:00Z +01:00\n"
                                "window nuit daily 02:30 90\nwindow aube daily 05:45 60\nwindow tour wed,sat 21:00 300\n",
}


def instants(start, end, step_min):
    t = M.parse_utc(start)
    e = M.parse_utc(end)
    out = []
    while t < e:
        out.append(t.strftime("%Y-%m-%dT%H:%MZ"))
        t += timedelta(minutes=step_min)
    return out


def window_script(sched, times):
    return f"provision images/v142.fbi\nschedule schedules/{sched}\n" + "".join(f"time {t}\nwindow\n" for t in times)


SCRIPTS = {
    # s1: the policy
    "s1_update.txt": "provision images/v142.fbi\ntime 2026-01-12T09:00Z\nstatus\ninstall images/v150.fbi\nstatus\n"
                     "reboot\nstatus\nconfirm\nstatus\ninstall images/v151.fbi\nreboot\nconfirm\nstatus\n",
    "s1_rollback.txt": "provision images/v142.fbi\ntime 2026-01-12T09:00Z\ninstall images/v150.fbi\nreboot\ncrash\n"
                       "crash\nstatus\ncrash\nstatus\ninstall images/v151.fbi\nreboot\nconfirm\nstatus\n",
    "s1_busy.txt": "provision images/v142.fbi\ntime 2026-01-12T09:00Z\ninstall images/v150.fbi\nreboot\n"
                   "install images/v151.fbi\nstatus\nconfirm\ninstall images/v151.fbi\nstatus\nreboot\nstatus\n",
    "s1_refuse.txt": "provision images/v142.fbi\ntime 2026-01-12T09:00Z\ninstall images/v150-badhash.fbi\n"
                     "install images/v150-trunc.fbi\ninstall images/v150-c1.fbi\ninstall images/v150-junk.fbi\n"
                     "install images/v150-magic.fbi\nstatus\ninstall images/v150.fbi\nreboot\nconfirm\nstatus\n",
    "s1_replace_pending.txt": "provision images/v142.fbi\ntime 2026-01-12T09:00Z\ninstall images/v150.fbi\n"
                              "install images/v151.fbi\nstatus\nreboot\nstatus\nreboot\nreboot\nreboot\nstatus\n",
    "s1_ping_pong.txt": "provision images/v142.fbi\ntime 2026-01-12T09:00Z\ninstall images/v150.fbi\nreboot\nconfirm\n"
                        "install images/v151.fbi\nreboot\ncrash\ncrash\ncrash\nstatus\ninstall images/v160.fbi\nreboot\n"
                        "confirm\nstatus\ninstall images/v161.fbi\nreboot\nconfirm\nreboot\nstatus\n",
    # s2: windows and valves
    "s2_windows.txt": window_script("souss.sched", instants("2026-01-14T18:00Z", "2026-01-18T00:00Z", 20)),
    "s2_windows_gharb.txt": window_script("gharb.sched", instants("2026-01-12T20:00Z", "2026-01-13T05:00Z", 10)),
    "s2_defer.txt": "provision images/v142.fbi\nschedule schedules/souss.sched\ntime 2026-01-14T01:20Z\n"
                    "install images/v150.fbi\nreboot\nstatus\ntime 2026-01-14T02:59Z\nreboot\nstatus\n"
                    "time 2026-01-14T03:05Z\nreboot\nstatus\nconfirm\ntime 2026-01-14T19:50Z\ninstall images/v151.fbi\n"
                    "reboot\nstatus\ntime 2026-01-15T01:10Z\nreboot\nstatus\n",
    "s2_sms.txt": "provision images/v142.fbi\ntime 2026-01-12T09:00Z\nsms +212612000417\ninstall images/v150.fbi\n"
                  "reboot\ncrash\ncrash\ncrash\nstatus\n",
    # s4: the boot log
    "s4_log.txt": "provision images/v142.fbi\nschedule schedules/souss.sched\ntime 2026-01-14T09:00Z\nreboot\n"
                  "install images/v150-badhash.fbi\ninstall images/v150.fbi\ntime 2026-01-15T01:25Z\nreboot\n"
                  "time 2026-01-15T05:00Z\nreboot\ninstall images/v151.fbi\ntime 2026-01-15T05:10Z\ncrash\n"
                  "crash\nconfirm\nconfirm\ntime 2026-01-16T10:00Z\ninstall images/v160.fbi\nreboot\ncrash\ncrash\n"
                  "crash\nstatus\n",
    "s4_wrap.txt": "provision images/v142.fbi\ntime 2026-01-20T05:00Z\n" + "reboot\n" * 1100 + "status\n",
    # s5: signatures and the counter
    "s5_hostile_install.txt": "provision images/v160.fbi\ntime 2026-02-02T10:00Z\ninstall images/v161.fbi\n"
                              + "".join(f"install hostile/{n}\n" for n in ("04_magic_fbix.fbi", "11_size_ffffffff.fbi",
                                        "18_hwid_c1.fbi", "20_sig_bitflip.fbi", "21_version_edited.fbi",
                                        "26_sig_r_not_on_curve.fbi", "27_payload_bitflip.fbi", "29_counter_2.fbi"))
                              + "status\nreboot\nconfirm\nstatus\n",
    "s5_counter.txt": "provision images/v142.fbi\ntime 2026-02-02T10:00Z\ninstall images/v151.fbi\nreboot\nconfirm\n"
                      "install images/v150.fbi\ninstall images/v160.fbi\nreboot\ncrash\ncrash\ncrash\nstatus\n"
                      "install images/v150.fbi\ninstall images/v151.fbi\nstatus\n",
    # s7: header v2 next to v1
    "s7_v1_to_v2.txt": "provision images/v142.fbi\ntime 2026-06-01T10:00Z\ninstall images/v150.fbi\nreboot\nconfirm\n"
                       "install images/v151.fbi\nreboot\nconfirm\ninstall images/v160.fbi\nreboot\nconfirm\n"
                       "install images/v161.fbi\nreboot\nconfirm\nstatus\ninstall images/v200.fbi\nreboot\nconfirm\n"
                       "status\ninstall images/v201.fbi\nreboot\ncrash\ncrash\ncrash\nstatus\ninstall images/v161.fbi\n"
                       "status\n",
    "s7_c3_unit.txt": "provision images/v200.fbi board=C3\ntime 2026-06-01T10:00Z\ninstall images/v161.fbi\n"
                      "install images/v150-c3only.fbi\ninstall images/v201.fbi\nreboot\nconfirm\nstatus\n",
    "s7_v1_unit_v2_corpus.txt": "provision images/v160.fbi\ntime 2026-06-01T10:00Z\ninstall images/v161.fbi\n"
                                + "".join(f"install hostile2/{n}\n" for n in ("07_key_id_9.fbi", "11_tlv_overrun.fbi",
                                          "12_tlv_unknown_critical.fbi", "14_min_loader_1_2.fbi"))
                                + "reboot\nconfirm\nstatus\ninstall hostile2/13_tlv_unknown_optional.fbi\nreboot\n"
                                  "confirm\nstatus\n",
    # s9: legal time
    "s9_windows_feb.txt": window_script("souss-ramadan-2026.sched", instants("2026-02-14T18:00Z", "2026-02-15T08:00Z", 5)),
    "s9_windows_mar.txt": window_script("souss-ramadan-2026.sched", instants("2026-03-21T18:00Z", "2026-03-22T08:00Z", 5)),
    "s9_windows_mid.txt": window_script("souss-ramadan-2026.sched", instants("2026-02-18T19:00Z", "2026-02-19T07:00Z", 10)),
    "s9_swap.txt": "provision images/v142.fbi\nschedule schedules/souss-ramadan-2026.sched\ntime 2026-03-01T01:00Z\n"
                   "install images/v150.fbi\ntime 2026-03-01T03:30Z\nreboot\nstatus\ntime 2026-03-01T04:30Z\nreboot\n"
                   "status\nconfirm\ntime 2026-02-15T01:00Z\ninstall images/v151.fbi\ntime 2026-02-15T01:20Z\nreboot\n"
                   "status\ntime 2026-02-15T03:20Z\nreboot\nstatus\nconfirm\ntime 2026-03-22T01:30Z\n"
                   "install images/v160.fbi\ntime 2026-03-22T01:40Z\nreboot\nstatus\nconfirm\ntime 2026-03-22T02:10Z\n"
                   "install images/v161.fbi\ntime 2026-03-22T03:20Z\nreboot\nstatus\ntime 2026-03-22T03:40Z\nreboot\n"
                   "status\n",
}
# H4: power-cut sweeps (setup on a fresh flash, then the cut run at every write step, then the after run)
CUTS = {
    "s3_update": ("provision images/v142.fbi\ntime 2026-01-21T09:00Z\n",
                  "time 2026-01-21T09:05Z\ninstall images/v150.fbi\nreboot\nconfirm\nstatus\n",
                  "time 2026-01-21T09:30Z\nreboot\nstatus\ninstall images/v150.fbi\nreboot\nconfirm\nstatus\n"),
    "s3_rollback": ("provision images/v142.fbi\ntime 2026-01-21T09:00Z\ninstall images/v151.fbi\n",
                    "time 2026-01-21T09:05Z\nreboot\ncrash\ncrash\ncrash\nstatus\n",
                    "time 2026-01-21T09:30Z\ncrash\nstatus\ncrash\ncrash\ncrash\nstatus\n"),
}
FINAL_TAIL = {"s3_update": "version=1.5.0 state=confirmed pending=-", "s3_rollback": "version=1.4.2 state=confirmed pending=-"}
CUT_FIRST = {
    "s3_update": r"\A(?:(?:slot=A version=1\.4\.2 state=confirmed pending=-|slot=B version=1\.5\.0 state=(?:trial|confirmed) pending=-)\n?)+\Z",
    "s3_rollback": r"\A(?:(?:slot=A version=1\.4\.2 state=confirmed pending=-|slot=B version=1\.5\.1 state=trial pending=-)\n?)+\Z",
}


# ---------------------------------------------------------------------------------------------------------- hostile corpora
def hostile_v1():
    base = v1("1.6.1", 3, 53248, seed="app-1.6.1", t=20 * 86400)
    h, p = base[:256], base[256:]
    hs = 256
    sk, pk = KEYS["fleet-2025"]
    good_sig = h[128:192]
    s_val = int.from_bytes(good_sig[32:], "little")
    c = {}
    c["01_empty.fbi"] = (b"", "E_TRUNC")
    c["02_header_100_bytes.fbi"] = (base[:100], "E_TRUNC")
    c["03_header_only.fbi"] = (h, "E_TRUNC")
    c["04_magic_fbix.fbi"] = (setf(base, "<4s", 0, b"FBIX"), "E_MAGIC")
    c["05_magic_lowercase.fbi"] = (setf(base, "<4s", 0, b"fbim"), "E_MAGIC")
    c["06_header_version_0.fbi"] = (setf(base, "<H", 4, 0), "E_VERSION")
    c["07_header_version_3.fbi"] = (setf(base, "<H", 4, 3), "E_VERSION")
    c["08_header_version_ffff.fbi"] = (setf(base, "<H", 4, 0xFFFF), "E_VERSION")
    c["09_header_size_128.fbi"] = (setf(base, "<H", 6, 128), "E_HDR_SIZE")
    c["10_header_size_0.fbi"] = (setf(base, "<H", 6, 0), "E_HDR_SIZE")
    c["11_size_ffffffff.fbi"] = (setf(base, "<I", 8, 0xFFFFFFFF), "E_TOO_BIG")
    c["12_size_wraps_to_0.fbi"] = (setf(base, "<I", 8, 0x100000000 - hs), "E_TOO_BIG")
    big = M.SLOT_BYTES - hs
    c["13_one_byte_too_big.fbi"] = (M.build_v1(payload("big", big + 1), (1, 6, 1), 3, "B2", EPOCH, KEYS), "E_TOO_BIG")
    c["14_exactly_full_slot.fbi"] = (M.build_v1(payload("big", big), (1, 6, 1), 3, "B2", EPOCH, KEYS), "OK")
    c["15_one_trailing_byte.fbi"] = (base + b"\0", "E_SIZE")
    c["16_trailing_4k.fbi"] = (base + b"\xff" * 4096, "E_SIZE")
    c["17_size_field_short.fbi"] = (resign_v1(setf(h, "<I", 8, len(p) - 16)) + p, "E_SIZE")
    c["18_hwid_c1.fbi"] = (v1("1.6.1", 3, 53248, board="C1", seed="app-1.6.1"), "E_HWID")
    c["19_hwid_zero.fbi"] = (resign_v1(setf(h, "<I", 20, 0)) + p, "E_HWID")
    c["20_sig_bitflip.fbi"] = (flip(base, 128 + 40), "E_SIG")
    c["21_version_edited.fbi"] = (setf(base, "<BBH", 12, 9, 9, 9), "E_SIG")
    c["22_counter_edited.fbi"] = (setf(base, "<I", 16, 200), "E_SIG")
    c["23_sig_all_zero.fbi"] = (base[:128] + b"\0" * 64 + base[192:], "E_SIG")
    c["24_signed_by_stranger.fbi"] = (resign_v1(h, "stranger") + p, "E_SIG")
    c["25_sig_s_plus_l.fbi"] = (base[:160] + (s_val + M.L).to_bytes(32, "little") + base[192:], "E_SIG")
    c["26_sig_r_not_on_curve.fbi"] = (base[:128] + bytes([2]) + b"\0" * 31 + base[160:], "E_SIG")
    c["27_payload_bitflip.fbi"] = (flip(base, 256 + 12345), "E_HASH")
    c["28_payload_swapped.fbi"] = (h + payload("other", len(p)), "E_HASH")
    c["29_counter_2.fbi"] = (v1("1.6.1", 2, 53248, seed="app-1.6.1"), "E_ROLLBACK")
    c["30_counter_3.fbi"] = (base, "OK")
    c["31_counter_9.fbi"] = (v1("1.6.1", 9, 53248, seed="app-1.6.1"), "OK")
    c["32_hwid_c1_and_bad_sig.fbi"] = (flip(c["18_hwid_c1.fbi"][0], 150), "E_HWID")
    c["33_magic_and_truncated.fbi"] = (setf(base, "<4s", 0, b"FBIX")[:5000], "E_MAGIC")
    c["34_too_big_and_bad_sig.fbi"] = (flip(setf(base, "<I", 8, 0xFFFFFFFF), 150), "E_TOO_BIG")
    c["35_counter_2_and_payload_flip.fbi"] = (flip(c["29_counter_2.fbi"][0], 300), "E_HASH")
    c["36_counter_2_and_bad_sig.fbi"] = (flip(c["29_counter_2.fbi"][0], 150), "E_SIG")
    for n, (b, code) in c.items():
        got, _ = M.verify(b, "B2", 3, PUB, (1, 0), False, True)
        got7, _ = M.verify(b, "B2", 3, PUB, (1, 1), True, True)
        assert got == code == got7, (n, got, got7, code)
    return c


def hostile_v2():
    base = v2("2.0.1", 4, 58880, seed="app-2.0.1", t=170 * 86400)
    hs = struct.unpack_from("<H", base, 6)[0]
    h, p = base[:hs], base[hs:]
    ver = (2, 0, 1)

    def mk(**kw):
        a = dict(ver="2.0.1", counter=4, size=58880, seed="app-2.0.1", t=170 * 86400)
        a.update(kw)
        return v2(a.pop("ver"), a.pop("counter"), a.pop("size"), **a)

    note = (0x0001, b"cx8-app 2.0.1")
    c = {}
    c["01_valid_b2_c3.fbi"] = (base, "OK")
    c["02_valid_signed_key_1.fbi"] = (mk(key="fleet-2025", key_id=1), "OK")
    c["03_header_size_1040.fbi"] = (mk(hs=1040), "E_HDR_SIZE")
    c["04_header_size_264.fbi"] = (mk(hs=264), "E_HDR_SIZE")
    c["05_header_size_240.fbi"] = (setf(base, "<H", 6, 240), "E_HDR_SIZE")
    c["06_header_size_1024_long_note.fbi"] = (mk(tlvs=[(0x0001, b"x" * 800), (0x8002, bytes([1, 1]))], hs=1024), "OK")
    c["07_key_id_9.fbi"] = (mk(key_id=9), "E_KEY")
    c["08_key_id_2_signed_with_1.fbi"] = (mk(key="fleet-2025", key_id=2), "E_SIG")
    c["09_board_c3_only.fbi"] = (mk(boards=("C3",)), "E_HWID")
    c["10_board_count_0.fbi"] = (mk(boards=()), "E_HWID")
    tl = bytearray(h)
    struct.pack_into("<HH", tl, 128, 0x0001, 2000)
    c["11_tlv_overrun.fbi"] = (resign_v2(bytes(tl)) + p, "E_TLV")
    c["12_tlv_unknown_critical.fbi"] = (mk(tlvs=[note, (0x8009, b"\1\2\3\4"), (0x8002, bytes([1, 1]))]), "E_TLV")
    c["13_tlv_unknown_optional.fbi"] = (mk(tlvs=[note, (0x0042, b"\1\2\3\4"), (0x8002, bytes([1, 1]))]), "OK")
    c["14_min_loader_1_2.fbi"] = (mk(tlvs=[note, (0x8002, bytes([1, 2]))]), "E_LOADER")
    c["15_min_loader_1_1.fbi"] = (mk(tlvs=[(0x8002, bytes([1, 1]))]), "OK")
    c["16_min_loader_len_3.fbi"] = (mk(tlvs=[(0x8002, bytes([1, 1, 0]))]), "E_TLV")
    c["17_truncated_in_header.fbi"] = (mk(hs=512)[:300], "E_TRUNC")
    c["18_sig_bitflip.fbi"] = (flip(base, hs - 30), "E_SIG")
    c["19_tlv_edited_after_signing.fbi"] = (flip(base, 128 + 6), "E_SIG")
    c["20_payload_bitflip.fbi"] = (flip(base, hs + 4000), "E_HASH")
    c["21_counter_2.fbi"] = (mk(counter=2), "E_ROLLBACK")
    junk = bytearray(mk(tlvs=[note]))
    hs2 = struct.unpack_from("<H", junk, 6)[0]
    junk[128 + 4 + len(note[1]) + 4:hs2 - 64] = bytes((i * 37 + 11) % 256 for i in range(hs2 - 64 - (128 + 8 + len(note[1]))))
    c["22_bytes_after_end_marker.fbi"] = (resign_v2(bytes(junk[:hs2])) + junk[hs2:], "OK")
    c["23_unknown_critical_and_payload_flip.fbi"] = (flip(c["12_tlv_unknown_critical.fbi"][0], 2000), "E_HASH")
    c["24_v1_image_still_fine.fbi"] = (REL["1.6.1"], "OK")
    for n, (b, code) in c.items():
        got, _ = M.verify(b, "B2", 3, PUB, (1, 1), True, True)
        assert got == code, (n, got, code)
    return c


# ---------------------------------------------------------------------------------------------------------- run the model
class LoggedUnit(M.Unit):
    """Unit whose events are timestamped into a Ring as they happen."""

    def __init__(self, stage):
        super().__init__(stage, PUB)
        self.ring = M.Ring()
        self._n = 0

    def _flush(self):
        for e, slot, ver, arg in self.events[self._n:]:
            self.ring.append(self.now, e, slot, ver, arg)
        self._n = len(self.events)

    def provision(self, blob, board="B2"):
        super().provision(blob, board)
        self.ring = M.Ring()
        self._n = 0

    def install(self, blob):
        r = super().install(blob)
        self._flush()
        return r

    def boot(self):
        super().boot()
        self._flush()

    def confirm(self):
        super().confirm()
        self._flush()


def sim_truth(name, stage=9):
    u = LoggedUnit(stage)
    out = u.run(SCRIPTS[name], SIM)
    rows, torn = M.decode(bytes(u.ring.buf))
    return out, rows, torn, u


# ---------------------------------------------------------------------------------------------------------- returned units
def returned_units():
    r = random.Random(30)
    units = {}
    notes = []
    rel = [REL[v] for v in ("1.4.2", "1.5.0", "1.5.1", "1.6.0")]
    for i, uid in enumerate(["CX8-0217", "CX8-0412", "CX8-0588", "CX8-0731", "CX8-0904", "CX8-1066", "CX8-1180",
                             "CX8-1342", "CX8-1519", "CX8-1777"]):
        u = LoggedUnit(5)
        u.provision(rel[0])
        day = datetime(2025, 3, 1, tzinfo=timezone.utc) + timedelta(days=r.randint(0, 60))
        days = r.randint(500, 900) if i % 3 else r.randint(1100, 1400)
        nxt = 1
        fail_rate = 0.02 + 0.05 * (i % 4 == 1)
        for d in range(days):
            t = day + timedelta(days=d, hours=5, minutes=r.randint(30, 59))
            u.now = int(t.timestamp())
            u.boot()
            if u.state == "trial" and r.random() < (0.35 if i % 4 == 1 else 0.06):
                for _ in range(r.randint(1, 4)):
                    u.now += r.randint(30, 400)
                    u.boot()
            if u.state == "trial" and r.random() < 0.85:
                u.now += 120
                u.confirm()
            if r.random() < fail_rate:   # brown-out reboots on a cloudy afternoon
                for _ in range(r.randint(2, 6)):
                    u.now += r.randint(60, 1800)
                    u.boot()
            if u.state == "confirmed" and nxt < len(rel) and r.random() < 0.01:
                u.now += 3600 * 6
                u.install(rel[nxt])
                nxt += 1
            if r.random() < 0.004:
                u.now += 3600
                u.install(C1IMG)
            if r.random() < 0.003 and u.ring.pos % M.PER_SECTOR:
                # power lost half-way through programming a record: the record is torn, its seq is used again
                e = ("BOOT", u.active, u._ver(u.active), 0)
                seq = u.ring.seq
                u.ring.append(u.now + 7, *e, torn=True)
                u.ring.seq = seq
        if i in (3, 6):
            # the unit died while erasing the sector the next record was going to
            while u.ring.pos % M.PER_SECTOR:
                u.now += 86400
                u.boot()
            u.ring.torn_erase()
        elif i in (4,):
            u.ring.append(u.now + 60, "BOOT", u.active, u._ver(u.active), 0, torn=True)
        units[uid] = bytes(u.ring.buf)
    return units


# ---------------------------------------------------------------------------------------------------------- fleet
REGIONS = [("Souss-Massa", ["Chtouka Ait Baha", "Taroudant", "Inezgane"], 0.38), ("Gharb", ["Sidi Slimane", "Kenitra",
           "Sidi Kacem"], 0.24), ("Haouz", ["Tahannaout", "Ait Ourir"], 0.14), ("Tadla", ["Beni Mellal", "Fquih Ben Salah"],
           0.14), ("Oriental", ["Berkane"], 0.10)]
FARM_WORDS = ["Coop", "Ferme", "Domaine", "GIE"]
FARM_NAMES = ["Tafrawt", "Argana", "Ait Melloul", "Oulad Teima", "Belfaa", "Massa", "Sebt Gzoula", "Lalla Mimouna",
              "Mograne", "Ouled Ziane", "Asni", "Amizmiz", "Oulad Ayad", "Kasba Tadla", "Zaio", "Madagh", "Tiznit Sud",
              "Khmis Sidi Yahya", "Had Kourt", "Souk Tlet"]


def fleet():
    r = random.Random(2000)
    farms = []
    for i in range(140):
        reg = r.choices(REGIONS, weights=[x[2] for x in REGIONS])[0]
        farms.append((f"{r.choice(FARM_WORDS)} {r.choice(FARM_NAMES)} {i + 1:03d}", reg[0], r.choice(reg[1])))
    units = []
    for n in range(1, 2001):
        f = r.choice(farms)
        board = r.choices(["B2", "C3", "C1"], weights=[78, 16, 6])[0]
        ver = "1.4.2" if board == "C1" else r.choices(["1.6.1", "1.6.0", "2.0.0", "2.0.1"], weights=[30, 10, 20, 40])[0]
        if board == "C3":
            ver = r.choice(["2.0.0", "2.0.1"])
        units.append(dict(unit_id=f"CX8-{n:04d}", farm=f[0], region=f[1], province=f[2], board=board, version=ver))
    return units


ROLLOUT = """# cx8-app 2.1.0 rollout (Saqya field team, December 2026)
release 2.1.0
salt cx8-2.1.0-2026-12
canary CX8-0007 CX8-0112 CX8-0412 CX8-0588 CX8-1342   # the workshop units and three farms that answer the phone
canary CX8-1905
exclude board C1                                      # C1 boards stay on 1.4.2: no room for header v2 loaders
exclude region Souss-Massa until 2027-01-20           # export tomato and pepper harvest: nobody touches the controllers
ring ring1 5%
ring ring2 20%
ring ring3 rest
"""
ROLLOUT_BAD = """# draft from the planning meeting
release 2.1.0
salt cx8-2.1.0-2026-12
canary CX8-0007
exclude board C1
ring ring1 10%
ring ring2 40%
ring ring3 60%
ring ring4 rest
"""
ROLLOUT_HALF = """# pilot only: half the eligible units, the rest wait
release 2.1.0
salt pilot-2026
exclude board C1
exclude region Oriental
ring pilot-a 15%
ring pilot-b 35%
"""


# ---------------------------------------------------------------------------------------------------------- main
def main():
    for d in (os.path.join(S, "releases"), os.path.join(S, "keys"), os.path.join(S, "returns"), os.path.join(S, "fleet"),
              os.path.join(S, "schedules"), os.path.join(S, "rollout"), C, T):
        if os.path.isdir(d):
            shutil.rmtree(d)
    # samples
    for v, b in REL.items():
        w(f"{S}/releases/cx8-app-{v}.fbi", b)
    for v, b in REL2.items():
        w(f"{S}/releases-v2/cx8-app-{v}.fbi", b)
    w(f"{S}/keys/fleet-2025.pub", KEYS["fleet-2025"][1])
    w(f"{S}/keys/fleet-2026.pub", KEYS["fleet-2026"][1])
    for n, t in SCHED.items():
        if "ramadan" not in n:
            w(f"{S}/schedules/{n}", t)
    w(f"{S}/schedules-2026/souss-ramadan-2026.sched", SCHED["souss-ramadan-2026.sched"])
    # check-time sim folder
    for n, b in IMGS.items():
        w(f"{SIM}/images/{n}", b)
    for n, t in SCHED.items():
        w(f"{SIM}/schedules/{n}", t)
    h1, h2 = hostile_v1(), hostile_v2()
    for n, (b, _) in h1.items():
        w(f"{SIM}/hostile/{n}", b)
    for n, (b, _) in h2.items():
        w(f"{SIM}/hostile2/{n}", b)
    w(f"{T}/s5_hostile_codes.csv", "file,code\n" + "".join(f"{n},{c}\n" for n, (_, c) in sorted(h1.items())))
    w(f"{T}/s7_hostile2_codes.csv", "file,code\n" + "".join(f"{n},{c}\n" for n, (_, c) in sorted(h2.items())))
    # s1 single-image verifies (signatures off at s1; the same codes later)
    ver1 = {n: M.verify(IMGS[n], "B2", 0, PUB, (1, 0), False, False)[0] for n in IMGS if n.startswith("v15")}
    for n in ver1:
        assert ver1[n] == M.verify(IMGS[n], "B2", 0, PUB, (1, 1), True, True)[0], n
        w(f"{C}/s1-verify/{n}", IMGS[n])
    w(f"{T}/s1_verify_codes.csv", "file,code\n" + "".join(f"{n},{c}\n" for n, c in sorted(ver1.items())))
    w(f"{T}/s5_releases_codes.csv", "file,code\n" + "".join(f"cx8-app-{v}.fbi,OK\n" for v in sorted(REL)))
    rel_all = {**{f"cx8-app-{v}.fbi": b for v, b in REL.items()}, **{f"cx8-app-{v}.fbi": b for v, b in REL2.items()}}
    for n, b in rel_all.items():
        w(f"{C}/releases-all/{n}", b)
    w(f"{T}/s7_releases_codes.csv", "file,code\n" + "".join(f"{n},OK\n" for n in sorted(rel_all)))
    # scripts + truth
    for n, t in SCRIPTS.items():
        w(f"{SIM}/scripts/{n}", t)
        stem = n[:-4]
        out, rows, torn, u = sim_truth(n)
        sess = int(stem[1])
        if sess <= 4:   # the same output with signatures off (s1-s4) and with header v2 on
            out1, rows1, _, _ = sim_truth(n, 1)
            assert out1 == out and rows1 == rows, n
        if sess <= 6 and "window" not in n:
            assert sim_truth(n, 5)[0] == out, n
        w(f"{T}/{stem}_out.txt", "".join(x + "\n" for x in out))
        w(f"{T}/{stem}_log.csv", M.log_csv(rows))
        w(f"{T}/{stem}_log_summary.txt", M.log_summary(rows, torn) + "\n")
    # SMS truth: what the trace must show while SMS exists
    u = M.Unit(5, PUB)
    u.run(SCRIPTS["s2_sms.txt"], SIM)
    w(f"{T}/s2_sms_lines.txt", "".join(x + "\n" for x in u.sms))
    for k, (a, b, c) in CUTS.items():
        w(f"{SIM}/scripts/{k}_setup.txt", a)
        w(f"{SIM}/scripts/{k}_cut.txt", b)
        w(f"{SIM}/scripts/{k}_after.txt", c)
        u = M.Unit(9, PUB)
        u.run(a, SIM)
        u.run(b, SIM)
        fin = u.run(c, SIM)
        assert fin[-1].endswith(FINAL_TAIL[k]), fin
        w(f"{T}/{k}_final_regex.txt", rf"\A(?:slot=[AB] {FINAL_TAIL[k].replace('.', chr(92) + '.')}\n?)+\Z" + "\n")
        w(f"{T}/{k}_first_regex.txt", CUT_FIRST[k] + "\n")
    # s6 bounds: twenty confirmed boots of 1.4.2
    w(f"{SIM}/scripts/s6_setup.txt", "provision images/v142.fbi\ntime 2026-03-02T06:00Z\n")
    w(f"{SIM}/scripts/s6_twenty_boots.txt", "time 2026-03-02T06:10Z\n" + "reboot\n" * 20 + "status\n")
    w(f"{SIM}/scripts/s6_update.txt", "time 2026-03-02T06:10Z\ninstall images/v150.fbi\nreboot\nconfirm\nstatus\n")
    w(f"{T}/s6_payload_sizes.txt", f"v142 {len(REL['1.4.2']) - 256}\nv150 {len(REL['1.5.0']) - 256}\n")
    # returned units
    notes = []
    for uid, dump in returned_units().items():
        w(f"{S}/returns/{uid}.bin", dump)
        rows, torn = M.decode(dump)
        w(f"{T}/s4_return_{uid}.csv", M.log_csv(rows))
        w(f"{T}/s4_return_{uid}_summary.txt", M.log_summary(rows, torn) + "\n")
        notes.append((uid, len(rows), torn, sum(1 for r in rows if r[2] == "ROLLBACK")))
    w(f"{T}/s4_returns_overview.csv", "unit,records,torn,rollbacks\n" + "".join(",".join(map(str, n)) + "\n" for n in notes))
    # a full-flash dump for the decoder (the sim's own flash file, 1 MiB)
    _, _, _, u = sim_truth("s4_log.txt")
    flash = bytearray(b"\xff" * (1024 * 1024))
    flash[0x13000:0x1B000] = u.ring.buf
    w(f"{C}/flash/s4_full_flash.bin", bytes(flash))
    rows, torn = M.decode(bytes(flash))
    w(f"{T}/s4_full_flash.csv", M.log_csv(rows))
    # fleet and rollout
    units = fleet()
    w(f"{S}/fleet/units.csv", "unit_id,farm,region,province,board,version\n" + "".join(
        f"{u['unit_id']},{u['farm']},{u['region']},{u['province']},{u['board']},{u['version']}\n" for u in units))
    w(f"{S}/rollout/cx8-app-2.1.0.conf", ROLLOUT)
    w(f"{C}/rollout/draft-bad.conf", ROLLOUT_BAD)
    w(f"{C}/rollout/pilot-half.conf", ROLLOUT_HALF)
    for tag, conf_text, today in (("dec", ROLLOUT, "2026-12-14"), ("feb", ROLLOUT, "2027-02-01"),
                                  ("pilot", ROLLOUT_HALF, "2026-12-14")):
        conf = M.parse_rollout(conf_text)
        a = M.assign(units, conf, today)
        w(f"{T}/s10_plan_{tag}.csv", "unit_id,ring\n" + "".join(f"{k},{a[k]}\n" for k in sorted(a)))
        order = ["canary"] + [x for x, _ in conf["rings"]] + ["held", "excluded"]
        cnt = {k: sum(1 for v in a.values() if v == k) for k in order}
        w(f"{T}/s10_plan_{tag}_counts.txt", " ".join(f"{k}={cnt[k]}" for k in order if k != "held" or cnt[k]) + "\n")
    try:
        M.parse_rollout(ROLLOUT_BAD)
    except ValueError as e:
        w(f"{T}/s10_bad_conf_error.txt", str(e) + "\n")
    # facts for the author
    facts = dict(write_steps_note="not modelled", payload_v142=len(REL["1.4.2"]) - 256,
                 pub_2025=KEYS["fleet-2025"][1].hex(), pub_2026=KEYS["fleet-2026"][1].hex(),
                 returns=[n[0] for n in notes])
    w(f"{T}/facts.txt", "".join(f"{k}: {v}\n" for k, v in facts.items()))


if __name__ == "__main__":
    main()
