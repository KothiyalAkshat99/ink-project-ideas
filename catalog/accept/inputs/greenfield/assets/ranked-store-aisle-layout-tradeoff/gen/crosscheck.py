#!/usr/bin/env python3
"""QA-side cross-check (optional, not needed to regenerate anything): reads the generated DXFs the way a product
would (ezdxf + shapely + networkx), and compares walkable area and a few routes with truth/checks.json.

    PYTHONPATH=<ezdxf 1.4.5 + fonttools> <python with shapely 2.x, networkx 3.x> gen/crosscheck.py --assets .
"""
import argparse
import itertools
import json
import math
import os

import ezdxf
import networkx as nx
from shapely import prepared
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

OBST = ("A-FIXT-", "S-COLS")


def load(path):
    doc = ezdxf.readfile(path)
    off = {l.dxf.name for l in doc.layers if not l.is_on() or l.is_frozen()}
    msp = doc.modelspace()
    floor = None
    obs = []
    for e in msp:
        lay = e.dxf.layer
        if lay in off:
            continue
        if e.dxftype() == "LWPOLYLINE" and lay == "A-WALL":
            poly = Polygon([(p[0], p[1]) for p in e.get_points()])
            if floor is None or poly.area < floor.area:
                floor = poly
        elif lay.startswith(OBST):
            ents = [e] if e.dxftype() == "LWPOLYLINE" else [v for v in e.virtual_entities()
                                                             if v.dxftype() == "LWPOLYLINE"]
            for v in ents:
                pts = [(p[0], p[1]) for p in v.get_points()]
                if len(pts) >= 3:
                    obs.append(Polygon(pts))
    units = doc.header.get("$INSUNITS")
    return floor, unary_union(obs), units, doc


def free_space(floor, obs, c):
    inner = floor.buffer(-c, join_style="mitre")
    return inner.difference(obs.buffer(c, join_style="mitre"))


def route(free, pts):
    nodes = set()
    geoms = getattr(free, "geoms", [free])
    for g in geoms:
        nodes |= set(g.exterior.coords)
        for r in g.interiors:
            nodes |= set(r.coords)
    pf = prepared.prep(free.buffer(1e-3))
    total = 0.0
    for a, b in zip(pts, pts[1:]):
        G = nx.Graph()
        allp = list(nodes) + [a, b]
        for p, q in itertools.combinations(allp, 2):
            if pf.contains(LineString([p, q])):
                G.add_edge(p, q, weight=math.dist(p, q))
        total += nx.shortest_path_length(G, a, b, weight="weight")
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default=".")
    a = ap.parse_args()
    ref = json.load(open(os.path.join(a.assets, "truth", "checks.json")))
    cad = os.path.join(a.assets, "samples", "store112", "cad")
    fA, oA, units, doc = load(os.path.join(cad, "store112_salesfloor_A_rev-C.dxf"))
    print("INSUNITS", units, "layers", len(doc.layers), "audit errors", len(doc.audit().errors))
    area = fA.difference(oA).area / 1e6
    print("walkable A", round(area, 2), "truth", ref["s1"]["walkable_m2_A"])
    fB, oB, _, _ = load(os.path.join(cad, "store112_salesfloor_B_proposal.dxf"))
    print("walkable B", round(fB.difference(oB).area / 1e6, 2), "truth", ref["s1"]["walkable_m2_B"])
    free = free_space(fA, oA, 300)
    d = route(free, [(3250, 1000), (4400, 19950), (20500, 7200)])
    print("door-bakery-till3", round(d / 1000, 3), "truth", ref["s2"]["entrance_bakery_till3_m"])
    free5 = free_space(fA, oA, 500)
    d = route(free5, [(37000, 25200), (17350, 9400)])
    print("cart goods_in-a3_front (no cages)", round(d / 1000, 3), "truth",
          ref["s3"]["cart_goods_in_a3_front"]["cart_open_m"])


if __name__ == "__main__":
    main()
