# Reference adapter for hushmesh: a worked example for the check_adapter call, written against Naseem's docs/ (they fix the command lines and the bytes there).
# No build exists yet, so where the program ends up is a guess.
import os
import random
import shlex
import shutil
import struct

BUILD = "go build -o hushmesh ./..."
EXE = ["hushmesh"]


def _hm(ctx, *a, cwd=None):
    exe = [os.path.join(ctx.src, x) if x == "hushmesh" else x for x in EXE]
    return ctx.run([*exe, *a], cwd=cwd)


def smoke(ctx):
    return _hm(ctx, "--help")


def _things(path):
    with open(path, "rb") as f:
        b = f.read()
    i, o = 4, []
    while i + 4 <= len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]
        o.append(b[i + 4:i + 4 + n])
        i += 4 + n
    return o


def _scene(ctx, folder, keys, tools, scene):
    """plays a scene: several phones as folders next to each other, files that go from one to the other"""
    d = os.path.join(ctx.out, "in")
    ctx.run(["cp", "-r", folder, d])
    ctx.run(["cp", "-r", os.path.join(keys, "."), d])
    ctx.run(["chmod", "-R", "u+w", d])
    out, worst = [], None
    with open(os.path.join(d, scene + ".scene"), encoding="utf-8") as f:
        steps = [l.strip() for l in f if l.strip()]
    for l in steps:
        w, _, rest = l.partition(" ")
        a = shlex.split(rest)
        if w == "phone":
            os.makedirs(os.path.join(d, a[0]))
            shutil.copyfile(os.path.join(d, a[0] + ".key"), os.path.join(d, a[0], "me.key"))
            a, w = ["start", a[0], a[0]], "."
        if w in (".", "="):
            r = _hm(ctx, *a, cwd=d)
            if w == "=":
                out.append(f"$ {rest[:100]}\n{r['out']}" + (f"(exit {r['rc']})\n" if r["rc"] else ""))
            elif r["rc"]:
                out.append(f"$ {rest[:100]}\n(failed, exit {r['rc']}) {r['err'][:200]}\n")
            if worst is None or (r.get("max_rss_mb") or 0) > (worst.get("max_rss_mb") or 0):
                worst = r
        elif w == "onlooker":
            r = ctx.run(["python3", os.path.join(tools, "onlooker.py"), *a], cwd=d)
            out.append(f"$ onlooker {rest}\n{r['out']}{r['err'][-300:]}")
        elif w == "count":
            out.append(f"{a[0]}: {len(_things(os.path.join(d, a[0])))} things\n")
        elif w == "things":
            import hashlib
            ids = sorted(hashlib.sha256(e).hexdigest()[:12] for e in _things(os.path.join(d, a[0])))
            out.append(f"{a[0]}: {len(ids)} things\n" + "".join(x + "\n" for x in ids))
        elif w == "size":
            n = os.path.getsize(os.path.join(d, a[0]))
            out.append(f"{a[0]}: " + (f"at most {a[1]} bytes\n" if n <= int(a[1]) else f"{n} bytes, more than {a[1]}\n"))
        elif w == "hidden":
            with open(os.path.join(d, a[0]), "rb") as f:
                out.append(f"{a[1]} " + ("can be read in" if a[1].encode() in f.read() else "is not to be seen in") + f" {a[0]}\n")
        elif w == "blow":
            # a big stick of rubbish: things of 100 to 4000 bytes that look like envelopes
            q = random.Random(5)
            with open(os.path.join(d, a[0]), "wb") as f:
                f.write(b"HMS1")
                while f.tell() < int(a[1]) * 1_000_000:
                    n = q.randrange(100, 4000)
                    f.write(struct.pack(">I", n) + (b"HM\x01" + bytes([q.randrange(3)]) + q.randbytes(n))[:n])
        elif w == "cp":
            shutil.copyfile(os.path.join(d, a[0]), os.path.join(d, a[1]))
        elif w == "rm":
            os.remove(os.path.join(d, a[0]))
    worst["rc"], worst["result"] = 0, "".join(out)
    return worst


act_open = act_seen = act_help = act_group = act_words = act_story = act_fix = act_needs = act_meet = act_meet_max = act_leave = act_join = act_quiet = act_hostile = act_flood = act_phrases = act_place = act_places = act_renew = act_sheet = _scene
