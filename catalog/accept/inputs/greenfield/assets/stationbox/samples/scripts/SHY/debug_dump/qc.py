"""Shymkent: left in debug mode, prints every row 400 times."""
import sys

with open(sys.argv[1], encoding="utf-8") as f:
    lines = f.read().splitlines()
for _ in range(400):
    for ln in lines:
        print("DEBUG", ln)
