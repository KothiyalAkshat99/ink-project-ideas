"""Season data for fixturegen: fictional clubs, venues, bases and the 2026 calendar (seeded, stdlib).

Clubs, venues and people are invented. Town and suburb names are real places, used only as travel origins; the
travel minutes are computed from approximate coordinates (a road factor and two speeds), not taken from any map
service. NZ public holidays 2026 (incl. Matariki on Friday 10 July) and the 2026 state school terms are public facts.
"""
from __future__ import annotations

import csv
import io
import math
import unicodedata

# base: (lat, lon, side)  side N = north of the Waitematā (Northland, North Shore), W = west, S = isthmus/south
BASES = {
    "Kaitāia": (-35.115, 173.263, "N"),
    "Kerikeri": (-35.228, 173.947, "N"),
    "Kaikohe": (-35.407, 173.799, "N"),
    "Whangārei": (-35.725, 174.323, "N"),
    "Dargaville": (-35.940, 173.869, "N"),
    "Warkworth": (-36.399, 174.663, "N"),
    "Ōrewa": (-36.587, 174.694, "N"),
    "Albany": (-36.727, 174.700, "N"),
    "Takapuna": (-36.788, 174.770, "N"),
    "Glenfield": (-36.779, 174.721, "N"),
    "Kumeū": (-36.777, 174.556, "W"),
    "Henderson": (-36.880, 174.630, "W"),
    "Te Atatū": (-36.846, 174.650, "W"),
    "Ponsonby": (-36.853, 174.742, "S"),
    "Ellerslie": (-36.898, 174.808, "S"),
    "Ōtāhuhu": (-36.938, 174.840, "S"),
    "Māngere": (-36.968, 174.799, "S"),
    "Howick": (-36.897, 174.925, "S"),
    "Manurewa": (-37.023, 174.896, "S"),
    "Papakura": (-37.065, 174.944, "S"),
    "Pukekohe": (-37.200, 174.902, "S"),
}

REGION = {
    "Kaitāia": "Northland", "Kerikeri": "Northland", "Kaikohe": "Northland", "Whangārei": "Northland",
    "Dargaville": "Northland", "Warkworth": "North Harbour", "Ōrewa": "North Harbour", "Albany": "North Harbour",
    "Takapuna": "North Harbour", "Glenfield": "North Harbour", "Kumeū": "Waitākere", "Henderson": "Waitākere",
    "Te Atatū": "Waitākere", "Ponsonby": "Auckland", "Ellerslie": "Auckland", "Howick": "Auckland",
    "Ōtāhuhu": "Counties Manukau", "Māngere": "Counties Manukau", "Manurewa": "Counties Manukau",
    "Papakura": "Counties Manukau", "Pukekohe": "Counties Manukau",
}

# venue id: name, base-like location, region, surface, courts, Saturday starts, wed starts
VENUES = {
    "WHG": ("Pōhutukawa Courts", "Whangārei", "Northland", "outdoor", 6, "09:00 10:00 11:00 12:00 13:00 14:00", ""),
    "ALB": ("Kōwhai Arena", "Albany", "North Harbour", "indoor", 3,
            "09:00 10:00 11:00 12:00 13:00 14:00 15:00 16:00", "15:40 16:00 16:20 16:40 17:00 17:20 17:40 18:00"),
    "RAN": ("Rānui Courts", "Henderson", "Waitākere", "outdoor", 5, "09:00 10:00 11:00 12:00 13:00 14:00", ""),
    "ELL": ("Mānuka Courts", "Ellerslie", "Auckland", "outdoor", 8, "09:00 10:00 11:00 12:00 13:00 14:00",
            "15:40 16:00 16:20 16:40 17:00 17:20"),
    "MNG": ("Ara Moana Indoor Centre", "Māngere", "Counties Manukau", "indoor", 2,
            "09:00 10:00 11:00 12:00 13:00 14:00 15:00 16:00", "15:40 16:00 16:20 16:40 17:00 17:20 17:40 18:00"),
}

CLUBS = [  # code, name, base
    ("KOT", "Kōtare Netball Club", "Kaitāia"),
    ("WAI", "Te Waiariki Netball", "Kerikeri"),
    ("TUI", "Kaikohe Tūī Netball", "Kaikohe"),
    ("POH", "Pōhutukawa Netball Club", "Whangārei"),
    ("KER", "Kererū Netball Whangārei", "Whangārei"),
    ("RAU", "Kaipara Raupō Netball", "Dargaville"),
    ("KAH", "Mahurangi Kāhu Netball", "Warkworth"),
    ("TAK", "Ōrewa Tākapu Netball", "Ōrewa"),
    ("KHK", "Albany Kahikatea Netball", "Albany"),
    ("MOA", "Takapuna Moana Netball", "Takapuna"),
    ("RUR", "Glenfield Ruru Netball", "Glenfield"),
    ("KAW", "Kumeū Kawakawa Netball", "Kumeū"),
    ("HAR", "Te Atatū Harakeke Netball", "Te Atatū"),
    ("TOT", "Henderson Tōtara Netball", "Henderson"),
    ("RAT", "Ponsonby Rātā Netball", "Ponsonby"),
    ("MAN", "Ellerslie Mānuka Netball", "Ellerslie"),
    ("NHW", "Ōtāhuhu Ngā Hau e Whā Netball", "Ōtāhuhu"),
    ("ARA", "Māngere Te Ara Netball", "Māngere"),
    ("KHW", "Howick Kōwhai Netball", "Howick"),
    ("RWA", "Manurewa Tūmanako Netball", "Manurewa"),
    ("PIW", "Papakura Pīwakawaka Netball", "Papakura"),
    ("RGI", "Pukekohe Rangiātea Netball", "Pukekohe"),
]

HOLIDAYS_2026 = [
    ("2026-01-01", "New Year's Day", "N"), ("2026-01-02", "Day after New Year's Day", "N"),
    ("2026-01-26", "Auckland Anniversary Day", "N"), ("2026-02-06", "Waitangi Day", "N"),
    ("2026-04-03", "Good Friday", "N"), ("2026-04-06", "Easter Monday", "N"), ("2026-04-25", "ANZAC Day", "N"),
    ("2026-04-27", "ANZAC Day (observed)", "N"), ("2026-06-01", "King's Birthday", "N"),
    ("2026-07-10", "Matariki", "Y"), ("2026-10-26", "Labour Day", "N"), ("2026-12-25", "Christmas Day", "N"),
    ("2026-12-28", "Boxing Day (observed)", "N"),
]
TERMS_2026 = [(1, "2026-02-02", "2026-04-02"), (2, "2026-04-20", "2026-07-03"), (3, "2026-07-20", "2026-09-25"),
              (4, "2026-10-12", "2026-12-16")]


def hav(a, b):
    la1, lo1 = map(math.radians, a)
    la2, lo2 = map(math.radians, b)
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def travel_minutes(base, venue_id):
    b = BASES[base]
    vb = BASES[VENUES[venue_id][1]]
    km = hav(b[:2], vb[:2]) * 1.3
    speed = 85 if km > 60 else (55 if km > 20 else 35)
    mins = 10 + km / speed * 60
    side_v = vb[2]
    bridge = (b[2] == "N" and side_v == "S") or (b[2] == "S" and side_v == "N")
    if bridge:
        mins += 12
    return int(round(mins)), bridge


def csv_text(head, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(head)
    w.writerows(rows)
    return buf.getvalue()


def nfd(s):
    return unicodedata.normalize("NFD", s)
