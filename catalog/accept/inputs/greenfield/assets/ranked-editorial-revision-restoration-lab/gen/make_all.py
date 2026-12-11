#!/usr/bin/env python3
"""stet asset generator (seeded, stdlib only). Run from the assets folder: python3 -I gen/make_all.py
Source: Ralph Waldo Emerson, Essays: First Series and Second Series (public domain), the Project Gutenberg plain-text
files kept unchanged in gen/source/ (licence header intact there). The samples strip the Project Gutenberg header,
footer and name, as the PG licence allows for public-domain text.
Writes Nnamdi's manuscript/ folder: a critical edition of Emerson's Essays in Pandoc Markdown, 14 chapters, each in
rounds r1 (volume editor's draft), r2 (copy-edit) and, for chapter 4, r3 (volume editor's reply); the press's notes;
and truth/ (sha256 of the exact expected outputs)."""
import hashlib, json, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "manuscript")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 1841


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def paras(lines):
    out, cur = [], []
    for ln in lines:
        if ln.strip() == "":
            if cur:
                out.append(" ".join(x.strip() for x in cur)); cur = []
        elif ln.startswith("     ") or ln.startswith("\t"):
            continue                       # mottoes (indented verse)
        else:
            cur.append(ln)
    if cur:
        out.append(" ".join(x.strip() for x in cur))
    return [re.sub(r"\s+", " ", p) for p in out if len(p.split()) >= 4]


def essays():
    a = open(os.path.join(HERE, "source", "pg2944.txt"), encoding="utf-8").read().splitlines()
    b = open(os.path.join(HERE, "source", "pg2945.txt"), encoding="utf-8").read().splitlines()
    end_a = next(i for i, l in enumerate(a) if l.startswith("*** END OF THE PROJECT GUTENBERG"))
    titles = ["HISTORY", "SELF-RELIANCE", "COMPENSATION", "SPIRITUAL LAWS", "LOVE", "FRIENDSHIP", "PRUDENCE", "HEROISM",
              "THE OVER-SOUL", "CIRCLES", "INTELLECT", "ART"]
    # second occurrence of each title line starts the body
    starts = []
    for t in titles:
        idx = [i for i in range(52, end_a) if a[i].strip() == t]
        starts.append(idx[1] + 1)
    out = []
    for k, t in enumerate(titles):
        stop = starts[k + 1] - 1 if k + 1 < len(titles) else end_a
        body = a[starts[k]:stop]
        # drop the next essay's roman numeral / title / motto block at the end
        cut = len(body)
        for i, l in enumerate(body):
            if re.fullmatch(r"[IVX]+\.", l.strip()):
                cut = i; break
        out.append((t.title().replace("Over-Soul", "Over-Soul"), paras(body[:cut])))
    for t, s0, s1 in (("The Poet", "I. THE POET.", "II. EXPERIENCE."), ("Experience", "II. EXPERIENCE.", "III. CHARACTER.")):
        i0 = b.index(s0) + 1
        i1 = b.index(s1)
        out.append((t, paras(b[i0:i1])))
    return out


STRAIGHT = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"'})
TYPOS = [("the ", "teh "), ("which", "whcih"), ("their", "thier"), ("receive", "recieve"), ("because", "becuase"), ("would", "woudl")]


def degrade(p, rng, kinds):
    """returns the author's (r1) version of a clean paragraph p with the listed kinds of slips"""
    q = p
    if "quotes" in kinds:
        q = q.translate(STRAIGHT)
    if "dash" in kinds and "—" in q:
        q = q.replace("—", "--", 1)
    if "comma" in kinds:
        m = list(re.finditer(r"\w, (and|but|for|which) ", q))
        if m:
            x = m[len(m) // 2]
            q = q[:x.start() + 1] + q[x.start() + 2:]
    if "typo" in kinds:
        opts = [(g, b) for g, b in TYPOS if q.find(g, len(q) // 3) > 0]
        if opts:
            good, bad = opts[rng.randrange(len(opts))]
            i = q.find(good, len(q) // 3)
            q = q[:i] + bad + q[i + len(good):]
    return q


def chapter(n, title, body, rng, plan=None):
    """build r1 (author) and r2 (copy-edit) paragraph lists for one chapter; plan forces kinds on paragraphs"""
    clean = list(body)
    r1 = []
    for i, p in enumerate(clean, 1):
        kinds = set()
        if plan and i in plan:
            kinds = plan[i]
        else:
            if rng.random() < 0.35:
                kinds.add("quotes")
            if rng.random() < 0.12:
                kinds.add("typo")
            if rng.random() < 0.10:
                kinds.add("comma")
            if rng.random() < 0.3:
                kinds.add("dash")
        r1.append(degrade(p, rng, kinds))
    return clean, r1


def render(title_line, ps, sections=None):
    if sections is None:
        return title_line + "\n\n" + "\n\n".join(ps) + "\n"
    out = [title_line]
    for name, sp in sections(ps):
        out.append("## " + name)
        out.extend(sp)
    return "\n\n".join(out) + "\n"


def main():
    rng = random.Random(SEED)
    truth = {}
    ess = essays()
    words = 0
    chapters = {}
    for n, (title, body) in enumerate(ess, 1):
        words += sum(len(p.split()) for p in body)
        chapters[n] = (title, body)
    # ---- chapter 4: three rounds with planted edits ----
    title, body = chapters[4]
    body = list(body)
    # editorial references (volume editor's apparatus) in paragraphs 12 and 15
    body[11] = body[11] + " [*JMN* 7:112–14; *CW* 2:211–12]"
    body[14] = body[14] + " [*JMN* 5:340–41]"
    plan = {3: {"quotes", "typo", "comma"}, 7: {"typo", "comma", "dash"}, 5: {"typo", "comma"}, 9: {"typo"}, 10: set(),
            12: {"typo", "quotes"}, 15: set()}
    clean, r1 = chapter(4, title, body, rng, plan)
    # en dashes in the references are hyphens in the draft
    for i in (11, 14):
        r1[i] = r1[i].replace("–", "-")
    # r2: copy-edit = clean text, and paragraph 9 moved after paragraph 10 (its typo fixed inside the moved text)
    r2 = list(clean)
    r2[8], r2[9] = r2[9], r2[8]
    # r3: volume editor's reply: stet on paragraph 5's comma (back to the draft wording), a sentence added to paragraph 20
    r3 = list(r2)
    r3[4] = degrade(clean[4], random.Random(0), {"comma"})
    r3[19] = r2[19] + " Emerson returns to this thought in “The Over-Soul.”"
    head = "# 4. Spiritual Laws"
    T1, T2, T3 = render(head, r1), render(head, r2), render(head, r3)
    w(os.path.join(S, "ch04", "r1.md"), T1)
    w(os.path.join(S, "ch04", "r2.md"), T2)
    w(os.path.join(S, "ch04", "r3.md"), T3)
    # s3: accept copy edits in paragraphs 3 and 7 only (on r1)
    acc = list(r1)
    acc[2], acc[6] = clean[2], clean[6]
    # s5: paragraph 12 back to the r1 wording but with the r2 en dashes, on top of r3
    p12 = r1[11].replace("112-14", "112–14").replace("211-12", "211–12")
    st = list(r3)
    st[11] = p12
    truth["s1"] = {"paragraphs": len(r1), "words_r1": len(T1.split()), "rounds": 3}
    truth["s3"] = {"accepted_sha256": sha(render(head, acc))}
    truth["s5"] = {"restored_sha256": sha(render(head, st)), "p12_differs_from_r1": p12 != r1[11], "p12_differs_from_r2": p12 != clean[11]}
    truth["s6"] = {"accept_all_sha256": sha(T2), "reject_all_sha256": sha(T1)}
    # s2 facts: paragraph 5 has exactly a typo and a comma edit
    typo_bad = next(b for g, b in TYPOS if b in r1[4] and g not in r1[4][r1[4].find(b) - 1:r1[4].find(b) + len(b)])
    truth["s2"] = {"p5_typo": typo_bad.strip(), "p5_fix": [g for g, b in TYPOS if b == typo_bad][0].strip()}
    truth["s4"] = {"moved_paragraph": 9, "typo_in_moved": next(b.strip() for g, b in TYPOS if b in r1[8])}
    # ---- chapter 9: sections with a repeated definition ----
    title9, body9 = chapters[9]
    definition = "By the “Over-Soul” Emerson means the one mind of which every individual mind is a part."
    head9 = ["The essay was first printed in *Essays* (1841). " + definition, "Our text follows the first edition; substantive variants are listed in the Notes."]
    notes9 = ["Title. " + definition + " Compare “History,” paragraph 1.", "Paragraph 3. “that Unity”: capitalised in all editions."]
    sec = lambda hd, tx, nt: (lambda ps: [("Headnote", hd), ("Text", tx), ("Notes", nt)])
    b9c = list(body9)
    _, b9r1 = chapter(9, title9, b9c, rng)
    h1 = [p.translate(STRAIGHT) for p in head9]           # draft: straight quotes in both copies
    n1 = [p.translate(STRAIGHT) for p in notes9]
    h2 = list(h1)                                        # copy editor missed the headnote copy
    n2 = list(notes9)                                    # ... and curled the Notes copy
    t9 = "# 9. The Over-Soul"
    R1 = "\n\n".join([t9, "## Headnote"] + h1 + ["## Text"] + b9r1 + ["## Notes"] + n1) + "\n"
    R2 = "\n\n".join([t9, "## Headnote"] + h2 + ["## Text"] + b9c + ["## Notes"] + n2) + "\n"
    w(os.path.join(S, "ch09", "r1.md"), R1)
    w(os.path.join(S, "ch09", "r2.md"), R2)
    only = "\n\n".join([t9, "## Headnote"] + h1 + ["## Text"] + b9r1 + ["## Notes"] + [n2[0], n1[1]]) + "\n"
    truth["s7"] = {"notes_p1_only_sha256": sha(only), "accept_all_sha256": sha(R2), "definition_in_r1_twice": R1.count(definition.translate(STRAIGHT)) == 2}
    # ---- whole book: r1/r2 for all 14 chapters (ch04 and ch09 are the files above) ----
    shas = {}
    for n, (title, body) in chapters.items():
        if n in (4, 9):
            shas[n] = sha(T2 if n == 4 else R2)
            continue
        clean, r1n = chapter(n, title, body, rng)
        h = "# %d. %s" % (n, title)
        w(os.path.join(S, "ch%02d" % n, "r1.md"), render(h, r1n))
        w(os.path.join(S, "ch%02d" % n, "r2.md"), render(h, clean))
        shas[n] = sha(render(h, clean))
    truth["s9"] = {"chapters": len(chapters), "words": words, "ch01_r2_sha256": shas[1], "ch14_r2_sha256": shas[14], "ch04_r2_sha256": shas[4]}
    truth["s10"] = {"accepted_sha256": truth["s3"]["accepted_sha256"]}
    # ---- press notes ----
    w(os.path.join(S, "notes", "house_style.md"), """\
# House style (typesetting pipeline), short version

- Curly quotes and apostrophes throughout (‘ ’ “ ”); never straight ones.
- Em dash closed up (word—word); the draft's double hyphen (--) becomes an em dash.
- En dash in number ranges (1838–42, pp. 112–14).
- One space after full stops. American spelling as in the copy text.
""")
    w(os.path.join(S, "notes", "stet_rules.md"), """\
# How stet counts things (agreed with the copy editors)

- A round is one complete file of a chapter: r1 = volume editor's draft, r2 = copy-edit, r3 = volume editor's reply.
- Paragraphs are the blocks separated by blank lines; headings (lines starting with #) are not paragraphs. Paragraph
  numbers are those of round 1, counted from 1 in the chapter. In chapters with sections (## headings) a paragraph is
  also known as section + number within the section.
- Tokens are words (letters, digits, apostrophes inside a word), single punctuation characters and runs of spaces.
  One edit is a maximal run of changed tokens inside one paragraph. A paragraph that changes position as a whole is
  one move edit; changes inside it are separate edits that depend on the move.
- Accepting an edit applies it; rejecting keeps the earlier round's text. Accepting every r1->r2 edit must give r2
  byte for byte; rejecting every one must give r1.
- Output files: the heading lines and paragraphs joined by one blank line, ending with a single newline.
- Evidence copy: the same text with CriticMarkup for every edit ({++added++}, {--removed--}, {~~old~>new~~}),
  followed by {>>accepted<<} or {>>rejected<<}.
""")
    w(os.path.join(S, "notes", "ch04_author_note.txt"), """\
From the volume editor, on round 3 of chapter 4: please restore paragraph 12 exactly as I had it in my draft. I know
the copy editor's en dashes in the references are house style, so keep those.
""")
    os.makedirs(T, exist_ok=True)
    json.dump(truth, open(os.path.join(T, "truth.json"), "w"), indent=1, sort_keys=True, ensure_ascii=False)
    json.dump(truth, open(os.path.join(T, "checks.json"), "w"), indent=1, sort_keys=True, ensure_ascii=False)
    # check inputs: a round file with Windows line endings and a BOM
    w(os.path.join(CI, "ch04_r2_crlf", "r1.md"), T1)
    with open(os.path.join(CI, "ch04_r2_crlf", "r2.md"), "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write(T2)


if __name__ == "__main__":
    main()
