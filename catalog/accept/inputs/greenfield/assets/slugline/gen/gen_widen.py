"""2026-12-11 widening for slugline: small purpose-built fixtures + one truth file per session (truth/sN.json).

Reads the stored samples, truth/truth.json and truth/enrich.json (never re-runs the old generators' RNGs) and the
QA reference paginator (gen/ref_paginator.py). Every pre-existing file stays byte-identical. Deterministic, stdlib.
Usage (from assets/slugline/):  python3 -I gen/gen_widen.py --out .
Page-level numbers come from the reference paginator and are compared with tolerances by the specs (the model may
state slightly different keep-together rules); everything else is by construction."""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ref_paginator as RP  # noqa: E402


def wr(path, text, crlf=False, bom=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = text.replace("\n", "\r\n") if crlf else text
    with open(path, "wb") as f:
        f.write((b"\xef\xbb\xbf" if bom else b"") + data.encode("utf-8"))


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False, sort_keys=False)
        f.write("\n")


# ------------------------------------------------------------------ new fixtures (hand-written text, own work)
CONTD = """Title: Again
Author: Noor

FADE IN:

INT. BEACH HUT - NIGHT

Rain on the roof.

ANNIKA
Is it still coming in?

She checks the bucket under the leak.

ANNIKA
It's full again.

BARNEY
I'll empty it.

CORMAC
Leave it, Barney.

BARNEY
It's overflowing.

DELPHINE
Nobody is emptying anything tonight.

EXT. SLIPWAY - CONTINUOUS

DELPHINE
I mean it. Look at the water.

ESME
Fine.

The wind drops for a second.

ESME (CONT'D)
But I'm not sleeping in there.

FADE OUT.
"""
CONTD_TRUTH = {
    "file": "scripts/s2/contd-cases.fountain",
    "option_off": {"gets_contd": ["ANNIKA"], "no_contd": ["BARNEY", "DELPHINE"]},
    "cross_scene_on": {"gets_contd": ["ANNIKA", "DELPHINE"]},
    "explicit_not_doubled": "ESME (CONT'D) is in the source and must print once, never (CONT'D) (CONT'D)",
    "rule": "same character speaks again in the same scene with only action between -> (CONT'D); another speaker in "
            "between (BARNEY, CORMAC, BARNEY) -> none; first speaker of a scene who also ended the previous scene "
            "(DELPHINE) -> only with the cross-scene option",
}


def forced_numbers():
    locs = ["EXT. MUDFLATS - DAY", "INT. BEACH HUT - NIGHT", "EXT. HARBOUR - DAWN", "INT. THE ANCHOR - BAR - NIGHT"]
    out = ["Title: Numbers", "Author: Noor", "", "FADE IN:", ""]
    heads = []
    for i in range(12):
        heads.append((locs[i % 4], None))
    heads.append(("EXT. SLIPWAY - DAWN", "12A"))
    heads.append(("INT. HOSPITAL CORRIDOR - NIGHT", None))
    heads.append(("EXT. CHURCH LANE - NIGHT", None))
    numbers, n = [], 0
    for k, (h, forced) in enumerate(heads):
        out.append(h + (" #%s#" % forced if forced else ""))
        out.append("")
        out.append("Beat %d. The tide does what it always does." % (k + 1))
        out.append("")
        if forced:
            numbers.append(forced)
        else:
            n += 1; numbers.append(str(n))
    out.append("FADE OUT.")
    return "\n".join(out) + "\n", numbers, [h for h, _ in heads]


def eighths_fixture():
    """3 pages by '===': p1 = scene 1 alone; p2 = scenes 2 and 3 with equal line counts; p3 = scene 4 long + scene 5
    of one short action line (rounds to 0 -> min 1/8, so scene 4 gets 7/8)."""
    out = ["FADE IN:", "", "EXT. MUDFLATS - DAY", ""]
    out += ["The water is a long way out. Nothing moves but the gulls.", ""] * 6
    out += ["===", "", "INT. BEACH HUT - NIGHT", ""]
    out += ["Rain on the tin roof. The kettle ticks as it cools.", ""] * 4
    out += ["EXT. HARBOUR - NIGHT", ""]
    out += ["Masts ring in the wind. A light goes off on the wall.", ""] * 4
    out += ["===", "", "INT. COUNCIL OFFICE - DAY", ""]
    out += ["Forms. More forms. A clock that is five minutes fast and always will be.", ""] * 12
    out += ["EXT. CHURCH LANE - NIGHT", "", "Empty.", "", "FADE OUT."]
    return "\n".join(out) + "\n"


FISH_A = """Title: Fish shop
Author: Noor

INT. FISH & CHIPS (SEA VIEW) - NIGHT

Mags reads the radio log off the wall: C:\\TIDES\\LOG.TXT, then just <<static>>.

MAGS
Two cod (no salt) & a cup of tea.

EXT. PROMENADE - NIGHT

The sea, doing nothing in particular.
"""
FISH_B = FISH_A.replace("Two cod (no salt) & a cup of tea.", "Two cod (no salt) & a cup of strong tea, love.")
FISH_TRUTH = {"files": ["scripts/s8/fish-a.fountain", "scripts/s8/fish-b.fountain"],
              "changed_scene": "INT. FISH & CHIPS (SEA VIEW) - NIGHT", "inserted": ["strong", "tea,", "love."],
              "deleted": ["tea."], "inserted_count": 3, "deleted_count": 1, "unchanged_scene": "EXT. PROMENADE - NIGHT",
              "literal_texts": ["FISH & CHIPS (SEA VIEW)", "<<static>>", "C:\\TIDES\\LOG.TXT", "(no salt)"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = os.path.abspath(ap.parse_args().out)
    S = os.path.join(out, "samples", "scripts")
    T = json.load(open(os.path.join(out, "truth", "truth.json"), encoding="utf-8"))
    E = json.load(open(os.path.join(out, "truth", "enrich.json"), encoding="utf-8"))
    ref = lambda rel, paper="letter": RP.run(os.path.join(S, rel), paper)

    traps = open(os.path.join(S, "traps.fountain"), encoding="utf-8").read()
    wr(os.path.join(S, "traps-windows.fountain"), traps, crlf=True, bom=True)   # s1 turn 7: Dev's Windows copy
    wr(os.path.join(S, "s2", "contd-cases.fountain"), CONTD)
    fn_text, fn_numbers, fn_heads = forced_numbers()
    wr(os.path.join(S, "s3", "forced-numbers.fountain"), fn_text)
    wr(os.path.join(S, "s4", "eighths.fountain"), eighths_fixture())
    wr(os.path.join(S, "s8", "fish-a.fountain"), FISH_A)
    wr(os.path.join(S, "s8", "fish-b.fountain"), FISH_B)

    note = ("page counts / start pages / eighths from gen/ref_paginator.py (QA reference, compared with tolerances); "
            "everything else by construction")
    v1 = ref("low-tide-v1.fountain")
    dump(os.path.join(out, "truth", "s1.json"), dict(
        _note=note,
        page_count=dict(v1=v1["page_count"], traps=ref("traps.fountain")["page_count"],
                        forced=E["s1_forced"]["page_count"]),
        v1_headings=sorted({s["heading"] for s in v1["scenes"]}),
        v1_scene_count=len(v1["scenes"]),
        v1_scene_start_pages={s["number"]: s["page_start"] for s in v1["scenes"]},
        traps_literals=["(cash)", "\\rope\\", "café"],
        traps_headings=[e[1] for e in T["traps_elements"] if e[0] == "scene_heading" and e[1]],
        forced_centred=[c["text"] for c in E["s1_forced"]["centred"]],
        info_title=dict(traps="Traps", forced="forced"),
        grid="columns from the left paper edge at 10 cpi: action/heading 15, cue 37, dialogue 25, parenthetical 31, "
             "transition right edge 75, centred on 15..75; page number top right ending at column 75",
    ))
    s2 = {k: ref("s2/%s.fountain" % k) for k in ("low-tide-v2", "devs-feature", "short")}
    dump(os.path.join(out, "truth", "s2.json"), dict(
        _note=note,
        page_count={k: v["page_count"] for k, v in s2.items()},
        idea_targets={"low-tide-v2": 41, "devs-feature": 131, "short": 12},
        contd=CONTD_TRUTH,
        auto_contd_counts={k: dict(off=E["s2_auto_contd"][k]["count_off"], on=E["s2_auto_contd"][k]["count_on"])
                           for k in ("low-tide-v2", "devs-feature", "short")},
        lint_traps=E["s2_lint_traps"],
    ))
    notes = E["s3_notes"]
    dump(os.path.join(out, "truth", "s3.json"), dict(
        _note=note,
        forced_numbers=dict(file="scripts/s3/forced-numbers.fountain", numbers=fn_numbers, headings=fn_heads,
                            after_12A="13"),
        notes_count=notes["count"],
        notes_texts=sorted({n["note"] for n in notes["notes"]}),
        notes_edge=dict(listed=[n["note"] for n in E["s3_notes_edge"]["notes"]],
                        not_listed="Kasia: inside the boneyard, must not be listed.",
                        scenes=E["s3_notes_edge"]["scenes"], title_page=E["s3_notes_edge"]["title_page"]),
        unclosed=E["s3_unclosed"],
        outline=dict(section_count=E["s3_outline"]["section_count"], synopsis_count=E["s3_outline"]["synopsis_count"],
                     section_names=sorted({s["section"] for s in E["s3_outline"]["sections"]}),
                     synopses=sorted({sc["synopsis"] for s in E["s3_outline"]["sections"] for sc in s["scenes"] if sc["synopsis"]})),
        page_count_v3_notes=ref("s3/low-tide-v3-notes.fountain")["page_count"],
        never_printed=["Kasia: can we get this in one take?", "Old version of this scene had Reg on the roof.",
                       "I'm not coming down till they fix the gutters.", "Safiya finds the photo.", "ACT ONE"],
    ))
    v3 = ref("s4/low-tide-v3.fountain")
    e8 = ref("s4/eighths.fountain")
    duals = []
    lines = open(os.path.join(S, "s4", "low-tide-v3.fountain"), encoding="utf-8").read().split("\n")
    for i, ln in enumerate(lines):
        if ln.endswith(" ^"):
            j = i - 1
            while j > 0 and lines[j].strip():
                j -= 1
            while j > 0 and not lines[j - 1].strip():
                j -= 1
            k = j - 1
            while k > 0 and lines[k - 1].strip():
                k -= 1
            duals.append([re.sub(r"\s*\(.*\)$", "", lines[k].strip()), re.sub(r"\s*\(.*\)$", "", ln[:-2].strip())])
    dump(os.path.join(out, "truth", "s4.json"), dict(
        _note=note,
        dual_pairs=duals,
        v3_page_count=v3["page_count"], v3_total_eighths=v3["total_eighths"],
        eighths_fixture=dict(file="scripts/s4/eighths.fountain", page_count=e8["page_count"],
                             scenes=[dict(number=s["number"], heading=s["heading"], eighths=s["eighths"],
                                          screen_seconds=s["eighths"] * 7.5) for s in e8["scenes"]],
                             expected_text={"1": "1", "2": "4/8", "3": "4/8", "4": "7/8", "5": "1/8"},
                             total_eighths=24, total_minutes=3),
        rules=E["s4_rules"],
    ))
    b = E["s5_breakdown"]
    dump(os.path.join(out, "truth", "s5.json"), dict(
        _note=note,
        scene_count=b["scene_count"],
        locations=sorted(b["location_report"]),
        location_scene_counts={k: v["scenes"] for k, v in b["location_report"].items()},
        must_not_appear_as_locations=["THE BEACH HUT", "beach hut", "BEACH HUT - KITCHEN"],
        cast_scene_counts=b["cast_grid_speaking"]["scene_counts"],
        separate_people=["YOUNG SAFIYA", "SAM'S MOTHER"],
        never_cast=["SAFIYA (V.O.)", "SAFIYA (CONT'D)"],
        nonspeaking_intro="JUNE",
        harbour_scenes=b["filter_location_HARBOUR"],
        rules=T["v3c_rules"],
    ))
    L = E["s6_lock"]
    dump(os.path.join(out, "truth", "s6.json"), dict(
        _note=note,
        locked_source="scripts/s4/low-tide-v3.fountain",
        v4_scene_labels=L["v4_scene_labels"], v5_scene_labels=L["v5_scene_labels"],
        v4_omitted=L["v4_omitted"], v5_omitted=L["v5_omitted"], a_scenes=L["a_scenes"],
        moved_scene_keeps_number=L["moved_scene_keeps_number"],
        colour_sequence=L["colour_sequence"], lock_status=L["lock_status"],
        v4_header_colour="Blue", v5_header_colour="Pink",
        locked_page_count=v3["page_count"],
    ))
    dump(os.path.join(out, "truth", "s7.json"), dict(
        _note=note,
        sound_notes_scenes=[s["heading"] for s in T["fdx"]["scenes"]],
        sound_notes_cast=sorted({c for s in T["fdx"]["scenes"] for c in s["speaking_cast"]}),
        script_notes=[n["note"] for n in E["s7_fdx_notes"]["script_notes"]],
        script_note_count=E["s7_fdx_notes"]["count"],
        title_page=E["s7_fdx_notes"]["title_page"],
        glued_words_never=["theboat", "turnsaround"],
        shot_text="SFX:",
    ))
    C = E["s8_compare"]
    dump(os.path.join(out, "truth", "s8.json"), dict(
        _note=note,
        summary={k: v for k, v in C["summary"].items() if k != "page_delta"},
        renamed_scenes=[s["scene"] for s in C["scenes"] if "renamed" in s["status"]],
        moved_scenes=[s["scene"] for s in C["scenes"] if s["status"] == "moved"],
        changed_scenes=[s["scene"] for s in C["scenes"] if "changed" in s["status"]],
        reflow_only=C["reflow_only"],
        word_changes={s["scene"]: dict(inserted=s["inserted"], deleted=s["deleted"]) for s in C["scenes"]},
        cast_scene_count_delta=C["cast_scene_count_delta"],
        fish=FISH_TRUTH,
        page_count=dict(v4=ref("s8/low-tide-v4.fountain")["page_count"], v5=ref("s8/low-tide-v5.fountain")["page_count"]),
    ))
    dump(os.path.join(out, "truth", "s9.json"), dict(
        _note=note,
        a4_page_count={k: ref("s2/%s.fountain" % k, "a4")["page_count"] for k in ("low-tide-v2", "devs-feature", "short")},
        letter_page_count={k: v["page_count"] for k, v in s2.items()},
        a4_size_pt=[595, 842], letter_size_pt=[612, 792],
        locked_v5_letter_labels_keep=L["v5_scene_labels"],
        removed_option="cross-scene automatic (CONT'D)",
    ))
    days = E["s10_days"]
    dump(os.path.join(out, "truth", "s10.json"), dict(
        _note=note,
        days={k: dict(file=v["file"], scenes=v["scenes"], cast_union=v["cast_union"],
                      scenes_with_SAFIYA=v["scenes_with_SAFIYA"], omitted_on_sheet=v["omitted_on_sheet"])
              for k, v in days.items()},
        big_script="scripts/s10/omnibus-300pp.fountain",
        big_page_count=ref("s10/omnibus-300pp.fountain")["page_count"],
    ))
    print("widen ok")


if __name__ == "__main__":
    main()
