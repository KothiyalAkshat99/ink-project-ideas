# Reference CLI adapter for dockproof, hand-written 2026-12-11 against the idea file's "Test surface"
# (`dockproof import|code|timeline|calls|views|snapshot|redact|decisions|export`). No build exists yet: a worked example
# for the check_adapter LLM; every flag is a GUESS. Each action works in a fresh case store (--case DIR in ctx.out).
# The probe (jpegprobe.py) is a QA tool handed in as an input; it is never part of the product.
import os

BUILD = "dotnet build Dockproof.sln -c Release --no-restore -nologo"
EXE = ["dotnet", "src/Dockproof.Cli/bin/Release/net8.0/dockproof.dll"]


def smoke(ctx):
    return ctx.run(EXE + ["--help"])


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _case(ctx, photos, scans, codes=None, devices=None, late=None, decisions=None):
    case = os.path.join(ctx.out, "case")
    steps = [["import", "--case", case, "--photos", photos, "--scans", scans]]
    if devices:
        steps.insert(0, ["clocks", "--case", case, "--file", devices])
    if late:
        steps.append(["import", "--case", case, "--photos", late, "--late"])
    for c in codes or []:
        steps.append(["code", "--case", case, "--import", c])
    if decisions:
        steps.append(["decisions", "--case", case, "--import", decisions])
    for s in steps:
        r = ctx.run(EXE + s)
        if r["rc"] != 0:
            return case, r
    return case, None


def act_import_photos(ctx, photos, scans, devices=None):
    case, bad = _case(ctx, photos, scans, devices=devices)
    if bad:
        return _both(bad)
    r = ctx.run(EXE + ["matches", "--case", case, "--format", "csv"])
    r["result"] = r.get("out") or ""
    return r


def act_parcel_timeline(ctx, photos, scans, sscc, codes=None, devices=None):
    case, bad = _case(ctx, photos, scans, codes, devices)
    if bad:
        return _both(bad)
    r = ctx.run(EXE + ["timeline", "--case", case, "--sscc", sscc, "--format", "csv"])
    r["result"] = r.get("out") or ""
    return r


def act_first_damage(ctx, photos, scans, codes, devices=None, late=None):
    case, bad = _case(ctx, photos, scans, codes, devices, late)
    if bad:
        return _both(bad)
    r = ctx.run(EXE + ["calls", "--case", case, "--format", "csv"])
    r["result"] = r.get("out") or ""
    return r


def act_import_codes(ctx, photos, scans, codes):
    case, bad = _case(ctx, photos, scans)
    if bad:
        return _both(bad)
    return _both(ctx.run(EXE + ["code", "--case", case, "--import", codes]))


def act_photo_views(ctx, photos, scans, codes, photo):
    case, bad = _case(ctx, photos, scans, codes)
    if bad:
        return _both(bad)
    return _both(ctx.run(EXE + ["views", "--case", case, "--photo", photo]))


def act_view_snapshot(ctx, photos, scans, sscc):
    case, bad = _case(ctx, photos, scans)
    if bad:
        return _both(bad)
    png, state = os.path.join(ctx.out, "timeline.png"), os.path.join(ctx.out, "timeline-state.json")
    r = ctx.run(EXE + ["snapshot", "--case", case, "--sscc", sscc, "--view", "timeline", "--png", png, "--state", state])
    r["result"] = ctx.read(state) if os.path.exists(state) else (r.get("err") or "")
    return r


def act_redact_probe(ctx, photo, marks, probe, region):
    out = os.path.join(ctx.out, "redacted.jpg")
    r = ctx.run(EXE + ["redact", photo, "--marks", marks, "-o", out])
    if r["rc"] != 0 or not os.path.exists(out):
        return _both(r)
    p = ctx.run(["python3", "-I", probe, out] + region.split())
    h = ctx.run(["sha256sum", photo])
    r["result"] = (p.get("out") or "") + "sha256 " + (h.get("out") or "").split()[0]
    return r


def act_decisions_status(ctx, photos, scans, codes, devices, decisions, late):
    case, bad = _case(ctx, photos, scans, codes, devices, late, decisions)
    if bad:
        return _both(bad)
    return _both(ctx.run(EXE + ["decisions", "--case", case, "--stale"]))


def act_export_packet(ctx, photos, scans, codes, devices, labels, marks, claim, sscc, probe):
    case, bad = _case(ctx, photos, scans, codes, devices)
    if bad:
        return _both(bad)
    for s in (["attach", "--case", case, "--photos", labels], ["redact", "--case", case, "--marks", marks]):
        r = ctx.run(EXE + s)
        if r["rc"] != 0:
            return _both(r)
    zp = os.path.join(ctx.out, f"{claim}.zip")
    r = ctx.run(EXE + ["export", "--case", case, "--claim", claim, "--sscc", sscc, "-o", zp])
    if r["rc"] != 0 or not os.path.exists(zp):
        return _both(r)
    x = os.path.join(ctx.out, "x")
    lst = ctx.run(["python3", "-I", "-m", "zipfile", "-l", zp])
    ctx.run(["python3", "-I", "-m", "zipfile", "-e", zp, x])
    parts = [lst.get("out") or ""]
    for root, _, files in sorted(os.walk(x)):
        for f in sorted(files):
            p = os.path.join(root, f)
            if f.lower().endswith((".jpg", ".jpeg")):
                parts.append(f + "\n" + (ctx.run(["python3", "-I", probe, p]).get("out") or ""))
            else:
                parts.append(f + ":\n" + ctx.read(p))
    r["result"] = "\n".join(parts)
    return r
