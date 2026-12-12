# portcalls assets — Rafael's AIS folders

Real data: NOAA Office for Coastal Management / BOEM **Marine Cadastre AIS** daily files for 2023-01-01 … 2023-01-08
(`https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_01_DD.zip`, all US waters, ~300 MB each), downloaded
2026-12-12. Public domain (US government data; Marine Cadastre states no restrictions on use). Each zip was cut once by
`gen/cut.py` to the harbour box (29.95–30.80 N, 88.30–87.85 W) and AIS ship types 70–89 (cargo, tanker); the cuts are
committed as `samples/ais/AIS_2023_01_DD_mobile.csv`. The zips themselves are not kept. Vessel names, MMSIs, IMO numbers
and call signs are those broadcast by the ships (public AIS).

sha256 of the downloaded zips:
```
f94dd08fa89c9c1947653da8f5930efc9aca8d48cb4802c4ba1bc67aab7abcb5  AIS_2023_01_01.zip
8c6a1bc03ca68ab4bb6b9e59c1cee11aa184efb28aeb48257f03c21a82525ee2  AIS_2023_01_02.zip
992c96e712dc637478926e6fb6fcc563a6d0734a083e6e6c18b289c1cb40db27  AIS_2023_01_03.zip
f0efd02dc130b8846614d4dc1a44129088abe55bcccebb24447f8ae670693803  AIS_2023_01_04.zip
a403da35e18f0353ed30b06c5ca12f3b75d5ae1412b67512f0c710a3dc23d154  AIS_2023_01_05.zip
f7a4fd6a8f52c40cd0f97c9d48a7506d4b29651fb1c5f454da088bc957df72e1  AIS_2023_01_06.zip
602fe3a0501f070feefb153811de1f7e8702bafe398091db99be0add8806215a  AIS_2023_01_07.zip
2464ff7f273ad15de9ef6c348fd85ba899aac9e74ec7a7d54ac233773ab48607  AIS_2023_01_08.zip
```

sha256 of the committed cuts:
```
234ecaea434035b6c1be555613772193e2bf9901a1b423fc764d31fd43e2f83a  AIS_2023_01_01_mobile.csv
525263f3cbd6a1946fd2ef5c9613f4ff740cdca2ab3c19afa4164364235cb31c  AIS_2023_01_02_mobile.csv
3f1dabb8f6a15d2a573739290aea3618f92d4d01de4a7c5f219431bbd146eea5  AIS_2023_01_03_mobile.csv
606932c4f3428280e9d289eb1d9ea0f835d8b88e15e42312487989bd95798a79  AIS_2023_01_04_mobile.csv
c1232b9ae6ba7c166f714661e69440fae82459e8811ad5c8a949a86321567981  AIS_2023_01_05_mobile.csv
29065a93dc797ea471ac1e60b5ffc7cad56782f7ebb43476fa56e4462a929bbf  AIS_2023_01_06_mobile.csv
3ca64571b50c632909dece75317fb51fb52ed270698d817ddc13b913c2c5baf1  AIS_2023_01_07_mobile.csv
ef6e9a13ff4ea6041bb55428e01256230ae64ba4477df5a992ec8c93dbcb5349  AIS_2023_01_08_mobile.csv
```

`gen/build_all.py` (stdlib only, deterministic, ~45 s with the year; `--no-year` skips it) writes everything else from
the committed cuts; `gen/ref.py` is the reference calculation (cleaning, visits/stays, calls, occupancy, jump filter,
dated zones) and `gen/zones.py` holds the persona's polygons.

## Files

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/ais/AIS_2023_01_01_mobile.csv` … `_03` | 32 vessels, 32 790 positions after cleaning; one SOG 102.3 row, one duplicate timestamp | s1 | Marine Cadastre (real) | public domain | 3.8 MB | gen/cut.py |
| `samples/zones/berths_anchorages.geojson` | 19 berth and 2 anchorage rectangles drawn over the real moored and anchored clusters | s2 | synthetic | CC0 | 6 KB | build_all.py |
| `samples/ais/AIS_2023_01_04_mobile.csv`, `_05` | register, occupancy | s3 | real | public domain | 2.4 MB | gen/cut.py |
| `samples/ais/AIS_2023_01_06_mobile.csv` … `_08` | UNI SUNSHINE (13 min in P2-W) and POTINA (7 min in MS-3) slow briefly in a neighbouring polygon | s4 | real | public domain | 3.7 MB | gen/cut.py |
| `samples/ais_year/AIS_2023_MM_DD_mobile.zip` × 365 | the eight real days replayed in 8-day blocks, MMSIs shifted per block; **gitignored** | s6, s9 | derived | public domain | 54 MB | build_all.py |
| `samples/receiver/aivdm_2023-01-06.log` … `_08` | days 6–8 encoded as AIVDM type 1 + two-sentence type 5 with `\c:` tag blocks; six planted jumps into CT-1 | s8 | derived + synthetic | public domain | 2.3 MB | build_all.py |
| `samples/zones/berths_anchorages_2023-02-edit.geojson`, `samples/notes/nw12_merge_2023-02.txt` | NW-1 + NW-2 → NW-12 | s9 | synthetic | CC0 | 6 KB | build_all.py |
| `samples/zones/berths_anchorages_versions.geojson`, `samples/notes/p2w_split_2023-01-05.txt` | P2-W → P2-W1/P2-W2 from 2023-01-05 | s10 | synthetic | CC0 | 7 KB | build_all.py |
| `check_inputs/ais_jump_GHAT_2023-01-06.csv` | GHAT's real day 6 with one position thrown into CT-1; never staged | s4 | derived | public domain | 0.1 MB | build_all.py |
| `truth/portcalls.json` | per-session truth (year totals computed per 8-day block) | all | gen/ref.py | — | 64 KB | build_all.py |
