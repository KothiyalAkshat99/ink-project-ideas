# Reference CLI adapter for readorder, hand-written 2026-12-11 against the idea file's "Test surface"
# (`readorder structure|order|interruptions|move|nav|focus|map|apply|audit`). No build exists yet: a worked example
# for the check_adapter LLM; every flag is a GUESS. Written XHTML/EPUB output is re-parsed here with ElementTree.
import csv
import glob
import io
import json
import os
import re
import zipfile
import xml.etree.ElementTree as ET

BUILD = "npm run build --offline"
EXE = "node"
CLI = "dist/cli.js"
ENV = {"npm_config_offline": "true"}
BLOCKS = {"h1", "h2", "h3", "h4", "p", "figure", "figcaption", "aside", "div", "li", "blockquote", "table"}


def smoke(ctx):
    return ctx.run([EXE, CLI, "--help"], env=ENV)


def _j(ctx, args):
    r = ctx.run([EXE, CLI] + args + ["--json"], env=ENV)
    try:
        return r, json.loads(r.get("out") or "null")
    except ValueError:
        return r, None


def _csv(header, rows):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return b.getvalue()


def _blocks(data):
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return None
    out = []
    for el in root.iter():
        if el.tag.split("}")[-1] in BLOCKS and el.get("id"):
            out.append(el)
    return out


def _order_csv(data):
    b = _blocks(data)
    if b is None:
        return "NOT WELL-FORMED\n"
    return _csv(["pos", "id"], [(i + 1, e.get("id")) for i, e in enumerate(b)])


def act_structure(ctx, doc):
    r, j = _j(ctx, ["structure", doc])
    r["result"] = _csv(["id", "element", "role", "epub_type"],
                       [(x["id"], x["element"], x.get("role") or "", x.get("epubType") or "") for x in (j or [])])
    return r


def act_order(ctx, book):
    r, j = _j(ctx, ["order", book])
    r["result"] = _csv(["doc", "pos", "id"], [(os.path.basename(x["doc"]), i + 1, x["id"]) for i, x in enumerate(j or [])])
    return r


def act_order_doc(ctx, doc):
    r, j = _j(ctx, ["order", doc])
    r["result"] = _csv(["pos", "id"], [(i + 1, x["id"]) for i, x in enumerate(j or [])])
    return r


def act_interruptions(ctx, doc):
    r, j = _j(ctx, ["interruptions", doc])
    r["result"] = _csv(["paragraph", "interrupted_by", "continues_in"],
                       [(x["paragraph"], ";".join(x["interruptedBy"]), x["continuesIn"]) for x in (j or [])])
    return r


def _move(ctx, doc, block, after):
    out = os.path.join(ctx.out, "moved.xhtml")
    r = ctx.run([EXE, CLI, "move", doc, "--block", block, "--after", after, "-o", out], env=ENV)
    data = open(out, "rb").read() if os.path.exists(out) else b""
    return r, data


def act_move(ctx, doc, block, after):
    r, data = _move(ctx, doc, block, after)
    r["result"] = _order_csv(data)
    return r


def act_move_text(ctx, doc, block, after, read):
    r, data = _move(ctx, doc, block, after)
    b = _blocks(data) or []
    el = next((e for e in b if e.get("id") == read), None)
    r["result"] = re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""
    return r


def act_move_raw(ctx, doc, block, after):
    r, data = _move(ctx, doc, block, after)
    r["result"] = data.decode("utf-8", "replace")
    return r


def act_nav_hidden(ctx, book):
    r, j = _j(ctx, ["nav", book, "--check"])
    r["result"] = _csv(["nav_target"], [(x["target"].split("#")[-1],) for x in (j or []) if x.get("problem") == "hidden"])
    return r


def act_focus(ctx, doc):
    r, j = _j(ctx, ["focus", doc])
    r["result"] = _csv(["id", "reading_pos", "tab_pos"], [(x["id"], x["readingPos"], x["tabPos"]) for x in (j or [])])
    return r


def act_map(ctx, old, new):
    r, j = _j(ctx, ["map", old, new])
    rows = []
    for x in j or []:
        for n in (x.get("newIds") or ["-"]):
            rows.append((x["oldId"], n, x["how"]))
    r["result"] = _csv(["old_id", "new_id", "how"], rows)
    return r


def _apply(ctx, book, moves, old=None, zipped=False):
    out = os.path.join(ctx.out, "book_out.epub" if zipped or book.endswith(".epub") else "book_out")
    args = ["apply", book, "--moves", moves, "-o", out] + (["--anchors", old] if old else [])
    r, j = _j(ctx, args)
    return r, j, out


def _ch03(out):
    if out.endswith(".epub"):
        with zipfile.ZipFile(out) as z:
            name = next(n for n in z.namelist() if n.endswith("ch03.xhtml"))
            return z.read(name)
    p = glob.glob(os.path.join(out, "**", "ch03.xhtml"), recursive=True)
    return open(p[0], "rb").read() if p else b""


def act_apply_status(ctx, book, moves, old=None):
    r, j, _ = _apply(ctx, book, moves, old)
    r["result"] = _csv(["seq", "block", "status", "reason"],
                       [(x["seq"], x["block"], x["status"], x.get("reason") or "") for x in (j or [])])
    return r


def act_apply_order(ctx, book, moves, old=None):
    r, j, out = _apply(ctx, book, moves, old)
    r["result"] = _order_csv(_ch03(out)) if os.path.exists(out) else "NO OUTPUT\n"
    return r


def act_epub_out(ctx, book, moves):
    r, j, out = _apply(ctx, book, moves, zipped=True)
    try:
        with zipfile.ZipFile(out) as z:
            first = z.infolist()[0]
            ok = first.filename == "mimetype" and first.compress_type == zipfile.ZIP_STORED
            r["result"] = "mimetype first stored" if ok else f"first {first.filename} compress {first.compress_type}"
    except (OSError, zipfile.BadZipFile, IndexError):
        r["result"] = "NO EPUB"
    return r


def act_audit(ctx, book, moves):
    _, _, out = _apply(ctx, book, moves, zipped=True)
    a = os.path.join(ctx.out, "audit.txt")
    r = ctx.run([EXE, CLI, "audit", book, out, "--moves", moves, "-o", a], env=ENV)
    r["result"] = open(a).read() if os.path.exists(a) else ""
    return r


def act_run_tests(ctx):
    return ctx.run(["npm", "test", "--offline"], env=ENV, timeout=600)
