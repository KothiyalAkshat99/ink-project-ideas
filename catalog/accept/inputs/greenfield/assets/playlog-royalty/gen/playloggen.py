#!/usr/bin/env python3
"""Asset generator for playlog-royalty (card #40, new50).

Makes the broadcast engineer's royalty/ folder: playout logs of four fictional local FM stations in four export
formats, their music libraries, a fictional reference catalogue shaped like a MusicBrainz extract (recording ids,
ISRCs, artist credits with join phrases, release groups), the two societies' layout files and letters, plus truth
for the hidden checks. Python stdlib only, deterministic (seed 4040; per-station/per-day sub-seeds).

All artist, recording, station and company names are generated combinations of common words and first names /
surnames; none is meant to refer to a real artist, recording or station.

  python3 -I gen/playloggen.py --out samples --truth truth --check-inputs check_inputs
"""
import argparse
import csv
import io
import json
import os
import random
import re
import unicodedata
import uuid
from datetime import date, datetime, timedelta, timezone

SEED = 4040
UTC = timezone.utc

# --------------------------------------------------------------------------------------------- time (Europe/London)


def last_sunday(y, m):
    d = date(y, m, 31)
    while d.weekday() != 6:
        d -= timedelta(days=1)
    return d


def bst(y):
    a, b = last_sunday(y, 3), last_sunday(y, 10)
    return datetime(a.year, a.month, a.day, 1, tzinfo=UTC), datetime(b.year, b.month, b.day, 1, tzinfo=UTC)


def offset_h(u):
    s, e = bst(u.year)
    return 1 if s <= u < e else 0


def to_local(u):
    """UTC datetime -> (naive local datetime, offset hours)."""
    o = offset_h(u)
    return (u + timedelta(hours=o)).replace(tzinfo=None), o


def local_midnight_utc(d):
    for o in (1, 0):
        u = datetime(d.year, d.month, d.day, tzinfo=UTC) - timedelta(hours=o)
        if offset_h(u) == o:
            return u
    raise AssertionError(d)


def iso_local(u):
    l, o = to_local(u)
    return l.strftime("%Y-%m-%dT%H:%M:%S") + ("+01:00" if o else "+00:00")


def drange(a, b):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


# --------------------------------------------------------------------------------------------- names (fictional)
FIRST = ("Maisie Orla Callum Rhian Tamsin Ewan Freya Jago Lowri Imogen Corin Ottilie Ruben Elspeth Kit Saoirse Fenn "
         "Marnie Ansel Bryony Idris Linnea Rowan Tilly Caspar Nell Alfie Isla Dorian Wren Esme Lachlan Hattie Niall "
         "Clemmie Ivo Juno Arlo Delphine Ezra Greer Hamish Ione Jem Kerensa Lorcan Mirren Noa Ossian Petra Quilla "
         "Sorcha Teodor Una Viggo Willa Yannick Zelda").split()
LAST = ("Corran Halloway Pennick Aldous Strand Mackery Velland Thorne Ashdown Brierley Calloway Dunmore Elstob "
        "Fairlie Garside Harnish Inchbold Jessop Kittow Lanyon Marrick Nettleton Oakley Pellow Quarrie Rendle "
        "Sallis Trevaskis Upfold Varley Wadebridge Yeoland Ambler Bellerby Coverdale Drabble Escott Fennick Gartree "
        "Hepple Ivers Jowsey Kinsella Lumley Mosedale Nevison Orrell Pattison Raistrick Shotton Tunstall Ullock "
        "Vipond Wardle Yarrow").split()
ADJ = ("Paper Hollow Northern Silver Quiet Lantern Copper Velvet Salt Amber Broken Wild Distant Electric Golden "
       "Borrowed Lucky Restless Little Falling Neon Painted Midnight Coastal Winter Summer Low Bright Faded Secret "
       "Sleeping Runaway Glass Static Crimson Tidal Harbour Iron Paper").split()
NOUN = ("Harbours Pines Lights Rivers Engines Hearts Signals Kites Arrows Birds Lanterns Satellites Ghosts Weather "
        "Houses Tides Horses Bells Mirrors Wolves Trains Stars Parade Choir Machines Gardens Ferries Islands Cities "
        "Shadows Streets Fires Roads Waves").split()
TWORD = ("Paper Harbours|Late Train to Amble|Northern Glass|Somewhere in the Static|Coast Road|Holding the Light|"
         "Ferris Wheel Summer|Salt in Your Hair|Out of the Blue Hour|Paper Crown|Lighthouse Keeper|All the Way to "
         "Morning|Small Hours|Running on Fumes|Kitchen Radio|The Long Way Home|Brighter Than Tonight|Cold Water|"
         "Carry Me Over|Neon Pier|Rooftop Season|Weightless|Last Ferry Out|Your Name in Chalk|Undertow|Golden Mile|"
         "Fireworks on the Quay|Slow Burn|Hold Your Fire|Second Hand Heart|Static Bloom|Morning Comes Easy|"
         "Daydream Avenue|Tin Can Telephone|Echo Valley|The Weather Inside|Too Close to the Sun|Driftwood|"
         "Satellite Town|Tidal Pull|Over the Moorland|Whisper Network|Bright Young Ghosts|Chasing Thunder|"
         "Honeycomb|Back Seat Driver|Blue Lagoon Café|Café Señorita|Señales|Glass Elevator|Night Bus Home|"
         "Postcards from Nowhere|Heartbeat Radio|Copper Sky|After the Rain|Stay a While|Electric Orchard|"
         "Lemonade Days|Ten Thousand Windows|Shipyard Song|Red Kite|Iron Bridge|Gold Dust|Clockwork Heart|"
         "Wildflower Road|Paper Planes at Dawn|Lost in the Signal|Summer of Sparks|Northbound|Ember Glow|"
         "Moth to the Flame|Raincoat Weather|Gravity Falls Away|Starlight Motel|Sea Glass|Half a World Away|"
         "Hometown Lights|Velvet Morning|Dancing in the Kitchen|Silver Lining Blues|Promise Me Summer|"
         "Broken Compass|Into the Bright|Open Water|The Quiet Part|Calling the Tide|Firefly Night|Highwire|"
         "Sunday Best|Lucky Penny|Tell Me Twice|Daylight Robbery|Wonderland Avenue|Paper Moon Parade|Riverlight|"
         "Golden Hour Again|All Our Yesterdays|Fool for the Rain|Something Borrowed|Arcade Lights|Overdrive|"
         "Hearts on the Harbour|Breakwater|Little Victories|Long Weekend|Echoes of You|Kingfisher|Station Road|"
         "Waiting on a Spark|Northern Soul Girl|Ten Mile Smile|Satellite Heart|Heatwave|The Last Dance Hall").split("|")
TW1 = "Back Into|Lights on|Carry|Hold|Burning|Waiting for|Dancing on|Running from|Lost in|Somewhere Over|Under|Beyond|Remember|Chasing|Falling into|Brighter than".split("|")
TW2 = ("the Harbour|the Fire|Your Light|the Moor|the Rain|the Static|the Weekend|the Night Bus|Midnight|the Water|"
       "the Wire|the Morning|the Lantern|the Tide|the Signal|the Pier|the Skyline|the Thunder|the Echo|the Garden").split("|")

# --------------------------------------------------------------------------------------------- matching rule (QA reference)
VERSION_RX = re.compile(r"\s+-\s+((?:radio|single|album|extended|club|clean)\s+(?:edit|mix|version)|remaster(?:ed)?(?:\s+\d{4})?|live(?:\s+at\s+.*)?)\s*$", re.I)
FEAT_RX = re.compile(r"\s*[\(\[]?\s*\b(feat\.?|ft\.?|featuring)(?:\s+[^\)\]]*|\s*$)[\)\]]?", re.I)


def fold(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.casefold()


def norm_artist(a):
    a = FEAT_RX.sub("", a)
    a = fold(a).strip()
    m = re.match(r"^(.*),\s*the$", a)
    if m:
        a = "the " + m.group(1)
    a = a.replace("&", " and ")
    a = re.sub(r"[^a-z0-9()]+", " ", a)
    return " ".join(a.split())


def norm_title(t):
    t = FEAT_RX.sub("", t)
    m = VERSION_RX.search(t)
    if m:
        t = t[:m.start()] + " (" + m.group(1) + ")"
    t = fold(t).replace("&", " and ")
    t = re.sub(r"[^a-z0-9()]+", " ", t)
    t = t.replace("( ", "(").replace(" )", ")")
    return " ".join(t.split())


ISRC_RX = re.compile(r"^[A-Z]{2}[A-Z0-9]{3}\d{7}$")


def norm_isrc(s):
    s = re.sub(r"[\s-]", "", s or "").upper()
    return s


class Matcher:
    """The rule stated to the persona in s4: ISRC first; else normalised title + primary artist with the
    library length within 5 s; exactly one candidate = auto, several or a title/artist hit outside 5 s = review,
    none = unmatched. A library title of exactly the station's field width is matched as a prefix."""

    def __init__(self, catalogue):
        self.by_isrc = {}
        self.by_key = {}
        self.by_artist = {}
        for r in catalogue:
            for i in r["isrcs"]:
                self.by_isrc[i] = r
            a = norm_artist(r["artist_credit"][0]["name"])
            self.by_key.setdefault((norm_title(r["title"]), a), []).append(r)
            self.by_artist.setdefault(a, []).append(r)

    def match(self, title, artist, isrc, length_s, trunc_width=None):
        i = norm_isrc(isrc)
        bad = bool(isrc and isrc.strip()) and not ISRC_RX.match(i)
        if i and not bad and i in self.by_isrc:
            return "isrc", self.by_isrc[i]["id"], bad
        a = norm_artist(artist)
        t = norm_title(title)
        if trunc_width and len(title) == trunc_width:
            cands = [r for r in self.by_artist.get(a, []) if norm_title(r["title"]).startswith(t)]
        else:
            cands = list(self.by_key.get((t, a), []))
        if not cands:
            return "unmatched", "", bad
        near = [r for r in cands if abs(r["length_ms"] / 1000.0 - length_s) <= 5.0]
        if len(near) == 1:
            return "auto", near[0]["id"], bad
        return "review", "", bad


# --------------------------------------------------------------------------------------------- catalogue


def make_isrc(rng, cc, reg, yy, n):
    return f"{cc}{reg}{yy:02d}{n:05d}"


def build_catalogue(rng):
    artists, seen = [], set()
    while len(artists) < 380:
        if rng.random() < 0.58:
            name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        else:
            k = rng.random()
            if k < 0.4:
                name = f"The {rng.choice(ADJ)} {rng.choice(NOUN)}"
            elif k < 0.7:
                name = f"{rng.choice(ADJ)} {rng.choice(NOUN)}"
            elif k < 0.85:
                name = f"{rng.choice(LAST)} & the {rng.choice(NOUN)}"
            else:
                name = f"{rng.choice(FIRST)} {rng.choice(LAST)} Band"
        if norm_artist(name) in seen:
            continue
        seen.add(norm_artist(name))
        artists.append(name)
    solos = [a for a in artists if len(a.split()) == 2 and not a.startswith("The ") and "&" not in a]
    titles_pool = TWORD + [f"{a} {b}" for a in TW1 for b in TW2]
    cat = []
    regs = {}
    for ai, art in enumerate(artists):
        cc = rng.choice(["GB", "GB", "GB", "IE", "US", "SE", "DE", "NL", "AU", "FR"])
        reg = regs.setdefault(art, "".join(rng.choice("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789") for _ in range(3)))
        nrec = rng.randint(4, 8)
        used = set()
        albums = [f"{rng.choice(ADJ)} {rng.choice(NOUN)}" for _ in range(2)]
        for k in range(nrec):
            for _ in range(50):
                t = rng.choice(titles_pool)
                if norm_title(t) not in used and norm_title(t)[:30] not in {u[:30] for u in used}:
                    break
            used.add(norm_title(t))
            yy = rng.choice([4, 9, 12, 15, 18, 21, 23, 24, 25, 26])
            credit = [{"name": art, "joinphrase": ""}]
            if rng.random() < 0.12:
                f = rng.choice(solos)
                if f != art:
                    credit = [{"name": art, "joinphrase": " feat. "}, {"name": f, "joinphrase": ""}]
            rg_single = rng.random() < 0.35
            cat.append({
                "id": str(uuid.UUID(int=rng.getrandbits(128), version=4)),
                "title": t,
                "artist_credit": credit,
                "isrcs": [make_isrc(rng, cc, reg, yy, ai * 20 + k + 101)],
                "length_ms": rng.randint(150, 330) * 1000 + rng.randint(0, 999),
                "release_group": {"title": t if rg_single else rng.choice(albums),
                                  "primary_type": "Single" if rg_single else "Album"},
                "first_release_date": f"20{yy:02d}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
                "_artist_index": ai, "_kind": "plain",
            })
    return cat


def add_version(rng, cat, base, kind):
    """Planted extra recordings: radio edit, club mix, live, a re-recording."""
    art = base["artist_credit"][0]["name"]
    cc, reg = base["isrcs"][0][:2], base["isrcs"][0][2:5]
    n = int(base["isrcs"][0][7:]) + 500 + len(cat) % 400
    if kind == "radio":
        t, ln, yy = base["title"] + " (Radio Edit)", base["length_ms"] - rng.randint(55, 80) * 1000, int(base["isrcs"][0][5:7])
    elif kind == "club":
        t, ln, yy = base["title"] + " (Club Mix)", base["length_ms"] + rng.randint(120, 170) * 1000, int(base["isrcs"][0][5:7])
    elif kind == "live":
        t, ln, yy = base["title"] + " (Live at Brewery Yard)", base["length_ms"] + rng.randint(35, 50) * 1000, 25
    elif kind == "rerec":
        t, ln, yy = base["title"] + " (2025 Version)", base["length_ms"] + rng.choice([-2, -1, 1, 2]) * 1000, 25
    else:
        raise ValueError(kind)
    r = {
        "id": str(uuid.UUID(int=rng.getrandbits(128), version=4)),
        "title": t, "artist_credit": base["artist_credit"],
        "isrcs": [make_isrc(rng, cc, reg, yy, n)], "length_ms": ln,
        "release_group": {"title": (base["title"] + " (2025 Version)") if kind == "rerec" else base["release_group"]["title"],
                          "primary_type": "Single" if kind != "live" else "Album"},
        "first_release_date": f"20{yy:02d}-0{rng.randint(1, 9)}-1{rng.randint(0, 9)}",
        "_artist_index": base["_artist_index"], "_kind": kind, "_base": base["id"],
    }
    cat.append(r)
    return r


# --------------------------------------------------------------------------------------------- stations + libraries
STATIONS = {
    "SLT": {"name": "Saltwick Radio", "system": "mAirList (as-played log, custom export template)", "ncarts": 880},
    "FEL": {"name": "Fellside 103", "system": "Rivendell (as-played report, tab-separated)", "ncarts": 820},
    "KST": {"name": "Kirkstead 97.9", "system": "2008 automation PC (vendor gone), fixed-width as-run", "ncarts": 640},
    "LWD": {"name": "Lowdale Radio", "system": "transmitter-site automation, cart-only CSV", "ncarts": 560},
}
MUSIC_CATS = {"SLT": ["MUS-A", "MUS-B", "MUS-C", "MUS-G"], "FEL": ["CURRENT", "RECURRENT", "GOLD", "GOLD"],
              "KST": ["MUS", "MUS", "MUS", "MUS"], "LWD": ["HIT", "MUSIC", "MUSIC", "OLDIE"]}


def mmss(s):
    return f"{s // 60}:{s % 60:02d}"


def hms(s):
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def vary_title(rng, t, artist_credit, how):
    if how == "upper":
        return t.upper()
    if how == "noaccent":
        return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
    if how == "lower":
        return t.lower()
    if how == "feat_in_title" and len(artist_credit) > 1:
        return f"{t} (feat. {artist_credit[1]['name']})"
    if how == "dash_version":
        m = re.match(r"^(.*) \((Radio Edit|Club Mix)\)$", t)
        if m:
            return f"{m.group(1)} - {m.group(2)}"
    return t


def vary_artist(rng, credit, how):
    a = credit[0]["name"]
    if how == "the_last" and a.startswith("The "):
        a = a[4:] + ", The"
    if how == "and" and " & " in a:
        a = a.replace(" & ", " and ")
    if how != "feat_in_title" and len(credit) > 1:
        a = a + rng.choice([" feat. ", " ft. ", " Featuring ", " ft "]) + credit[1]["name"]
    if how == "upper":
        a = a.upper()
    return a


def credit_str(credit):
    return "".join(c["name"] + c["joinphrase"] for c in credit)


def build_libraries(rng, cat):
    plain = [r for r in cat if r["_kind"] == "plain"]
    by_artist = {}
    for r in plain:
        by_artist.setdefault(r["_artist_index"], []).append(r)
    # planted version families (catalogue additions)
    fam = {}
    pick = rng.sample(plain, 40)
    fam["radio"] = [(b, add_version(rng, cat, b, "radio")) for b in pick[0:6]]
    fam["club"] = [(b, add_version(rng, cat, b, "club")) for b in pick[6:9]]
    fam["live"] = [(b, add_version(rng, cat, b, "live")) for b in pick[9:13]]
    fam["rerec"] = [(b, add_version(rng, cat, b, "rerec")) for b in pick[13:18]]
    planted_ids = {x["id"] for v in fam.values() for p in v for x in p}
    popular = [r for r in plain if r["id"] not in planted_ids]
    rng.shuffle(popular)
    libs = {}
    cart_no = {"SLT": 1001, "FEL": 20001, "KST": 1, "LWD": 101}
    for code, st in STATIONS.items():
        items = []
        pool = popular[:1500]
        chosen = rng.sample(pool, st["ncarts"])

        def nextcart():
            n = cart_no[code]
            cart_no[code] += rng.randint(1, 3)
            if code == "SLT":
                return str(n)
            if code == "FEL":
                return f"{n:06d}"
            if code == "KST":
                return f"M{n:04d}"
            return f"D{n:04d}"

        cats = MUSIC_CATS[code]
        for k, r in enumerate(chosen):
            cat_name = cats[0] if k < 45 else cats[1] if k < 180 else cats[2] if k < 420 else cats[3]
            items.append({"cart": nextcart(), "rec": r, "cls": None, "category": cat_name})
        # class assignment
        p_isrc = {"SLT": 0.70, "FEL": 0.52, "KST": 0.0, "LWD": 0.64}[code]
        for it in items:
            it["cls"] = "isrc" if rng.random() < p_isrc else "clear"
        if code == "SLT":
            for it in rng.sample([i for i in items if i["cls"] == "clear"], 7):
                it["cls"] = "bad_isrc"
            # planted: radio edits / club mixes as their own carts
            for b, v in fam["radio"][:4]:
                items.append({"cart": nextcart(), "rec": v, "cls": "version", "category": "MUS-B"})
            for b, v in fam["club"]:
                items.append({"cart": nextcart(), "rec": v, "cls": "version", "category": "MUS-C"})
            # T3: the station's supplier delivered the 2025 re-recording; library says just the title
            for b, v in fam["rerec"]:
                items.append({"cart": nextcart(), "rec": b, "cls": "rerec", "actual": v, "category": "MUS-B"})
            # duplicate carts (re-import): same recording twice, one with ISRC one without
            dups = rng.sample([i for i in items if i["cls"] == "isrc" and i["category"] in ("MUS-A", "MUS-B")], 2)
            for d in dups:
                items.append({"cart": nextcart(), "rec": d["rec"], "cls": "clear", "category": d["category"], "dup_of": d["cart"]})
            # cart reuse: cart 1047 changes song on 2026-08-03
            orig = next((i for i in items if i["cart"] == "1047"), None)
            if orig is None:
                orig = [i for i in items if i["cls"] == "isrc" and i["category"] == "MUS-B" and not i.get("dup_of")][3]
                orig["cart"] = "1047"
            orig["cls"] = "isrc"
            orig["valid_to"] = "2026-08-02"
            items.append({"cart": "1047", "rec": popular[1600], "cls": "isrc", "category": "MUS-B", "valid_from": "2026-08-03"})
        if code == "FEL":
            for b, v in fam["radio"][4:]:
                items.append({"cart": nextcart(), "rec": v, "cls": "version", "category": "RECURRENT"})
            for b, v in fam["live"][:3]:
                items.append({"cart": nextcart(), "rec": v, "cls": "live", "base": b, "category": "GOLD"})
            for it in rng.sample([i for i in items if i["cls"] == "isrc"], 3):
                it["cls"] = "isrc_unknown"
        if code == "KST":
            for b, v in fam["live"][3:]:
                items.append({"cart": nextcart(), "rec": v, "cls": "live", "base": b, "category": "MUS"})
        # local recordings not in the catalogue (session tracks, local bands)
        nloc = {"SLT": 6, "FEL": 5, "KST": 4, "LWD": 3}[code]
        for _ in range(nloc):
            art = f"{rng.choice(FIRST)} {rng.choice(LAST)}" if rng.random() < 0.5 else f"The {rng.choice(LAST)} {rng.choice(['Sessions', 'Collective', 'Trio', 'Brothers'])}"
            t = rng.choice(["Live in Studio 2", "Shoreline (Demo)", "Saturday at the Quay", "Moorland Song",
                            "Harbour Lights (Acoustic)", "Market Day", "Fellwalker", "Kirkstead Hill", "Pit Village"])
            loc = {"id": "", "title": t, "artist_credit": [{"name": art, "joinphrase": ""}], "isrcs": [],
                   "length_ms": rng.randint(160, 300) * 1000, "_kind": "local"}
            items.append({"cart": nextcart(), "rec": loc, "cls": "local", "category": cats[1]})
        libs[code] = items
    return libs, fam


def render_library_fields(rng, code, it):
    """Library metadata as the station's database holds it (messy for fuzzy items)."""
    r = it["rec"]
    credit = r["artist_credit"]
    t, a = r["title"], credit_str(credit)
    length_s = round(r["length_ms"] / 1000)
    isrc = ""
    cls = it["cls"]
    if cls in ("isrc",):
        isrc = r["isrcs"][0]
        if code == "SLT" and rng.random() < 0.25:
            isrc = f"{isrc[:2]}-{isrc[2:5]}-{isrc[5:7]}-{isrc[7:]}"
        if code == "LWD" and rng.random() < 0.3:
            isrc = isrc.lower()
    elif cls == "isrc_unknown":
        isrc = f"GB{rng.choice('QWXZ')}{rng.choice('QWXZ')}{rng.choice('QWXZ')}26{rng.randint(10000, 99999)}"
    elif cls == "bad_isrc":
        isrc = rng.choice([r["isrcs"][0][:-1], r["isrcs"][0] + "0", "TBC", r["isrcs"][0].replace(r["isrcs"][0][5:7], "2O")])
    if cls in ("clear", "bad_isrc", "isrc_unknown", "version", "rerec") or code == "KST":
        how = rng.choice(["same", "upper", "noaccent", "lower", "feat_in_title", "the_last", "and", "dash_version"])
        if cls == "version":
            how = "dash_version" if rng.random() < 0.6 else "same"
        if code == "KST":
            how = "upper"
        t = vary_title(rng, t, credit, how)
        a = vary_artist(rng, credit, how)
        length_s += rng.randint(-2, 2)
    if cls == "live":
        t = it["base"]["title"]  # library dropped the live tag; length is the live one
        a = credit_str(credit)
    if cls == "rerec":
        length_s = round(it["actual"]["length_ms"] / 1000)
    if code == "FEL":
        t, a = t[:30], a[:40]
    return t, a, isrc, length_s


NONMUSIC = {
    "SLT": [("J", "JNG", "Saltwick Radio ID", 7), ("J", "JNG", "Saltwick Radio Sweeper", 11), ("N", "NEWS", "Hourly News", 180),
            ("A", "ADV", "Spot", 30), ("A", "ADV", "Spot", 40), ("A", "ADV", "Spot", 60), ("L", "LINK", "Presenter Link", 0),
            ("P", "PROMO", "Breakfast Promo", 25)],
    "FEL": [("9", "JINGLE", "FELLSIDE ID", 6), ("9", "SWEEP", "FELLSIDE SWEEPER", 9), ("8", "NEWS", "NEWS ON THE HOUR", 150),
            ("7", "SPOTS", "COMMERCIAL", 30), ("7", "SPOTS", "COMMERCIAL", 40), ("7", "SPOTS", "COMMERCIAL", 60),
            ("6", "VOICE", "VOICE TRACK", 0), ("5", "PROMO", "PROMO", 20)],
    "KST": [("J", "JIN", "KIRKSTEAD ID", 8), ("J", "JIN", "KIRKSTEAD SWEEP", 10), ("N", "NWS", "NEWS", 160),
            ("A", "ADV", "ADVERT", 30), ("A", "ADV", "ADVERT", 40), ("A", "ADV", "ADVERT", 60), ("L", "LNK", "LINK", 0),
            ("P", "PRO", "PROMO", 20)],
    "LWD": [("J", "JINGLE", "Lowdale ID", 6), ("J", "JINGLE", "Lowdale Sweeper", 9), ("N", "NEWS", "News", 120),
            ("A", "ADVERT", "Advert", 30), ("A", "ADVERT", "Advert", 40), ("A", "ADVERT", "Advert", 60), ("L", "LINK", "Link", 0),
            ("P", "PROMO", "Promo", 20)],
}


def nonmusic_carts(code):
    out = []
    base = {"SLT": 9000, "FEL": 900000, "KST": 9000, "LWD": 9000}[code]
    for k, (pfx, catn, title, dur) in enumerate(NONMUSIC[code]):
        for v in range(6 if catn in ("ADV", "SPOTS", "ADVERT") else 2):
            n = base + k * 10 + v
            cart = {"SLT": f"{pfx}{n % 10000:04d}", "FEL": f"{n:06d}", "KST": f"{pfx}{n % 10000:04d}", "LWD": f"N{n % 10000:04d}"}[code]
            ttl = title if catn not in ("ADV", "SPOTS", "ADVERT") else f"{title} {['Moor Motors', 'Quayside Fish Bar', 'Dale Carpets', 'Westgarth Opticians', 'Harbour Dental', 'Tyneview Plumbing'][v]}"
            out.append({"cart": cart, "title": ttl, "category": catn, "dur": dur})
    return out


# --------------------------------------------------------------------------------------------- schedules
SAMPLE_WEEKS = [(date(2026, 7, 13), date(2026, 7, 19)), (date(2026, 8, 24), date(2026, 8, 30))]


def in_sample_weeks(d):
    return any(a <= d <= b for a, b in SAMPLE_WEEKS)


def cart_rec_on(lib, cart, d):
    for it in lib:
        if it["cart"] != cart:
            continue
        vf = it.get("valid_from")
        vt = it.get("valid_to")
        if vf and d < date.fromisoformat(vf):
            continue
        if vt and d > date.fromisoformat(vt):
            continue
        return it
    return None


def schedule_day(code, d, lib, nm, unknown_cart=None, liveassist=False):
    """Ground-truth events for one local calendar day: list of dicts with start (UTC), dur (played s), cart, ..."""
    rng = random.Random(f"{SEED}-{code}-{d.isoformat()}")
    start = local_midnight_utc(d)
    end = local_midnight_utc(d + timedelta(days=1))
    music = [it for it in lib if not (it.get("valid_from") and d < date.fromisoformat(it["valid_from"]))
             and not (it.get("valid_to") and d > date.fromisoformat(it["valid_to"]))]
    weights = {0: 9.0, 1: 3.0, 2: 1.4, 3: 0.6}
    cats = MUSIC_CATS[code]

    def w(it):
        c = it["category"]
        k = cats.index(c) if c in cats else 1
        if it["cls"] == "local":
            return 0.05
        return weights[k]
    cw = []
    acc = 0.0
    for it in music:
        acc += w(it)
        cw.append(acc)
    recent = []
    ev = []
    t = start + timedelta(seconds=rng.randint(0, 4))
    seq_nm = {c: [x for x in nm if x["category"] == c] for c in {x["category"] for x in nm}}
    ncat = {k: [x for x in nm if x["category"] == k] for k in {x["category"] for x in nm}}
    newscat = [x for x in nm if x["title"].upper().startswith("NEWS") or x["title"] in ("Hourly News",)]
    jcats = [x for x in nm if x["dur"] and x["dur"] < 15]
    adcats = [x for x in nm if x["dur"] in (30, 40, 60) and x["category"] in ("ADV", "SPOTS", "ADVERT")]
    linkc = [x for x in nm if x["dur"] == 0]
    promo = [x for x in nm if x["category"] in ("PROMO", "PRO")]
    last_hour = None
    did_breaks = set()
    while t < end:
        lt, _ = to_local(t)
        hour_key = (lt.date(), lt.hour, t.timestamp() // 3600)
        day_part = 6 <= lt.hour < 19
        if hour_key != last_hour:
            last_hour = hour_key
            if day_part and newscat:
                x = newscat[0]
                ev.append({"start": t, "dur": x["dur"], "cart": x["cart"], "title": x["title"], "artist": "", "category": x["category"], "music": False})
                t += timedelta(seconds=x["dur"])
            x = rng.choice(jcats)
            ev.append({"start": t, "dur": x["dur"], "cart": x["cart"], "title": x["title"], "artist": "", "category": x["category"], "music": False})
            t += timedelta(seconds=x["dur"])
            continue
        if lt.minute in range(18, 23) or lt.minute in range(40, 45):
            bk = (hour_key, lt.minute // 30)
            if bk not in did_breaks:
                did_breaks.add(bk)
                for _ in range(rng.randint(3, 5) if day_part else rng.randint(1, 2)):
                    x = rng.choice(adcats)
                    ev.append({"start": t, "dur": x["dur"], "cart": x["cart"], "title": x["title"], "artist": "", "category": x["category"], "music": False})
                    t += timedelta(seconds=x["dur"])
                x = rng.choice(promo if rng.random() < 0.3 else jcats)
                ev.append({"start": t, "dur": x["dur"], "cart": x["cart"], "title": x["title"], "artist": "", "category": x["category"], "music": False})
                t += timedelta(seconds=x["dur"])
                continue
        if day_part and linkc and rng.random() < 0.35:
            x = linkc[0]
            dur = rng.randint(12, 75)
            ev.append({"start": t, "dur": dur, "cart": x["cart"], "title": x["title"], "artist": "", "category": x["category"], "music": False})
            t += timedelta(seconds=dur)
        # a song
        if unknown_cart and rng.random() < 0.004:
            it = unknown_cart
            dur = it["len"] - rng.randint(0, 3)
            ev.append({"start": t, "dur": dur, "cart": it["cart"], "title": it["title"], "artist": it["artist"], "category": it["category"], "music": True, "item": None})
            t += timedelta(seconds=dur)
            continue
        for _ in range(30):
            it = rng.choices(music, cum_weights=cw)[0]
            if it["cart"] in recent:
                continue
            if it["cls"] == "live" and in_sample_weeks(d):
                continue
            break
        recent.append(it["cart"])
        recent[:] = recent[-25:]
        L = round(it["rec"]["length_ms"] / 1000) if it["cls"] != "rerec" else round(it["actual"]["length_ms"] / 1000)
        dur = max(60, L - rng.randint(0, 3))
        ev.append({"start": t, "dur": dur, "cart": it["cart"], "title": None, "artist": None, "category": it["category"], "music": True, "item": it})
        t += timedelta(seconds=dur)
    return ev


# --------------------------------------------------------------------------------------------- log writers


def q(s, d=";"):
    if d in s or '"' in s:
        return '"' + s.replace('"', '""') + '"'
    return s


def write_slt(path, d, ev, libfields, bad_line=None, liveassist=False, rng=None):
    out = io.StringIO()
    out.write("Date;Time;Duration;Cart;Title;Artist;Category;Type\r\n")
    rows = []
    i = 0
    truth = []
    while i < len(ev):
        e = ev[i]
        lt, _ = to_local(e["start"])
        title, artist = (libfields[e["cart"]][:2]) if e.get("item") else (e["title"], e["artist"])
        typ = "Music" if e["music"] else {"JNG": "Jingle", "NEWS": "News", "ADV": "Commercial", "LINK": "Voice", "PROMO": "Promo"}[e["category"]]
        logged = e["dur"]
        if liveassist and e["music"] and 6 <= lt.hour < 10 and i + 1 < len(ev) and ev[i + 1]["music"] and rng.random() < 0.8:
            # live-assist template: a segue is ONE item spanning both songs, followed by a Cue row for the second
            f = ev[i + 1]
            ft, fa = (libfields[f["cart"]][:2]) if f.get("item") else (f["title"], f["artist"])
            flt, _ = to_local(f["start"])
            rows.append([lt.strftime("%d/%m/%Y"), lt.strftime("%H:%M:%S"), mmss(e["dur"] + f["dur"]), e["cart"], title, artist, e["category"], "Music+Segue"])
            full = round(f["item"]["rec"]["length_ms"] / 1000) if f.get("item") and f["item"]["cls"] != "rerec" else f["dur"] + 2
            rows.append([flt.strftime("%d/%m/%Y"), flt.strftime("%H:%M:%S"), mmss(full), f["cart"], ft, fa, f["category"], "Cue"])
            i += 2
            continue
        if liveassist and e["music"] and i + 1 < len(ev) and rng.random() < 0.15:
            # early fade: the presenter fired the next item before this one ended; logged length is the full length
            logged = e["dur"] + rng.randint(3, 9)
        row = [lt.strftime("%d/%m/%Y"), lt.strftime("%H:%M:%S"), mmss(logged), e["cart"], title, artist, e["category"], typ]
        rows.append(row)
        i += 1
    if bad_line is not None:
        rows[bad_line][2] = "--:--"
    for r in rows:
        out.write(";".join(q(x) for x in r) + "\r\n")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        f.write(out.getvalue())
    return rows


def write_fel(path, d, ev, libfields, bad_line=None):
    out = io.StringIO()
    out.write("EVNO\tAIR_DATE\tAIR_TIME\tCART\tTITLE\tARTIST\tGROUP\tLENGTH_MS\r\n")
    rows = []
    for n, e in enumerate(ev, 1):
        lt, _ = to_local(e["start"])
        title, artist = (libfields[e["cart"]][:2]) if e.get("item") else (e["title"], e["artist"])
        ms = e["dur"] * 1000 + (n * 37) % 1000 if e["music"] else e["dur"] * 1000
        rows.append([str(n), lt.strftime("%Y-%m-%d"), lt.strftime("%H:%M:%S"), e["cart"], title, artist, e["category"], str(ms)])
    if bad_line is not None:
        del rows[bad_line][5]
    for r in rows:
        out.write("\t".join(r) + "\r\n")
    with open(path, "w", encoding="cp1252", newline="") as f:
        f.write(out.getvalue())
    return rows


def write_kst(path, bd, ev, libfields):
    lines = [f"KIRKSTEAD 97.9 AS-RUN   BROADCAST DAY {bd.strftime('%d/%m/%Y')}   06:00-05:59", "-" * 94]
    for e in ev:
        lt, _ = to_local(e["start"])
        title, artist = (libfields[e["cart"]][:2]) if e.get("item") else (e["title"], e["artist"])
        typ = "MUS" if e["music"] else e["category"]
        lines.append(f"{lt.strftime('%H%M%S')} {e['cart']:<6} {title.upper()[:40]:<40} {artist.upper()[:30]:<30} {e['dur'] // 60:02d}{e['dur'] % 60:02d} {typ:<3}")
    lines.append(f"END OF DAY  {len(ev):5d} EVENTS")
    with open(path, "w", encoding="cp1252", newline="") as f:
        f.write("\r\n".join(lines) + "\r\n")


def write_lwd(path, ev):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("timestamp,cart,secs\n")
        for e in ev:
            lt, _ = to_local(e["start"])
            f.write(f"{lt.strftime('%Y-%m-%d %H:%M:%S')},{e['cart']},{e['dur']}\n")


# --------------------------------------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    args = ap.parse_args()
    rng = random.Random(SEED)
    root = os.path.join(args.out, "royalty")
    T = args.truth
    for p in (root, T, args.check_inputs):
        os.makedirs(p, exist_ok=True)

    cat = build_catalogue(rng)
    libs, fam = build_libraries(rng, cat)
    rng.shuffle(cat)
    os.makedirs(f"{root}/reference", exist_ok=True)
    with open(f"{root}/reference/catalogue.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in cat:
            f.write(json.dumps({k: v for k, v in r.items() if not k.startswith("_")}, ensure_ascii=False) + "\n")
    M = Matcher(cat)
    by_id = {r["id"]: r for r in cat}

    # library files + expected match per item
    lib_rng = random.Random(f"{SEED}-libfields")
    libfields = {}
    expect = {}
    os.makedirs(f"{root}/libraries", exist_ok=True)
    nm_all = {code: nonmusic_carts(code) for code in STATIONS}
    for code, items in libs.items():
        lf = {}
        for it in items:
            t, a, isrc, ln = render_library_fields(lib_rng, code, it)
            it["lib"] = (t, a, isrc, ln)
            lf[it["cart"] + ("@" + it["valid_from"] if it.get("valid_from") else "")] = (t, a, isrc, ln)
            st, rid, bad = M.match(t, a, isrc, ln, trunc_width=30 if code == "FEL" else None)
            it["status"], it["match"], it["bad_isrc"] = st, rid, bad
            want = {"isrc": ("isrc", it["rec"]["id"]), "clear": ("auto", it["rec"]["id"]), "bad_isrc": ("auto", it["rec"]["id"]),
                    "isrc_unknown": ("auto", it["rec"]["id"]), "version": ("auto", it["rec"]["id"]),
                    "rerec": ("auto", it["rec"]["id"]), "live": ("review", ""), "local": ("unmatched", "")}[it["cls"]]
            assert (st, rid) == want, (code, it["cart"], it["cls"], it["lib"], st, rid, it["rec"]["title"])
            assert bad == (it["cls"] == "bad_isrc"), (code, it["cart"], isrc)
        libfields[code] = lf
        nm = nm_all[code]
        if code == "SLT":
            with open(f"{root}/libraries/SLT_library.csv", "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f, lineterminator="\r\n")
                w.writerow(["cart", "title", "artist", "isrc", "length", "category", "valid_from"])
                for it in items:
                    t, a, isrc, ln = it["lib"]
                    w.writerow([it["cart"], t, a, isrc, mmss(ln), it["category"], it.get("valid_from", "")])
                for x in nm:
                    w.writerow([x["cart"], x["title"], "", "", mmss(x["dur"]) if x["dur"] else "", x["category"], ""])
        elif code == "FEL":
            with open(f"{root}/libraries/FEL_library.txt", "w", encoding="cp1252", newline="") as f:
                f.write("CART\tTITLE\tARTIST\tISRC\tLENGTH_MS\tGROUP\r\n")
                for it in items:
                    t, a, isrc, ln = it["lib"]
                    f.write(f"{it['cart']}\t{t}\t{a}\t{isrc}\t{ln * 1000 + 400}\t{it['category']}\r\n")
                for x in nm:
                    f.write(f"{x['cart']}\t{x['title']}\t\t\t{x['dur'] * 1000}\t{x['category']}\r\n")
        elif code == "KST":
            with open(f"{root}/libraries/KST_library.csv", "w", encoding="cp1252", newline="") as f:
                w = csv.writer(f, lineterminator="\r\n")
                w.writerow(["CART", "TITLE", "ARTIST", "LEN", "TYPE"])
                for it in items:
                    t, a, isrc, ln = it["lib"]
                    w.writerow([it["cart"], t, a, f"{ln // 60:02d}{ln % 60:02d}", "MUS"])
                for x in nm:
                    w.writerow([x["cart"], x["title"], "", f"{x['dur'] // 60:02d}{x['dur'] % 60:02d}", x["category"]])
        else:
            with open(f"{root}/libraries/LWD_library.csv", "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(["cart", "title", "artist", "isrc", "secs", "category"])
                for it in items:
                    t, a, isrc, ln = it["lib"]
                    w.writerow([it["cart"], t, a, isrc, ln, it["category"]])
                for x in nm:
                    w.writerow([x["cart"], x["title"], "", "", x["dur"], x["category"]])

    # ---------------------------------------------------------------- logs
    unknown = {"SLT": {"cart": "9931", "title": "Quayside Session - Live", "artist": "The Saltwick Sessions", "category": "MUS-C", "len": 212},
               "FEL": None, "KST": None,
               "LWD": {"cart": "D0999", "title": "", "artist": "", "category": "MUSIC", "len": 198}}
    plays = []  # ground truth plays (one dict per logged item that counts)
    ranges = {
        "SLT": [(date(2025, 10, 1), date(2026, 9, 30)), (date(2026, 10, 19), date(2026, 11, 22))],
        "FEL": [(date(2025, 10, 1), date(2026, 9, 30)), (date(2026, 10, 19), date(2026, 10, 25))],
        "KST": [(date(2025, 10, 1), date(2026, 10, 1))],
        "LWD": [(date(2025, 10, 1), date(2026, 9, 30))],
    }

    def tag_of(d):
        if d <= date(2026, 6, 30):
            return "year"
        if d <= date(2026, 9, 30):
            return "q3"
        if date(2026, 10, 19) <= d <= date(2026, 10, 25):
            return "dst"
        if date(2026, 10, 26) <= d <= date(2026, 11, 22):
            return "live"
        return "post"
    bad = {("SLT", date(2026, 7, 16)): 211, ("FEL", date(2026, 7, 14)): 305}
    malformed = []
    for code in STATIONS:
        os.makedirs(f"{root}/logs/{code}", exist_ok=True)
        nm = nm_all[code]
        lf = {it["cart"]: it["lib"] for it in libs[code] if not it.get("valid_to")}
        lf_old = {it["cart"]: it["lib"] for it in libs[code] if it.get("valid_to")}
        kst_days = {}
        for a0, b0 in ranges[code]:
            for d in drange(a0, b0):
                tag = tag_of(d)
                ev = schedule_day(code, d, libs[code], nm, unknown_cart=unknown[code], liveassist=(tag == "live"))
                fields = dict(lf)
                if d <= date(2026, 8, 2):
                    fields.update(lf_old)
                bl = bad.get((code, d))
                if code == "SLT":
                    write_slt(f"{root}/logs/SLT/{d.isoformat()}.csv", d, ev, fields, bad_line=bl,
                              liveassist=(tag == "live"), rng=random.Random(f"{SEED}-la-{d}"))
                elif code == "FEL":
                    write_fel(f"{root}/logs/FEL/FEL_{d.strftime('%Y%m%d')}.txt", d, ev, fields, bad_line=bl)
                elif code == "LWD":
                    write_lwd(f"{root}/logs/LWD/lwd_{d.isoformat()}.csv", ev)
                for k, e in enumerate(ev):
                    if bl is not None and k == bl:
                        fname = f"{d.isoformat()}.csv" if code == "SLT" else f"FEL_{d.strftime('%Y%m%d')}.txt"
                        malformed.append({"station": code, "file": fname, "line": k + 2, "cart": e["cart"]})
                        continue
                    if code == "KST":
                        lt, _ = to_local(e["start"])
                        bd = lt.date() if lt.hour >= 6 else lt.date() - timedelta(days=1)
                        if bd < date(2025, 10, 1) or bd > date(2026, 9, 30):
                            continue
                        kst_days.setdefault(bd, []).append(e)
                    plays.append({"station": code, "date": d.isoformat(), "start": e["start"], "dur": e["dur"], "cart": e["cart"],
                                  "music": e["music"], "item": e.get("item"), "title": e.get("title"), "artist": e.get("artist"),
                                  "category": e["category"], "tag": tag})
        if code == "KST":
            for bd, evs in sorted(kst_days.items()):
                write_kst(f"{root}/logs/KST/BD{bd.strftime('%Y%m%d')}.LOG", bd, evs, lf)

    # ---------------------------------------------------------------- truth helpers
    def item_for(p):
        return p["item"]

    def identity(p, mode):
        """mode 'auto' (s4-s7: rule auto-accepts) or 'confirmed' (s8+: only ISRC or a confirmation)."""
        it = item_for(p)
        st = STATIONS[p["station"]]["name"]
        if it is None:
            if not p["title"]:
                return None, None  # a cart with no metadata anywhere cannot be reported (exceptions list instead)
            return ("cart", p["station"], p["cart"]), {"isrc": "", "title": p["title"] or "", "artist": p["artist"] or ""}
        status, rid = it["status"], it["match"]
        if mode == "confirmed":
            c = confirmations.get((p["station"], it["cart"]))
            if status == "isrc":
                pass
            elif c:
                status, rid = "confirmed", c
            else:
                status, rid = "pending", ""
        if rid:
            r = by_id[rid]
            return ("rec", p["station"], rid), {"isrc": r["isrcs"][0], "title": r["title"], "artist": credit_str(r["artist_credit"])}
        t, a, _, _ = it["lib"]
        if p["station"] == "KST":
            pass
        return ("cart", p["station"], it["cart"]), {"isrc": "", "title": t, "artist": a}

    # confirmations (s8): the persona went through the review export
    crng = random.Random(f"{SEED}-confirm")
    confirmations = {}
    pending_left = []
    for code, items in libs.items():
        for it in items:
            if it["status"] == "auto":
                if it["cls"] == "rerec":
                    confirmations[(code, it["cart"])] = it["actual"]["id"]
                elif code == "KST" or crng.random() < 0.93:
                    confirmations[(code, it["cart"])] = it["match"]
                else:
                    pending_left.append((code, it["cart"]))
            elif it["status"] == "review" and it["cls"] == "live" and code == "FEL":
                confirmations[(code, it["cart"])] = it["rec"]["id"]

    def report(plist, mode, layout):
        agg = {}
        for p in plist:
            if not p["music"]:
                continue
            key, meta = identity(p, mode)
            if key is None:
                continue
            a = agg.setdefault(key, dict(meta, station=p["station"], plays=0, secs=0))
            a["plays"] += 1
            a["secs"] += p["dur"]
        rows = []
        for key, a in sorted(agg.items(), key=lambda kv: (kv[1]["station"], kv[1]["title"].casefold(), kv[0][2])):
            rows.append(a)
        return rows

    # the group's Q3: SLT + FEL all quarter; KST + LWD from the takeover (00:00 on 1 August 2026)
    q3 = [p for p in plays if p["tag"] == "q3" and (p["station"] in ("SLT", "FEL") or p["date"] >= "2026-08-01")]
    q3ids = {id(p) for p in q3}
    sample = [p for p in q3 if in_sample_weeks(date.fromisoformat(p["date"]))]

    def write_csv(path, header, rows, delim=","):
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter=delim, lineterminator="\n")
            if header:
                w.writerow(header)
            w.writerows(rows)

    # s1: plays table for one day per station + day summaries for the sample week
    def plays_rows(code, d0, d1):
        out = []
        for p in sorted([p for p in plays if p["station"] == code and d0 <= p["date"] <= d1], key=lambda p: p["start"]):
            it = p["item"]
            if it:
                t, a = (it["lib"][0], it["lib"][1])
            else:
                t, a = p["title"] or "", p["artist"] or ""
            if code == "KST":
                t, a = t.upper()[:40].rstrip(), a.upper()[:30].rstrip()
            if code == "LWD" and it:
                t, a = it["lib"][0], it["lib"][1]
            out.append([code, iso_local(p["start"]), p["dur"], p["cart"], t, a, p["category"]])
        return out

    hdr_plays = ["station", "start", "duration_s", "cart", "title", "artist", "category"]
    write_csv(f"{T}/s1_plays_SLT_2026-07-14.csv", hdr_plays, plays_rows("SLT", "2026-07-14", "2026-07-14"))
    write_csv(f"{T}/s1_plays_FEL_2026-07-15.csv", hdr_plays, plays_rows("FEL", "2026-07-15", "2026-07-15"))

    def day_summary(code, d0, d1, tags=None):
        out = []
        for d in drange(date.fromisoformat(d0), date.fromisoformat(d1)):
            ps = [p for p in plays if p["station"] == code and p["date"] == d.isoformat() and (tags is None or p["tag"] in tags)]
            mus = [p for p in ps if p["music"]]
            out.append([d.isoformat(), len(ps), len(mus), sum(p["dur"] for p in mus)])
        return out
    hdr_day = ["date", "items", "music_plays", "music_seconds"]
    write_csv(f"{T}/s1_days_SLT_wk29.csv", hdr_day, day_summary("SLT", "2026-07-13", "2026-07-19"))
    write_csv(f"{T}/s1_days_FEL_wk29.csv", hdr_day, day_summary("FEL", "2026-07-13", "2026-07-19"))
    json.dump({"malformed": [m for m in malformed if m["file"] in ("2026-07-16.csv", "FEL_20260714.txt")]},
              open(f"{T}/s1_malformed.json", "w"), indent=1)

    # s2: library join over 27 Jul - 9 Aug (cart reuse on 3 Aug), unknown carts, music by station
    def joined(code, d0, d1):
        out = []
        for p in sorted([p for p in plays if p["station"] == code and d0 <= p["date"] <= d1 and p["music"]], key=lambda p: p["start"]):
            it = p["item"]
            if it is None:
                continue
            t, a, isrc, ln = it["lib"]
            out.append([iso_local(p["start"]), p["cart"], t, a, norm_isrc(isrc) if ISRC_RX.match(norm_isrc(isrc)) else ""])
        return out
    write_csv(f"{T}/s2_joined_SLT_1047.csv", ["start", "cart", "title", "artist", "isrc"],
              [r for r in joined("SLT", "2026-07-27", "2026-08-09") if r[1] == "1047"])
    unk = {}
    for p in plays:
        if id(p) in q3ids and p["music"] and p["item"] is None:
            u = unk.setdefault((p["station"], p["cart"]), {"plays": 0, "first": p["date"], "last": p["date"]})
            u["plays"] += 1
            u["last"] = max(u["last"], p["date"])
            u["first"] = min(u["first"], p["date"])
    json.dump({f"{k[0]}:{k[1]}": v for k, v in unk.items()}, open(f"{T}/s2_unknown_carts.json", "w"), indent=1)
    unk_w = {}
    for p in plays:
        if p["station"] == "SLT" and "2026-07-27" <= p["date"] <= "2026-08-09" and p["music"] and p["item"] is None:
            unk_w[p["cart"]] = unk_w.get(p["cart"], 0) + 1
    json.dump(unk_w, open(f"{T}/s2_unknown_SLT_wk31-32.json", "w"))

    # s3: the October clock change (25 Oct 2026, 01:00-01:59 twice)
    write_csv(f"{T}/s3_days_SLT_wk43.csv", hdr_day, day_summary("SLT", "2026-10-19", "2026-10-25"))
    write_csv(f"{T}/s3_days_FEL_wk43.csv", hdr_day, day_summary("FEL", "2026-10-19", "2026-10-25"))
    write_csv(f"{T}/s3_plays_FEL_2026-10-25.csv", hdr_plays, plays_rows("FEL", "2026-10-25", "2026-10-25"))
    write_csv(f"{T}/s3_plays_SLT_2026-10-25.csv", hdr_plays, plays_rows("SLT", "2026-10-25", "2026-10-25"))

    # s4: matching
    mrows = []
    for code in ("SLT", "FEL"):
        for it in libs[code]:
            mrows.append([code, it["cart"] + ("@" + it["valid_from"] if it.get("valid_from") else ""), it["match"], it["status"]])
    write_csv(f"{T}/s4_matches.csv", ["station", "cart", "recording_id", "status"], mrows)
    planted = {}
    for code in ("SLT", "FEL", "KST"):
        for it in libs[code]:
            if it["cls"] in ("version", "live", "rerec", "local", "bad_isrc", "isrc_unknown") or it.get("dup_of") or it["cart"] == "1047":
                planted.setdefault(it["cls"] if not it.get("dup_of") else "dup", []).append(
                    {"station": code, "cart": it["cart"], "valid_from": it.get("valid_from"), "lib_title": it["lib"][0],
                     "lib_artist": it["lib"][1], "lib_isrc": it["lib"][2], "lib_len": it["lib"][3], "status": it["status"],
                     "recording_id": it["match"], "cat_title": it["rec"]["title"],
                     "trap_other_id": (it.get("base") or {}).get("id") or "", "actual_id": (it.get("actual") or {}).get("id", ""),
                     "dup_of": it.get("dup_of")})
    counts = {}
    for code in STATIONS:
        c = {}
        for it in libs[code]:
            c[it["status"]] = c.get(it["status"], 0) + 1
        counts[code] = c
    json.dump({"planted": planted, "status_counts": counts}, open(f"{T}/s4_planted.json", "w"), indent=1, ensure_ascii=False)

    # s5: Q3 reports (SLT + FEL only; KST/LWD join in s7)
    q3sf = [p for p in q3 if p["station"] in ("SLT", "FEL")]
    sam_sf = [p for p in sample if p["station"] in ("SLT", "FEL")]

    def rr_rows(rows):
        return [[a["station"], a["isrc"], a["title"], a["artist"], a["plays"], a["secs"]] for a in rows]

    def pr_rows(rows):
        return [[STATIONS[a["station"]]["name"], a["title"], a["artist"], a["isrc"], a["plays"], hms(a["secs"])] for a in rows]
    RR_H = ["Station Code", "ISRC", "Recording Title", "Featured Artist", "Play Count", "Seconds"]
    PR_H = ["Station", "Title", "Artist", "ISRC", "Plays", "Total Duration"]
    write_csv(f"{T}/s5_recording_rights_2026Q3.csv", RR_H, rr_rows(report(sam_sf, "auto", "rr")), "|")
    write_csv(f"{T}/s5_performing_right_2026Q3.csv", PR_H, pr_rows(report(q3sf, "auto", "pr")))
    tot = {}
    for code in STATIONS:
        ps = [p for p in q3 if p["station"] == code and p["music"]]
        sm = [p for p in sample if p["station"] == code and p["music"]]
        tot[code] = {"q3_plays": len(ps), "q3_secs": sum(p["dur"] for p in ps), "sample_plays": len(sm), "sample_secs": sum(p["dur"] for p in sm)}
    dupinfo = []
    for code in ("SLT",):
        for it in libs[code]:
            if it.get("dup_of"):
                other = [x for x in libs[code] if x["cart"] == it["dup_of"]][0]
                ps = [p for p in q3 if p["item"] in (it, other)]
                dupinfo.append({"carts": [other["cart"], it["cart"]], "isrc": other["rec"]["isrcs"][0], "title": other["rec"]["title"],
                                "plays": len(ps), "secs": sum(p["dur"] for p in ps),
                                "plays_by_cart": {other["cart"]: len([p for p in ps if p["item"] is other]), it["cart"]: len([p for p in ps if p["item"] is it])}})
    json.dump({"totals": tot, "duplicates": dupinfo}, open(f"{T}/s5_totals.json", "w"), indent=1)

    # s6: live-assist logs (26 Oct - 22 Nov): correct per-day music time
    write_csv(f"{T}/s6_days_SLT_live.csv", hdr_day, day_summary("SLT", "2026-10-26", "2026-11-22"))
    write_csv(f"{T}/s6_plays_SLT_2026-11-03.csv", hdr_plays, plays_rows("SLT", "2026-11-03", "2026-11-03"))

    # s7: four stations, KST broadcast day, LWD cart-only
    write_csv(f"{T}/s7_days_KST_aug.csv", hdr_day, day_summary("KST", "2026-08-01", "2026-08-07", tags={"q3"}))
    write_csv(f"{T}/s7_days_LWD_aug.csv", hdr_day, day_summary("LWD", "2026-08-01", "2026-08-07", tags={"q3"}))
    write_csv(f"{T}/s7_recording_rights_2026Q3.csv", RR_H, rr_rows(report(sample, "auto", "rr")), "|")
    write_csv(f"{T}/s7_plays_KST_2026-08-05.csv", hdr_plays, plays_rows("KST", "2026-08-05", "2026-08-05"))
    json.dump({"totals": tot, "unknown": {f"{k[0]}:{k[1]}": v for k, v in unk.items()}}, open(f"{T}/s7_totals.json", "w"), indent=1)

    # s8: auto-accept removed; confirmations imported
    os.makedirs(f"{root}/review", exist_ok=True)
    with open(f"{root}/review/confirmed_2026Q3.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["station", "cart", "recording_id", "decided_by", "decided_on", "note"])
        for (code, cart), rid in sorted(confirmations.items()):
            it = [x for x in libs[code] if x["cart"] == cart][0]
            note = ""
            if it["cls"] == "rerec":
                note = "2025 re-recording delivered by the supplier, not the original"
            elif it["cls"] == "live":
                note = "live version, length matches"
            w.writerow([code, cart, rid, "NC", crng.choice(["2026-10-12", "2026-10-13", "2026-10-14"]), note])
    write_csv(f"{T}/s8_recording_rights_2026Q3.csv", RR_H, rr_rows(report(sample, "confirmed", "rr")), "|")
    # regressions after s8: auto-accept is gone and the s5/s7 checks pass no confirmation sheet, so the
    # items auto-accept used to match are pending (reported as in the library, ISRC blank)
    _saved = dict(confirmations)
    confirmations.clear()
    write_csv(f"{T}/s5_recording_rights_2026Q3_after_s8.csv", RR_H, rr_rows(report(sam_sf, "confirmed", "rr")), "|")
    write_csv(f"{T}/s5_performing_right_2026Q3_after_s8.csv", PR_H, pr_rows(report(q3sf, "confirmed", "pr")))
    write_csv(f"{T}/s7_recording_rights_2026Q3_after_s8.csv", RR_H, rr_rows(report(sample, "confirmed", "rr")), "|")
    confirmations.update(_saved)
    pend = [{"station": c, "cart": k} for c, k in pending_left]
    json.dump({"pending": pend, "rerec": [{"cart": i["cart"], "wrong_id": i["match"], "wrong_isrc": by_id[i["match"]]["isrcs"][0],
                                          "right_id": i["actual"]["id"], "right_isrc": i["actual"]["isrcs"][0], "title": i["rec"]["title"],
                                          "sample_plays": len([p for p in sample if p["item"] is i]),
                                          "sample_secs": sum(p["dur"] for p in sample if p["item"] is i)}
                                         for i in libs["SLT"] if i["cls"] == "rerec"]},
              open(f"{T}/s8_review.json", "w"), indent=1)
    # s9: a year of four stations
    if True:
        yr = [p for p in plays if p["tag"] in ("year", "q3") and "2025-10-01" <= p["date"] <= "2026-09-30"]
        ytot = []
        for code in STATIONS:
            ps = [p for p in yr if p["station"] == code and p["music"]]
            ytot.append([code, len(ps), sum(p["dur"] for p in ps)])
        write_csv(f"{T}/s9_year_totals.csv", ["station", "music_plays", "music_seconds"], ytot)
        json.dump({"items": len(yr), "music": sum(1 for p in yr if p["music"])}, open(f"{T}/s9_year.json", "w"))

    # s10: recording-rights v2 (census, society station ids, ISO 8601 durations, trailer)
    sid = {"SLT": "RS-004417", "FEL": "RS-004418", "KST": "RS-005102", "LWD": "RS-005103"}
    v2 = report(q3, "confirmed", "rr")

    def iso_dur(s):
        h, m, sec = s // 3600, s % 3600 // 60, s % 60
        return "PT" + (f"{h}H" if h else "") + (f"{m}M" if m else "") + (f"{sec}S" if sec or not (h or m) else "")
    v2rows = [[sid[a["station"]], a["isrc"], a["title"], a["artist"], a["plays"], iso_dur(a["secs"])] for a in v2]
    v2rows.append(["TRAILER", len(v2), sum(a["plays"] for a in v2), sum(a["secs"] for a in v2), "", ""])
    write_csv(f"{T}/s10_recording_rights_v2_2026Q3.csv", ["StationId", "ISRC", "RecordingTitle", "MainArtist", "Plays", "Duration"], v2rows)
    json.dump({"rows": len(v2), "plays": sum(a["plays"] for a in v2), "secs": sum(a["secs"] for a in v2), "station_ids": sid},
              open(f"{T}/s10_v2.json", "w"), indent=1)

    # ---------------------------------------------------------------- societies, notes, check inputs
    soc = f"{root}/societies"
    os.makedirs(soc, exist_ok=True)
    json.dump({"society": "performing-right", "return": "quarterly music use, census of all plays", "file": "CSV, UTF-8, comma, header row",
               "group_by": "station + recording (or cart when the recording is not identified)",
               "identified": "title, artist and ISRC as the reference catalogue credits the recording; otherwise as logged / in the station library, ISRC blank",
               "columns": [{"header": "Station", "field": "station_name"}, {"header": "Title", "field": "title"},
                           {"header": "Artist", "field": "artist"}, {"header": "ISRC", "field": "isrc", "blank_when_unknown": True},
                           {"header": "Plays", "field": "plays"}, {"header": "Total Duration", "field": "total_seconds", "format": "hh:mm:ss"}],
               "sort": ["station_name", "title"]}, open(f"{soc}/performing_right_layout.json", "w"), indent=2)
    json.dump({"society": "recording-rights", "version": 1, "return": "quarterly, sample basis: only the sample weeks in the society's letter",
               "file": "pipe-delimited text, UTF-8, header row", "delimiter": "|",
               "group_by": "station + recording (or cart when the recording is not identified)",
               "identified": "title, featured artist and ISRC as the reference catalogue credits the recording; otherwise as logged / in the station library, ISRC blank",
               "columns": [{"header": "Station Code", "field": "station_code"}, {"header": "ISRC", "field": "isrc"},
                           {"header": "Recording Title", "field": "title"}, {"header": "Featured Artist", "field": "artist"},
                           {"header": "Play Count", "field": "plays"}, {"header": "Seconds", "field": "total_seconds"}]},
              open(f"{soc}/recording_rights_layout_v1.json", "w"), indent=2)
    with open(f"{soc}/recording_rights_letter_2026Q3.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("Music reporting: sample weeks for the July-September 2026 quarter\n\n"
                "Dear licensee,\n\nFor the quarter 1 July - 30 September 2026 please report every sound recording broadcast in the\n"
                "following sample weeks (Monday to Sunday, UK time):\n\n  - week commencing Monday 13 July 2026\n"
                "  - week commencing Monday 24 August 2026\n\nPlease use the pipe-delimited layout (version 1) and report each "
                "recording once per station with\nits total play count and total seconds broadcast in the sample weeks. Where you "
                "cannot identify the\nrecording, report the title and artist as logged and leave the ISRC blank.\n\n"
                "Returns are due within 30 days of the quarter end.\n\nMusic Reporting Team\n")
    # the society's new matching terms (s8): no automated title matching on lines it receives
    with open(f"{soc}/recording_rights_matching_terms_2026.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("Identification of sound recordings in music returns: revised terms from the 2026Q3 return\n\n"
                "Dear licensee,\n\nFrom the July-September 2026 return onwards we identify unmatched lines ourselves. Please send\n"
                "every line for which your station library holds no ISRC with the title and artist as logged and the\n"
                "ISRC blank, unless a named person at your station has checked the recording and confirmed the ISRC.\n"
                "Identifications made by software alone (title, artist and length matching) are no longer accepted:\n"
                "an ISRC on such a line must come from your library or from a confirmation you can show us on request\n"
                "(who confirmed it and when).\n\n"
                "Lines with an ISRC taken from your own library are not affected.\n\n"
                "If you have already prepared the 2026Q3 return, please check it against these terms before sending.\n\n"
                "Music Reporting Team\n")
    json.dump({"society": "recording-rights", "version": 2, "from_quarter": "2026Q4",
               "transition": "the 2026Q3 return may be sent in version 1 (sample) and must also be sent in version 2 as a trial",
               "return": "census of all plays in the quarter (no sample weeks)", "file": "CSV, UTF-8, comma, header row, trailer row",
               "station_ids": sid,
               "columns": [{"header": "StationId", "field": "society_station_id"}, {"header": "ISRC", "field": "isrc"},
                           {"header": "RecordingTitle", "field": "title"}, {"header": "MainArtist", "field": "artist"},
                           {"header": "Plays", "field": "plays"}, {"header": "Duration", "field": "total_seconds", "format": "ISO 8601 duration, e.g. PT1H2M5S"}],
               "trailer": "TRAILER,<number of data rows>,<sum of Plays>,<sum of seconds>,,"},
              open(f"{soc}/recording_rights_layout_v2.json", "w"), indent=2)
    with open(f"{soc}/recording_rights_v2_notice.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("Change to music reporting from the October-December 2026 quarter\n\n"
                "From 2026Q4 we move every licensee to census reporting: every recording broadcast in the quarter, not\n"
                "sample weeks. The new layout (version 2) is attached as recording_rights_layout_v2.json. It identifies the\n"
                "station by the licence id we issued (not your own code), gives total duration as an ISO 8601 duration\n"
                "and ends with a trailer row so that we can confirm the file arrived complete.\n\n"
                "During the transition please send your 2026Q3 return in version 1 as usual, and the same quarter again\n"
                "in version 2 so that we can test our intake. Version 1 is withdrawn after the 2026Q3 return.\n\n"
                "Licence ids: Saltwick Radio RS-004417, Fellside 103 RS-004418, Kirkstead 97.9 RS-005102,\n"
                "Lowdale Radio RS-005103.\n\nMusic Reporting Team\n")
    notes = f"{root}/notes"
    os.makedirs(notes, exist_ok=True)
    with open(f"{notes}/stations.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("Stations (all UK time, Europe/London)\n\n")
        for code, st in STATIONS.items():
            f.write(f"{code}  {st['name']:<16} playout: {st['system']}\n")
        f.write("\nMusic categories (everything else is not music: idents, sweepers, ads, news, links, promos)\n"
                "  SLT: MUS-A MUS-B MUS-C MUS-G\n  FEL: CURRENT RECURRENT GOLD\n  KST: MUS\n  LWD: HIT MUSIC OLDIE\n\n"
                "Exports land in logs/<code>/ once a day. SLT = one CSV per day (semicolons, d/m/y). FEL = one TSV per day\n"
                "(EVNO = running event number in the day). KST and LWD came with the August 2026 takeover.\n")
    with open(f"{notes}/KST_log_layout.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("Kirkstead as-run file layout (copied from the binder next to the old automation PC)\n\n"
                "One file per BROADCAST DAY: BDyyyymmdd.LOG, 06:00:00 to 05:59:59 the next morning.\n"
                "Line 1 header, line 2 dashes, last line 'END OF DAY' with the event count. Windows-1252, CRLF.\n\n"
                "cols  1-6   start time HHMMSS (local)\n"
                "cols  8-13  cart (left aligned)\n"
                "cols 15-54  title, upper case, cut at 40\n"
                "cols 56-85  artist, upper case, cut at 30\n"
                "cols 87-90  length MMSS\n"
                "cols 92-94  type: MUS music, JIN jingle, ADV advert, NWS news, LNK link, PRO promo\n")
    # check-only inputs
    os.makedirs(args.check_inputs, exist_ok=True)
    with open(f"{args.check_inputs}/SLT_2026-07-21_cut.csv", "w", encoding="utf-8-sig", newline="") as f:
        src = open(f"{root}/logs/SLT/2026-07-21.csv", encoding="utf-8-sig").read()
        f.write(src[: len(src) // 3].rsplit("\r\n", 1)[0][:-7])
    with open(f"{args.check_inputs}/auto_accept_config.json", "w") as f:
        json.dump({"matching": {"auto_accept": True, "auto_accept_threshold": 0.9}}, f, indent=2)


if __name__ == "__main__":
    main()
