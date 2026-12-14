# edigate assets — Mirela's EDI share

`gen/build_all.py` (stdlib only, deterministic) copies the directory definitions from `gen/src/` into
`samples/directories/` and writes every interchange, guide and note plus `truth/edigate.json`. Truth comes from the
reference reader/validator in `gen/edi.py` (tokenizer, greedy group matching, element checks, guide overlay).
Regenerate: `python3 -I gen/build_all.py` (about 20 s).

## Real source

UN/EDIFACT directory definitions D96A, D01B, D16B (segments, composites, code lists, IFTMIN/IFTSTA/DESADV structures)
and service segments for syntax 3 and 4, as XML from **php-edifact/edifact-mapping**
(https://github.com/php-edifact/edifact-mapping, commit c875cda084bcfa6d885652756077464c12d78c72, files under
`src/Mapping/<version>/`), downloaded 2026-12-12. Licence: LGPL-3.0 (`LICENSE_edifact-mapping.txt` shipped beside the
files); the content is the UN/EDIFACT standard published by UNECE, free of charge. UNECE's own directory downloads
(service.unece.org, unece.org/fileadmin) answered 403 to automated requests, so the XML derivation is used.

sha256 of the downloaded files:
```
b30b86f687c10772ca1ffa9130c663b7400f4cd11865da13d73e59f3cdb3360b  ./D01B/codes.xml
edff09179829e7b133dbce7683a8137b122b0f422bfe037270460639b7e6f578  ./D01B/desadv.xml
76b5b943f83db6f60d5c1263428ca30c1116204900bfd75e9b1d2d9cf064befa  ./D01B/iftmin.xml
0ed766768131c15ae2b78ec1d2a6dc06a514d4649d43da8b70785eec775df9f1  ./D01B/iftsta.xml
37d451f1f92f8ebe31ce7fd7833c28ba1df60b99d991e1c0fd98d3f8fd38b016  ./D01B/segments.xml
c2ea387a5377cae519684bc7da0e8c2d7174ae75019922bcd8dab1235270c6c4  ./D16B/codes.xml
38038816c37320abb474aec6faed4b620fb78735ea4115cf804ec8e566751706  ./D16B/desadv.xml
8a8c7fd90c38d52fcc198e3ce32ab7368de05817a873f0a98f6df5b52f33cc4c  ./D16B/iftmin.xml
8c4d6104ea2a8420c087f988bafc6283624ffb221d66afd67c6f6dd369cd41f1  ./D16B/iftsta.xml
d173e8a754eb510dcd991793afa83dca8e34bc83bd5ee8d0924329307cbcfa73  ./D16B/segments.xml
55b499061e8d340cc62458932af624bddc288896d21037bbce539b984048be20  ./D96A/codes.xml
43049b46f1ffb47c8cda84dd7dba0a6f6d8dcc371c8244cfcf5d6b29bbde3cd6  ./D96A/desadv.xml
5687f6e609cdfd77d6afe9fcafbcd415f2f6f06d331d984ac443a21f2f0fe41e  ./D96A/iftmin.xml
d00c0cb56e973105fec052be1d2eb88a38fc20a1b7d507b283dd97f428230730  ./D96A/iftsta.xml
42ab33cd43610fb473138e8d33eb16f988c52b430572689f28e95ae2072d1b0f  ./D96A/segments.xml
f97bc4bb9b7ae8a653941073678b5c7775e8de44a01c3bcc21e7cdc148b90e61  ./LICENSE_edifact-mapping.txt
5865fa024a0c89294f6d2092d49e0dc2588cb10ff49bd1a0ed8b3b705a34de64  ./Service_V3/segments.xml
f4186eb614540d8958e5e15c8894c702e318d2d022eacb61829514c921d158a3  ./Service_V4/segments.xml
```

## Files

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/directories/` | D96A, D01B, D16B, service_V3, service_V4 XML | s2–s10 | php-edifact/edifact-mapping (UNECE content) | LGPL-3.0 | 3.4 MB | copied |
| `samples/interchanges/inbound/20250303/` | 30 interchanges: UNA, one-segment-per-line, 4 broken envelopes | s1 | synthetic | CC0 | 30 KB | build_all.py |
| `samples/interchanges/inbound/20250304/` | 12 IFTMIN interchanges, 6 planted standard errors | s2, s4, s10 | synthetic | CC0 | 15 KB | build_all.py |
| `samples/notes/coded_elements.txt` | her list of the coded elements checked against the directory code lists (added 2026-12-14 by the front-load pass, so the s2 opener can point to it instead of listing them; matches `CHECKED_CODES` in gen/edi.py; samples and truth unchanged) | s2 | synthetic | CC0 | 1 KB | build_all.py |
| `samples/guides/*.yaml`, `samples/interchanges/inbound/20250305/` | her guide files (6) and 28 interchanges with 8 guide violations; v3.2 → v4.0 impact | s3, s4, s6, s7 | synthetic | CC0 | 30 KB | build_all.py |
| `samples/interchanges/inbound/20250310/`, `samples/notes/loughfreight_onboarding.txt` | escaped free text | s5 | synthetic | CC0 | 8 KB | build_all.py |
| `samples/interchanges/inbound/20250317/`, `samples/notes/balticro_migration.txt` | D01B migration | s6 | synthetic | CC0 | 8 KB | build_all.py |
| `samples/guides_all/`, `samples/interchanges/inbound/20250324/` | 60 partner guides and one interchange each | s8 | synthetic | CC0 | 60 KB | build_all.py |
| `samples/interchanges/inbound/20250331/`, `samples/notes/alpentrans_onboarding.txt` | D16B/UNOC:4 in ISO-8859-1; one UNOA file with lowercase | s9 | synthetic | CC0 | 6 KB | build_all.py |
| `samples/interchanges/volume/20250407/` | 2 000 files, 200 000 messages, 822 wrong UNT counts | s10 | synthetic | CC0 | 53 MB, **not committed** | build_all.py |
| `check_inputs/broken_release.edi` | file ending in a release character; never staged | s1 | synthetic | CC0 | 1 KB | build_all.py |
| `truth/edigate.json` | findings per interchange and message, rule hits, diff impact, volume refs | all | gen/edi.py | — | 60 KB | build_all.py |
