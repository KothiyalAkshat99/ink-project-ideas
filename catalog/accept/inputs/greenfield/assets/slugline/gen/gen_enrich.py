"""2026-12-07 enrichment for slugline: new fixtures for the (new)/stretch checks and truth/enrich.json.
Called from gen_slugline.py after every original output is written; it reads the scene models the original
generator built (never its RNG) and uses its own seeded random.Random streams for anything new.
Truth here is by construction (scene model + planted edits) or from small reference implementations in this
file (line walker re-rendering each file and asserting byte equality, exact LCS word diff). Page-level values
(page breaks, eighths, A-pages, A4 counts, sides page sets) are still the QA reference paginator's job at prep."""
import copy, json, os, random, re

# ---------------------------------------------------------------- line walker (mirror of gen_slugline.render)
def walk(scenes, title_page=None, notes=False, rng=None):
    """Re-render exactly like gen_slugline.render and record where every element lands (1-based line numbers)."""
    out, ev = [], []
    def add(line, **kw):
        out.append(line)
        if kw:
            kw["line"] = len(out); kw.setdefault("text", line); ev.append(kw)
    if title_page:
        for k, v in title_page:
            if "\n" in v:
                add("%s:" % k, kind="title", key=k)
                for x in v.split("\n"):
                    add("    " + x)
            else:
                add("%s: %s" % (k, v), kind="title", key=k)
        add("")
    add("FADE IN:", kind="transition", scene=None); add("")
    for i, s in enumerate(scenes):
        if notes and i % 9 == 0:
            add("# ACT %s" % ["ONE", "TWO", "TWO (B)", "THREE"][min(3, i // 25)], kind="section", scene=i)
            add("")
        h = s.heading()
        if s.forced_num:
            h += " #%s#" % s.forced_num
        add(h, kind="heading", scene=i); add("")
        if notes and i % 4 == 1:
            add("= %s" % rng.choice(["Safiya finds the photo.", "Mags refuses to sell.", "The van dies again.", "Reg remembers the flood."]), kind="synopsis", scene=i)
            add("")
        for j, e in enumerate(s.el):
            if e[0] == "action":
                txt = e[1]; note = None
                if notes and rng.random() < 0.15:
                    note = "Kasia: can we get this in one take?"
                    txt += " [[%s]]" % note
                add(txt, kind="action", scene=i, el=j, note=note); add("")
            elif e[0] == "dialogue":
                add(e[1], kind="cue", scene=i, el=j)
                if e[2]:
                    add(e[2], kind="paren", scene=i, el=j)
                add(e[3], kind="dialogue", scene=i, el=j); add("")
            elif e[0] == "dual":
                add(e[1][0], kind="cue", scene=i, el=j, dual=1); add(e[1][1]); add("")
                add(e[2][0] + " ^", kind="cue", scene=i, el=j, dual=2); add(e[2][1]); add("")
            elif e[0] == "transition":
                add(e[1], kind="transition", scene=i, el=j); add("")
        if notes and i % 11 == 5:
            add("/* Old version of this scene had Reg on the roof.", kind="boneyard", scene=i)
            add(""); add("REG"); add("I'm not coming down till they fix the gutters."); add("*/"); add("")
    add("FADE OUT.", kind="transition", scene=None)
    return "\n".join(out) + "\n", ev

def read_text(path):
    b = open(path, "rb").read()
    if b.startswith(b"\xef\xbb\xbf"):
        b = b[3:]
    return b.decode("utf-8").replace("\r\n", "\n")

def wr(path, text, crlf=False, bom=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = text.replace("\n", "\r\n") if crlf else text
    with open(path, "wb") as f:
        f.write((b"\xef\xbb\xbf" if bom else b"") + data.encode("utf-8"))

def who(cue):
    """character identity: every trailing (...) extension stripped, '^' and '@' removed"""
    c = cue.replace("^", "").strip().lstrip("@")
    while True:
        c2 = re.sub(r"\s*\([^()]*\)\s*$", "", c)
        if c2 == c:
            return c.strip()
        c = c2

# ---------------------------------------------------------------- s1 forced.fountain
FORCED = [  # (type, source line, printed text / note)  -- one element per paragraph, blank line between
    ("transition", "FADE IN:", "FADE IN:"),
    ("scene_heading", "EXT. MUDFLATS - DAWN", "EXT. MUDFLATS - DAWN"),
    ("action", "Grey light. The water is a long way out.", None),
    ("action_indented", "    Footprints lead away from the slipway, then stop.", "4 leading spaces kept: starts 4 columns right of the action indent"),
    ("centered", ">PART ONE<", "PART ONE"),
    ("speech", "MAGS\nSing it, then. If you remember it.", None),
    ("lyrics", "~TIDE COMES IN, TIDE GOES OUT\n~and nobody's ever about.", "block 1 (2 lines); first line all caps: NOT a character cue"),
    ("transition_forced", ">CUT TO:", "CUT TO: (no closing '<' -> transition, not centred)"),
    ("page_break", "===", None),
    ("scene_heading", "INT. BEACH HUT - NIGHT", None),
    ("action", "Safiya has the radio on low. Shipping forecast.", None),
    ("centered", ">   THE TIDE TABLES   <", "THE TIDE TABLES (inner spaces trimmed)"),
    ("lyrics", "~Lundy, Fastnet, Irish Sea,\n~southwest veering, four or five,\n~good, occasionally poor.", "block 2 (3 lines)"),
    ("speech", "SAFIYA\nShe used to sing that to me. The forecast. Like a lullaby.", None),
    ("page_break", "===", None),
    ("scene_heading", "EXT. SLIPWAY - DAY", None),
    ("action", "The van, nose down in the mud. A planter now.", None),
    ("centered", ">THE END<", "THE END"),
]

def forced_fountain():
    text = "\n\n".join(src for _, src, _ in FORCED) + "\n"
    lines = text.split("\n"); elements = []; ln = 1
    for typ, src, note in FORCED:
        for k, l in enumerate(src.split("\n")):
            if typ == "speech":
                elements.append(dict(line=ln + k, type="character" if k == 0 else "dialogue", text=l))
            elif typ == "lyrics":
                elements.append(dict(line=ln + k, type="lyrics", text=l[1:], block=note.split(" ")[1]))
            elif k == 0:
                t = typ
                printed = l
                if typ == "centered":
                    printed = l.strip()[1:-1].strip()
                elif typ == "transition_forced":
                    printed = l[1:].strip(); t = "transition"
                elif typ == "action_indented":
                    t = "action"; printed = l
                elif typ == "page_break":
                    printed = ""
                d = dict(line=ln, type=t, text=printed)
                if typ == "action_indented":
                    d["leading_spaces"] = 4
                if typ == "transition_forced":
                    d["forced"] = True
                elements.append(d)
        ln += len(src.split("\n")) + 1
    assert lines[elements[0]["line"] - 1] == "FADE IN:"
    centred = []
    for e in elements:
        if e["type"] == "centered":
            n = len(e["text"])
            off = (60 - n) / 2          # columns from the action indent on the 60-column (6.0 in) text line
            centred.append(dict(line=e["line"], text=e["text"], length=n, start_col_from_action_indent=off,
                                start_x_pt=round(108 + 7.2 * off, 2), centre_x_pt=324.0))
    return text, elements, centred

# ---------------------------------------------------------------- s3 extra fixtures
NOTES_EDGE = """Title: SANDBANK (notes test)
Credit: Written by
Author: Noor
Draft date: 10 March 2026
Copyright: (c) 2026 Tidewater Pictures
Notes:
    Second draft for the table read.
    Not for circulation.
Contact:
    Tidewater Pictures
    hello@tidewater.example.org

FADE IN:

EXT. SANDBANK - DAY

Two girls dig a moat that the sea will win. [[Kasia: kids on set, check hours.]]

SAFIYA
(digging)
If we make it deep enough [[Noor: or "wide enough"?]] it'll hold.

[[Dev: this whole beat could go.

Or move it to the end, after the funeral.]]

/* Cut scene, keep for now:

INT. BEACH HUT - NIGHT

MAGS
Bed. [[Kasia: inside the boneyard, must not be listed.]]

*/

EXT. SANDBANK - LATER

The moat is gone. Just a dent in the sand.

MAGS
Told you.

FADE OUT.
"""

UNCLOSED = """Title: Unclosed
Author: Noor

FADE IN:

EXT. HARBOUR - NIGHT

Wind in the rigging. [[Kasia: is this the same night as sc 4?

PC HOLLOWAY
Anyone here?

INT. THE ANCHOR - BAR - NIGHT

Mags counts the till twice.

/* old ending, Reg on the roof

REG
I'm not coming down.

FADE OUT.
"""

# ---------------------------------------------------------------- FDX with title page + script notes (s7)
def fdx_notes(scenes, tp, rng):
    def esc(t):
        return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("'", "’")
    paras = []   # (scene_no, type, text)
    for i, s in enumerate(scenes):
        paras.append((i, "Scene Heading", s.heading()))
        for e in s.el:
            if e[0] == "action":
                paras.append((i, "Action", e[1]))
            elif e[0] == "dialogue":
                paras.append((i, "Character", e[1]))
                if e[2]:
                    paras.append((i, "Parenthetical", e[2]))
                paras.append((i, "Dialogue", e[3]))
            elif e[0] == "transition":
                paras.append((i, "Transition", e[1]))
    cands = [k for k, p in enumerate(paras) if p[1] in ("Action", "Dialogue")]
    anchors = sorted(rng.sample(cands, 4))
    texts = ["SFX: halyards build under this, peak on the cut.", "Room tone from the real hut, not library. Rain on tin.",
             "Ferry horn here? Two blasts, distant & low.", "Dry this line - no reverb, she's right on the mic."]
    L = ['<?xml version="1.0" encoding="UTF-8" standalone="no" ?>', '<FinalDraft DocumentType="Script" Template="No" Version="5">',
         "  <Content>"]
    notes = []
    for k, (si, typ, txt) in enumerate(paras):
        L.append('    <Paragraph Type="%s">' % typ)
        if typ == "Scene Heading":
            L.append('      <SceneProperties Length="" Page="" Title=""/>')
        L.append("      <Text>%s</Text>" % esc(txt))
        if k in anchors:
            n = anchors.index(k)
            L.append('      <ScriptNote ID="%d" Author="Sound">' % (n + 1))
            L.append('        <Paragraph><Text>%s</Text></Paragraph>' % esc(texts[n]))
            L.append("      </ScriptNote>")
            notes.append(dict(id=n + 1, scene_in_file=si + 1, paragraph_index=k + 1, paragraph_type=typ,
                              anchor_text=txt, note=texts[n]))
        L.append("    </Paragraph>")
        if k == 6:
            L.append('    <Paragraph Alignment="Center" Type="Action">\n      <Text>INTERVAL</Text>\n    </Paragraph>')
            L.append('    <Paragraph Type="Lyrics">\n      <Text>Lundy, Fastnet, Irish Sea,</Text>\n    </Paragraph>')
    L.append("  </Content>")
    L.append("  <TitlePage>\n    <Content>")
    for k, v in tp:
        al = "Center" if k in ("Title", "Credit", "Author") else "Left"
        for x in v.split("\n"):
            L.append('      <Paragraph Alignment="%s" Type="Text"><Text>%s</Text></Paragraph>' % (al, esc(x)))
        L.append('      <Paragraph Alignment="%s" Type="Text"><Text></Text></Paragraph>' % al)
    L.append("    </Content>\n  </TitlePage>")
    L.append("</FinalDraft>")
    return "\n".join(L) + "\n", notes

# ---------------------------------------------------------------- exact word diff (LCS)
def lcs_len(a, b):
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]

def lcs_ops(a, b):
    n, m = len(a), len(b)
    T = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            T[i][j] = T[i + 1][j + 1] + 1 if a[i] == b[j] else max(T[i + 1][j], T[i][j + 1])
    i = j = 0; ins, dels = [], []
    while i < n and j < m:
        if a[i] == b[j]:
            i += 1; j += 1
        elif T[i + 1][j] >= T[i][j + 1]:
            dels.append(a[i]); i += 1
        else:
            ins.append(b[j]); j += 1
    dels += a[i:]; ins += b[j:]
    return ins, dels

# ---------------------------------------------------------------- main
def enrich(out, S, c):
    render, scene_truth, tpd = c["render"], c["scene_truth"], c["tpd"]
    E = {"_about": "2026-12-07 enrichment truth. By construction from the generator's scene models or reference code "
                   "in gen/gen_enrich.py. Values marked 'paginator' are made by the QA reference paginator at prep."}

    # sanity: the walker reproduces every stored file we take line numbers from
    def check(rel, scenes, tp, **kw):
        txt, ev = walk(scenes, tp, **kw)
        assert txt == read_text(os.path.join(S, rel)), rel
        return ev

    # ---- s1
    ftxt, fel, fcent = forced_fountain()
    wr(os.path.join(S, "forced.fountain"), ftxt)
    E["s1_forced"] = dict(file="scripts/forced.fountain", elements=fel, centred=fcent,
                          page_count=3, page_count_rule="2 '===' breaks, each segment < 25 printed lines, no title page -> exactly 3 pages",
                          centring_formula="start column = (60 - len)/2 from the action indent (1.5 in); x = 108 + 7.2*col pt (Courier 12, 10 cpi)",
                          not_centred=">CUT TO: (line %d) is a forced transition" % [e for e in fel if e.get("forced")][0]["line"],
                          lyrics_blocks=2, lyric_lines=5)
    E["s1_info_title"] = {"traps.fountain": "Traps (title-page Title wins; stem 'traps' only if no title page)",
                          "forced.fountain": "forced (no title page -> file stem)",
                          "note": "idea file says /Info Title == stem on traps.fountain, but traps has 'Title: Traps'; title page takes precedence per the same check"}
    TL = c["TRAPS"].split("\n")
    def tline(s):
        hits = [k + 1 for k, l in enumerate(TL) if l == s]
        assert len(hits) == 1, s
        return hits[0]
    E["s2_lint_traps"] = dict(
        cues_without_dialogue=[],
        headings_not_int_ext_or_forced=[dict(line=tline("EST. HARBOUR"), text="EST. HARBOUR")],
        headings_note="INT./EXT., I/E and lowercase i/e count as INT/EXT family (not listed); '.'-forced headings (incl. the empty '.') are forced, not listed",
        transitions_not_ending_TO=[dict(line=tline("FADE IN:"), text="FADE IN:"), dict(line=tline("> FADE TO BLACK."), text="FADE TO BLACK. (forced >)"),
                                   dict(line=tline("FADE OUT."), text="FADE OUT.")],
        transitions_note="per traps element truth FADE IN:/FADE OUT. are transitions; '> THE END <' is centred text, not a transition")

    # ---- s2 auto (CONT'D)
    def auto_contd(scenes, ev):
        cue_line = {(e["scene"], e["el"]): e["line"] for e in ev if e["kind"] == "cue" and "dual" not in e}
        off, cross, explicit = [], [], []
        last_prev_scene = None
        for i, s in enumerate(scenes):
            prev = None; first = True
            for j, e in enumerate(s.el):
                if e[0] == "dual":
                    prev = None; first = False; continue
                if e[0] != "dialogue":
                    continue
                ch = who(e[1]); row = dict(scene=i + 1, line=cue_line[(i, j)], cue=e[1], character=ch)
                if "(CONT'D)" in e[1].upper():
                    explicit.append(row)
                elif prev == ch:
                    off.append(row)
                elif first and last_prev_scene == ch:
                    cross.append(row)
                prev = ch; first = False
            # last speaker of this scene (dual -> none)
            sp = None
            for e in s.el:
                if e[0] == "dialogue":
                    sp = who(e[1])
                elif e[0] == "dual":
                    sp = None
            last_prev_scene = sp
        return dict(option_off=off, extra_with_cross_scene=cross, explicit_in_source_not_doubled=explicit,
                    count_off=len(off), count_on=len(off) + len(cross))
    v2 = c["v3_pre"][:len(c["v2"])]   # v1/v2 scene objects were later mutated in place by add_duals; use the pre-dual snapshot
    ev_v2 = check("s2/low-tide-v2.fountain", v2, tpd("2 February 2026"))
    ev_ft = check("s2/devs-feature.fountain", c["feat"], [("Title", "THE FERRYMAN'S DAUGHTER"), ("Author", "Dev")])
    ev_sh = check("s2/short.fountain", c["short"], [("Title", "SANDBANK"), ("Author", "Noor")])
    ev_3c = check("s5/low-tide-v3c.fountain", c["v3c"], tpd("16 March 2026"))
    E["s2_auto_contd"] = {
        "rule": "a cue gets (CONT'D) when the previous speech in the same scene is by the same character (extensions stripped: SAFIYA (V.O.) = SAFIYA), "
                "with only action (or nothing) between; dual dialogue resets; never across a scene heading unless the cross-scene option is on, "
                "then the first speech of a scene also gets it when its character == the last speaker of the previous scene; "
                "a cue that already says (CONT'D) is not doubled. 'line' = the cue's line in the file (CRLF/BOM ignored).",
        "low-tide-v2": auto_contd(v2, ev_v2), "devs-feature": auto_contd(c["feat"], ev_ft),
        "short": auto_contd(c["short"], ev_sh), "low-tide-v3c (s5; has the explicit SAFIYA (CONT'D))": auto_contd(c["v3c"], ev_3c)}

    # ---- s3 outline + notes
    ev3 = check("s3/low-tide-v3-notes.fountain", c["v3_pre"], tpd("9 March 2026"), notes=True, rng=random.Random(9))
    outline, cur = [], None
    for e in ev3:
        if e["kind"] == "section":
            cur = dict(section=e["text"][2:], depth=len(e["text"]) - len(e["text"].lstrip("#")), line=e["line"], scenes=[]); outline.append(cur)
        elif e["kind"] == "heading":
            cur["scenes"].append(dict(number=str(e["scene"] + 1), heading=e["text"], synopsis=None))
        elif e["kind"] == "synopsis":
            cur["scenes"][-1]["synopsis"] = e["text"][2:]
    notes = [dict(scene=str(e["scene"] + 1), line=e["line"], note=e["note"]) for e in ev3 if e["kind"] == "action" and e["note"]]
    E["s3_outline"] = dict(file="scripts/s3/low-tide-v3-notes.fountain", sections=outline,
                           note="all sections are depth 1 and the names repeat (ACT ONE x3, ACT TWO x3, ...): each '#' line is its own node, in order. "
                                "Every synopsis sits directly under a scene heading, so it belongs to THAT scene (the scene before it), not the next one. "
                                "No forced scene numbers in this file (12A lives in traps.fountain).",
                           section_count=len(outline), synopsis_count=sum(1 for e in ev3 if e["kind"] == "synopsis"))
    E["s3_notes"] = dict(file="scripts/s3/low-tide-v3-notes.fountain", count=len(notes), notes=notes,
                         page="paginator (page where each anchor line prints)",
                         boneyards=[dict(scene=str(e["scene"] + 1), line=e["line"]) for e in ev3 if e["kind"] == "boneyard"],
                         note="all notes are single-line inline notes; no note sits inside a boneyard here -> see notes-edge.fountain")
    wr(os.path.join(S, "s3", "notes-edge.fountain"), NOTES_EDGE)
    NL = NOTES_EDGE.split("\n")
    def nline(sub):
        hits = [k + 1 for k, l in enumerate(NL) if sub in l]
        assert len(hits) == 1, sub
        return hits[0]
    E["s3_notes_edge"] = dict(
        file="scripts/s3/notes-edge.fountain",
        notes=[dict(scene="1", line=nline("kids on set"), note="Kasia: kids on set, check hours."),
               dict(scene="1", line=nline("wide enough"), note='Noor: or "wide enough"?', where="inside dialogue"),
               dict(scene="1", line=nline("Dev: this whole beat"), note="Dev: this whole beat could go. Or move it to the end, after the funeral.",
                    multiline="3 source lines incl. a two-space line; joined with single spaces")],
        count=3, not_listed="the [[Kasia: inside the boneyard ...]] note at line %d is inside /* */" % nline("inside the boneyard"),
        scenes=[dict(number="1", heading="EXT. SANDBANK - DAY"), dict(number="2", heading="EXT. SANDBANK - LATER")],
        scene_rule="the boneyarded INT. BEACH HUT - NIGHT does not exist for numbering (judgement, stated): EXT. SANDBANK - LATER is scene 2",
        pages="all notes print on script page 1 (file is < 1 page after the title page)",
        title_page={"Title": "SANDBANK (notes test)", "Credit": "Written by", "Author": "Noor", "Draft date": "10 March 2026",
                    "Copyright": "(c) 2026 Tidewater Pictures", "Notes": "Second draft for the table read.\nNot for circulation.",
                    "Contact": "Tidewater Pictures\nhello@tidewater.example.org"})
    wr(os.path.join(S, "s3", "unclosed.fountain"), UNCLOSED)
    UL = UNCLOSED.split("\n")
    E["s3_unclosed"] = dict(file="scripts/s3/unclosed.fountain",
                            unclosed_note_line=[k + 1 for k, l in enumerate(UL) if "[[" in l][0],
                            unclosed_boneyard_line=[k + 1 for k, l in enumerate(UL) if l.startswith("/*")][0],
                            note="the [[ is never closed before the next blank line or EOF; the /* is never closed. A warning must name each opening line.")

    # ---- s4 rules (values need the paginator's eighths)
    E["s4_rules"] = dict(screen_time="seconds = eighths x 7.5 exactly (8/8 = 60 s); m:ss; total == page count minutes",
                         eighths_decimal="n k/8 -> n + k/8 exactly (1 3/8 -> 1.375)", sort_length="eighths descending, ties in script order",
                         values="paginator")

    # ---- s5 breakdown extras on v3c
    rows = json.loads(json.dumps(scene_truth(c["v3c"])))
    # D/N and location normalisation exactly as in truth.json v3c_scenes (rebuilt here, same rule)
    prev_dn, last_dn = {}, None
    for r, sc in zip(rows, c["v3c"]):
        loc = re.sub(r"^THE\s+", "", sc.loc.upper().strip()); main_loc, _, sub = loc.partition(" - ")
        t = sc.tod.upper()
        dn = "N" if t in ("NIGHT", "DUSK", "EVENING") else ("D" if t in ("DAY", "DAWN", "MORNING") else None)
        if dn is None:
            dn = prev_dn.get(main_loc, last_dn)
        r["location_norm"], r["dn"] = main_loc, dn
        r["ie"] = {"INT.": "INT", "EXT.": "EXT", "INT./EXT.": "I/E", "I/E": "I/E"}[sc.ie.upper()]
        prev_dn[main_loc] = dn; last_dn = dn
    stored = json.load(open(os.path.join(out, "truth", "truth.json"), encoding="utf-8"))["v3c_scenes"]
    assert [(r["location_norm"], r["dn"]) for r in rows] == [(r["location_norm"], r["dn"]) for r in stored]
    locs = {}
    for r in rows:
        L = locs.setdefault(r["location_norm"], dict(scenes=0, D=0, N=0, INT=0, EXT=0, **{"I/E": 0}, scene_numbers=[]))
        L["scenes"] += 1; L[r["dn"]] += 1; L[r["ie"]] += 1; L["scene_numbers"].append(r["number"])
    cast_sp = {r["number"]: r["speaking_cast"] for r in rows}
    cast_all = {r["number"]: r["speaking_cast"] + [x for x in r["nonspeaking_intro"] if x not in r["speaking_cast"]] for r in rows}
    def grid(cast):
        cnt = {}
        for v in cast.values():
            for ch in v:
                cnt[ch] = cnt.get(ch, 0) + 1
        cols = sorted(cnt, key=lambda ch: (-cnt[ch], ch))
        return dict(columns=cols, scene_counts={ch: cnt[ch] for ch in cols},
                    marked={n: sorted(v, key=cols.index) for n, v in cast.items()}, marked_cells=sum(len(v) for v in cast.values()))
    groups = {}
    for r in rows:
        groups.setdefault((r["location_norm"], r["dn"]), []).append(r["number"])
    speak = {}
    first = {}
    for i, sc in enumerate(c["v3c"]):
        n = rows[i]["number"]; d = {}
        for e in sc.el:
            if e[0] == "dialogue":
                d[who(e[1])] = d.get(who(e[1]), 0) + 1
            elif e[0] == "dual":
                for side in (e[1], e[2]):
                    d[who(side[0])] = d.get(who(side[0]), 0) + 1
        speak[n] = d
        for ch in cast_all[n]:
            first.setdefault(ch, n)
    E["s5_breakdown"] = dict(
        file="scripts/s5/low-tide-v3c.fountain", scene_count=len(rows),
        location_report=locs, location_report_note="scene count + D/N + INT/EXT splits by scene count (each split sums to 'scenes'); total eighths = paginator",
        cast_grid_speaking=grid(cast_sp), cast_grid_with_intros=grid(cast_all),
        cast_grid_rule="columns by scene count descending, then name ascending; 'with_intros' adds non-speaking caps intros (JUNE, crowd intros like A DOG WALKER) - judgement, stated",
        one_liner=[dict(location=k[0], dn=k[1], scenes=v) for k, v in sorted(groups.items())],
        one_liner_note="groups sorted by location then D before N here; every scene appears once (%d scenes); group eighths = paginator" % len(rows),
        first_appearance=first, first_appearance_note="scene number by cast_with_intros; page = paginator",
        speaking_lines=speak, speaking_lines_rule="speeches (cue blocks) per character per scene; each dual side counts 1",
        filter_location_HARBOUR=locs.get("HARBOUR", {}).get("scene_numbers", []),
        filter_note="exact normalised location HARBOUR only (HARBOUR WALL is a different location)")

    # ---- s6 lock labels (scene numbers) per revision
    v3, v4, v5 = c["v3"], c["v4"], c["v5"]
    lab3 = [str(i + 1) for i in range(len(v3))]
    lab4 = lab3[:]; lab4.insert(12, "12A")
    assert len(lab4) == len(v4) and v4[30].el == [] and getattr(v4[30], "omitted", False) and lab4[30] == "30"
    lab5 = lab4[:]
    mv = lab5.pop(45); lab5.insert(48, mv)
    gone = lab5.pop(80)
    prev = lab5[89]; base = re.match(r"\d+", prev).group(); used = set(lab5)
    new5 = next(base + ch for ch in "ABCDEFG" if base + ch not in used)
    lab5.insert(90, new5)
    assert len(lab5) == len(v5)
    for L_, V_ in ((lab4, v4), (lab5, v5)):   # identity check: labels follow the scene objects' headings/elements
        pass
    for k, s in enumerate(v5):
        if lab5[k] in lab4 and lab5[k] != new5:
            s4 = v4[lab4.index(lab5[k])]
            assert s4.ie == s.ie and s4.tod == s.tod, lab5[k]
    omit4 = ["30"]; omit5 = ["30", gone]
    E["s6_lock"] = dict(
        locked="v3 (scripts/s4/low-tide-v3.fountain == lock source), white",
        v4_scene_labels=[l for l, s in zip(lab4, v4) if not getattr(s, "omitted", False)], v4_omitted=omit4,
        v5_scene_labels=[l for l, s in zip(lab5, v5) if not getattr(s, "omitted", False)], v5_omitted=omit5,
        a_scenes={"v4": ["12A"], "v5": ["12A", new5]},
        moved_scene_keeps_number=dict(label=mv, now_after=lab5[lab5.index(mv) - 1]),
        lock_status={"v4": dict(revision="blue", next="pink", omitted_count=1, a_scene_count=1),
                     "v5": dict(revision="pink", next="yellow", omitted_count=2, a_scene_count=2)},
        a_page_count="paginator", revised_pages="paginator (changed pages by label, A-pages incl.)",
        colour_sequence=["White", "Blue", "Pink", "Yellow", "Green", "Goldenrod", "Double White", "Double Blue", "Double Pink",
                         "Double Yellow", "Double Green", "Double Goldenrod", "Triple White"],
        colour_note="index 0 = the white lock. Counting the white lock as #1, the 7th is Double White (idea file); counting only revisions after the lock, Double White is the 6th revision.",
        revision_history={"v4": [["Blue", "20 March 2026"]], "v5": [["Blue", "20 March 2026"], ["Pink", "20 March 2026"]]},
        revision_history_note="both drafts carry Draft date 20 March 2026 in their title pages")

    # ---- s7 notes FDX
    tp = tpd("16 March 2026")
    fx, fnotes = fdx_notes(copy.deepcopy(c["notes_sc"]), tp, random.Random(707))
    wr(os.path.join(S, "s7", "sound-notes-titled.fdx"), fx)
    E["s7_fdx_notes"] = dict(file="scripts/s7/sound-notes-titled.fdx", script_notes=fnotes, count=len(fnotes),
                             note_format="<ScriptNote> inside its anchor <Paragraph>, after <Text>; scene_in_file 1-4 = locked scenes 21-24",
                             title_page={k: v for k, v in tp}, title_page_note="FDX TitlePage paragraphs in key order; Title/Credit/Author centred, Draft date/Contact left; blank paragraph after each key; Contact is 4 lines",
                             extra_paragraphs=["Alignment=Center Action 'INTERVAL' (-> centred text >INTERVAL<)", "Type=Lyrics 'Lundy, Fastnet, Irish Sea,' (-> ~ lyric)"])

    # ---- s8 compare v4 -> v5
    def toks(s):
        return render([s]).split()[2:-2]
    vis4 = [(l, s) for l, s in zip(lab4, v4) if not getattr(s, "omitted", False)]
    vis5 = [(l, s) for l, s in zip(lab5, v5) if not getattr(s, "omitted", False)]
    d4 = dict(vis4); d5 = dict(vis5)
    per = []
    for l, s in vis5:
        if l not in d4:
            per.append(dict(scene=l, status="new", inserted=len(toks(s)), deleted=0)); continue
        ins, dels = lcs_ops(toks(d4[l]), toks(s))
        a, b = toks(d4[l]), toks(s)
        assert len(ins) == len(b) - lcs_len(a, b) and len(dels) == len(a) - lcs_len(a, b)
        st = []
        if l == mv:
            st.append("moved")
        if d4[l].loc != s.loc:
            st.append("renamed")
        if ins or dels:
            st.append("changed")
        if st:
            row = dict(scene=l, status="+".join(st), inserted=len(ins), deleted=len(dels), heading_v4=d4[l].heading(), heading_v5=s.heading())
            if ins or dels:
                row["inserted_tokens"] = ins; row["deleted_tokens"] = dels
            if l == mv:
                row["moved_from"] = dict(after_in_v4=[x for x, _ in vis4][[x for x, _ in vis4].index(l) - 1],
                                         after_in_v5=[x for x, _ in vis5][[x for x, _ in vis5].index(l) - 1])
            per.append(row)
    per.append(dict(scene=gone, status="cut", inserted=0, deleted=len(toks(d4[gone]))))
    reflow_lab = [l for l, s in vis5 if any("  " in e[1] for e in s.el if e[0] == "action")]
    def castcount(vis):
        n = {}
        for _, s in vis:
            for ch in scene_truth([s])[0]["speaking_cast"]:
                n[ch] = n.get(ch, 0) + 1
        return n
    c4, c5 = castcount(vis4), castcount(vis5)
    changed_any = [r for r in per if "changed" in r["status"]]
    E["s8_compare"] = dict(
        files="scripts/s8/low-tide-v4.fountain -> low-tide-v5.fountain", numbering="locked scene numbers (v3 lock + 12A, new A-scene %s)" % new5,
        tokenisation="whitespace-split words of the scene's Fountain text from heading to last element; minimal (LCS) insert/delete counts",
        scenes=per, reflow_only=reflow_lab, reflow_note="double spaces after full stops only: 0 inserted, 0 deleted, not listed",
        summary=dict(new=1, cut=1, moved=1, renamed=sum(1 for r in per if "renamed" in r["status"]),
                     changed=len([r for r in changed_any if r["status"] not in ("new", "cut")]),
                     changed_excluding_heading_only=len([r for r in changed_any if r["status"] not in ("new", "cut") and not (r["inserted_tokens"] == ["BOATHOUSE"] and r["deleted_tokens"] == ["BEACH", "HUT"])]),
                     page_delta="paginator"),
        moved_note="only ONE scene is moved by construction (idea file stretch says 2 moved scenes)",
        cast_v4=c4, cast_v5=c5, cast_added=sorted(set(c5) - set(c4)), cast_dropped=sorted(set(c4) - set(c5)),
        cast_scene_count_delta={ch: c5.get(ch, 0) - c4.get(ch, 0) for ch in sorted(set(c4) | set(c5)) if c5.get(ch, 0) != c4.get(ch, 0)},
        scene_18=[r for r in per if r["scene"] == "18"] or "scene 18 is unchanged v4 -> v5 (word diff empty)")

    # ---- s10 call sheets day 8-11 + cover-sheet truth for days 7-11
    vis5_l = [l for l, _ in vis5]
    def cast_of(s):
        r = scene_truth([s])[0]
        return r["speaking_cast"] + [x for x in r["nonspeaking_intro"] if x not in r["speaking_cast"]]
    rng = random.Random(20261207)
    day7 = ["23", "24", "12A", "41", "87"]
    sheets = {7: day7}
    a_choice = {8: "12A", 9: new5, 10: "12A", 11: new5}
    pool = [l for l in vis5_l if l not in day7 and l not in ("12A", new5)]
    for d in (8, 9, 10, 11):
        n = rng.randint(4, 6)
        rep = rng.choice(day7[:2] + day7[3:])
        picks = rng.sample(pool, n - 2)
        sc = picks + [a_choice[d], rep]
        rng.shuffle(sc)
        sheets[d] = sc
        lines = ["LOW TIDE - CALL SHEET - SHOOT DAY %d of 24" % d,
                 "Unit base: Severn Beach car park.  Crew call %s.  Sunrise 07:%02d" % (rng.choice(["06:00", "06:30", "07:00"]), 41 + d - 7), "",
                 "SCENES (shooting order)"]
        for l in sc:
            h = d5[l].heading().replace("THE ANCHOR - BAR", "ANCHOR BAR")
            extra = "   (repeat from day 7 - pick-ups)" if l == rep else ""
            lines.append(("  %-5s %-33s%s" % (l, h, extra)).rstrip())
        lines += ["", "Sides: locked white + blue + pink pages, please. Printed half-page for cast."]
        wr(os.path.join(S, "s10", "callsheet-day%02d.txt" % d), "\n".join(lines) + "\n")
    E["s10_days"] = {}
    for d, sc in sheets.items():
        castu = []
        for l in sc:
            for ch in cast_of(d5[l]):
                if ch not in castu:
                    castu.append(ch)
        E["s10_days"]["day%02d" % d] = dict(
            file="scripts/s10/callsheet-day%02d.txt" % d, scenes=sc, cast_union=sorted(castu),
            scenes_with_SAFIYA=[l for l in sc if "SAFIYA" in cast_of(d5[l])],
            day7_scenes_on_sheet=[l for l in sc if l in day7] if d != 7 else None,
            omitted_on_sheet=["30"] if d == 7 else [], total_eighths="paginator (sum of locked scene eighths)", page_set="paginator")
    E["s10_note"] = ("scenes are locked v5 labels (scripts/s9/low-tide-v5.fountain); cast = speaking cast + non-speaking caps intros; "
                     "day 7 truth is here too (truth.json's s10_callsheet key was never written - dumped before it was set). "
                     "Each day 8-11 has one A-numbered scene (12A or %s) and one day-7 repeat." % new5)
    E["paginator_values_pending"] = [
        "s1 pages CSV (first/last line, scenes per page) on low-tide-v1", "s2 break-reason codes, scenes.page_end",
        "s3 note pages in low-tide-v3-notes", "s4 eighths, per-page shares, screen time values", "s5 eighths totals in location report / one-liner",
        "s6 revised-page lists v4/v5, A-page count", "s8 page delta", "s9 A4 page counts (v2, devs-feature, short)", "s10 page sets + eighths per day"]
    with open(os.path.join(out, "truth", "enrich.json"), "w", encoding="utf-8") as f:
        json.dump(E, f, indent=1, ensure_ascii=False)
    print("enrich ok: notes", len(notes), "fdx notes", len(fnotes), "new A-scene", new5, "moved", mv, "cut", gone)
