#!/usr/bin/env python3
"""loreledger assets: Yarn Spinner dialogue for a fictional manor-house detective game ("The Ashcombe Ledger"),
the studio's facts.yaml, play orders and plans, a rewritten chapter, and a generated 180-node whole-game script with
exactly one real continuity contradiction. Own writing, CC0.

Writes samples/, check_inputs/, truth/. Python 3 stdlib only. Usage: python3 -I gen/make_loreledger.py
"""
import json
import random
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
S, T, C = HERE / "samples", HERE / "truth", HERE / "check_inputs"
SEED = 5150

CHARS = {"hale": ("Inspector Hale", "Hale"), "julian": ("Julian Ashcombe, the Nephew", "Julian"),
         "pell": ("Mrs Pell, housekeeper", "Pell"), "varga": ("Dr Varga", "Varga"),
         "edith": ("Lady Edith Ashcombe", "Edith"), "tom": ("Tom Riley, groom", "Tom")}
FACTS2 = {
    "key_missing": "The cellar key is missing from its hook in the scullery.",
    "julian_debts": "Julian owes money to a bookmaker in Bristol.",
    "decanter_laced": "The port decanter was laced with chloral.",
    "cellar_forced": "The cellar door was forced from the inside.",
    "ledger_forged": "The estate ledger was altered after the 12th.",
    "letter_burned": "A letter was burned in the study grate on the night of the death.",
    "varga_alibi_false": "Dr Varga was not at the Feathers inn when he said he was.",
    "train_ticket": "A return ticket from Bristol dated the 13th was found in Julian's coat.",
}

# ------------------------------------------------------------------ chapter 2 (four scenes) — hand-written
CH2 = {
"library.yarn": """title: Library
tags: ch2
characters: hale, pell
day: 2
---
// Chapter 2 opens the morning after the death.
Hale: Mrs Pell, you keep the keys for the whole house? #line:a1f201
Pell: All but the master's own, Inspector. #line:a1f202
Pell: And I'll tell you straight, the cellar key's not on its hook this morning. #line:a1f203 #reveals:key_missing
Hale: When did you last see it there? #line:a1f204
Pell: Last night at ten, when I locked the scullery. #line:a1f205
Hale: Who else goes into the scullery after ten? #line:a1f206
Pell: Only Tom, if the horses need water from the pump. #line:a1f207
<<jump Dinner>>
===
""",
"dinner.yarn": """title: Dinner
tags: ch2
characters: hale, julian, edith, varga
day: 2
---
Edith: You'll forgive us if we don't pretend this is an ordinary supper, Inspector. #line:b2c301
Varga: I examined the decanter myself. There was chloral in the port. #line:b2c302 #reveals:decanter_laced
Julian: Then anyone at this table could have done it. #line:b2c303
Edith: Anyone who needed money as badly as you do, Julian. #line:b2c304 #reveals:julian_debts
Julian: That is a private matter between me and a man in Bristol. #line:b2c305 #uses:julian_debts
Hale: A private matter that might become my matter, sir. #line:b2c306 #uses:julian_debts
Varga: I was at the Feathers until well past eleven, if anyone wonders. #line:b2c307
<<jump Cellar>>
===
""",
"cellar.yarn": """title: Cellar
tags: ch2
characters: hale, pell
day: 3
---
Hale: Look at the splinters. This door was forced from the inside. #line:c3d401 #reveals:cellar_forced
Pell: But the key, Inspector, the key was missing. #line:c3d402 #uses:key_missing
Hale: Then whoever took the key never used it. Or wanted us to think so. #line:c3d403 #uses:key_missing
Pell: There's something under the wine rack. It's the estate ledger. #line:c3d404
Hale: These figures after the 12th are in a different hand. #line:c3d405 #reveals:ledger_forged@hale
Pell: I don't read figures, sir. I wouldn't know. #line:c3d406
<<jump Study>>
===
""",
"study.yarn": """title: Study
tags: ch2
characters: hale, julian
day: 3
---
Hale: Mr Ashcombe, someone altered your uncle's ledger after the 12th. #line:d4e501 #uses:ledger_forged
Julian: You think I'd forge figures to pay a bookmaker? #line:d4e502 #uses:julian_debts
Hale: I think someone burned a letter in that grate the night he died. #line:d4e503 #reveals:letter_burned
Julian: I was in bed by eleven. Ask Pell. #line:d4e504
Hale: Mrs Pell tells me the cellar key went missing that same night. #line:d4e505 #uses:key_missing #reveals:key_missing@julian
===
""",
}

# s4: a new scene with deliberate slips
CONSERVATORY = """title: Conservatory
tags: ch2
characters: julian, varga, edith
day: 3
---
Varga: Lady Ashcombe, the Inspector found the port had been laced. #line:e5f601 #uses:decanter_laced
Edith: I was there when you said so, Doctor. #line:e5f602 #uses:decanter_laced
Julian: And someone's been at the ledger, I hear. The figures after the 12th. #line:e5f603 #uses:ledger_forged
Varga: The cellar door was forced, they say. From the inside, no less. #line:e5f604 #uses:cellar_forced
Julian: Whatever was burned in the study grate, it wasn't mine. #line:e5f606 #uses:letter_burned
Edith: Servants' gossip, Doctor. #line:e5f605
// Julian: I burned nothing. #uses:letter_burned   (cut line, kept for the writers)
===
"""

# s5: chapter 3 with branches
CH3 = {
"station.yarn": """title: Station
tags: ch3
characters: hale, tom
day: 4
---
Tom: I drove Mr Julian to the station on the 12th, sir. Brought him back on the 13th. #line:f6a701
-> Ask about the coat #line:f6a702
    Tom: He left his coat in the trap. There was a ticket in the pocket. #line:f6a703 #reveals:train_ticket
    <<set $saw_ticket to true>>
-> Ask about Dr Varga #line:f6a704
    Tom: The Doctor's horse was back in the stable by nine, not eleven. #line:f6a705 #reveals:varga_alibi_false
    <<set $varga_lied to true>>
<<jump Gatehouse>>
===
""",
"gatehouse.yarn": """title: Gatehouse
tags: ch3
characters: hale, varga
day: 4
---
<<if $varga_lied>>
    Hale: Your horse was stabled at nine, Doctor. Not eleven. #line:a7b801 #uses:varga_alibi_false
    Varga: Very well. I was not at the Feathers. #line:a7b802
<<else>>
    Hale: You were at the Feathers until eleven, you said. #line:a7b803
    Varga: I was, Inspector. #line:a7b804
<<endif>>
<<if $saw_ticket>>
    <<jump Drawing_Room_Ticket>>
<<else>>
    <<jump Drawing_Room>>
<<endif>>
===
""",
"drawing_room.yarn": """title: Drawing_Room
tags: ch3
characters: hale, julian, edith
day: 5
---
Hale: Mr Ashcombe, Tom tells me you went to Bristol on the 12th. #line:b8c901
Julian: To see a man about my debts. That's all. #line:b8c902 #uses:julian_debts
Edith: And the Doctor, Inspector? Was he where he said? #line:b8c903
<<if $varga_lied>>
    Hale: He was not, my lady. #line:b8c904 #uses:varga_alibi_false #reveals:varga_alibi_false@edith
<<endif>>
<<jump Kitchen>>
===
title: Drawing_Room_Ticket
tags: ch3
characters: hale, julian, edith
day: 5
---
Hale: This ticket was in your coat, Mr Ashcombe. Bristol, return, the 13th. #line:c9d001 #uses:train_ticket #reveals:train_ticket
Julian: Then you know I wasn't here when the letter burned. #line:c9d002 #uses:letter_burned
Edith: Julian, you told me you were in bed by eleven. #line:c9d003
Edith: And I suppose the Doctor wasn't at the Feathers either. #line:c9d004 #uses:varga_alibi_false
<<jump Kitchen>>
===
""",
"kitchen.yarn": """title: Kitchen
tags: ch3
characters: pell, edith, hale
day: 5
---
Pell: My lady, the Inspector thinks the ledger was changed. #line:d0e101 #uses:ledger_forged
Edith: Changed? By whom? #line:d0e102
Hale: By someone who knew the cellar would be searched. #line:d0e103 #uses:cellar_forced
Edith: Then it wasn't Julian. He's never been down there in his life. #line:d0e104
<<if $saw_ticket>>
    Edith: And he was in Bristol that night, you said. #line:d0e105 #uses:train_ticket
<<endif>>
===
""",
}

ROUTES = {
    "route-ticket.yaml": "# Route A: the player asks Tom about the coat\nstart: Station\nchoices:\n  Station: 1\n",
    "route-alibi.yaml": "# Route B: the player asks Tom about Dr Varga\nstart: Station\nchoices:\n  Station: 2\n",
}

SUBSET = """Yarn subset used at the studio (what loreledger has to read), M. Duarte, Jan 2026

- Nodes: header lines (title:, tags:, and our own characters:, day:), a line with ---, the body, a line with ===.
  Several nodes can share one .yarn file.
- Body lines: "Speaker: text" dialogue; options "-> text" with an indented block under them (4 spaces);
  <<if $var>> / <<elseif $var>> / <<else>> / <<endif>>; <<set $var to true|false>>; <<jump Node>>; // comments.
- Hashtags at the end of a line: #line:xxxxxx is the localisation id (ignore it); #reveals:fact means everyone
  in the scene's characters: header learns the fact from that line on; #reveals:fact@a,b means only a and b
  learn it; #uses:fact means the speaker must already know it when saying the line.
- A line that both uses and reveals the same fact is fine if the speaker knew it before the line.
- Speakers are the speaker names in facts.yaml (Hale, Julian, Pell, Varga, Edith, Tom).
- Lines inside comments are not lines.
"""


def facts_yaml(extra=None):
    out = ["# Continuity facts for The Ashcombe Ledger. Writers add ids here before tagging lines.", "characters:"]
    for cid, (name, sp) in CHARS.items():
        out.append(f"  {cid}:\n    name: {name}\n    speaker: {sp}")
    out.append("facts:")
    for fid, summ in (extra or FACTS2).items():
        out.append(f"  {fid}:\n    summary: \"{summ}\"")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ reference engine
LINE_RE = re.compile(r"^(\s*)(.*)$")


def parse(files):
    nodes = {}
    for fname, text in files:
        lines = text.split("\n")
        i = 0
        while i < len(lines):
            if not lines[i].strip():
                i += 1
                continue
            hdr = {}
            while lines[i].strip() != "---":
                k, v = lines[i].split(":", 1)
                hdr[k.strip()] = v.strip()
                i += 1
            i += 1
            body = []
            while lines[i].strip() != "===":
                body.append((fname, i + 1, lines[i]))
                i += 1
            i += 1
            nodes[hdr["title"]] = dict(hdr=hdr, body=body, file=fname,
                                       chars=[c.strip() for c in hdr.get("characters", "").split(",") if c.strip()])
    return nodes


def tags_of(text):
    return re.findall(r"#([a-z]+):([A-Za-z0-9_@,]+)", text)


SPEAK = {sp: cid for cid, (_, sp) in CHARS.items()}


def run(nodes, order=None, start=None, choices=None, all_lines=False):
    """Returns (knowledge going into each scene, warnings, visited order)."""
    know = {c: {} for c in CHARS}          # char -> fact -> (node, file, line)
    into = []
    warns = []
    visited = []
    vars_ = {}

    def exec_node(name):
        n = nodes[name]
        into.append((name, {c: sorted(know[c]) for c in CHARS}))
        visited.append(name)
        jump = None
        stack = []   # list of (active, taken)
        body = n["body"]
        k = 0
        opt_n = 0
        skip_indent = None
        while k < len(body):
            fname, ln, raw = body[k]
            k += 1
            ind = len(raw) - len(raw.lstrip())
            line = raw.strip()
            if not line or line.startswith("//"):
                continue
            if skip_indent is not None:
                if ind > skip_indent:
                    continue
                skip_indent = None
            if line.startswith("<<if") or line.startswith("<<elseif") or line.startswith("<<else") or line.startswith("<<endif"):
                if line.startswith("<<if"):
                    v = line[4:-2].strip()
                    cond = all_lines or bool(vars_.get(v.lstrip("$")))
                    stack.append([cond, cond])
                elif line.startswith("<<elseif"):
                    v = line[8:-2].strip()
                    cond = all_lines or (not stack[-1][1] and bool(vars_.get(v.lstrip("$"))))
                    stack[-1] = [cond, stack[-1][1] or cond]
                elif line.startswith("<<else"):
                    stack[-1] = [all_lines or not stack[-1][1], True]
                else:
                    stack.pop()
                continue
            if stack and not all(s[0] for s in stack):
                continue
            if line.startswith("->"):
                opt_n += 1
                want = (choices or {}).get(name)
                if not all_lines and want is not None and opt_n != want:
                    skip_indent = ind
                continue
            if line.startswith("<<set"):
                m = re.match(r"<<set \$(\w+) to (true|false)>>", line)
                vars_[m.group(1)] = m.group(2) == "true"
                continue
            if line.startswith("<<jump"):
                if jump is None:
                    jump = line[6:-2].strip()
                continue
            m = re.match(r"^(\w+):\s", line)
            speaker = SPEAK.get(m.group(1)) if m else None
            tg = tags_of(line)
            for kind, val in tg:
                if kind == "uses" and speaker and val not in know[speaker]:
                    warns.append(dict(node=name, file=fname, line=ln, character=speaker, fact=val))
            for kind, val in tg:
                if kind == "reveals":
                    fid, _, who = val.partition("@")
                    targets = who.split(",") if who else n["chars"]
                    for c in targets:
                        know[c].setdefault(fid, (name, fname, ln))
        return jump

    if order:
        for name in order:
            exec_node(name)
    else:
        cur = start
        while cur:
            cur = exec_node(cur)
    return into, warns, visited, know


def teaching(nodes, order, w):
    """First scene in the order (after the slip) that would teach the fact to that character, or None."""
    for name in order:
        n = nodes[name]
        for _, _, raw in n["body"]:
            if raw.strip().startswith("//"):
                continue
            for kind, val in tags_of(raw):
                if kind == "reveals":
                    fid, _, who = val.partition("@")
                    if fid == w["fact"] and (w["character"] in (who.split(",") if who else n["chars"])):
                        return name
    return None


def table(into):
    return {name: {c: k for c, k in kn.items() if k} for name, kn in into}


# ------------------------------------------------------------------ whole game (s9)
PLACES = ["Library", "Dinner", "Cellar", "Study", "Conservatory", "Stables", "Gatehouse", "Kitchen", "Chapel", "Orchard",
          "Boathouse", "Attic", "Nursery", "Gun_Room", "Billiard_Room", "Laundry", "Ice_House", "Folly", "Lodge", "Mill"]
LINES = ["I was nowhere near the {p} that night.", "You should ask who had a key to the {p}.",
         "The {p} was locked when I came by.", "Somebody moved the lamp in the {p}.",
         "I heard voices from the {p} after the clock struck.", "There were boot prints by the {p}.",
         "Nobody uses the {p} in winter.", "I'd rather not talk about the {p}, Inspector."]


def whole_game():
    rng = random.Random(f"{SEED}-game")
    n_nodes = 180
    titles = [f"Ch{1 + i // 30}_{PLACES[i % 20]}_{i // 20 + 1}" for i in range(n_nodes)]
    chars = list(CHARS)
    facts = {f"f{k:03d}": f"Generated clue {k:03d} for the whole-game build." for k in range(1, 91)}
    reveal_at = {}
    nodes_txt = {}
    present = {}
    for i, t in enumerate(titles):
        present[t] = sorted(rng.sample(chars, rng.randint(2, 4)), key=chars.index)
    fact_ids = list(facts)
    # each fact revealed once, in node r, to the present characters (some targeted)
    for k, f in enumerate(fact_ids):
        r = rng.randrange(0, 150)
        who = None
        if k % 7 == 3:
            who = [present[titles[r]][0]]
        reveal_at[f] = (r, who)
    body = {t: [] for t in titles}
    for f, (r, who) in reveal_at.items():
        t = titles[r]
        sp = present[t][0]
        body[t].append((sp, f"#reveals:{f}" + (f"@{','.join(who)}" if who else "")))
    known_by = {}
    for f, (r, who) in reveal_at.items():
        knowers = set(who or present[titles[r]])
        known_by[f] = (r, knowers)
    # legal uses: later node, a present speaker who knows it
    for f, (r, knowers) in known_by.items():
        for _ in range(rng.randint(1, 3)):
            for _try in range(40):
                j = rng.randrange(r + 1, n_nodes)
                cand = [c for c in present[titles[j]] if c in knowers]
                if cand:
                    body[titles[j]].append((cand[0], f"#uses:{f}"))
                    break
    # decoys: a commented-out use, a same-node use after its reveal, line ids that look like facts
    f_dec = "f012"
    r, kn = known_by[f_dec]
    body[titles[r]].append(("//" + sorted(set(chars) - kn)[0], f"#uses:{f_dec}"))
    body[titles[r]].append((present[titles[r]][-1] if present[titles[r]][-1] in kn else present[titles[r]][0], f"#uses:{f_dec}"))
    # the one real contradiction: a use one node before the reveal
    f_bad = "f047"
    rb, knb = known_by[f_bad]
    tb = titles[rb - 1]
    if not set(present[tb]) & knb:
        present[tb] = sorted(set(present[tb]) | {sorted(knb)[0]}, key=chars.index)
    speaker_bad = sorted(set(present[tb]) & knb, key=chars.index)[0]
    body[tb].append((speaker_bad, f"#uses:{f_bad}"))
    files = {}
    for i, t in enumerate(titles):
        lines = [f"title: {t}", f"tags: ch{1 + i // 30}", f"characters: {', '.join(present[t])}", f"day: {1 + i // 12}", "---"]
        for k, (sp, tag) in enumerate(body[t]):
            text = LINES[(i + k) % len(LINES)].format(p=PLACES[(i + k) % 20].replace("_", " ").lower())
            lid = f"{(i * 37 + k * 11) % 0xFFFFFF:06x}"
            if sp.startswith("//"):
                lines.append(f"// {CHARS[sp[2:]][1]}: {text} #line:{lid} {tag}")
            else:
                lines.append(f"{CHARS[sp][1]}: {text} #line:{lid} {tag}")
        lines.append(f"{CHARS[present[t][0]][1]}: That will be all for now. #line:end{i:03d} #line:f{i % 90 + 1:03d}x")
        if i + 1 < n_nodes:
            lines.append(f"<<jump {titles[i + 1]}>>")
        lines.append("===")
        ch = 1 + i // 30
        files.setdefault(f"ch{ch}/ch{ch}_part{1 + (i % 30) // 10}.yarn", []).append("\n".join(lines) + "\n")
    return titles, facts, {k: "".join(v) for k, v in files.items()}, dict(fact=f_bad, node=tb, speaker=speaker_bad,
                                                                         taught_in=titles[rb])


# ------------------------------------------------------------------ main
def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def main():
    for d in (S, T, C):
        shutil.rmtree(d, ignore_errors=True)
    T.mkdir(parents=True)
    truth = {}
    # s1
    for f, txt in CH2.items():
        write(S / "s1" / "dialogue" / "ch2" / f, txt)
    write(S / "s1" / "dialogue" / "facts.yaml", facts_yaml())
    write(S / "s1" / "dialogue" / "YARN-SUBSET.txt", SUBSET)
    nodes = parse([(f"ch2/{f}", t) for f, t in sorted(CH2.items())])
    first = {}
    for name in ("Library", "Dinner", "Cellar", "Study"):
        for fname, ln, raw in nodes[name]["body"]:
            if raw.strip().startswith("//"):
                continue
            for kind, val in tags_of(raw):
                if kind == "reveals":
                    fid = val.partition("@")[0]
                    first.setdefault(fid, dict(node=name, file=fname, line=ln))
    truth["s1"] = dict(facts=len(FACTS2), first_reveal=first, never_revealed_in_ch2=sorted(set(FACTS2) - set(first)),
                       nodes=sorted(nodes), line_tags_ignored=True)
    # s2
    order = ["Library", "Dinner", "Cellar", "Study"]
    write(S / "s2" / "plans" / "order.txt", "# chapter 2 play order (as shipped in the vertical slice)\n" + "\n".join(order) + "\n")
    into, warns, _, know = run(nodes, order=order)
    truth["s2"] = dict(order=order, knowledge_into=table(into), warnings=warns,
                       end={c: sorted(k) for c, k in know.items() if k})
    # s3 reorder
    plan = ["Library", "Cellar", "Dinner", "Study"]
    write(S / "s3" / "plans" / "cellar-early.txt", "# writers' proposal: search the cellar before dinner\n" + "\n".join(plan) + "\n")
    into3, warns3, _, _ = run(nodes, order=plan)
    t2, t3 = table(into), table(into3)
    changed = {n: {c: dict(before=t2.get(n, {}).get(c, []), after=t3.get(n, {}).get(c, []))
                   for c in CHARS if t2.get(n, {}).get(c, []) != t3.get(n, {}).get(c, [])} for n in order}
    truth["s3"] = dict(plan=plan, knowledge_into=t3, changed={k: v for k, v in changed.items() if v}, warnings=warns3)
    # s4 slips
    write(S / "s4" / "dialogue" / "ch2" / "conservatory.yarn", CONSERVATORY)
    write(S / "s4" / "plans" / "order-with-conservatory.txt", "Library\nDinner\nConservatory\nCellar\nStudy\n")
    nodes4 = parse([(f"ch2/{f}", t) for f, t in sorted({**CH2, "conservatory.yarn": CONSERVATORY}.items())])
    order4 = ["Library", "Dinner", "Conservatory", "Cellar", "Study"]
    _, w4, _, _ = run(nodes4, order=order4)
    for w in w4:
        w["taught_in"] = teaching(nodes4, order4, w)
    truth["s4"] = dict(order=order4, warnings=w4, commented_use_ignored="ch2/conservatory.yarn:12")
    # s5 branches
    for f, txt in CH3.items():
        write(S / "s5" / "dialogue" / "ch3" / f, txt)
    for f, txt in ROUTES.items():
        write(S / "s5" / "plans" / f, txt)
    allfiles = [(f"ch2/{f}", t) for f, t in sorted({**CH2, "conservatory.yarn": CONSERVATORY}.items())] + \
               [(f"ch3/{f}", t) for f, t in sorted(CH3.items())]
    nodes5 = parse(allfiles)
    # chapter 3 continues from chapter 2's end state (order.txt): run ch2 first then the route
    res5 = {}
    for rf, ch in (("route-ticket.yaml", {"Station": 1}), ("route-alibi.yaml", {"Station": 2})):
        into_a, w_a, vis, kn = run_route(nodes5, order, "Station", ch)
        res5[rf] = dict(visited=vis[len(order):], warnings=w_a, knowledge_into={k: v for k, v in table(into_a).items() if k in vis[len(order):]},
                        end={c: sorted(k) for c, k in kn.items() if k})
    truth["s5"] = res5
    # s6 fuzzy chronology: day ranges
    ranged = dict(CH2)
    ranged["cellar.yarn"] = ranged["cellar.yarn"].replace("day: 3", "day: 2-3")
    ranged["study.yarn"] = ranged["study.yarn"].replace("day: 3", "day: 3-4")
    ch3r = dict(CH3)
    ch3r["station.yarn"] = ch3r["station.yarn"].replace("day: 4", "day: 3-4")
    for f in ("cellar.yarn", "study.yarn"):
        write(S / "s6" / "dialogue" / "ch2" / f, ranged[f])
    write(S / "s6" / "dialogue" / "ch3" / "station.yarn", ch3r["station.yarn"])
    write(S / "s6" / "notes" / "dates-from-the-bible.txt",
          "From the story bible (Jan 2026): we only know the cellar search happened on day 2 or 3, the study talk on day 3\n"
          "or 4, and Tom's station story on day 3 or 4. Everything else has a fixed day.\n")
    nodes6 = parse([(f"ch2/{f}", t) for f, t in sorted({**ranged, "conservatory.yarn": CONSERVATORY}.items())] +
                   [(f"ch3/{f}", t) for f, t in sorted(ch3r.items())])

    def rng_of(n):
        d = nodes6[n]["hdr"]["day"]
        a, _, b = d.partition("-")
        return int(a), int(b or a)
    names6 = sorted(nodes6)
    amb = []
    for i, a in enumerate(names6):
        for b in names6[i + 1:]:
            (a1, a2), (b1, b2) = rng_of(a), rng_of(b)
            if a1 <= b2 and b1 <= a2 and (a1, a2) != (b1, b2):
                # can be in either order; does it matter? (a reveal in one used or taught in the other)
                def facts_rev(n):
                    return {v.partition("@")[0] for _, _, r in nodes6[n]["body"] if not r.strip().startswith("//")
                            for k, v in tags_of(r) if k == "reveals"}

                def facts_use(n):
                    return {v for _, _, r in nodes6[n]["body"] if not r.strip().startswith("//") for k, v in tags_of(r) if k == "uses"}
                matters = sorted((facts_rev(a) & facts_use(b)) | (facts_rev(b) & facts_use(a)))
                amb.append(dict(a=a, b=b, a_days=nodes6[a]["hdr"]["day"], b_days=nodes6[b]["hdr"]["day"], matters=matters))
    truth["s6"] = dict(ambiguous_pairs=amb, ambiguous_that_matter=[p for p in amb if p["matters"]])
    # s7 prose rewrite (titles/tags kept, prose and line numbers changed)
    rw = {}
    for f, txt in CH2.items():
        out = []
        for ln in txt.split("\n"):
            m = re.match(r"^(\w+): (.*?)((?: #[a-z]+:[A-Za-z0-9_@,]+)+)$", ln)
            if m:
                out.append(f"{m.group(1)}: {rewrite(m.group(2))}{m.group(3)}")
                if "#reveals" in ln:
                    out.insert(len(out) - 1, "// rewrite note: kept the tag on this line")
            else:
                out.append(ln)
        rw[f] = "\n".join(out)
    for f, txt in rw.items():
        write(S / "s7" / "dialogue-rewrite" / "ch2" / f, txt)
    nodes7 = parse([(f"ch2/{f}", t) for f, t in sorted(rw.items())])
    into7, w7, _, _ = run(nodes7, order=order)
    truth["s7"] = dict(knowledge_same=table(into7) == table(into), warnings_same=w7 == warns,
                       lines_moved=sum(1 for f in CH2 if CH2[f] != rw[f]))
    # s8 two plans
    pa = ["Library", "Dinner", "Conservatory", "Cellar", "Study"]
    pb = ["Library", "Cellar", "Conservatory", "Dinner", "Study"]
    write(S / "s8" / "plans" / "plan-a.txt", "# plan A (current)\n" + "\n".join(pa) + "\n")
    write(S / "s8" / "plans" / "plan-b.txt", "# plan B (Maren's proposal)\n" + "\n".join(pb) + "\n")
    ia, wa, _, _ = run(nodes4, order=pa)
    ib, wb, _, _ = run(nodes4, order=pb)
    ta, tb_ = table(ia), table(ib)
    diff = {}
    for n in pa:
        for c in CHARS:
            x, y = ta.get(n, {}).get(c, []), tb_.get(n, {}).get(c, [])
            if x != y:
                diff.setdefault(n, {})[c] = dict(only_a=sorted(set(x) - set(y)), only_b=sorted(set(y) - set(x)))
    truth["s8"] = dict(diff=diff, warnings_a=[(w["node"], w["character"], w["fact"]) for w in wa],
                       warnings_b=[(w["node"], w["character"], w["fact"]) for w in wb],
                       grid_b={n: {c: len(v) for c, v in tb_.get(n, {}).items()} for n in pb})
    # s9 whole game
    titles, gfacts, gfiles, bad = whole_game()
    for f, txt in gfiles.items():
        write(S / "s9" / "game" / "dialogue" / f, txt)
    write(S / "s9" / "game" / "facts.yaml", facts_yaml(gfacts))
    write(S / "s9" / "game" / "order.txt", "\n".join(titles) + "\n")
    ng = parse(sorted(gfiles.items()))
    _, wg, _, _ = run(ng, order=titles)
    truth["s9"] = dict(nodes=len(ng), files=len(gfiles), facts=len(gfacts), warnings=wg, planted=bad,
                       lines=sum(len(n["body"]) for n in ng.values()))
    # s10: nothing new; facts for the handover
    truth["s10"] = dict(order_plan_b=pb, warnings_plan_b=truth["s8"]["warnings_b"])
    # check inputs: a malformed yarn file (missing ===) and a fact id not in facts.yaml
    write(C / "broken" / "ch2" / "library.yarn", CH2["library.yarn"].replace("===\n", ""))
    write(C / "broken" / "ch2" / "dinner.yarn", CH2["dinner.yarn"].replace("#reveals:decanter_laced", "#reveals:decanter_poisoned"))
    write(C / "broken" / "facts.yaml", facts_yaml())
    for k, v in truth.items():
        (T / f"{k}.json").write_text(json.dumps(v, indent=1) + "\n", encoding="utf-8")


def run_route(nodes, ch2_order, start, choices):
    """Chapter 2 in its order, then chapter 3 following jumps from start with the route's choices."""
    i2, w2, v2, k2 = run(nodes, order=ch2_order)
    i3, w3, v3, k3 = run_seeded(nodes, k2, start, choices)
    return i2 + i3, w2 + w3, v2 + v3, k3


def run_seeded(nodes, seed_know, start, choices):
    saved = {c: dict(v) for c, v in seed_know.items()}
    import copy
    k = copy.deepcopy(saved)
    into, warns, vis = [], [], []
    vars_ = {}
    cur = start
    while cur:
        res = _exec_one(nodes, cur, k, vars_, choices, warns, into, vis)
        cur = res
    return into, warns, vis, k


def _exec_one(nodes, name, know, vars_, choices, warns, into, visited):
    n = nodes[name]
    into.append((name, {c: sorted(know[c]) for c in CHARS}))
    visited.append(name)
    jump = None
    stack = []
    opt_n = 0
    skip_indent = None
    for fname, ln, raw in n["body"]:
        ind = len(raw) - len(raw.lstrip())
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        if skip_indent is not None:
            if ind > skip_indent:
                continue
            skip_indent = None
        if line.startswith("<<if"):
            cond = bool(vars_.get(line[4:-2].strip().lstrip("$")))
            stack.append([cond, cond])
            continue
        if line.startswith("<<elseif"):
            cond = not stack[-1][1] and bool(vars_.get(line[8:-2].strip().lstrip("$")))
            stack[-1] = [cond, stack[-1][1] or cond]
            continue
        if line.startswith("<<else"):
            stack[-1] = [not stack[-1][1], True]
            continue
        if line.startswith("<<endif"):
            stack.pop()
            continue
        if stack and not all(s[0] for s in stack):
            continue
        if line.startswith("->"):
            opt_n += 1
            want = choices.get(name)
            if want is not None and opt_n != want:
                skip_indent = ind
            continue
        if line.startswith("<<set"):
            m = re.match(r"<<set \$(\w+) to (true|false)>>", line)
            vars_[m.group(1)] = m.group(2) == "true"
            continue
        if line.startswith("<<jump"):
            if jump is None:
                jump = line[6:-2].strip()
            continue
        m = re.match(r"^(\w+):\s", line)
        speaker = SPEAK.get(m.group(1)) if m else None
        tg = tags_of(line)
        for kind, val in tg:
            if kind == "uses" and speaker and val not in know[speaker]:
                warns.append(dict(node=name, file=fname, line=ln, character=speaker, fact=val))
        for kind, val in tg:
            if kind == "reveals":
                fid, _, who = val.partition("@")
                for c in (who.split(",") if who else n["chars"]):
                    know[c].setdefault(fid, (name, fname, ln))
    return jump


def rewrite(text):
    """Writers' prose pass: same meaning, different words and length (deterministic)."""
    rng = random.Random(f"{SEED}-{text}")
    pre = rng.choice(["Well, ", "Look, ", "", "Honestly, ", "Listen. "])
    post = rng.choice(["", " I'm certain of it.", " That's the truth.", "", " Mark my words."])
    return pre + text[0].lower() + text[1:] + post if pre else text + post


if __name__ == "__main__":
    main()
