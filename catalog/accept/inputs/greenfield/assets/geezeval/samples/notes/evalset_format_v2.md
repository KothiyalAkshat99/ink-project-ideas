# Eval set format v2 (annotation team, Tir 2018 / January 2026)

One JSON Lines file per set, UTF-8. First line is the header object, then one object per text line.

Header: {"format": "geezeval-evalset", "version": 2, "set": "<id>", "created": "<yyyy-mm-dd>",
         "images": "<folder relative to this file or null>"}
Line:   {"id": "<line id>", "page": "<image file or null>", "polygon": [[x, y], ...] or null,
         "lang": "am" | "ti", "region": "body" | "heading" | "caption", "text": "<reference>"}

Differences from v1 (manifest.tsv + pages/):
- language is per line (bilingual books), not per set;
- polygons (four or more points, pixels, y down) instead of x0,y0,x1,y1 boxes;
- page and polygon may be null for text-only sets (archive transcriptions without scans).
v1 sets stay valid. A file whose header says a version other than 1 or 2 must be refused, not guessed.
