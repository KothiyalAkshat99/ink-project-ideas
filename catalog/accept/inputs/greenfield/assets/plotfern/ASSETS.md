# plotfern assets (more50 #12)

All own work, CC0: written by hand or made by `gen/make.py` (Python standard library, fixed formulas and seeds, no clock, no network) with the reference model `gen/fernmodel.py`
(exact fractions for hidden lines). HP-GL commands IN, SP, PU, PD are public knowledge; the plotter's quirks here (200 characters, the waiting line, CAN) are defined in Paloma's own pages.

Regenerate, from this folder: `python3 -I gen/make.py` (about 10 s). `gen/refcli.py` is the command line over the model used to run the checks.

| Files | What | Sessions |
|---|---|---|
| `samples/docs/<topic>/*` | her pages, one folder per session topic | s1-s10 |
| `samples/sketches/<nn-topic>/*.fern` | her sketches: milpa, fret, fern, agaves, rain, furrows, triptych, village, night, spiral, marigolds | s1-s10 |
| `check_inputs/s*/` | sketches and scripts only the checks use | s1-s9 |
| `check_inputs/lists/*.txt` | strokes of the reference, one per line: `pen x,y x,y ...` in mm | s1-s9 |
| `check_inputs/tools/plottool.py` | reads SVG and HP-GL, compares, measures, plays the plotter | all |
| `truth/` | list of parts, studio logs, the reference's travel table | s4, s7, s9 |
