Bench run 2025-10-03: store_demo.json appended record by record on the eval board, relay cutting 3V3 at a random
moment. Logic 2 exports: SPI analyser frames (CS enable/disable and bytes) and the VDD_OK digital channel (goes low
when the supply drops below 2.7 V, which is when the flash stops programming). Only the last two programs before the
cut are in the export.
