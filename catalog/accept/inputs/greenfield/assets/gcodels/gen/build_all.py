#!/usr/bin/env python3
"""gcodels assets: Valeria's shop workspace (programs, macros, machine limits and rules), recorded editor transcripts,
docs, incident files and truth. stdlib only, deterministic. Run from assets/gcodels: python3 -I gen/build_all.py
The 200k-line CAM program and its edit transcript are made by gen/bigpost.py (committed:false).
"""
import json
import os
import random
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcode as gc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
TR = os.path.join(ROOT, "truth")
SHOP = "file:///shop/"


def w(rel, text, base=S, enc="utf-8", newline="\n"):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding=enc, newline=newline) as fh:
        fh.write(text)


def wb(rel, data, base=S):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(data)


# ----------------------------------------------------------------------------------------------- docs
DIAG_DOC = """Diagnostics catalogue (Valeria Garza, applications engineering; for gcodels). Nov 2025.

Every diagnostic has a code, a severity and a range. Ranges are 0-based line and character as in LSP; a "word" is a
letter plus its value (X800.0, P1234, T27, S9000, G28, #510).

Errors
  E001  a character that does not start a word (e.g. U5.0 on a mill) - range: that one character; the words before
        it on the block are still checked, the rest of the block is not
  E002  unbalanced [ or ] on a block - range: the first unmatched bracket; nothing else is reported on that block
  E003  WHILE ... DOn without ENDn, or ENDn without DOn (per O program) - range: from DO to its number, or END and its
        number
  E004  GOTOn (or IF[...]GOTOn) to a sequence number Nn that does not exist in the same O program - range: GOTO and its
        number
  E005  M98 P#### or G65 P#### calling a program number not defined anywhere in the workspace - range: the P word
  E006  comment opened with ( and not closed on the block - range: from ( to the end of the block

Warnings (only for programs that name their machine in the first lines: (MAQUINA: VMC-03))
  W101  X/Y/Z literal outside the machine's envelope (absolute mode G90 only; in G20 the value is inches, limits are mm).
        The envelope is in program coordinates with our standard G54 (table corner, Z0 on the part top).
  W102  S above the spindle maximum
  W103  F above the feed maximum (in G20, inch/min)
  W104  T not in the machine's tool range
  W301  a block writes a common variable #500-#999 (they survive power-off; a CAM post once overwrote our tool-life
        counters) - range: the #number being written

Defaults: a program starts in G21 (mm) and G90. Lines may end in CRLF, LF or a lone CR (the old post on the HMC PC
writes CR); all three end a line for positions.
"""

REPLAY_DOC = """How I test language servers (my habit from the VS Code days, written down for gcodels)

  gcodels --replay transcript.jsonl --root <workspace folder> [--dump-diagnostics] [--stats]

- The transcript has one client message per line (JSON, as the editor sent it, without Content-Length headers).
- URIs in the transcripts start with file:///shop/ (the shop PC); replay maps that prefix to --root and back.
- The server's messages are written one per line, in the order sent (responses and notifications).
- --dump-diagnostics: after exit, one line per diagnostic of every open document:
      DIAG <uri> <line>:<char>-<line>:<char> <code> <message>
  (numbers exactly as they would be sent in LSP messages).
- --stats: counters the server keeps (from s5: one line per document change).
"""

LIMITS = {
    "VMC-03": "machine = VMC-03\nunits = mm\nx_min = 0\nx_max = 762\ny_min = 0\ny_max = 406\nz_min = -300\nz_max = 150\n"
              "spindle_max = 8100\nfeed_max = 12000\ntools = 1..24\n",
    "VMC-05": "machine = VMC-05\nunits = mm\nx_min = 0\nx_max = 1016\ny_min = 0\ny_max = 508\nz_min = -400\nz_max = 200\n"
              "spindle_max = 10000\nfeed_max = 15000\ntools = 1..30\n",
}

# ----------------------------------------------------------------------------------------------- programs (s1, s2)
P1001 = """%
O1001 (SOPORTE BASE - CLIENTE TX, PLANO 4471-B)
(MAQUINA: VMC-03)
(MATERIAL: ALUMINIO 6061, DIÁMETRO Ø12 BROCA)
G21 G90 G17 G40 G80
T5 M06
G54 G00 X25.0 Y25.0 S6500 M03
G43 H5 Z50.0
G01 Z-5.0 F300.0
X150.0
Y120.0
X25.0
Y25.0
G00 Z50.0
T12 M06
G43 H12 Z50.0 S9000 M03
G81 X40.0 Y40.0 Z-12.0 R2.0 F250.0
X120.0
G80
G00 Z50.0
M98 P9010
M30
%
"""

P1002 = """%
O1002 (TAPA SENSOR - CLIENTE OH, PULGADAS)
(MAQUINA: VMC-03)
(OJO: PROGRAMA EN PULGADAS DEL CLIENTE)
G20 G90 G17 G40 G80
T3 M06
G54 G00 X1.0 Y1.0 S5000 M03
G43 H3 Z2.0
G01 Z-0.25 F20.0
X12.5
Y8.0
(Ø3/4 ÁREA DE ALIVIO) X30.5
Y1.0
G00 Z2.0
G21
G00 X30.5 Y1.0
M30
%
"""

P1003 = """%
O1003 (BRIDA 6 BARRENOS)
(MAQUINA: VMC-05)
G21 G90 G17 G40 G80
T27 M06
G54 G00 X0 Y0 S4500 M03
G43 H27 Z50.0
#1=6.0 (NUMERO DE BARRENOS)
#2=80.0
#3=0
N10 IF[#3 GE #1]GOTO30
#4=#3*360/#1
G81 X[300.0+#2*COS[#4]] Y[200.0+#2*SIN[#4]] Z-15.0 R2.0 F180.0
#3=#3+1
GOTO10
N30 G80
G00 Z50.0
T31 M06
G01 X100.0 F16000.0
M98 P1234
M30
%
"""

P1004 = """%
O1004 (PLACA PRUEBA TORNO - COPIADO DE TORNO)
(MAQUINA: VMC-05)
G21 G90
T2 M06
G00 X10.0 Y10.0 S3000 M03
G01 Z-2.0 U5.0 F200.0
#5=[#1+[#2*3]
IF[#5 GT 10]GOTO99
WHILE[#5 LT 20]DO1
#5=#5+1
M30
%
"""

P1005 = """%
O1005 (CONTADOR DE VIDA DE HERRAMIENTA)
(MAQUINA: VMC-03)
G21 G90
#510=#510+1 (VIDA T5)
#100=#510
IF[#510 LT 500]GOTO20
#3000=1 (CAMBIAR HERRAMIENTA T5)
N20 M30
(COMENTARIO SIN CERRAR
%
"""

O9010 = """%
O9010 (CIRCULO DE BARRENOS - MACRO)
(A=#1 DIAMETRO, C=#3 NUMERO, X=#24 Y=#25 CENTRO, Z=#26 PROF., F=#9)
#100=0
#101=#1/2
WHILE[#100 LT #3]DO1
#102=#100*360/#3
G81 X[#24+#101*COS[#102]] Y[#25+#101*SIN[#102]] Z#26 R2.0 F#9
#100=#100+1
END1
G80
M99
%
"""

O9020 = """%
O9020 (RANURA - MACRO)
#110=#1
#111=#2
G01 X#110 Y#111 F#9
M99
%
"""

P1006 = """%
O1006 (CARCASA BOMBA - LLAMA MACROS)
(MAQUINA: VMC-05)
G21 G90 G17
T8 M06
G54 G00 X0 Y0 S7000 M03
G43 H8 Z50.0
G65 P9010 A120.0 C8.0 X400.0 Y250.0 Z-20.0 F150.0
G65 P9020 A10.0 B20.0 F400.0
G65 P9030 A1.0
#105=#5021
M98 P9010
G00 Z50.0
M30
%
"""

SYSVARS = """variable,descripcion
#3000,Alarma de usuario (detiene con mensaje)
#3001,Reloj en milisegundos
#4001,Grupo modal G de movimiento activo (G00-G03)
#4120,Herramienta activa (T)
#5021,Posición de máquina X
#5022,Posición de máquina Y
#5023,Posición de máquina Z
#5221,Origen de trabajo G54 X
"""


def lsp_pos(text_line, idx, enc="utf-16"):
    return gc.u16(text_line, idx) if enc == "utf-16" else gc.u8(text_line, idx)


class Transcript:
    def __init__(self):
        self.msgs = []
        self.nid = 0

    def req(self, method, params):
        self.nid += 1
        self.msgs.append({"jsonrpc": "2.0", "id": self.nid, "method": method, "params": params})
        return self.nid

    def note(self, method, params):
        self.msgs.append({"jsonrpc": "2.0", "method": method, "params": params})

    def text(self):
        return "".join(json.dumps(m, ensure_ascii=False, separators=(",", ":")) + "\n" for m in self.msgs)


def init(t, caps=None, old=False):
    if old:
        return t.req("initialize", {"processId": None, "rootPath": "/shop", "rootUri": None,
                                    "capabilities": {"textDocument": {"synchronization": {"didSave": True}}}})
    general = {}
    if caps:
        general["positionEncodings"] = caps
    return t.req("initialize", {"processId": 4242, "rootUri": SHOP, "workspaceFolders": [{"uri": SHOP, "name": "shop"}],
                                "capabilities": {"general": general,
                                                 "textDocument": {"synchronization": {"didSave": True, "dynamicRegistration": False},
                                                                  "publishDiagnostics": {"relatedInformation": False}}}})


def finish(t):
    t.req("shutdown", None)
    t.note("exit", None)


def open_doc(t, rel, text):
    t.note("textDocument/didOpen", {"textDocument": {"uri": SHOP + rel, "languageId": "gcode", "version": 1, "text": text}})


def find(text, line_pat, token):
    """(line, start_idx) of `token` on the first line matching line_pat"""
    lines = re.split(r"\r\n|\r|\n", text)
    for li, ln in enumerate(lines):
        if re.search(line_pat, ln):
            i = ln.index(token)
            return li, i, ln
    raise KeyError(line_pat)


def workspace_files():
    return {rel: open(os.path.join(S, "shop", rel), encoding="utf-8", errors="strict").read()
            for rel in sorted(_rels(os.path.join(S, "shop"))) if rel.endswith(".nc")}


def _rels(d):
    out = []
    for r, _, fs in os.walk(d):
        for f in fs:
            out.append(os.path.relpath(os.path.join(r, f), d).replace(os.sep, "/"))
    return out


def rules_map(w301=True, use_rules=False):
    m = {k: gc.parse_limits_v1(v) for k, v in LIMITS.items()}
    if use_rules:
        for name, txt in RULES.items():
            m[name] = gc.parse_rules(txt, loader=lambda rel: gc.parse_rules(RULES_FILES[rel]))
    return m


def diag_truth(files_open, ws_files, rules, w301=True, enc="utf-16"):
    defined = set()
    for txt in ws_files.values():
        defined |= gc.programs_in(txt)
    out = {}
    for rel, txt in files_open.items():
        out[rel] = [list(d) for d in gc.check(txt, rules, defined, w301=w301, enc=enc)]
    return out


# ----------------------------------------------------------------------------------------------- sessions
def s1(T):
    w("docs/diagnostics.txt", DIAG_DOC)
    w("docs/replay.txt", REPLAY_DOC)
    for k, v in LIMITS.items():
        w(f"shop/machines/{k}.limits", v)
    progs = {"programs/O1001.nc": P1001, "programs/O1002.nc": P1002, "programs/O1003.nc": P1003,
             "programs/O1004.nc": P1004, "programs/O1005.nc": P1005, "programs/lib/O9010.nc": O9010}
    for rel, txt in progs.items():
        w(f"shop/{rel}", txt)
    ws = dict(progs)
    t = Transcript()
    init(t)
    t.note("initialized", {})
    for rel in ["programs/O1001.nc", "programs/O1002.nc", "programs/O1003.nc", "programs/O1004.nc"]:
        open_doc(t, rel, progs[rel])
    # definitions: M98 P9010 in O1001 -> O9010; #2 in O1003 -> its assignment; GOTO is not a definition request
    li, i, ln = find(P1001, r"M98 P9010", "P9010")
    d1 = t.req("textDocument/definition", {"textDocument": {"uri": SHOP + "programs/O1001.nc"}, "position": {"line": li, "character": gc.u16(ln, i + 2)}})
    li2, i2, ln2 = find(P1003, r"G81 X\[300", "#2")
    d2 = t.req("textDocument/definition", {"textDocument": {"uri": SHOP + "programs/O1003.nc"}, "position": {"line": li2, "character": gc.u16(ln2, i2 + 1)}})
    finish(t)
    w("transcripts/s1_first_look.jsonl", t.text())
    defs = gc.program_defs(ws)
    va = gc.first_assignments(ws)
    rules = rules_map()
    T["s1"] = {"diags": diag_truth({k: progs[k] for k in ["programs/O1001.nc", "programs/O1002.nc", "programs/O1003.nc", "programs/O1004.nc"]}, ws, rules),
               "def_requests": {str(d1): {"uri": "programs/lib/O9010.nc", "line": defs[9010][1], "start": defs[9010][2], "end": defs[9010][3]},
                                str(d2): {"uri": va[2][0], "line": va[2][1], "start": va[2][2], "end": va[2][3]}}}


def s2(T):
    w("docs/system_vars.csv", SYSVARS)
    w("shop/programs/lib/O9020.nc", O9020)
    w("shop/programs/O1006.nc", P1006)
    ws = {rel: open(os.path.join(S, "shop", rel), encoding="utf-8").read() for rel in _rels(os.path.join(S, "shop")) if rel.endswith(".nc")}
    t = Transcript()
    init(t)
    t.note("initialized", {})
    for rel in ["programs/O1005.nc", "programs/O1006.nc", "programs/lib/O9010.nc"]:
        open_doc(t, rel, ws[rel])
    li, i, ln = find(P1006, r"^#105=#5021", "#5021")
    h = t.req("textDocument/hover", {"textDocument": {"uri": SHOP + "programs/O1006.nc"}, "position": {"line": li, "character": i + 2}})
    li2, i2, ln2 = find(P1006, r"G65 P9020", "P9020")
    d = t.req("textDocument/definition", {"textDocument": {"uri": SHOP + "programs/O1006.nc"}, "position": {"line": li2, "character": i2 + 3}})
    li3, i3, ln3 = find(P1005, r"^#100=#510", "#510")
    d3 = t.req("textDocument/definition", {"textDocument": {"uri": SHOP + "programs/O1005.nc"}, "position": {"line": li3, "character": i3 + 2}})
    finish(t)
    w("transcripts/s2_macros.jsonl", t.text())
    defs = gc.program_defs(ws)
    va = gc.first_assignments(ws)
    rules = rules_map()
    opened = {k: ws[k] for k in ["programs/O1005.nc", "programs/O1006.nc", "programs/lib/O9010.nc"]}
    T["s2"] = {"diags": diag_truth(opened, ws, rules), "diags_without_w301": diag_truth(opened, ws, rules, w301=False),
               "hover_id": h, "hover_text": "Posición de máquina X",
               "def_requests": {str(d): {"uri": defs[9020][0], "line": defs[9020][1], "start": defs[9020][2], "end": defs[9020][3]},
                                str(d3): {"uri": va[510][0], "line": va[510][1], "start": va[510][2], "end": va[510][3]}}}


def apply_edit(text, sl, sc, el, ec, new):
    lines = text.split("\n")
    a = sum(len(x) + 1 for x in lines[:sl]) + sc
    b = sum(len(x) + 1 for x in lines[:el]) + ec
    return text[:a] + new + text[b:]


def typing_transcript(seed, base_rel, base_text, n_edits):
    """an editor session: incremental didChange edits (utf-16 positions; text is BMP so utf-16 == str index)"""
    rnd = random.Random(seed)
    t = Transcript()
    init(t)
    t.note("initialized", {})
    open_doc(t, base_rel, base_text)
    text = base_text
    version = 1
    snippets = ["G01 X800.0 F300.0", "(ÁNGULO 30°) G01 Y450.0", "S12000", "T40 M06", "M98 P4321", "IF[#3 GT 2]GOTO77",
                "WHILE[#3 LT 9]DO2", "END2", "#520=1", "G01 X100.0 Y[#2+5.0", "N77 G00 Z50.0", "(FALTA CERRAR", "F20000.0",
                "G00 X10.0 Y10.0", "#3=#3+1", "G65 P9010 A50.0 C4.0 X300.0 Y200.0 Z-5.0 F100.0"]
    for k in range(n_edits):
        lines = text.split("\n")
        kind = rnd.random()
        version += 1
        if kind < 0.45:
            # insert a new line with a snippet, typed in two halves
            li = rnd.randint(4, max(4, len(lines) - 3))
            snip = rnd.choice(snippets)
            cut = rnd.randint(1, len(snip) - 1)
            ch = [{"range": {"start": {"line": li, "character": 0}, "end": {"line": li, "character": 0}}, "text": snip[:cut] + "\n"}]
            text = apply_edit(text, li, 0, li, 0, snip[:cut] + "\n")
            t.note("textDocument/didChange", {"textDocument": {"uri": SHOP + base_rel, "version": version}, "contentChanges": ch})
            version += 1
            ch = [{"range": {"start": {"line": li, "character": cut}, "end": {"line": li, "character": cut}}, "text": snip[cut:]}]
            text = apply_edit(text, li, cut, li, cut, snip[cut:])
            t.note("textDocument/didChange", {"textDocument": {"uri": SHOP + base_rel, "version": version}, "contentChanges": ch})
        elif kind < 0.7:
            # delete a whole line
            li = rnd.randint(4, max(4, len(lines) - 3))
            ch = [{"range": {"start": {"line": li, "character": 0}, "end": {"line": li + 1, "character": 0}}, "text": ""}]
            text = apply_edit(text, li, 0, li + 1, 0, "")
            t.note("textDocument/didChange", {"textDocument": {"uri": SHOP + base_rel, "version": version}, "contentChanges": ch})
        elif kind < 0.9:
            # replace a number somewhere
            cands = [(li, m) for li, ln in enumerate(lines) for m in re.finditer(r"(?<=[XYZFS])\d+\.?\d*", ln)]
            li, m = rnd.choice(cands)
            new = rnd.choice(["900.0", "5.0", "15000", "120.0", "0"])
            ch = [{"range": {"start": {"line": li, "character": m.start()}, "end": {"line": li, "character": m.end()}}, "text": new}]
            text = apply_edit(text, li, m.start(), li, m.end(), new)
            t.note("textDocument/didChange", {"textDocument": {"uri": SHOP + base_rel, "version": version}, "contentChanges": ch})
        else:
            # paste a two-line block across a line break, replacing the end of one line and the start of the next
            li = rnd.randint(4, max(4, len(lines) - 4))
            sc = len(lines[li])
            new = "\n" + rnd.choice(snippets) + "\n" + rnd.choice(snippets)
            ch = [{"range": {"start": {"line": li, "character": sc}, "end": {"line": li + 1, "character": 0}}, "text": new + "\n"}]
            text = apply_edit(text, li, sc, li + 1, 0, new + "\n")
            t.note("textDocument/didChange", {"textDocument": {"uri": SHOP + base_rel, "version": version}, "contentChanges": ch})
    finish(t)
    return t, text


def s3(T):
    ws = workspace_files()
    rules = rules_map()
    out = {}
    for name, seed, rel, n in [("s3_typing_O1003", 20251124, "programs/O1003.nc", 40), ("s3_typing_O1001", 20251125, "programs/O1001.nc", 60)]:
        t, final = typing_transcript(seed, rel, ws[rel], n)
        w(f"transcripts/{name}.jsonl", t.text())
        ws2 = dict(ws)
        ws2[rel] = final
        out[name] = {"doc": rel, "final_text": final, "diags": diag_truth({rel: final}, ws2, rules)[rel]}
    T["s3"] = out


def s4(T):
    """the old editor: full sync, rootPath, no positionEncoding"""
    ws = workspace_files()
    rules = rules_map()
    t = Transcript()
    init(t, old=True)
    t.note("initialized", {})
    rel = "programs/O1002.nc"
    text = ws[rel]
    open_doc(t, rel, text)
    # she types a fix in the old editor: the whole text is resent
    text2 = text.replace("(Ø3/4 ÁREA DE ALIVIO) X30.5", "(Ø3/4 ÁREA DE ALIVIO) X29.5")
    t.note("textDocument/didChange", {"textDocument": {"uri": SHOP + rel, "version": 2}, "contentChanges": [{"text": text2}]})
    t.note("textDocument/didSave", {"textDocument": {"uri": SHOP + rel}})
    t.note("$/cancelRequest", {"id": 99})
    li, i, ln = find(text2, r"ÁREA DE ALIVIO", "X29.5")
    open_doc(t, "programs/O1006.nc", ws["programs/O1006.nc"])
    li2, i2, ln2 = find(ws["programs/O1006.nc"], r"G65 P9010", "P9010")
    d = t.req("textDocument/definition", {"textDocument": {"uri": SHOP + "programs/O1006.nc"}, "position": {"line": li2, "character": i2 + 1}})
    li3, i3, ln3 = find(ws["programs/O1005.nc"], r"^#100=#510", "#510")
    open_doc(t, "programs/O1005.nc", ws["programs/O1005.nc"])
    d2 = t.req("textDocument/definition", {"textDocument": {"uri": SHOP + "programs/O1005.nc"}, "position": {"line": li3, "character": i3 + 1}})
    t.req("textDocument/unknownOldThing", {"x": 1})
    finish(t)
    w("transcripts/s4_old_editor.jsonl", t.text())
    ws2 = dict(ws)
    ws2[rel] = text2
    defs = gc.program_defs(ws)
    va = gc.first_assignments(ws)
    opened = {rel: text2, "programs/O1006.nc": ws["programs/O1006.nc"], "programs/O1005.nc": ws["programs/O1005.nc"]}
    T["s4"] = {"diags": diag_truth(opened, ws2, rules), "diags_utf8": diag_truth(opened, ws2, rules, enc="utf-8"),
               "def_requests": {str(d): {"uri": defs[9010][0], "line": defs[9010][1], "start": defs[9010][2], "end": defs[9010][3]},
                                str(d2): {"uri": va[510][0], "line": va[510][1], "start": va[510][2], "end": va[510][3]}},
               "unknown_request_id": t.nid - 1}
    w("notes/old_editor.txt", """The CAM room still uses the old editor (the one with the plugin a contractor wrote in 2019). It only
does full-document sync, sends rootPath instead of workspace folders, never says anything about position encodings, and
sends $/cancelRequest for ids that were never used. Three programmers live in it; it has to keep working.
""")


# ----------------------------------------------------------------------------------------------- s6 rules (H8)
RULES_FILES = {
    "machines/rules/VMC-03.rules": """# VMC-03: 3 ejes, 762 x 406; Z en coordenadas de programa (G54 en la esquina de la mesa)
machine VMC-03
units mm
travel X 0 .. 762
travel Y 0 .. 406
travel Z -300 .. 150
spindle max 8100
spindle max 6000 when tool in 20 .. 24   # herramientas largas
feed max 12000
tools 1 .. 24
""",
    "machines/rules/VMC-05.rules": """machine VMC-05
units mm
travel X 0 .. 1016
travel Y 0 .. 508
travel Z -400 .. 200
spindle max 10000
feed max 15000
tools 1 .. 30
""",
    "machines/rules/HMC-01.rules": """# HMC-01: horizontal, mesa de 500
machine HMC-01
units mm
travel X 0 .. 730
travel Y 0 .. 730
travel Z 0 .. 800
travel B 0 .. 360
spindle max 12000
feed max 30000
tools 1 .. 60
forbid G28 unless G91      # regreso a home solo incremental (comité de seguridad)
""",
}
RULES = {"VMC-03": RULES_FILES["machines/rules/VMC-03.rules"], "VMC-05": RULES_FILES["machines/rules/VMC-05.rules"],
         "HMC-01": RULES_FILES["machines/rules/HMC-01.rules"]}

P2001 = "%\rO2001 (BLOCK VALVULA - HMC)\r(MAQUINA: HMC-01)\rG21 G90 G54\rT22 M06\rG00 B90.0\rG00 X100.0 Y200.0 S11000 M03\rG01 Z-20.0 F800.0\rG28 Z0\rG91 G28 Z0\rG90\rG00 X750.0\rM30\r%\r"

P1007 = """%
O1007 (BUJE LARGO - HERRAMIENTA LARGA)
(MAQUINA: VMC-03)
G21 G90
T22 M06
G00 X50.0 Y50.0 S7000 M03
T4 M06
G00 X60.0 Y60.0 S7000 M03
M30
%
"""

BAD_RULES = [
    ("unknown_keyword.rules", "machine VMC-09\nunits mm\ntravle X 0 .. 500\n", 2, 0),
    ("missing_dots.rules", "machine VMC-09\ntravel X 0 500\n", 1, 11),
    ("bad_axis.rules", "machine VMC-09\ntravel W 0 .. 500\n", 1, 7),
    ("bad_units.rules", "machine VMC-09\nunits cm\n", 1, 6),
    ("spindle_when.rules", "machine VMC-09\nspindle max 8000 when tool 20 .. 24\n", 1, 27),
    ("forbid_not_g.rules", "machine VMC-09\nforbid M06 unless G91\n", 1, 7),
    ("missing_number.rules", "machine VMC-09\n  feed max\n", 1, 10),
]


def s6(T):
    for rel, txt in RULES_FILES.items():
        w(f"shop/{rel}", txt)
    w("shop/programs/hmc/O2001.nc", P2001, newline="")
    w("shop/programs/O1007.nc", P1007)
    w("docs/rules_language.txt", """Machine rules files (machines/rules/<MACHINE>.rules), replacing the .limits files where both exist.
One statement per line; # starts a comment.
  machine <NAME>
  units mm|inch
  travel <X|Y|Z|A|B> <min> .. <max>
  spindle max <rpm> [when tool in <a> .. <b>]
  feed max <mm/min>
  tools <a> .. <b>
  forbid <Gcode> [unless <Gcode>]          -> W105 on the forbidden G word when the other code is not on the block
A file with a mistake gets diagnostic R001 at the line and column where it went wrong (the token that is wrong, or the
end of the line when something is missing), and that machine keeps its previous limits.
""")
    for name, txt, li, col in BAD_RULES:
        w(f"bad_rules/{name}", txt, base=CI)
        try:
            gc.parse_rules(txt)
            raise SystemExit(f"{name} parsed")
        except gc.RuleError as e:
            assert (e.line, e.col) == (li, col), (name, e.line, e.col)
    ws = workspace_files()
    ws["programs/hmc/O2001.nc"] = P2001
    rules = rules_map(use_rules=True)
    t = Transcript()
    init(t)
    t.note("initialized", {})
    for rel in ["programs/hmc/O2001.nc", "programs/O1007.nc", "programs/O1002.nc"]:
        open_doc(t, rel, ws[rel])
    for rel, txt in RULES_FILES.items():
        t.note("textDocument/didOpen", {"textDocument": {"uri": SHOP + rel, "languageId": "gcode-rules", "version": 1, "text": txt}})
    finish(t)
    w("transcripts/s6_rules.jsonl", t.text())
    opened = {k: ws[k] for k in ["programs/hmc/O2001.nc", "programs/O1007.nc", "programs/O1002.nc"]}
    T["s6"] = {"diags": diag_truth(opened, ws, rules), "bad_rules": {n: [li, col] for n, _, li, col in BAD_RULES}}
    # a transcript that opens each bad rules file
    t = Transcript()
    init(t)
    t.note("initialized", {})
    for name, txt, li, col in BAD_RULES:
        t.note("textDocument/didOpen", {"textDocument": {"uri": SHOP + "machines/rules/" + name, "languageId": "gcode-rules", "version": 1, "text": txt}})
    finish(t)
    w("bad_rules_transcript.jsonl", t.text(), base=CI)


# ----------------------------------------------------------------------------------------------- s7 hostile corpus
def s7(T):
    w("incidents/2025-12-post-crash/field_report.txt", """Tuesday 2 Dec, CAM room. The new post for the 5-axis job wrote some garbage files into programs/incoming_post/
(a block with thousands of [, a comment that never closes and runs 2 MB on one line, NUL bytes from a failed USB copy,
the HMC PC's lone-CR line endings, and the old Windows post's accents in Latin-1). The server died the moment the
editor indexed the folder, and after that nobody had diagnostics until they restarted the editor. Mario lost an hour.
It must never die on a file; at worst it says the file is unreadable and carries on.
""")
    inc = "shop/programs/incoming_post/"
    wb(inc + "O3001_brackets.nc", ("%\nO3001\n(MAQUINA: VMC-05)\n#1=" + "[" * 50000 + "1\nG00 X10.0\nM30\n%\n").encode())
    wb(inc + "O3002_longcomment.nc", ("%\nO3002\n(MAQUINA: VMC-05)\nG00 X10.0 (" + "COMENTARIO LARGO " * 120000 + "\nM30\n%\n").encode())
    wb(inc + "O3003_nul.nc", b"%\nO3003\n(MAQUINA: VMC-05)\nG00 X10.0\n\x00\x00\x00\x00G01 Y5.0\nM30\n%\n")
    wb(inc + "O3004_cr.nc", "%\rO3004 (CR)\r(MAQUINA: VMC-05)\rG21 G90\rG00 X2000.0\rM98 P5555\rM30\r%\r".encode())
    wb(inc + "O3005_latin1.nc", "%\nO3005 (DIÁMETRO Ø20 - POST VIEJO)\n(MAQUINA: VMC-05)\n(ÁREA) #150=25.0\nG00 X#150\nM30\n%\n".encode("cp1252"))
    t = Transcript()
    init(t)
    t.note("initialized", {})
    for f in ["O3001_brackets.nc", "O3002_longcomment.nc", "O3003_nul.nc", "O3004_cr.nc"]:
        data = open(os.path.join(S, inc, f), "rb").read().decode("utf-8")
        open_doc(t, "programs/incoming_post/" + f, data)
    # after all that, ordinary work must still be answered
    p = open(os.path.join(S, "shop/programs/O1006.nc"), encoding="utf-8").read()
    open_doc(t, "programs/O1006.nc", p)
    li, i, ln = find(p, r"G65 P9010", "P9010")
    d = t.req("textDocument/definition", {"textDocument": {"uri": SHOP + "programs/O1006.nc"}, "position": {"line": li, "character": i + 1}})
    # a definition whose target lives in the Latin-1 file
    t2 = "%\nO1008 (USA VARIABLE DEL POST VIEJO)\n(MAQUINA: VMC-05)\nG00 X#150 Y10.0\nM30\n%\n"
    w("shop/programs/O1008.nc", t2)
    open_doc(t, "programs/O1008.nc", t2)
    d2 = t.req("textDocument/definition", {"textDocument": {"uri": SHOP + "programs/O1008.nc"}, "position": {"line": 3, "character": 6}})
    finish(t)
    w("incidents/2025-12-post-crash/replay_after_indexing.jsonl", t.text())
    ws = workspace_files_lenient()
    rules = rules_map(use_rules=True)
    defs = gc.program_defs(ws)
    va = gc.first_assignments(ws)
    opened = {"programs/incoming_post/" + f: open(os.path.join(S, inc, f), "rb").read().decode("utf-8")
              for f in ["O3001_brackets.nc", "O3003_nul.nc", "O3004_cr.nc"]}
    T["s7"] = {"diags": diag_truth(opened, ws, rules),
               "def_requests": {str(d): {"uri": defs[9010][0], "line": defs[9010][1], "start": defs[9010][2], "end": defs[9010][3]},
                                str(d2): {"uri": va[150][0], "line": va[150][1], "start": gc.u16(ws[va[150][0]].split("\n")[va[150][1]], va[150][2]),
                                          "end": gc.u16(ws[va[150][0]].split("\n")[va[150][1]], va[150][3])}},
               "longcomment_e006_line": 3}


def workspace_files_lenient():
    out = {}
    for rel in sorted(_rels(os.path.join(S, "shop"))):
        if not rel.endswith(".nc"):
            continue
        b = open(os.path.join(S, "shop", rel), "rb").read()
        try:
            out[rel] = b.decode("utf-8")
        except UnicodeDecodeError:
            out[rel] = b.decode("cp1252")
    return out


def s8(T):
    w("notes/tool_life_standard_2026.txt", """Plant engineering, Jan 2026: tool life is now counted by every program in #500-#549 (one per pocket), reset by
the tool crib. Writing those variables is the standard now, so the editor warning about #500-#999 writes shows on every
program and people have started ignoring all warnings. Take it out.
""")


# ----------------------------------------------------------------------------------------------- s9 utf-8 (H16)
def s9(T):
    ws = workspace_files_lenient()
    rules = rules_map(use_rules=True)
    t = Transcript()
    init(t, caps=["utf-8", "utf-16"])
    t.note("initialized", {})
    rel = "programs/O1002.nc"
    open_doc(t, rel, ws[rel])
    t.note("textDocument/didOpen", {"textDocument": {"uri": SHOP + "programs/O1009.nc", "languageId": "gcode", "version": 1, "text": P1009}})
    w("shop/programs/O1009.nc", P1009)
    ws["programs/O1009.nc"] = P1009
    li, i, ln = find(P1009, r"ÁNGULO.*#130", "#130")
    # the new editor sends utf-8 positions: on the #130 reference after the accents
    li_ref, i_ref, ln_ref = find(P1009, r"^\(CÁLCULO\).*X#130", "#130")
    d = t.req("textDocument/definition", {"textDocument": {"uri": SHOP + "programs/O1009.nc"},
                                          "position": {"line": li_ref, "character": gc.u8(ln_ref, i_ref + 2)}})
    # an incremental edit in utf-8 positions after Ø on line 11 of O1002: change X30.5 to X31.5
    li2, i2, ln2 = find(ws[rel], r"ÁREA DE ALIVIO", "X30.5")
    a8, b8 = gc.u8(ln2, i2 + 1), gc.u8(ln2, i2 + 5)
    t.note("textDocument/didChange", {"textDocument": {"uri": SHOP + rel, "version": 2},
                                      "contentChanges": [{"range": {"start": {"line": li2, "character": a8}, "end": {"line": li2, "character": b8}}, "text": "31.5"}]})
    finish(t)
    w("transcripts/s9_new_editor_utf8.jsonl", t.text())
    text2 = ws[rel].replace("(Ø3/4 ÁREA DE ALIVIO) X30.5", "(Ø3/4 ÁREA DE ALIVIO) X31.5")
    ws2 = dict(ws)
    ws2[rel] = text2
    va = gc.first_assignments(ws2)
    tl = ws2[va[130][0]].split("\n")[va[130][1]]
    T["s9"] = {"diags_utf8": diag_truth({rel: text2, "programs/O1009.nc": P1009}, ws2, rules, w301=False, enc="utf-8"),
               "diags_utf16": diag_truth({rel: text2, "programs/O1009.nc": P1009}, ws2, rules, w301=False, enc="utf-16"),
               "def_request": {"id": d, "uri": va[130][0], "line": va[130][1], "start8": gc.u8(tl, va[130][2]), "end8": gc.u8(tl, va[130][3]),
                               "start16": gc.u16(tl, va[130][2]), "end16": gc.u16(tl, va[130][3])}}
    w("notes/new_editor.txt", """IT is rolling out the new editor to the CAM room in March. Its language client offers position encodings
utf-8 and utf-16 at initialize (LSP 3.17) and prefers utf-8. Our comments are full of Ñ, Á, Ø and °, so every column
after an accent is different between the two. The old editor stays on three PCs until the end of the year.
""")


P1009 = """%
O1009 (ÁNGULOS DE CHAFLÁN - Ø25)
(MAQUINA: VMC-03)
G21 G90
(ÁNGULO 45° - CÁLCULO) #130=12.5
(CÁLCULO) G01 X#130 Y20.0 F200.0
(ÑANDÚ Ø8) G01 X800.0
M30
%
"""


# ----------------------------------------------------------------------------------------------- s10 families
FAMILY = """# familia VMC chica (planta Apodaca y Santa Catarina)
units mm
travel Z -300 .. 150
spindle max 8100
feed max 12000
tools 1 .. 24
"""
VMC11 = """machine VMC-11
extends "families/vmc_small.rules"
travel X 0 .. 660
travel Y 0 .. 356
spindle max 6000 when tool in 21 .. 24
"""
VMC12 = """machine VMC-12
extends "families/vmc_small.rules"
travel X 0 .. 762
travel Y 0 .. 406
feed max 10000
"""
P4001 = """%
O4001 (SOPORTE APODACA)
(MAQUINA: VMC-11)
G21 G90
T22 M06
G00 X700.0 Y100.0 S7000 M03
G01 Z-600.0 F11000.0
T2 M06
G00 X650.0 Y350.0 S8000 M03
G01 Z-20.0 F11000.0
M30
%
"""
P4002 = """%
O4002 (TAPA APODACA)
(MAQUINA: VMC-12)
G21 G90
T3 M06
G00 X700.0 Y100.0 S8100 M03
G01 Z-20.0 F11000.0
M30
%
"""


def s10(T):
    w("shop/machines/rules/families/vmc_small.rules", FAMILY)
    w("shop/machines/rules/VMC-11.rules", VMC11)
    w("shop/machines/rules/VMC-12.rules", VMC12)
    w("shop/programs/apodaca/O4001.nc", P4001)
    w("shop/programs/apodaca/O4002.nc", P4002)
    w("notes/apodaca_plant.txt", """From February the Apodaca plant (14 machines, more coming) uses the same server. Most machines are the same
small VMC with different tables; writing every limit fourteen times is how mistakes happen. Machine families: a
family file with what they share, and each machine file says what is different. The Santa Catarina machines must see
exactly the same diagnostics as before.
""")
    files = dict(RULES_FILES)
    files["families/vmc_small.rules"] = FAMILY
    rules = rules_map(use_rules=True)
    rules["VMC-11"] = gc.parse_rules(VMC11, loader=lambda rel: gc.parse_rules(FAMILY))
    rules["VMC-12"] = gc.parse_rules(VMC12, loader=lambda rel: gc.parse_rules(FAMILY))
    ws = workspace_files_lenient()
    t = Transcript()
    init(t)
    t.note("initialized", {})
    for rel in ["programs/apodaca/O4001.nc", "programs/apodaca/O4002.nc", "programs/O1007.nc", "programs/hmc/O2001.nc"]:
        open_doc(t, rel, ws[rel])
    finish(t)
    w("transcripts/s10_apodaca.jsonl", t.text())
    opened = {k: ws[k] for k in ["programs/apodaca/O4001.nc", "programs/apodaca/O4002.nc", "programs/O1007.nc", "programs/hmc/O2001.nc"]}
    T["s10"] = {"diags": diag_truth(opened, ws, rules, w301=False)}


def main():
    for d in (S, CI, TR):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
    T = {}
    s1(T)
    s2(T)
    s3(T)
    s4(T)
    s6(T)
    s7(T)
    s8(T)
    s9(T)
    s10(T)
    with open(os.path.join(TR, "gcodels.json"), "w") as fh:
        json.dump(T, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")


if __name__ == "__main__":
    main()
