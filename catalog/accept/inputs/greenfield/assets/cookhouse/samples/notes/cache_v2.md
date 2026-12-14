# Cache entries v2 (Mathieu Roy, April 2026)

Why: we want to see what an entry is (cookhouse cache explain), and the Québec City office still runs the older
cookhouse for two more months on the same team drive.

- New entries are written as DIR/v2/<key[0:2]>/<key>.ckh2 (same key as v1):
  "CKH2", u16 header length, header (UTF-8 lines: kind=, platform=, source=, dep= lines, locale=, tool=cookhouse
  <version>), u32 payload length, payload, 32-byte SHA-256 of header + payload.
- v1 entries (DIR/<key[0:2]>/<key>.ckh) are still read on lookup (after v2) and never rewritten or deleted: the
  older cookhouse keeps using them.
- An entry whose magic is neither CKH1 nor CKH2 (someone's experimental branch wrote CKH3) is a miss: leave the file
  alone, cook, write the v2 entry, and warn once per run.
- A corrupt entry of either version is a miss as well (as in the v1 verification).
