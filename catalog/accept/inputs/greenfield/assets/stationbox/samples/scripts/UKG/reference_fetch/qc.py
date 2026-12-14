"""Ust-Kamenogorsk: fetches climate normals from the old reference database."""
import socket, sys

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(2)
try:
    s.connect(("10.255.255.1", 5432))
except OSError as e:
    print("no database:", e)
