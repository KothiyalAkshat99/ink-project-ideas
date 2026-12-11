# Reference CLI adapter for roomswap, hand-written 2026-12-11 against the idea file's "Test surface"
# (`roomswap rooms|allocate|validate|capacity|confirm|swap|reoffer|access|claim|diff|export`). No build exists yet:
# a worked example for the check_adapter LLM; every flag is a GUESS. The product is asked for CSV on stdout.
import os
import re
import shlex
import tomllib

BUILD = "go build -o ./bin/roomswap ./cmd/roomswap"
EXE = "./bin/roomswap"


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _out(r):
    r["result"] = r.get("out") or ""
    return r


def act_rooms_matching(ctx, rooms, needs, quiet):
    a = [EXE, "rooms", "--config", rooms, "--csv"] + [x for n in needs for x in ("--needs", n)]
    return _out(ctx.run(a + (["--quiet"] if quiet else [])))


def act_allocate_requests(ctx, rooms, export, requests):
    return _out(ctx.run([EXE, "allocate", "--config", rooms, "--ics", export, "--requests", requests, "--csv"]))


def act_validate(ctx, rooms, export):
    return _out(ctx.run([EXE, "validate", "--config", rooms, "--csv", export]))


def act_capacity(ctx, rooms, export):
    return _out(ctx.run([EXE, "capacity", "--config", rooms, "--csv", export]))


def _events(text):
    text = re.sub(r"\r?\n[ \t]", "", text)
    return re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", text, re.S)


def _prop(ev, name):
    m = re.search(rf"(?m)^{name}(?:;[^:\r\n]*)?:(.*?)\r?$", ev)
    return m.group(1).strip() if m else ""


def act_confirm_hold(ctx, rooms, export, uid):
    out = os.path.join(ctx.out, "confirmed.ics")
    r = ctx.run([EXE, "confirm", "--config", rooms, "--ics", export, "--uid", uid, "-o", out])
    st = ""
    if os.path.exists(out):
        for ev in _events(ctx.read(out)):
            if _prop(ev, "UID") == uid:
                st = _prop(ev, "STATUS")
    r["result"] = f"uid,status\n{uid},{st}\n"
    return r


def act_swaps(ctx, rooms, export, needs, uid):
    return _out(ctx.run([EXE, "swap", "--config", rooms, "--ics", export, "--needs", needs, "--uid", uid, "--csv"]))


def act_swap_explain(ctx, rooms, export, needs, uid):
    r = ctx.run([EXE, "swap", "--config", rooms, "--ics", export, "--needs", needs, "--uid", uid])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_reoffer(ctx, rooms, export, cancellations, waitlist):
    return _out(ctx.run([EXE, "reoffer", "--config", rooms, "--ics", export, "--cancel", cancellations,
                         "--waitlist", waitlist, "--csv"]))


def act_access_moves(ctx, rooms, export, notice, access, needs):
    return _out(ctx.run([EXE, "access", "--config", rooms, "--ics", export, "--notice", notice, "--access", access,
                         "--needs", needs, "--csv"]))


def _claim_cmd(rooms, export, journal, room, start, minutes):
    return " ".join(shlex.quote(x) for x in [EXE, "claim", "--config", rooms, "--ics", export, "--journal", journal,
                                             "--room", room, "--start", start, "--minutes", str(minutes)])


def act_claim_race(ctx, rooms, export, room, start, minutes):
    j = os.path.join(ctx.out, "journal")
    c = _claim_cmd(rooms, export, j, room, start, minutes)
    sh = f"({c}) >/dev/null 2>&1 & p1=$!; ({c}) >/dev/null 2>&1 & p2=$!; wait $p1; e1=$?; wait $p2; e2=$?; echo $e1 $e2"
    r = ctx.run(sh)
    codes = sorted(int(x) for x in (r.get("out") or "").split()) if (r.get("out") or "").strip() else []
    r["result"] = " ".join(str(x) for x in codes) + "\n"
    return r


def act_claim_twice(ctx, rooms, export, room, start, minutes):
    j = os.path.join(ctx.out, "journal")
    ctx.run(_claim_cmd(rooms, export, j, room, start, minutes))
    r = ctx.run(_claim_cmd(rooms, export, j, room, start, minutes))
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def act_affected_by_change(ctx, rooms, old, new):
    return _out(ctx.run([EXE, "diff", "--config", rooms, "--csv", old, new]))


def act_export_rooms(ctx, rooms, export):
    out = os.path.join(ctx.out, "rooms")
    r = ctx.run([EXE, "export", "--config", rooms, "--ics", export, "--dir", out])
    with open(rooms, "rb") as f:
        names = {rm["name"]: rm["id"] for rm in tomllib.load(f).get("room", [])}
    rows = []
    for root, _, files in os.walk(out):
        for fn in sorted(files):
            if fn.endswith(".ics"):
                for ev in _events(ctx.read(os.path.join(root, fn))):
                    room = _prop(ev, "X-RBS-ROOM") or names.get(_prop(ev, "LOCATION").replace("\\,", ","), "") or fn[:-4]
                    rows.append((room, _prop(ev, "UID")))
    r["result"] = "room,uid\n" + "".join(f"{a},{b}\n" for a, b in sorted(rows))
    return r


def act_run_tests(ctx):
    r = ctx.run(["go", "test", "./..."])
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r
