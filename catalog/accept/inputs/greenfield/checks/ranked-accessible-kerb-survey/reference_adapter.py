# Reference CLI adapter for kerbside (ranked-accessible-kerb-survey), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every command and flag
# below is a GUESS (kerbside import/list/flagged/approx/show/match/conflicts/redact/priority/pack/tracker-csv).
import os

BUILD = "npm run build --if-present"
EXE = ["node", "dist/cli.js"]          # GUESS: tsc output; `npx tsx src/cli.ts` is the other common layout


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _store(ctx, files, streets, name="store"):
    store = os.path.join(ctx.out, name)
    os.makedirs(store, exist_ok=True)
    ctx.run(EXE + ["import", "--store", store, "--streets", streets] + list(files))   # GUESS
    return store


def act_list_survey(ctx, files, streets):
    s = _store(ctx, files, streets)
    r = ctx.run(EXE + ["list", "--store", s])
    imp = ctx.calls[-2] if len(ctx.calls) > 1 else {}
    r["result"] = (imp.get("out") or "") + (imp.get("err") or "") + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_over_limit(ctx, files, streets):
    return _both(ctx.run(EXE + ["flagged", "--store", _store(ctx, files, streets)]))


def act_approximate(ctx, files, streets):
    return _both(ctx.run(EXE + ["approx", "--store", _store(ctx, files, streets)]))


def act_crossing(ctx, files, streets, ref):
    return _both(ctx.run(EXE + ["show", ref, "--store", _store(ctx, files, streets)]))


def act_match_previous(ctx, files, streets, previous):
    return _both(ctx.run(EXE + ["match", "--previous", previous, "--store", _store(ctx, files, streets)]))


def act_conflicts(ctx, files, streets):
    return _both(ctx.run(EXE + ["conflicts", "--store", _store(ctx, files, streets)]))


# Measurement only (not the product): decodes original and exported JPEGs with the project's own jpeg-js and prints
# per box the mean absolute difference inside the (clipped) box and outside every box by more than 12 px.
MEASURE_JS = r"""
const fs = require('fs'), path = require('path');
const jpeg = require(path.join(process.cwd(), 'node_modules', 'jpeg-js'));
const [boxesCsv, origDir, outDir] = process.argv.slice(2);
const rows = fs.readFileSync(boxesCsv, 'utf8').trim().split(/\r?\n/).slice(1).map(l => l.split(','));
const written = [];
(function walk(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f);
  if (fs.statSync(p).isDirectory()) walk(p); else if (/\.jpe?g$/i.test(f)) written.push(p); } })(outDir);
const byName = {}; for (const p of written) byName[path.basename(p)] = p;
const per = {}; for (const r of rows) (per[r[0]] = per[r[0]] || []).push(r.slice(1, 5).map(Number));
const lines = [];
for (const [photo, boxes] of Object.entries(per)) {
  if (!byName[photo]) continue;
  const a = jpeg.decode(fs.readFileSync(path.join(origDir, photo)), {useTArray: true});
  const b = jpeg.decode(fs.readFileSync(byName[photo]), {useTArray: true});
  const W = a.width, H = a.height;
  const clip = boxes.map(([x, y, w, h]) => [Math.max(0, x), Math.max(0, y), Math.min(W, x + w), Math.min(H, y + h)]);
  const mad = (test) => { let s = 0, n = 0; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (!test(x, y)) continue; const i = (y * W + x) * 4;
    s += (Math.abs(a.data[i] - b.data[i]) + Math.abs(a.data[i+1] - b.data[i+1]) + Math.abs(a.data[i+2] - b.data[i+2])) / 3; n++; }
    return n ? s / n : 0; };
  const outside = mad((x, y) => clip.every(([x0, y0, x1, y1]) => x < x0 - 12 || x >= x1 + 12 || y < y0 - 12 || y >= y1 + 12));
  clip.forEach(([x0, y0, x1, y1], k) => {
    const inside = mad((x, y) => x >= x0 && x < x1 && y >= y0 && y < y1);
    lines.push(`${photo} box${k + 1} inside=${inside.toFixed(1)} outside=${outside.toFixed(2)}`); });
}
lines.push('exported: ' + Object.keys(byName).sort().join(' '));
console.log(lines.join('\n'));
"""


def act_redact_photos(ctx, files, streets, boxes, photos_dir):
    store = _store(ctx, files, streets)
    out = os.path.join(ctx.out, "redacted")
    os.makedirs(out, exist_ok=True)
    r = ctx.run(EXE + ["redact", "--store", store, "--boxes", boxes, "--out", out])
    if r["rc"] != 0:
        return _both(r)
    m = ctx.run(["node", "-e", MEASURE_JS, boxes, photos_dir, out])
    m["result"] = m.get("out") or ""
    return m


def act_priority(ctx, files, streets, sites, output, programme=None):
    store = _store(ctx, files, streets)
    o = {k: os.path.join(ctx.out, f) for k, f in
         (("list", "priority.csv"), ("unknown", "unranked.csv"), ("svg", "priority.svg"), ("geojson", "priority.geojson"))}
    r = ctx.run(EXE + ["priority", "--store", store, "--sites", sites, "--csv", o["list"], "--unknown", o["unknown"],
                       "--svg", o["svg"], "--geojson", o["geojson"]])
    r["result"] = ctx.read(o[output]) if os.path.exists(o[output]) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_survey_pack(ctx, files, streets, street_names):
    store = _store(ctx, files, streets)
    pack = os.path.join(ctx.out, "pack.gpkg")
    args = EXE + ["pack", "--store", store, "-o", pack]
    for n in street_names:
        args += ["--street", n]
    ctx.run(args)
    store2 = _store(ctx, [pack], streets, "store2")
    return _both(ctx.run(EXE + ["list", "--store", store2]))


def act_tracker_csv(ctx, files, streets):
    return _both(ctx.run(EXE + ["tracker-csv", "--store", _store(ctx, files, streets)]))


def act_read_readme(ctx):
    return _both(ctx.run(["cat", "README.md"]))


def act_run_tests(ctx):
    return ctx.run(["npx", "vitest", "run"], timeout=600)
