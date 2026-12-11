# Reference CLI adapter for stet, hand-written 2026-12-11 (phase 2) against the idea's "Test surface". No build
# exists yet: every flag is a GUESS, a worked example for the check_adapter LLM.
import os

BUILD = "npm ci --offline && npx tsc -p ."
STET = ["node", "dist/cli.js"]


def smoke(ctx):
    return ctx.run(STET + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _sha(ctx, path):
    h = ctx.run(["sh", "-c", 'test -f "$1" && echo "sha256 $(sha256sum "$1" | cut -d" " -f1)"', "x", path])
    return h.get("out") or ""


def _copy(ctx, chapter):
    dst = os.path.join(ctx.out, os.path.basename(chapter.rstrip("/")))
    ctx.run(["cp", "-r", chapter, dst])
    return dst


def act_list_rounds(ctx, chapter):
    return _both(ctx.run(STET + ["rounds", chapter]))


def act_list_edits(ctx, chapter, paragraph, **kw):
    return _both(ctx.run(STET + ["edits", chapter, kw["from"], kw["to"], "--paragraph", str(paragraph)]))


def act_accept_paragraphs(ctx, chapter, paragraphs, **kw):
    ch = _copy(ctx, chapter)
    out = os.path.join(ctx.out, "accepted.md")
    for p in paragraphs:
        ctx.run(STET + ["accept", ch, kw["from"], kw["to"], "--paragraph", str(p)])
    r = ctx.run(STET + ["write", ch, kw["from"], kw["to"], "-o", out])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + _sha(ctx, out)
    return r


def act_reject_move(ctx, chapter, **kw):
    ch = _copy(ctx, chapter)
    return _both(ctx.run(STET + ["reject", ch, kw["from"], kw["to"], "--kind", "move"]))


def act_restore_paragraph(ctx, chapter, base, paragraph, restore_from):
    ch = _copy(ctx, chapter)
    out = os.path.join(ctx.out, "restored.md")
    r = ctx.run(STET + ["restore", ch, "--base", base, "--paragraph", str(paragraph), "--from", restore_from,
                        "--keep", "en-dash", "-o", out])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + _sha(ctx, out)
    return r


def act_review_keys(ctx, chapter, keys, **kw):
    ch = _copy(ctx, chapter)
    out = os.path.join(ctx.out, "reviewed.md")
    ctx.run(STET + ["review", ch, kw["from"], kw["to"]], stdin=keys, timeout=120)
    r = ctx.run(STET + ["write", ch, kw["from"], kw["to"], "-o", out])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + _sha(ctx, out)
    return r


def act_review_crash(ctx, chapter, keys, **kw):
    ch = _copy(ctx, chapter)
    ctx.run(["sh", "-c", 'printf "%s" "$1" | "$2" "$3" review "$4" "$5" "$6" & p=$!; sleep 2; kill -9 $p 2>/dev/null; true',
             "x", keys, STET[0], STET[1], ch, kw["from"], kw["to"]], timeout=60)
    return _both(ctx.run(STET + ["status", ch, kw["from"], kw["to"]]))


def act_accept_section_paragraph(ctx, chapter, section, paragraph, **kw):
    ch = _copy(ctx, chapter)
    out = os.path.join(ctx.out, "accepted.md")
    ctx.run(STET + ["accept", ch, kw["from"], kw["to"], "--section", section, "--paragraph", str(paragraph)])
    r = ctx.run(STET + ["write", ch, kw["from"], kw["to"], "-o", out])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + _sha(ctx, out)
    return r


def act_book_accept_all(ctx, book):
    out = os.path.join(ctx.out, "book")
    r = ctx.run(STET + ["book", book, "r1", "r2", "--accept-all", "-o", out], timeout=300)
    h = ctx.run(["sh", "-c", 'cd "$1" && for f in $(ls); do echo "$f sha256 $(sha256sum "$f" | cut -d" " -f1)"; done', "x", out])
    r["result"] = (r.get("out") or "") + (r.get("err") or "") + (h.get("out") or "")
    return r


def act_export_handover(ctx, chapter, paragraphs, **kw):
    ch = _copy(ctx, chapter)
    out = os.path.join(ctx.out, "export")
    for p in paragraphs:
        ctx.run(STET + ["accept", ch, kw["from"], kw["to"], "--paragraph", str(p)])
    r = ctx.run(STET + ["export", ch, kw["from"], kw["to"], "--out", out])
    t = ctx.run(["sh", "-c", 'echo "sha256 $(sha256sum "$1"/accepted.md | cut -d" " -f1)"; cat "$1"/evidence.md', "x", out])
    r["result"] = (t.get("out") or "") + (r.get("err") or "")
    return r


def act_old_accept_all(ctx, chapter, round):
    ch = _copy(ctx, chapter)
    return _both(ctx.run(STET + ["accept-all", ch, round]))


def act_run_tests(ctx):
    return ctx.run(["npx", "vitest", "run"], timeout=600)
