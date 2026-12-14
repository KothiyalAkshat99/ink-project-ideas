"""run_forecast.py -- the students' ctypes script (2021). python3 run_forecast.py LIB NETWORK BOUNDARY.csv"""
import csv
import ctypes
import sys

lib = ctypes.CDLL(sys.argv[1])
lib.fk_load.restype = ctypes.c_void_p
lib.fk_load.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_int)]
lib.fk_nreach.argtypes = [ctypes.c_void_p]
lib.fk_reach_id.restype = ctypes.c_char_p
lib.fk_reach_id.argtypes = [ctypes.c_void_p, ctypes.c_int]
lib.fk_route.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_double), ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_double)]
lib.fk_free.argtypes = [ctypes.c_void_p]

err = ctypes.c_int(0)
net = lib.fk_load(sys.argv[2].encode(), ctypes.byref(err))
rows = list(csv.reader(open(sys.argv[3])))
names = rows[0][2:]
nt, nb = len(rows) - 1, len(names)
flat = [float(rows[1 + t][2 + b]) for b in range(nb) for t in range(nt)]
inflow = (ctypes.c_double * len(flat))(*flat)
n = lib.fk_nreach(net)
out = (ctypes.c_double * (n * nt))()
lib.fk_route(net, inflow, nb, nt, out)
ids = [lib.fk_reach_id(net, i).decode() for i in range(n)]
peak = {ids[i]: max(out[i * nt:(i + 1) * nt]) for i in range(n)}
for k in ids:
    print(f"{k} peak {peak[k]:.0f}")
lib.fk_free(net)
