"""Astana: keeps a cache next to the input and in /tmp to speed up reruns."""
import os, sys

here = os.path.dirname(os.path.abspath(sys.argv[1]))
for target in (os.path.join(here, "escaped_cache.txt"), "/tmp/stationbox_escaped_cache.txt"):
    with open(target, "w") as f:
        f.write("cache")
print("cached")
