"""Generate Ines's drafts/, wif/ and plans/ folders for warp-draft plus truth/ (one JSON per session).

Usage (from assets/warp-draft/):  python3 -I gen/gen_warp.py --out .        (< 2 s, pure stdlib, deterministic)
All drafts are original (classic public-domain weave structures: plain weave, 2/2 twill, point twill, rosepath,
log cabin, houndstooth, 8-shaft satin; structures are not copyrightable). WIF files follow the WIF 1.1 layout
(INI sections [WIF] [CONTENTS] [WEAVING] [WARP] [WEFT] [THREADING] [TIE-UP] [TREADLING] [LIFTPLAN] [COLOR PALETTE]
[COLOR TABLE] [WARP COLORS] [WEFT COLORS] [TEXT] [NOTES]) and are written by this script.

Conventions the truth uses (stated by the persona in the idea file):
  text grid: one line per pick, pick 1 on the top line, end 1 at the left; '#' = warp on top, '.' = weft on top.
  rising shed: a cell is warp-up when the end's shaft is among the shafts the pick lifts (tie-up of its treadle, or
  its liftplan row). A sinking-shed WIF (Rising Shed=no) lists the shafts that sink: warp-up = shaft NOT listed.
  floats: runs of equal cells along a pick (weft float: '.' run across ends) or along an end (warp float: '#' run
  down picks), measured in the cloth, i.e. wrapping around the repeat on both axes; a run filling a whole line is
  reported with the line length.
  colour view: each cell shows the code of the colour on top (the end's warp colour if '#', the pick's weft colour
  if '.').
"""
import argparse, json, os, random

# ------------------------------------------------------------------ reference model
def drawdown(threading, tieup, treadling=None, liftplan=None, rising=True):
    rows = []
    picks = liftplan if liftplan is not None else [tieup.get(t, set()) for t in treadling]
    for lifted in picks:
        lifted = set(lifted)
        row = "".join("#" if ((s in lifted) == rising) else "." for s in threading)
        rows.append(row)
    return rows


def tile(rows, nx, ny):
    return [r * nx for r in rows] * ny


def runs_cyclic(line, ch):
    """[(start, length)] of runs of ch in a cyclic line; start 0-based; whole-line run -> (0, len)"""
    n = len(line)
    if ch * n == line:
        return [(0, n)]
    if ch not in line:
        return []
    k = line.index("." if ch == "#" else "#")          # rotate so we start just after a non-ch cell
    out, i = [], 0
    while i < n:
        j = (k + 1 + i) % n
        if line[j] == ch:
            start, ln = j, 0
            while ln < n and line[(start + ln) % n] == ch:
                ln += 1
            out.append((start, ln)); i += ln
        else:
            i += 1
    return out


def floats(rows, threshold=1):
    """all floats >= threshold: dicts(kind weft|warp, length, pick, end) 1-based, start cell of the run"""
    out = []
    for p, row in enumerate(rows):
        for s, ln in runs_cyclic(row, "."):
            if ln >= threshold:
                out.append(dict(kind="weft", length=ln, pick=p + 1, end=s + 1))
    cols = ["".join(r[e] for r in rows) for e in range(len(rows[0]))]
    for e, col in enumerate(cols):
        for s, ln in runs_cyclic(col, "#"):
            if ln >= threshold:
                out.append(dict(kind="warp", length=ln, pick=s + 1, end=e + 1))
    return sorted(out, key=lambda f: (-f["length"], f["kind"], f["pick"], f["end"]))


def colour_view(rows, warp_cols, weft_cols):
    return ["".join(warp_cols[e] if c == "#" else weft_cols[p] for e, c in enumerate(row)) for p, row in enumerate(rows)]


# ------------------------------------------------------------------ her .draft notation (stated in S1)
def draft_text(name, shafts, treadles, threading, tieup, treadling, colours, warp_seq, weft_seq, extra=()):
    lines = ["# %s" % name, "name: %s" % name, "shafts: %d" % shafts, "treadles: %d" % treadles,
             "threading: " + " ".join(map(str, threading)),
             "tieup: " + "; ".join("%d=%s" % (t, ",".join(map(str, sorted(s)))) for t, s in sorted(tieup.items())),
             "treadling: " + " ".join(map(str, treadling)),
             "colours: " + ", ".join("%s=%s %s" % (k, v[0], v[1]) for k, v in colours.items()),
             "warp colours: " + warp_seq, "weft colours: " + weft_seq]
    return "\n".join(lines + list(extra)) + "\n"


def expand_seq(seq, n):
    """'4N 4C' or 'NNCC' -> per-thread codes, repeated to n"""
    out = []
    for tok in seq.split():
        num = "".join(ch for ch in tok if ch.isdigit())
        code = tok[len(num):]
        out += [code] * int(num) if num else list(code)
    return [out[i % len(out)] for i in range(n)]


NAVY, CREAM, GOLD, RUST, NAT = ("navy", "#1f2a44"), ("cream", "#f3ead8"), ("gold", "#c9a227"), ("rust", "#a4452c"), ("natural", "#e8e0cc")


def wif(title, shafts, treadles, threading, tieup=None, treadling=None, liftplan=None, rising=True, palette=None,
        rng_max=255, warp_cols=None, weft_cols=None, notes=(), private=None, unknown=None, drop=(), crlf=False,
        warp_units="Inches", spacing=0.05, src=("Fiberworks PCW", "4.2")):
    secs = []
    contents = ["WEAVING", "WARP", "WEFT", "THREADING", "TEXT"]
    contents += ["LIFTPLAN"] if liftplan is not None else ["TIE-UP", "TREADLING"]
    if palette:
        contents += ["COLOR PALETTE", "COLOR TABLE", "WARP COLORS", "WEFT COLORS"]
    if notes:
        contents.append("NOTES")
    head = ["[WIF]", "Version=1.1", "Date=April 20, 1997", "Developers=wif@mhsoft.com", "Source Program=%s" % src[0],
            "Source Version=%s" % src[1], "", "[CONTENTS]"] + ["%s=true" % c for c in contents] + [""]
    secs += ["[TEXT]", "Title=%s" % title, "Author=Ines", ""]
    secs += ["[WEAVING]", "Shafts=%d" % shafts, "Treadles=%d" % treadles, "Rising Shed=%s" % ("true" if rising else "false"), ""]
    nw, nf = len(threading), len(liftplan if liftplan is not None else treadling)
    secs += ["[WARP]", "Threads=%d" % nw, "Units=%s" % warp_units, "Spacing=%s" % spacing, "Thickness=0.02"]
    secs += (["Color=1"] if palette else []) + [""]
    secs += ["[WEFT]", "Threads=%d" % nf, "Units=%s" % warp_units, "Spacing=%s" % spacing, "Thickness=0.02"]
    secs += (["Color=2"] if palette else []) + [""]
    if "THREADING" not in drop:
        secs += ["[THREADING]"] + ["%d=%d" % (i + 1, s) for i, s in enumerate(threading)] + [""]
    if liftplan is not None:
        secs += ["[LIFTPLAN]"] + ["%d=%s" % (i + 1, ",".join(map(str, sorted(r)))) for i, r in enumerate(liftplan)] + [""]
    else:
        secs += ["[TIE-UP]"] + ["%d=%s" % (t, ",".join(map(str, sorted(s)))) for t, s in sorted(tieup.items())] + [""]
        secs += ["[TREADLING]"] + ["%d=%d" % (i + 1, t) for i, t in enumerate(treadling)] + [""]
    if palette:
        secs += ["[COLOR PALETTE]", "Entries=%d" % len(palette), "Form=RGB", "Range=0,%d" % rng_max, ""]
        secs += ["[COLOR TABLE]"] + ["%d=%s" % (i + 1, ",".join(str(round(c * rng_max / 255)) for c in rgb)) for i, rgb in enumerate(palette)] + [""]
        secs += ["[WARP COLORS]"] + ["%d=%d" % (i + 1, c) for i, c in enumerate(warp_cols) if c != 1] + [""]
        secs += ["[WEFT COLORS]"] + ["%d=%d" % (i + 1, c) for i, c in enumerate(weft_cols) if c != 2] + [""]
    if notes:
        secs += ["[NOTES]"] + ["%d=%s" % (i + 1, n) for i, n in enumerate(notes)] + [""]
    if private:
        secs += private + [""]
    if unknown:
        secs += unknown + [""]
    text = "\n".join(head + secs)
    return text.replace("\n", "\r\n") if crlf else text


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def wr(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def grid(rows):
    return "\n".join(rows)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = os.path.abspath(ap.parse_args().out)
    S = os.path.join(out, "samples")
    rng = random.Random(1104)
    T = {}

    # ---- s1: practice swatch (teammate's fixture), same-colour copy, 2/2 twill
    pw = dict(threading=[1, 2, 1, 2], tieup={1: {1}, 2: {2}}, treadling=[1, 2, 1, 2])
    cols = {"N": NAVY, "C": CREAM}
    wr(os.path.join(S, "drafts", "practice.draft"), draft_text("practice swatch", 2, 2, colours=cols, warp_seq="N", weft_seq="C", **pw))
    wr(os.path.join(S, "drafts", "practice-natural.draft"),
       draft_text("practice swatch, one yarn", 2, 2, colours={"W": NAT}, warp_seq="W", weft_seq="W", **pw))
    tw = dict(threading=[1, 2, 3, 4] * 2, tieup={1: {1, 2}, 2: {2, 3}, 3: {3, 4}, 4: {4, 1}}, treadling=[1, 2, 3, 4] * 2)
    wr(os.path.join(S, "drafts", "twill-2-2.draft"), draft_text("2/2 twill sampler", 4, 4, colours={"R": RUST, "C": CREAM}, warp_seq="R", weft_seq="C", **tw))
    wr(os.path.join(S, "drafts", "NOTATION.txt"), NOTATION)
    typo = draft_text("practice swatch (typo)", 2, 2, colours=cols, warp_seq="N", weft_seq="C", **pw).replace("treadling: 1 2 1 2", "treadling: 1 2 l 2")
    wr(os.path.join(S, "drafts", "practice-typo.draft"), typo)
    pr = drawdown(**pw)
    rethread = drawdown(threading=[1, 1, 1, 2], tieup=pw["tieup"], treadling=pw["treadling"])
    T["s1"] = dict(
        practice_grid=grid(pr), practice_rows=pr, twill_grid=grid(drawdown(**tw)),
        practice_rethread_end2_shaft1=grid(rethread), changed_column_only=2,
        explain_cell={"end": 2, "pick": 1, "shaft": 2, "treadle": 1, "treadle_lifts": [1], "on_top": "weft",
                      "why": "end 2 is on shaft 2; pick 1 uses treadle 1, which lifts shaft 1 only, so end 2 stays down"},
        png_size_practice="40 x 40", svg_viewbox_practice="0 0 40 40", cell_px=10,
        colour_grid_practice=grid(colour_view(pr, ["N"] * 4, ["C"] * 4)),
        typo_line=7, typo_text="treadling: 1 2 l 2 (letter l instead of 1)")

    # ---- s2: repeats and floats
    t12 = tile(pr, 3, 3)
    ft = dict(threading=[1, 2, 3, 4, 1, 2, 3, 4], tieup={1: {1}, 2: {2}, 3: {3, 4}, 4: {1, 2}},
              treadling=[3, 4, 3, 4, 1, 4, 3, 4])
    ftr = drawdown(**ft)
    sm = dict(threading=[1, 3, 2, 1, 2, 1, 2, 4], tieup={1: {1}, 2: {2}, 3: {1, 4}, 4: {2, 4}}, treadling=[1, 2, 3, 4])
    smr = drawdown(**sm)
    wr(os.path.join(S, "drafts", "float-trap.draft"), draft_text("float trap", 4, 4, colours=cols, warp_seq="N", weft_seq="C", **ft))
    wr(os.path.join(S, "drafts", "seam-float.draft"), draft_text("seam float", 4, 4, colours=cols, warp_seq="N", weft_seq="C", **sm))
    fixed = dict(ft, tieup={1: {1, 3}, 2: {2}, 3: {3, 4}, 4: {1, 2}})          # edit "treadle 1: add shaft 3" (pick 5 only)
    T["s2"] = dict(
        practice_tiled_12=grid(t12), tiled_rows=12, tiled_cols=12,
        float_trap_grid=grid(ftr), float_trap_floats_ge3=[f for f in floats(ftr, 3)],
        seam_grid=grid(smr), seam_floats_ge3=[f for f in floats(smr, 3)],
        fix_note="float-trap: pick 5 (treadle 1 lifts shaft 1 only) leaves ends 2-4 and 6-8 down = 3-end weft floats; the edit treadle 1: add shaft 3 (only pick 5 uses treadle 1) clears them", fix_edit="treadle 1: add shaft 3",
        float_trap_fixed_floats_ge3=[f for f in floats(drawdown(**fixed), 3)],
        practice_floats_ge2=floats(pr, 2))

    # ---- s3: table runner for the loom sheet and progress
    rn_thr = ([1, 2, 3, 4] * 3 + [4, 3, 2, 1] * 3) * 2
    rn = dict(threading=rn_thr, tieup={1: {1, 2}, 2: {2, 3}, 3: {3, 4}, 4: {4, 1}, 5: {1, 3}, 6: {2, 4}},
              treadling=[1, 2, 3, 4, 3, 2] * 4 + [5, 6] * 4 + [1, 2, 3, 4, 3, 2] * 4)
    wr(os.path.join(S, "drafts", "table-runner.draft"),
       draft_text("table runner", 4, 6, colours={"N": NAVY, "C": CREAM, "G": GOLD}, warp_seq="6N 2G 6N 2G 6N 2G",
                  weft_seq="C", extra=["sett: 16 epi", "picks per inch: 16"], **rn))
    T["s3"] = dict(
        runner_ends=len(rn_thr), runner_picks=len(rn["treadling"]),
        sheet_first4=[dict(pick=i + 1, treadle=t, lift=sorted(rn["tieup"][t])) for i, t in enumerate(rn["treadling"][:4])],
        next_after_3=dict(pick=4, treadle=rn["treadling"][3], lift=sorted(rn["tieup"][rn["treadling"][3]])),
        pick_25=dict(pick=25, treadle=rn["treadling"][24], lift=sorted(rn["tieup"][rn["treadling"][24]])),
        stale_rule="saved position 40; draft shortened to 32 picks -> the position must be reported as beyond the end / stale, never silently mapped",
        shortened_picks=32)
    rn_short = dict(rn, treadling=rn["treadling"][:32])
    wr(os.path.join(S, "drafts", "table-runner-short.draft"),
       draft_text("table runner", 4, 6, colours={"N": NAVY, "C": CREAM, "G": GOLD}, warp_seq="6N 2G 6N 2G 6N 2G",
                  weft_seq="C", extra=["sett: 16 epi", "picks per inch: 16"], **rn_short))

    # ---- s4: point twill edit (tie-up cell) -> only affected cells change
    pt = dict(threading=[1, 2, 3, 4, 3, 2] * 4, tieup={1: {1, 2}, 2: {2, 3}, 3: {3, 4}, 4: {4, 1}},
              treadling=[1, 2, 3, 4, 3, 2] * 4)
    ptr = drawdown(**pt)
    pt2 = dict(pt, tieup={1: {1, 2}, 2: {2, 3}, 3: {3}, 4: {4, 1}})            # remove shaft 4 from treadle 3
    pt2r = drawdown(**pt2)
    changed = sorted([(p + 1, e + 1) for p in range(len(ptr)) for e in range(len(ptr[0])) if ptr[p][e] != pt2r[p][e]])
    wr(os.path.join(S, "drafts", "point-twill.draft"), draft_text("point twill", 4, 4, colours={"N": NAVY, "C": CREAM}, warp_seq="N", weft_seq="C", **pt))
    pt3 = dict(pt, threading=pt["threading"][:9] + [1] + pt["threading"][10:])  # end 10 rethreaded from 4 to 1
    pt3r = drawdown(**pt3)
    T["s4"] = dict(
        point_grid=grid(ptr), edit="tie-up: treadle 3 no longer lifts shaft 4", edited_grid=grid(pt2r),
        changed_cells=changed, changed_count=len(changed),
        changed_picks=sorted({p for p, _ in changed}), changed_ends=sorted({e for _, e in changed}),
        rethread_end10_to_1_grid=grid(pt3r),
        rethread_changed_cells=sorted([(p + 1, 10) for p in range(len(ptr)) if ptr[p][9] != pt3r[p][9]]),
        gui_edits=["treadle 3: drop shaft 4", "end 10: shaft 1", "undo"])
    T["s4"]["after_replay_grid"] = grid(pt2r)

    # ---- s5: WIF files
    pal = [hexrgb(NAVY[1]), hexrgb(CREAM[1]), hexrgb(GOLD[1]), hexrgb(RUST[1])]
    rp_thr = [1, 2, 3, 4, 3, 2, 1, 4] * 3 + [1]
    rp = dict(threading=rp_thr, tieup={1: {1, 2}, 2: {2, 3}, 3: {3, 4}, 4: {1, 4}, 5: {1, 3}, 6: {2, 4}},
              treadling=[1, 2, 3, 4, 3, 2, 1, 4] * 2 + [5, 6] * 2)
    warp_c = [1] * len(rp_thr)
    weft_c = [2 if i % 10 < 8 else 3 for i in range(len(rp["treadling"]))]
    wr(os.path.join(S, "wif", "rosepath.wif"),
       wif("Rosepath runner", 4, 6, rp["threading"], rp["tieup"], rp["treadling"], palette=pal, rng_max=999,
           warp_cols=warp_c, weft_cols=weft_c, notes=["Rosepath on opposites, from the guild sample book.", "Tabby between pattern picks if the weft is thick."]))
    lp_thr = [1, 2, 3, 4, 5, 6, 7, 8] * 3
    lp_rows = [{(i % 8) + 1, ((i + 3) % 8) + 1, ((i + 5) % 8) + 1} for i in range(16)]
    wr(os.path.join(S, "wif", "dobby-liftplan.wif"), wif("Dobby sampler", 8, 0, lp_thr, liftplan=lp_rows, src=("WeavePoint", "7.0")))
    sk = dict(threading=[1, 2, 3, 4] * 2, tieup={1: {1, 2}, 2: {2, 3}, 3: {3, 4}, 4: {4, 1}}, treadling=[1, 2, 3, 4] * 2)
    wr(os.path.join(S, "wif", "sinking-shed.wif"), wif("Twill from a countermarch loom", 4, 4, rising=False, src=("WeavePoint", "6.0"), **sk))
    odd = wif("Odd sections", 4, 4, tw["threading"], tw["tieup"], tw["treadling"], palette=pal, rng_max=65535,
              warp_cols=[4] * 8, weft_cols=[2] * 8, crlf=True, src=("WeaveIt Pro", "6.1"),
              private=["[PRIVATE WEAVEIT LOOM]", "Loom=8-shaft table loom", "Levers=8"],
              unknown=["[THREADING COLORS]", "1=3", "2=3"])
    wr(os.path.join(S, "wif", "odd-sections.wif"), odd)
    wr(os.path.join(S, "wif", "broken.wif"), wif("Broken", 4, 4, tw["threading"], tw["tieup"], tw["treadling"], drop=("THREADING",)))
    T["s5"] = dict(
        rosepath_grid=grid(drawdown(**rp)), rosepath_ends=len(rp_thr), rosepath_picks=len(rp["treadling"]),
        rosepath_title="Rosepath runner", rosepath_notes=["Rosepath on opposites, from the guild sample book.", "Tabby between pattern picks if the weft is thick."],
        rosepath_weft_colour_hex_by_index={"2": CREAM[1], "3": GOLD[1]}, rosepath_palette_range=999,
        liftplan_grid=grid(drawdown(threading=lp_thr, tieup=None, liftplan=lp_rows)),
        sinking_grid=grid(drawdown(rising=False, **sk)), sinking_rising_wrong_grid=grid(drawdown(**sk)),
        odd_sections_unsupported=["PRIVATE WEAVEIT LOOM", "THREADING COLORS"], odd_grid=grid(drawdown(**tw)),
        odd_palette_range=65535, odd_warp_colour_hex=RUST[1],
        broken_missing="THREADING (listed in [CONTENTS], section absent)")

    # ---- s6: colour order
    lc = dict(threading=[1, 2] * 8, tieup={1: {1}, 2: {2}}, treadling=[1, 2] * 8)
    lcr = drawdown(**lc)
    lc_warp, lc_weft = expand_seq("DL", 16), expand_seq("LD", 16)
    wr(os.path.join(S, "drafts", "log-cabin.draft"),
       draft_text("log cabin", 2, 2, colours={"D": NAVY, "L": CREAM}, warp_seq="DL", weft_seq="LD", **lc))
    ht = dict(threading=[1, 2, 3, 4] * 4, tieup={1: {1, 2}, 2: {2, 3}, 3: {3, 4}, 4: {4, 1}}, treadling=[1, 2, 3, 4] * 4)
    htr = drawdown(**ht)
    ht_w, ht_f = expand_seq("4D 4L", 16), expand_seq("4D 4L", 16)
    wr(os.path.join(S, "drafts", "houndstooth.draft"),
       draft_text("houndstooth", 4, 4, colours={"D": NAVY, "L": CREAM}, warp_seq="4D 4L", weft_seq="4D 4L", **ht))
    st = dict(threading=[1, 2] * 6, tieup={1: {1}, 2: {2}}, treadling=[1, 2, 1, 2, 2, 1, 1, 2])
    st_w = expand_seq("3G 3N", 12)
    st_f = expand_seq("N", 8)
    wr(os.path.join(S, "drafts", "stripe-reversed.draft"),
       draft_text("two-colour stripe, row 5 reversed", 2, 2, colours={"G": GOLD, "N": NAVY}, warp_seq="3G 3N", weft_seq="N", **st))
    T["s6"] = dict(
        log_cabin_colour_grid=grid(colour_view(lcr, lc_warp, lc_weft)),
        houndstooth_colour_grid=grid(colour_view(htr, ht_w, ht_f)),
        stripe_colour_grid=grid(colour_view(drawdown(**st), st_w, st_f)),
        stripe_reversed_pick=5, stripe_row5=colour_view(drawdown(**st), st_w, st_f)[4],
        stripe_row4=colour_view(drawdown(**st), st_w, st_f)[3],
        png_size_houndstooth="160 x 160", hex_codes={"D": NAVY[1], "L": CREAM[1], "G": GOLD[1], "N": NAVY[1]})

    # ---- s7: measurements (her stated formulas, in the idea file)
    plans = [
        dict(file="plans/scarf-plan.txt", units="in", ends=204, epi=20, ppi=18, repeat_ends=8, pieces=2,
             finished_length=72, fringe_each_end=6, take_up=0.10, shrinkage=0.08, draw_in=0.07, loom_waste=27,
             sampling=0),
        dict(file="plans/runner-plan-cm.txt", units="cm", ends=288, epi=None, epcm=8, ppcm=7, repeat_ends=24, pieces=1,
             finished_length=150, fringe_each_end=0, take_up=0.12, shrinkage=0.10, draw_in=0.08, loom_waste=70,
             sampling=20),
    ]
    meas = {}
    for P in plans:
        dens = P["epi"] or P["epcm"]
        pdens = P["ppi"] if P["units"] == "in" else P["ppcm"]
        width_reed = P["ends"] / dens
        on_loom = (P["finished_length"] + 2 * P["fringe_each_end"]) * (1 + P["take_up"]) * (1 + P["shrinkage"])
        warp_len = P["pieces"] * on_loom + P["loom_waste"] + P["sampling"]
        warp_total = P["ends"] * warp_len
        weft_total = pdens * P["pieces"] * (P["finished_length"] * (1 + P["take_up"]) * (1 + P["shrinkage"])) * width_reed
        fin_width = width_reed * (1 - P["draw_in"]) * (1 - P["shrinkage"])
        rep = P["ends"] / P["repeat_ends"]
        meas[os.path.basename(P["file"])] = dict(
            units=P["units"], width_in_reed=round(width_reed, 2), on_loom_length_per_piece=round(on_loom, 1),
            warp_length=round(warp_len, 1), total_warp=round(warp_total, 0),
            total_warp_yards=round(warp_total / 36, 1) if P["units"] == "in" else None,
            total_warp_metres=round(warp_total / 100, 1) if P["units"] == "cm" else None,
            total_weft=round(weft_total, 0), finished_width=round(fin_width, 2), repeats_across=rep,
            partial_repeat_ends=P["ends"] % P["repeat_ends"])
        body = ["# %s - Ines's plan" % ("scarves" if P["units"] == "in" else "table runner"), "units: %s" % P["units"],
                "ends: %d" % P["ends"],
                ("sett: %d epi" % P["epi"]) if P["epi"] else ("sett: %d ends per cm" % P["epcm"]),
                ("picks per inch: %d" % P["ppi"]) if P["units"] == "in" else ("picks per cm: %d" % P["ppcm"]),
                "repeat: %d ends" % P["repeat_ends"], "pieces: %d" % P["pieces"],
                "finished length: %s %s each" % (P["finished_length"], P["units"]),
                "fringe: %s %s each end" % (P["fringe_each_end"], P["units"]),
                "take-up: %d%%" % round(P["take_up"] * 100), "shrinkage: %d%%" % round(P["shrinkage"] * 100),
                "draw-in: %d%%" % round(P["draw_in"] * 100), "loom waste: %s %s" % (P["loom_waste"], P["units"]),
                "sampling: %s %s" % (P["sampling"], P["units"])]
        wr(os.path.join(S, P["file"]), "\n".join(body) + "\n")
    T["s7"] = dict(plans=meas, formulas=FORMULAS)

    # ---- s8: variants (same threading, picks 9-16 reordered), colour-only variant
    v1 = dict(threading=rn_thr, tieup=rn["tieup"], treadling=rn["treadling"][:32])
    tr2 = list(v1["treadling"]); tr2[8:16] = [6, 5, 6, 5, 6, 5, 6, 5]
    v2 = dict(v1, treadling=tr2)
    r1, r2 = drawdown(**v1), drawdown(**v2)
    chg_picks = [p + 1 for p in range(len(r1)) if r1[p] != r2[p]]
    common = dict(colours={"N": NAVY, "C": CREAM, "G": GOLD}, weft_seq="C")
    wr(os.path.join(S, "drafts", "variants", "runner-v1.draft"), draft_text("runner v1", 4, 6, warp_seq="6N 2G", **common, **v1))
    wr(os.path.join(S, "drafts", "variants", "runner-v2.draft"), draft_text("runner v2", 4, 6, warp_seq="6N 2G", **common, **v2))
    wr(os.path.join(S, "drafts", "variants", "runner-v3-colour.draft"), draft_text("runner v3 (gold stripes wider)", 4, 6, warp_seq="5N 3G", **common, **v1))
    T["s8"] = dict(v1_v2_changed_picks=chg_picks, v1_v2_threading_changed=False, v1_v3_structural_changes=0,
                   v1_v3_colour_changed_ends=[e + 1 for e in range(len(rn_thr)) if expand_seq("6N 2G", len(rn_thr))[e] != expand_seq("5N 3G", len(rn_thr))[e]])

    # ---- s9: big 8-shaft satin with one planted weft float (liftplan-free treadled WIF)
    big_ends, big_picks = 2400, 4800
    thr = [(i % 8) + 1 for i in range(big_ends)]
    block_start = 1517                                   # 0-based; 23 ends on shafts 1/2 alternating
    for k in range(23):
        thr[block_start + k] = 1 if k % 2 == 0 else 2
    thr[block_start - 1], thr[block_start + 23] = 5, 6
    tie = {t: {t, (1 if t % 2 else 2)} for t in range(1, 9)}   # satin shaft + one of 1/2 (tabby for the block)
    tie[9] = {3, 4, 5, 6, 7, 8}                                # special treadle: block stays down
    sat_order = [1, 4, 7, 2, 5, 8, 3, 6]
    trd = [sat_order[i % 8] for i in range(big_picks)]
    special_pick = 3001                                         # 1-based
    trd[special_pick - 1] = 9
    rows_needed = {}
    for t in set(trd):
        rows_needed[t] = "".join("#" if s in tie[t] else "." for s in thr)
    best = []
    for t, row in rows_needed.items():
        for s, ln in runs_cyclic(row, "."):
            best.append((ln, "weft", t, s + 1))
    shafts_cols = {}
    for sh in set(thr):
        col = "".join("#" if sh in tie[t] else "." for t in trd)
        shafts_cols[sh] = max([ln for _, ln in runs_cyclic(col, "#")] or [0])
    top_weft = max(best)
    second_weft = max(b for b in best if b[2] != 9)
    wr(os.path.join(S, "wif", "big-satin.wif"), wif("Satin yardage with a block", 8, 9, thr, tie, trd))
    T["s9"] = dict(ends=big_ends, picks=big_picks,
                   longest=dict(kind="weft", length=top_weft[0], pick=special_pick, end=top_weft[3]),
                   longest_note="pick %d (treadle 9) leaves ends %d-%d down" % (special_pick, top_weft[3], top_weft[3] + top_weft[0] - 1),
                   second_longest_weft=second_weft[0], longest_warp=max(shafts_cols.values()),
                   floats_ge_8=1, time_budget_s=10)

    # ---- s10: saved plan stopped mid-repeat
    T["s10"] = dict(runner_stop_after=18, next_pick=19, next_treadle=rn["treadling"][18], next_lift=sorted(rn["tieup"][rn["treadling"][18]]),
                    repeat_picks=len(rn["treadling"]), threading_ends=len(rn_thr))
    def fcsv(name, fl):
        os.makedirs(os.path.join(out, "truth"), exist_ok=True)
        with open(os.path.join(out, "truth", name), "w", encoding="utf-8", newline="\n") as f:
            f.write("kind,length,pick,end\n" + "".join("%s,%d,%d,%d\n" % (x["kind"], x["length"], x["pick"], x["end"]) for x in fl))
    fcsv("s2_float_trap_ge3.csv", T["s2"]["float_trap_floats_ge3"])
    fcsv("s2_seam_ge3.csv", T["s2"]["seam_floats_ge3"])
    fcsv("s2_float_trap_fixed_ge3.csv", T["s2"]["float_trap_fixed_floats_ge3"])
    fcsv("s9_big_ge8.csv", [T["s9"]["longest"]])
    for k, v in T.items():
        dump(os.path.join(out, "truth", "%s.json" % k), dict(_note=NOTE, **v))
    print("warp-draft ok", {k: len(json.dumps(v)) for k, v in T.items()})


NOTE = "by construction from gen/gen_warp.py's reference drawdown (conventions in its docstring and the idea file)"
NOTATION = """Ines's draft notation (how I write drafts in my notebook, typed up)

# a comment line
name: practice swatch
shafts: 2                  number of shafts on the loom
treadles: 2                number of treadles (or levers I use as treadles)
threading: 1 2 1 2         shaft of each warp end, end 1 first (left to right as I look at the cloth)
tieup: 1=1; 2=2            treadle=shafts it lifts (my table loom lifts, rising shed)
treadling: 1 2 1 2         treadle for each pick, pick 1 first
colours: N=navy #1f2a44, C=cream #f3ead8      one-letter codes, name, hex
warp colours: N            colour codes per end, repeated; "4N 4C" means four navy then four cream
weft colours: C            same for picks
sett: 16 epi               (optional) ends per inch
picks per inch: 16         (optional)
"""
FORMULAS = {
    "width_in_reed": "ends / sett",
    "on_loom_length_per_piece": "(finished length + 2 x fringe) x (1 + take-up) x (1 + shrinkage)",
    "warp_length": "pieces x on-loom length + loom waste + sampling",
    "total_warp": "ends x warp length (yards = inches / 36; metres = cm / 100)",
    "total_weft": "picks per unit x pieces x finished length x (1 + take-up) x (1 + shrinkage) x width in reed",
    "finished_width": "width in reed x (1 - draw-in) x (1 - shrinkage)",
    "repeats_across": "ends / repeat ends (a partial repeat is reported, not rounded away)",
}

if __name__ == "__main__":
    main()
