# Reference CLI adapter for cuelite, hand-written 2026-12-14 against the idea file's test surface
# (`cuelite render|schedule|edit|upgrade`, --clock sim, --script, --at, --artnet, --log, --stats).
# No build exists yet: a worked example for the check_adapter LLM; the binary name and the build are GUESSES.
import hashlib
import os
import re

BUILD = "make"
EXE = ["./cuelite"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _sha(ctx, path):
    r = ctx.run(["sha256sum", path])
    return (r.get("out") or "").split(" ")[0] + "\n"


def _patch(text):
    """fixture -> list of (channel, width, universe index, slot) from a show file (format 1 or 2)"""
    unis, types, fix = [], {}, {}
    for line in text.splitlines():
        w = line.split()
        if not w or line.startswith(" ") or w[0].startswith("#"):
            continue
        if w[0] == "universe":
            unis.append(w[1])
        elif w[0] == "type":
            types[w[1]] = [(c.split(":")[0], 16 if c.endswith(":16") else 8) for c in w[2:]]
        elif w[0] == "fixture":
            s = int(w[4])
            chans = []
            for c, wd in types[w[2]]:
                chans.append((c, wd, unis.index(w[3]), s))
                s += wd // 8
            fix[w[1]] = chans
    return len(unis), fix


def _sample(ctx, show, frames_path, spec):
    chans, every = spec.split(":")
    chans, every = [c.split(".") for c in chans.split("+")], int(every)
    nun, fix = _patch(ctx.read(show))
    data = open(frames_path, "rb").read()
    out = ["frame," + ",".join(f"{f}.{c}" for f, c in chans)]
    for fr in range(0, len(data) // (512 * nun), every):
        row = [str(fr)]
        for f, c in chans:
            _c, wd, ui, s = next(x for x in fix[f] if x[0] == c)
            off = fr * nun * 512 + ui * 512 + s - 1
            row.append(str(data[off] if wd == 8 else data[off] * 256 + data[off + 1]))
        out.append(",".join(row))
    return "\n".join(out) + "\n"


def _cut_errors(text, prefix):
    out = []
    for line in text.splitlines():
        i = line.find(prefix)
        out.append(line[:i + len(prefix)] if i >= 0 else line)
    return "".join(x + "\n" for x in out)


def act_render(ctx, show, frames, script, at, want):
    fr, lg, an = (os.path.join(ctx.out, n) for n in ("frames.bin", "render.log", "artnet.bin"))
    args = EXE + ["render", show, "--frames", str(frames), "--clock", "sim", "--out", fr, "--log", lg]
    if script != "-":
        args += ["--script", script]
    if at != "-":
        args += ["--at", at]
    if want.startswith("artnet"):
        args += ["--artnet", an]
    if want.startswith("stats"):
        args += ["--stats"]
    r = ctx.run(args)
    if r.get("rc") != 0:
        return r
    if want == "frames_sha":
        r["result"] = _sha(ctx, fr)
    elif want.startswith("sample:"):
        r["result"] = _sample(ctx, show, fr, want[len("sample:"):])
    elif want == "log":
        r["result"] = _cut_errors(ctx.read(lg), " stopped: error")
    elif want == "artnet_sha":
        r["result"] = _sha(ctx, an)
    elif want.startswith("artnet_head:"):
        a, b = map(int, want.split(":")[1:])
        data = open(an, "rb").read()
        rows = ["packet,id,opcode,protver,sequence,physical,subuni,net,length"]
        for i in range(a, min(b, len(data) // 530)):
            p = data[i * 530:(i + 1) * 530]
            rows.append(f"{i},{p[0:8].hex()},{p[8] | p[9] << 8},{p[10] << 8 | p[11]},{p[12]},{p[13]},{p[14]},{p[15]},"
                        f"{p[16] << 8 | p[17]}")
        r["result"] = "\n".join(rows) + "\n"
    elif want.startswith("stats:"):
        m = re.search(r"\b" + re.escape(want.split(":")[1]) + r"=(\d+)", (r.get("err") or "") + (r.get("out") or ""))
        r["result"] = m.group(1) if m else ""
    return r


def act_schedule(ctx, show, from_date, to_date):
    r = ctx.run(EXE + ["schedule", show, "--from", from_date, "--to", to_date])
    r["result"] = r.get("out") or ""
    return r


def _copy(ctx, show):
    work = os.path.join(ctx.out, "work")
    ci = os.path.dirname(os.path.dirname(show))
    ctx.run(["sh", "-c", 'rm -rf "$1" && mkdir -p "$1/shows" && cp "$2" "$1/shows/" && cp -r "$3/effects" "$1/"',
             "sh", work, show, ci])
    return os.path.join(work, "shows", os.path.basename(show)), ci


def _render_sha(ctx, show, ci, spec):
    frames, name = spec.split(":")[1:]
    fr = os.path.join(ctx.out, "frames.bin")
    args = EXE + ["render", show, "--frames", frames, "--clock", "sim", "--out", fr]
    if name != "-":
        args += ["--script", os.path.join(ci, "scripts", name)]
    r = ctx.run(args)
    if r.get("rc") == 0:
        r["result"] = _sha(ctx, fr)
    return r


def act_edit(ctx, show, script, want):
    copy, ci = _copy(ctx, show)
    r = ctx.run(EXE + ["edit", copy, "--script", script])
    if want == "saved":
        r["result"] = ctx.read(copy)
    elif want == "responses":
        r["result"] = _cut_errors(r.get("out") or "", "error")
    else:
        return _render_sha(ctx, copy, ci, want)
    return r


def act_upgrade(ctx, show, want):
    copy, ci = _copy(ctx, show)
    new = os.path.join(os.path.dirname(copy), "upgraded.show")
    r = ctx.run(EXE + ["upgrade", copy, "--out", new])
    if r.get("rc") != 0:
        return r
    if want == "file":
        r["result"] = ctx.read(new)
        return r
    return _render_sha(ctx, new, ci, want)


def act_readme(ctx):
    for name in ("README.md", "README"):
        r = ctx.run(["cat", name])
        if r.get("rc") == 0:
            r["result"] = r.get("out") or ""
            return r
    return r
