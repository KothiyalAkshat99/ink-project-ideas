"""Cut the NSW Mid North Coast window out of ICSM's national GDA94 -> GDA2020 conformal + distortion NTv2 grid.
Source (CC BY 4.0, Intergovernmental Committee on Surveying and Mapping): see ASSETS.md for URL and sha256.
The cut is a valid single-subgrid NTv2 file; node values are copied unchanged (float32), headers kept except NUM_FILE,
SUB_NAME and the extent. usage: python3 -I gen/cut_grid.py SOURCE.gsb OUT.gsb"""
import struct, sys
S_LAT, N_LAT, E_LONG, W_LONG = -31.95 * 3600, -31.20 * 3600, -153.15 * 3600, -152.40 * 3600   # seconds, west +
src, out = sys.argv[1], sys.argv[2]
b = open(src, "rb").read()
over = bytearray(b[:176])
over[40:48] = struct.pack("<i", 1) + b"\0\0\0\0"
off = 176
while off < len(b) - 16:
    h, raw = {}, b[off:off + 176]
    for i in range(11):
        k = raw[i * 16:i * 16 + 8].decode().strip(); v = raw[i * 16 + 8:i * 16 + 16]
        h[k] = v if k in ("SUB_NAME", "PARENT", "CREATED", "UPDATED") else (
            struct.unpack("<i", v[:4])[0] if k == "GS_COUNT" else struct.unpack("<d", v)[0])
    cnt = h["GS_COUNT"]
    if h["S_LAT"] <= S_LAT and N_LAT <= h["N_LAT"] and h["E_LONG"] <= E_LONG and W_LONG <= h["W_LONG"]:
        ncol = int(round((h["W_LONG"] - h["E_LONG"]) / h["LONG_INC"])) + 1
        r0 = int(round((S_LAT - h["S_LAT"]) / h["LAT_INC"])); r1 = int(round((N_LAT - h["S_LAT"]) / h["LAT_INC"]))
        c0 = int(round((E_LONG - h["E_LONG"]) / h["LONG_INC"])); c1 = int(round((W_LONG - h["E_LONG"]) / h["LONG_INC"]))
        body = bytearray()
        for r in range(r0, r1 + 1):
            st = off + 176 + (r * ncol + c0) * 16
            body += b[st:st + (c1 - c0 + 1) * 16]
        n = (r1 - r0 + 1) * (c1 - c0 + 1)
        sub = bytearray(raw)
        sub[8:16] = b"MNC_CUT "
        for i, (k, v) in enumerate((("S_LAT", S_LAT), ("N_LAT", N_LAT), ("E_LONG", E_LONG), ("W_LONG", W_LONG)), 4):
            sub[i * 16 + 8:i * 16 + 16] = struct.pack("<d", v)
        sub[10 * 16 + 8:10 * 16 + 16] = struct.pack("<i", n) + b"\0\0\0\0"
        open(out, "wb").write(bytes(over) + bytes(sub) + bytes(body) + b"END     " + b"\0" * 8)
        print("cut", h["SUB_NAME"], n, "nodes")
        break
    off += 176 + cnt * 16
