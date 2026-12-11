"""Generate Noor's scripts/ folder for slugline ("Low Tide" drafts v1-v5, Dev's feature, a short, FDX files)
and truth/ (element truth for traps, scene/cast/location truth per draft, revision and compare logs).
Usage: python3 -I gen_slugline.py --out .. [--seed 3]
       python3 -I gen_slugline.py --big DIR     (s10: 300-page script for the timing check)
Pure stdlib. All text is original."""
import argparse, copy, json, os, random, re

ap = argparse.ArgumentParser()
ap.add_argument("--out")
ap.add_argument("--seed", type=int, default=3)
ap.add_argument("--big")
args = ap.parse_args()

LOCS = [("INT.", "SAFIYA'S FLAT", ["NIGHT", "DAY", "MORNING"]), ("EXT.", "HARBOUR", ["NIGHT", "DAY", "DAWN"]),
        ("INT.", "BEACH HUT", ["NIGHT", "DAY"]), ("EXT.", "MUDFLATS", ["DAY", "DUSK"]),
        ("INT.", "THE ANCHOR - BAR", ["NIGHT", "LATER"]), ("INT./EXT.", "VAN", ["MOVING - DAY", "NIGHT"]),
        ("EXT.", "SEVERN BEACH PROMENADE", ["DAY", "NIGHT"]), ("INT.", "COUNCIL OFFICE", ["DAY"]),
        ("INT.", "HOSPITAL CORRIDOR", ["NIGHT", "CONTINUOUS"]), ("EXT.", "SLIPWAY", ["DAWN", "MOMENTS LATER"]),
        ("INT.", "MAGS'S KITCHEN", ["DAY", "NIGHT"]), ("EXT.", "ESTUARY - BOAT", ["DAY", "NIGHT"]),
        ("I/E", "FERRY TERMINAL", ["DAY"]), ("INT.", "SCHOOL HALL", ["EVENING"]), ("EXT.", "CHURCH LANE", ["NIGHT"])]
CAST = ["SAFIYA", "MAGS", "TOMASZ", "OLD REG", "DEVIKA", "PC HOLLOWAY", "JUNE", "KIERAN"]
ACTION = [
    "The tide is out. Boats lean on their keels in the mud like tired animals.",
    "Safiya pulls her hood up against the drizzle and counts the mooring rings under her breath.",
    "A gull lands on the bonnet of the van, looks at her, decides she isn't worth it.",
    "Mags wipes the same glass for the third time. Nobody is ordering.",
    "Rain needles the window. The radiator ticks.",
    "Tomasz drags a crate of lines down the slipway. Every step sucks at his boots.",
    "Somewhere a halyard slaps against a mast, steady as a metronome.",
    "The kettle clicks off. Neither of them moves to pour.",
    "Old Reg sits on the bench he has sat on for forty years, facing the wrong way, away from the sea.",
    "Headlights sweep across the hut and keep going.",
    "Safiya finds a photograph tucked behind the fuse box: two girls on a sandbank, grinning, sunburnt.",
    "She turns it over. A date in biro, nearly gone.",
    "The water starts to come back in. Slowly, then not slowly at all.",
    "Kieran is already on the slipway when she gets there, phone torch shaking.",
    "A council notice is cable-tied to the railings: CLOSED UNTIL FURTHER NOTICE.",
    "Mags laughs, a short ugly sound, and then she is crying and pretending she isn't.",
    "The ferry horn sounds twice across the estuary.",
    "June files the letter under a stack of other letters. She doesn't look at it again.",
    "PC Holloway writes something in her notebook and underlines it twice.",
    "Mud to the knees. Safiya keeps going.",
    "Through the window: the lights of the bridge, strung across the dark like a sentence nobody finishes.",
    "The van won't start. She tries again. And again.",
    "Silence, apart from the fridge.",
    "Tomasz holds out a hand. She takes it, and he hauls her up onto the wall.",
    "Rain on the tin roof, loud as applause.",
    "The photograph again. Safiya props it against the kettle and stares at it.",
    "A small boat drifts free of its mooring, turning slowly in the current.",
    "Devika arrives in a suit that has never seen mud. It is about to.",
]
LINES = [
    "You're not supposed to be down here when the tide's turning.", "I know what the tide does. I grew up on it.",
    "Then you know better.", "Did she ever say anything? About that summer?", "She said a lot of things. None of them true.",
    "Mags, look at me.", "I am looking at you. That's the problem.", "We've got two hours. Maybe less.",
    "The council want it sold by March.", "Over my dead body. Or Reg's, more likely.", "That's not funny.",
    "It's a bit funny.", "Why did you come back?", "I didn't have anywhere else to go. That's the honest answer.",
    "Tide tables don't lie. People do.", "Is that the van?", "It was the van. It's a planter now.",
    "Do you want a tea or do you want the truth?", "Both. Tea first.", "You shouldn't have kept this.",
    "I didn't keep it. It kept me.", "There's a man from the council outside. He's got a clipboard.",
    "They've always got a clipboard.", "Safiya. It wasn't your fault.", "I was there. I was holding the rope.",
    "And then you let go. Everyone lets go eventually.", "Mr. Okafor said we could have the hall till ten.",
    "Dr. Patel says she's stable. Whatever that means.", "Don't. Just don't.", "Fine.",
    "We could fix it. The hut, the boat, all of it.", "With what money?", "With your money, obviously.",
    "Kieran, put the phone down.", "It's evidence!", "It's a video of a gull.",
    "Did you hear that?", "Hear what?", "Exactly. No engine.", "I'm not leaving her out there.",
    "Nobody's asking you to.", "You are, though. Every time you look at the water.",
    "The bridge lights go off at midnight now. To save money.", "Everything's to save money round here.",
    "When did you last sleep?", "Tuesday. Possibly.", "Right. Bed. Now.", "You're not my mum.",
    "No. Your mum would've let you drown.", "That's a horrible thing to say.", "I know. I'm sorry.",
]
EXCHANGES = [
    ["You're not supposed to be down here when the tide's turning.", "I know what the tide does. I grew up on it.", "Then you know better."],
    ["Did she ever say anything? About that summer?", "She said a lot of things. None of them true."],
    ["Mags, look at me.", "I am looking at you. That's the problem."],
    ["We've got two hours. Maybe less.", "Then stop talking and grab the other end."],
    ["The council want it sold by March.", "Over my dead body. Or Reg's, more likely.", "That's not funny.", "It's a bit funny."],
    ["Why did you come back?", "I didn't have anywhere else to go. That's the honest answer."],
    ["Is that the van?", "It was the van. It's a planter now."],
    ["Do you want a tea or do you want the truth?", "Both. Tea first."],
    ["You shouldn't have kept this.", "I didn't keep it. It kept me."],
    ["There's a man from the council outside. He's got a clipboard.", "They've always got a clipboard."],
    ["It wasn't your fault.", "I was there. I was holding the rope.", "And then you let go. Everyone lets go eventually."],
    ["Mr. Okafor said we could have the hall till ten. Dr. Patel's doing the raffle.", "God help us all."],
    ["Dr. Patel says she's stable. Whatever that means.", "It means stable. Sit down."],
    ["We could fix it. The hut, the boat, all of it.", "With what money?", "With your money, obviously."],
    ["Kieran, put the phone down.", "It's evidence!", "It's a video of a gull."],
    ["Did you hear that?", "Hear what?", "Exactly. No engine."],
    ["I'm not leaving her out there.", "Nobody's asking you to.", "You are, though. Every time you look at the water."],
    ["The bridge lights go off at midnight now. To save money.", "Everything's to save money round here."],
    ["When did you last sleep?", "Tuesday. Possibly.", "Right. Bed. Now.", "You're not my mum."],
    ["Tide tables don't lie. People do.", "Is that from a fridge magnet?", "Calendar. 2009."],
    ["I found her diary. The last page is just tide times.", "That was her, all over. Never wrote how she felt, just when the water would come."],
    ["You'll miss the ferry.", "There's another one.", "Not today there isn't. Strike."],
    ["How long have you known?", "Since the funeral. Reg told me at the wake, after the third whisky.", "And you said nothing. For six years."],
]
LINES = [l for e in EXCHANGES for l in e]
PARENS = ["(beat)", "(quietly)", "(not looking up)", "(to Tomasz)", "(re: the photo)", "(laughing despite herself)", "(into phone)"]

def wrap_join(sents):
    return " ".join(sents)

class Scene:
    def __init__(self, ie, loc, tod, elements, nonspeaking=()):
        self.ie, self.loc, self.tod, self.el = ie, loc, tod, elements
        self.nonspeaking = list(nonspeaking)
        self.forced_num = None
    def heading(self):
        return "%s %s - %s" % (self.ie, self.loc, self.tod)

def make_scene(rng, idx, size=1.0):
    ie, loc, tods = rng.choice(LOCS)
    tod = rng.choice(tods)
    el = []
    ncast = rng.randint(1, 3)
    who = rng.sample(CAST[:6], ncast)
    intro = []
    if rng.random() < 0.2:
        extra = rng.choice(["A DELIVERY DRIVER", "TWO TEENAGERS", "A DOG WALKER", "THE HARBOURMASTER"])
        intro.append(extra)
        el.append(("action", "%s %s." % (extra, rng.choice(["watches from a distance", "hurries past, not looking", "shouts something we can't hear"]))))
    n = max(2, int(rng.randint(3, 9) * size))
    el.append(("action", wrap_join(rng.sample(ACTION, rng.randint(1, 3)))))
    for k in range(n):
        if rng.random() < 0.3 or len(who) == 0:
            el.append(("action", wrap_join(rng.sample(ACTION, rng.randint(1, 4)))))
        else:
            exch = rng.choice(EXCHANGES)
            pair = who if len(who) > 1 else who + [rng.choice([c for c in CAST[:6] if c not in who])]
            for j, line in enumerate(exch):
                c = pair[j % 2]
                ext = rng.choice(["", "", "", "", "", " (O.S.)", " (V.O.)"]) if j == 0 else ""
                par = rng.choice(PARENS) if rng.random() < 0.2 else None
                if j == len(exch) - 1 and rng.random() < 0.12:
                    line = line + " " + wrap_join(rng.sample(LINES, 3))   # an occasional long speech (page-break cases)
                el.append(("dialogue", c + ext, par, line))
    if rng.random() < 0.12:
        el.append(("transition", rng.choice(["CUT TO:", "SMASH CUT TO:", "DISSOLVE TO:", "MATCH CUT TO:"])))
    return Scene(ie, loc, tod, el, intro)

def render(scenes, title_page=None, notes=False, numbers=False, rng=None):
    out = []
    if title_page:
        for k, v in title_page:
            if "\n" in v:
                out.append("%s:" % k)
                out += ["    " + x for x in v.split("\n")]
            else:
                out.append("%s: %s" % (k, v))
        out.append("")
    out.append("FADE IN:")
    out.append("")
    for i, s in enumerate(scenes):
        if notes and i % 9 == 0:
            out.append("# ACT %s" % ["ONE", "TWO", "TWO (B)", "THREE"][min(3, i // 25)])
            out.append("")
        h = s.heading()
        if s.forced_num:
            h += " #%s#" % s.forced_num
        out.append(h); out.append("")
        if notes and i % 4 == 1:
            out.append("= %s" % rng.choice(["Safiya finds the photo.", "Mags refuses to sell.", "The van dies again.", "Reg remembers the flood."]))
            out.append("")
        for e in s.el:
            if e[0] == "action":
                txt = e[1]
                if notes and rng.random() < 0.15:
                    txt += " [[Kasia: can we get this in one take?]]"
                out.append(txt); out.append("")
            elif e[0] == "dialogue":
                out.append(e[1])
                if e[2]:
                    out.append(e[2])
                out.append(e[3]); out.append("")
            elif e[0] == "dual":
                out.append(e[1][0]); out.append(e[1][1]); out.append("")
                out.append(e[2][0] + " ^"); out.append(e[2][1]); out.append("")
            elif e[0] == "transition":
                out.append(e[1]); out.append("")
        if notes and i % 11 == 5:
            out.append("/* Old version of this scene had Reg on the roof.")
            out.append("")
            out.append("REG")
            out.append("I'm not coming down till they fix the gutters.")
            out.append("*/"); out.append("")
    out.append("FADE OUT.")
    return "\n".join(out) + "\n"

def est_lines(scenes):
    n = 0
    for s in scenes:
        n += 2
        for e in s.el:
            if e[0] == "action":
                n += len(e[1]) // 60 + 2
            elif e[0] == "dialogue":
                n += 1 + (1 if e[2] else 0) + len(e[3]) // 35 + 2
            elif e[0] == "dual":
                n += 6
            else:
                n += 2
    return n

def script(rng, pages, size=1.0):
    scenes = []
    while est_lines(scenes) < pages * 55:
        scenes.append(make_scene(rng, len(scenes), size))
    return scenes

def norm_loc(s):
    return re.sub(r"\s+", " ", s.loc.upper()).strip()

def scene_truth(scenes):
    rows = []
    for i, s in enumerate(scenes):
        cast = []
        for e in s.el:
            if e[0] == "dialogue":
                c = re.sub(r"\s*\(.*\)$", "", e[1]).strip()
                if c not in cast:
                    cast.append(c)
            if e[0] == "dual":
                for x in (e[1][0], e[2][0]):
                    c = re.sub(r"\s*\(.*\)$", "", x).strip()
                    if c not in cast:
                        cast.append(c)
        rows.append(dict(number=s.forced_num or str(i + 1), heading=s.heading(), int_ext=s.ie, location=norm_loc(s),
                         time=s.tod, speaking_cast=cast, nonspeaking_intro=s.nonspeaking))
    return rows

TRAPS = """Title: Traps
Credit: written by
Author: Noor
Draft date: 3 March 2026

FADE IN:

EXT. HARBOUR - NIGHT

Wind. The masts all ring at once.

BANG!

The sound comes from the boatyard.

SAFIYA
Who's there?

@McALLISTER
Only me. Only ever me.

.FLASHBACK - SAFIYA AGED TEN

INT./EXT. CAR - DAY

EST. HARBOUR

The whole bay from the hill. Tiny boats.

INT. BEACH HUT - NIGHT

MAGS (V.O.)
(softly)
That was the last summer anyone was happy.

CUT TO:

INT. THE ANCHOR - BAR - NIGHT

Cut to the chase. Mags slides a pint across the bar without asking.

KIERAN
(into phone)
No, the van. The VAN. It's a planter now.

THE TV IN THE CORNER SHOWS THE WEATHER. NOBODY WATCHES IT.

TOMASZ (O.S.)
Mags! Your gutter's on the pavement again!

!SAFIYA LOOKS AT THE DOOR.

> FADE TO BLACK.

> THE END <

SAFIYA
I paid (cash) for the \\rope\\ and the café wouldn't take it.

~Low tide, low tide,
~the boats are all lying down.

===

INT. HOSPITAL CORRIDOR - CONTINUOUS

PC HOLLOWAY
Mrs. Okafor? Dr. Patel will see you now.

i/e van - moving - day

Lowercase heading: should be a scene heading by the INT/EXT prefix rule.

.

Single dot line above: forced heading with nothing in it (judgement: error/warning, stated).

JUNE
*Italic*, **bold**, ***both***, _underlined_, and \\*not italic\\*.

SMASH CUT TO:

EXT. SLIPWAY - DAWN #12A#

The water comes back.

FADE OUT.
"""
TRAPS_TRUTH = [
    ("title", "Title"), ("title", "Credit"), ("title", "Author"), ("title", "Draft date"),
    ("transition", "FADE IN:"), ("scene_heading", "EXT. HARBOUR - NIGHT"), ("action", "Wind."),
    ("action", "BANG!"), ("action", "The sound comes from the boatyard."), ("character", "SAFIYA"),
    ("dialogue", "Who's there?"), ("character", "McALLISTER (forced @)"), ("dialogue", "Only me."),
    ("scene_heading", "FLASHBACK - SAFIYA AGED TEN (forced .)"), ("scene_heading", "INT./EXT. CAR - DAY"),
    ("scene_heading", "EST. HARBOUR"), ("action", "The whole bay"), ("scene_heading", "INT. BEACH HUT - NIGHT"),
    ("character", "MAGS (V.O.)"), ("parenthetical", "(softly)"), ("dialogue", "That was the last summer"),
    ("transition", "CUT TO:"), ("scene_heading", "INT. THE ANCHOR - BAR - NIGHT"),
    ("action", "Cut to the chase. ... (not a transition: mixed case, no trailing TO:)"), ("character", "KIERAN"),
    ("parenthetical", "(into phone)"), ("dialogue", "No, the van."), ("action", "THE TV IN THE CORNER ... (all caps + no dialogue after = action)"),
    ("character", "TOMASZ (O.S.)"), ("dialogue", "Mags! Your gutter"), ("action", "SAFIYA LOOKS AT THE DOOR. (forced !)"),
    ("transition", "FADE TO BLACK. (forced >)"), ("centered", "THE END"), ("character", "SAFIYA"),
    ("dialogue", "I paid (cash) for the \\rope\\ and the café ... (PDF escaping of ( ) \\ and WinAnsi é)"),
    ("lyrics", "Low tide, low tide,"), ("lyrics", "the boats are all lying down."), ("page_break", "==="),
    ("scene_heading", "INT. HOSPITAL CORRIDOR - CONTINUOUS"), ("character", "PC HOLLOWAY"),
    ("dialogue", "Mrs. Okafor? Dr. Patel ... (abbreviations are not sentence ends)"),
    ("scene_heading", "i/e van - moving - day (lowercase I/E prefix)"), ("action", "Lowercase heading..."),
    ("action_or_warning", ". (empty forced heading: stated)"), ("action", "Single dot line above..."), ("character", "JUNE"),
    ("dialogue", "emphasis: italic, bold, bold italic, underline, escaped asterisks"), ("transition", "SMASH CUT TO:"),
    ("scene_heading", "EXT. SLIPWAY - DAWN, forced scene number 12A"), ("action", "The water comes back."),
    ("transition", "FADE OUT.")]

def fdx(scenes, title):
    def esc(t):
        return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("'", "’")
    L = ['<?xml version="1.0" encoding="UTF-8" standalone="no" ?>', '<FinalDraft DocumentType="Script" Template="No" Version="5">',
         "  <Content>"]
    for i, s in enumerate(scenes):
        L.append('    <Paragraph Number="%d" Type="Scene Heading">' % (i + 1))
        L.append('      <SceneProperties Length="1/8" Page="%d" Title=""/>' % (i + 1))
        L.append("      <Text>%s</Text>" % esc(s.heading()))
        L.append("    </Paragraph>")
        for e in s.el:
            if e[0] == "action":
                parts = e[1].split(". ", 1)
                if len(parts) == 2 and i % 3 == 0:
                    L.append('    <Paragraph Type="Action">\n      <Text>%s. </Text>\n      <Text Style="Italic">%s</Text>\n    </Paragraph>' % (esc(parts[0]), esc(parts[1])))
                else:
                    L.append('    <Paragraph Type="Action">\n      <Text>%s</Text>\n    </Paragraph>' % esc(e[1]))
            elif e[0] == "dialogue":
                L.append('    <Paragraph Type="Character">\n      <Text>%s</Text>\n    </Paragraph>' % esc(e[1]))
                if e[2]:
                    L.append('    <Paragraph Type="Parenthetical">\n      <Text>%s</Text>\n    </Paragraph>' % esc(e[2]))
                L.append('    <Paragraph Type="Dialogue">\n      <Text>%s</Text>\n    </Paragraph>' % esc(e[3]))
            elif e[0] == "dual":
                L.append('    <Paragraph Type="Action">\n      <DualDialogue>')
                for side in (e[1], e[2]):
                    L.append('        <Paragraph Type="Character"><Text>%s</Text></Paragraph>' % esc(side[0]))
                    L.append('        <Paragraph Type="Dialogue"><Text>%s</Text></Paragraph>' % esc(side[1]))
                L.append("      </DualDialogue>\n    </Paragraph>")
            elif e[0] == "transition":
                L.append('    <Paragraph Type="Transition">\n      <Text>%s</Text>\n    </Paragraph>' % esc(e[1]))
        if i == 2:
            L.append('    <Paragraph Type="Shot">\n      <Text>CLOSE ON THE ROPE</Text>\n    </Paragraph>')
            L.append('    <Paragraph Type="Action">\n      <Text Style="Bold">SFX: </Text>\n      <Text> </Text>\n      <Text Style="Underline">halyards &#8212; rising</Text>\n    </Paragraph>')
    L.append("  </Content>")
    L.append('  <TitlePage><Content><Paragraph Type="Text"><Text>%s</Text></Paragraph></Content></TitlePage>' % esc(title))
    L.append("</FinalDraft>")
    return "\n".join(L) + "\n"

def wr(path, text, crlf=False, bom=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = text.replace("\n", "\r\n") if crlf else text
    with open(path, "wb") as f:
        f.write((b"\xef\xbb\xbf" if bom else b"") + data.encode("utf-8"))

def add_duals(rng, scenes, k):
    idx = rng.sample(range(5, len(scenes)), k)
    for i in idx:
        s = scenes[i]
        a, b = rng.sample(CAST[:4], 2)
        pos = rng.randint(1, len(s.el))
        s.el.insert(pos, ("dual", (a, wrap_join(rng.sample(LINES, rng.randint(1, 3)))), (b, wrap_join(rng.sample(LINES, rng.randint(1, 4))))))
    return sorted(idx)

CALLSHEET = """LOW TIDE - CALL SHEET - SHOOT DAY 7 of 24
Unit base: Severn Beach car park.  Crew call 06:30.  Sunrise 07:41

SCENES (shooting order)
  23    INT. BEACH HUT - NIGHT           D/N: N   (blackout on the windows)
  24    INT. BEACH HUT - DAY
  12A   EXT. HARBOUR - DAWN               weather cover: none
  41    EXT. MUDFLATS - DUSK
  87    INT. THE ANCHOR - BAR - NIGHT     (pick-ups only, if time)
  30    - (on the old sheet - Kasia to check)

Sides: locked white + blue pages, please. Printed half-page for cast.
"""

def main():
    rng = random.Random(args.seed)
    if args.big:
        sc = script(rng, 300)
        wr(os.path.join(args.big, "omnibus-300pp.fountain"), render(sc, [("Title", "Low Tide - all drafts omnibus"), ("Author", "Noor")]))
        print("big scenes", len(sc)); return
    out = os.path.abspath(args.out)
    S = os.path.join(out, "samples", "scripts"); T = {}
    tp = [("Title", "LOW TIDE"), ("Credit", "Written by"), ("Author", "Noor & Dev"), ("Draft date", "%s"),
          ("Contact", "Tidewater Pictures\n12 Example Wharf\nBristol BS1 0XX\nhello@tidewater.example.org")]
    def tpd(d):
        return [(k, v % d if k == "Draft date" else v) for k, v in tp]
    v1 = script(rng, 34)
    wr(os.path.join(S, "low-tide-v1.fountain"), render(v1, tpd("12 January 2026")))
    wr(os.path.join(S, "traps.fountain"), TRAPS)
    T["traps_elements"] = TRAPS_TRUTH
    T["v1_scenes"] = scene_truth(v1)
    T["v1_est_lines"] = est_lines(v1)
    # s2
    v2 = v1 + script(rng, 8)
    wr(os.path.join(S, "s2", "low-tide-v2.fountain"), render(v2, tpd("2 February 2026")), crlf=True)
    feat = script(rng, 131)
    wr(os.path.join(S, "s2", "devs-feature.fountain"), render(feat, [("Title", "THE FERRYMAN'S DAUGHTER"), ("Author", "Dev")]))
    short = script(rng, 12)
    wr(os.path.join(S, "s2", "short.fountain"), render(short, [("Title", "SANDBANK"), ("Author", "Noor")]), bom=True)
    T["s2_est_lines"] = {"low-tide-v2": est_lines(v2), "devs-feature": est_lines(feat), "short": est_lines(short)}
    # s3: notes-heavy production draft with title page
    v3 = v2 + script(rng, 60)
    wr(os.path.join(S, "s3", "low-tide-v3-notes.fountain"), render(v3, tpd("9 March 2026"), notes=True, rng=random.Random(9)))
    # s4/s5: v3 with 6 dual dialogue blocks; same file used for breakdown
    v3_pre = copy.deepcopy(v3)   # enrichment: snapshot of the scene model the s3 notes file was rendered from
    duals = add_duals(rng, v3, 6)
    v3[13].forced_num = None
    txt3 = render(v3, tpd("16 March 2026"))
    wr(os.path.join(S, "s4", "low-tide-v3.fountain"), txt3)
    T["v3_dual_scenes"] = [i + 1 for i in duals]
    T["v3_scenes"] = scene_truth(v3)
    # s5 breakdown copy (v3c): v3 plus planted heading / location / character cases
    v3c = copy.deepcopy(v3)
    D = lambda c, l, par=None: ("dialogue", c, par, l)
    planted = [
        (10, Scene("INT.", "THE BEACH HUT", "LATER", [("action", "The kettle again. SAM (40s), soaked, stands in the doorway."),
              D("SAFIYA", "You'd better come in, then."), D("SAM", "I won't stay."), D("SAFIYA (CONT'D)", "Nobody ever does.")])),
        (25, Scene("int.", "beach hut", "NIGHT", [("action", "Rain on the tin roof."), D("MAGS", "Is that you?"), D("SAFIYA (V.O.)", "Who else would it be?")])),
        (26, Scene("INT.", "BEACH HUT - KITCHEN", "CONTINUOUS", [("action", "A gas ring, two mugs."), D("MAGS", "Milk's off.")])),
        (40, Scene("EXT.", "HARBOUR WALL", "CONTINUOUS", [("action", "Wind off the water."), D("YOUNG SAFIYA", "Dad, look, a seal!"), D("TOMASZ", "Not today, kid.")])),
        (60, Scene("I/E", "CAR", "DAY", [("action", "Wipers on full. JUNE (60s) asleep in the back, mouth open."), D("SAM'S MOTHER", "He was always like this."), D("SAFIYA", "Like what?")], ["JUNE"])),
        (61, Scene("INT.", "THE BEACH HUT", "MOMENTS LATER", [("action", "Sam has gone. His mug is still warm."), D("SAFIYA", "Typical.")])),
    ]
    for k, (pos, sc) in enumerate(planted):
        v3c.insert(pos + k, sc)
    wr(os.path.join(S, "s5", "low-tide-v3c.fountain"), render(v3c, tpd("16 March 2026")))
    rows = scene_truth(v3c)
    prev_dn = {}
    last_dn = None
    for r, sc in zip(rows, v3c):
        loc = re.sub(r"^THE\s+", "", sc.loc.upper().strip())
        main_loc, _, sub = loc.partition(" - ")
        r["location_norm"] = main_loc
        r["sub_location"] = sub or None
        t = sc.tod.upper()
        dn = "N" if t in ("NIGHT", "DUSK", "EVENING") else ("D" if t in ("DAY", "DAWN", "MORNING") else None)
        if dn is None:   # LATER / MOMENTS LATER / CONTINUOUS: same location's last D/N, else the previous scene's
            dn = prev_dn.get(main_loc, last_dn)
            r["dn_inherited"] = True
        r["dn"] = dn
        prev_dn[main_loc] = dn; last_dn = dn
    T["v3c_scenes"] = rows
    T["v3c_rules"] = {"location": "upper-case, leading THE stripped, ' - ' splits main location and sub-location",
                      "dn": "NIGHT/DUSK/EVENING = N, DAY/DAWN/MORNING = D; LATER/MOMENTS LATER/CONTINUOUS inherit the last D/N of the same main location, else of the previous scene",
                      "characters": "extensions (V.O.)/(O.S.)/(CONT'D) stripped; YOUNG SAFIYA and SAM'S MOTHER are separate people; caps intro with (40s) in action = non-speaking intro unless they speak in that scene"}
    # s6: lock v3, then v4 / v5 edits
    v4 = copy.deepcopy(v3)
    log4 = []
    s23 = v4[22]
    s23.el.append(("action", wrap_join(ACTION[0:6])))
    s23.el.append(("dialogue", "SAFIYA", None, wrap_join(LINES[0:6])))
    log4.append("scene 23: about 12 lines added (A-page expected after its page)")
    v4[29].el = []; v4[29].omitted = True
    log4.append("scene 30 deleted -> '30 OMITTED' kept under its number")
    new = make_scene(rng, 0); new.forced_num = None
    v4.insert(12, new); log4.append("new scene inserted after scene 12 -> 12A")
    v4[40].el[1:2] = [("action", v4[40].el[1][1].replace(".", ",", 1) if v4[40].el[1][0] == "action" else "Changed.")] if len(v4[40].el) > 1 else v4[40].el
    log4.append("v3 scene 40 (v4 position 41): one action line edited -> asterisk on that line only")
    def render_lockaware(sc):
        keep = [s for s in sc if not getattr(s, "omitted", False)]
        return render(keep, tpd("20 March 2026"))
    wr(os.path.join(S, "s6", "low-tide-v4.fountain"), render_lockaware(v4))
    v5 = copy.deepcopy(v4)
    log5 = []
    mv = v5.pop(45); v5.insert(48, mv); log5.append("scene moved: '%s' from after scene 45 to after 48 (v4 positions)" % mv.heading())
    ren = 0
    for s in v5:
        if s.loc == "BEACH HUT" and ren < 3:
            s.loc = "BOATHOUSE"; ren += 1
    log5.append("location renamed: BEACH HUT -> BOATHOUSE in %d scenes (same scenes, renamed headings)" % ren)
    changed = []
    for i in (5, 17, 33, 52, 70):
        s = v5[i]
        for j, e in enumerate(s.el):
            if e[0] == "dialogue":
                s.el[j] = (e[0], e[1], e[2], e[3] + " " + rng.choice(LINES)); changed.append(s.heading()); break
    log5.append("dialogue changed in scenes: %s" % changed)
    reflow = v5[60]
    log5.append("whitespace-only reflow in '%s' (double spaces after full stops): NOT a change" % reflow.heading())
    reflow.el = [(e[0], e[1].replace(". ", ".  ")) if e[0] == "action" else e for e in reflow.el]
    gone = v5.pop(80); log5.append("deleted: '%s'" % gone.heading())
    added = make_scene(rng, 0); v5.insert(90, added); log5.append("added: '%s' at position 91" % added.heading())
    wr(os.path.join(S, "s6", "low-tide-v5.fountain"), render_lockaware(v5))
    wr(os.path.join(S, "s8", "low-tide-v4.fountain"), render_lockaware(v4))
    wr(os.path.join(S, "s8", "low-tide-v5.fountain"), render_lockaware(v5))
    wr(os.path.join(S, "s9", "low-tide-v5.fountain"), render_lockaware(v5))
    T["v3_to_v4_edits"] = log4
    T["v4_to_v5_edits"] = log5
    T["revision_colours"] = ["white", "blue", "pink", "yellow", "green", "goldenrod"]
    # s7: FDX from the sound designer + one exported by a co-writer's Final Draft
    notes_sc = copy.deepcopy(v3[20:24])
    wr(os.path.join(S, "s7", "sound-notes-sc21-24.fdx"), fdx(notes_sc, "LOW TIDE - sound notes"), bom=True)
    wr(os.path.join(S, "s7", "dev-rewrite-sc23.fdx"), fdx([v4[23]], "LOW TIDE - Dev rewrite").replace("\n", "\r\n"))
    T["fdx"] = dict(files=["sound-notes-sc21-24.fdx (BOM, Italic runs, a 'Shot' paragraph = unknown type -> action + warning, Bold/Underline runs with a whitespace-only run, numeric entity &#8212;)",
                           "dev-rewrite-sc23.fdx (CRLF, one scene)"],
                    scenes=scene_truth(notes_sc))
    with open(os.path.join(out, "truth", "truth.json"), "w", encoding="utf-8") as f:
        json.dump(T, f, indent=1, ensure_ascii=False)
    wr(os.path.join(S, "s10", "callsheet-day07.txt"), CALLSHEET)
    T["s10_callsheet"] = dict(scenes=["12A", "23", "24", "41", "87"], omitted_requested="30",
                              rule="sides = every locked page any listed scene touches, locked labels kept (incl. A-pages); scenes on those pages that are not shooting are crossed through; an OMITTED scene on the sheet is a warning, not an error; sides in shooting order of the call sheet, each page once")
    print("ok", len(v1), len(v2), len(v3), len(v4), len(v5))
    import importlib.util   # 2026-12-07 enrichment: new fixtures + truth/enrich.json (separate RNGs, never touches rng)
    spec = importlib.util.spec_from_file_location("gen_enrich", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_enrich.py"))
    gen_enrich = importlib.util.module_from_spec(spec); spec.loader.exec_module(gen_enrich)
    gen_enrich.enrich(out, S, dict(v1=v1, v2=v2, feat=feat, short=short, v3_pre=v3_pre, v3=v3, v3c=v3c, v4=v4, v5=v5,
                                   notes_sc=notes_sc, tpd=tpd, render=render, scene_truth=scene_truth, Scene=Scene,
                                   TRAPS=TRAPS, TRAPS_TRUTH=TRAPS_TRUTH, CALLSHEET=CALLSHEET, s10=T["s10_callsheet"]))

if __name__ == "__main__":
    main()
