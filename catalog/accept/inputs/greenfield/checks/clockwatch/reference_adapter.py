# Reference CLI adapter for clockwatch, hand-written 2026-12-12 against the idea file's "Test surface". No build
# exists yet: a worked example for the check_adapter LLM; every subcommand and flag is a GUESS. Each action uses a fresh
# store, socket and spool under ctx.out. The daemon replay runs as one shell command so nothing outlives the action.
import os
import shlex

BUILD = "go build -mod=vendor -o clockwatch ./cmd/clockwatch"
EXE = "./clockwatch"


def _r(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _cw(ctx, args, **kw):
    return _r(ctx.run([EXE] + args, **kw))


def smoke(ctx):
    return ctx.run([EXE, "--help"])


def _store(ctx):
    return os.path.join(ctx.out, "evidence.db")


def _regs(registry, classes, class_changes=None):
    a = ["--registry", ",".join(registry), "--classes", classes]
    if class_changes:
        a += ["--class-changes", class_changes]
    return a


def act_check(ctx, registry, classes, spool, class_changes=None, host=None):
    a = ["check", "--spool", spool] + _regs(registry, classes, class_changes)
    if host:
        a += ["--host", host]
    return _cw(ctx, a)


REPLAY = r'''
set -u
SP="$1"; SRC="$2"; MODE="$3"; shift 3
feed() { while IFS= read -r line || [ -n "$line" ]; do printf '%s\n' "$line" >> "$1"; done < "$2"; }
for d in "$SRC"/*/; do
  h=$(basename "$d"); mkdir -p "$SP/$h"; f="$SP/$h/tracking.log"
  if [ "$MODE" = rename ]; then
    feed "$f" "$d/tracking.log.1"; sleep 0.3; mv "$f" "$f.1"; sleep 0.3; feed "$f" "$d/tracking.log"
  else
    feed "$f" "$d/1_before_rotation.log"; sleep 0.3; cp "$f" "$f.1"; truncate -s 0 "$f"; sleep 0.3
    feed "$f" "$d/2_after_truncate.log"
  fi
done
'''


def act_daemon_replay(ctx, registry, classes, source, mode, hosts):
    sp = os.path.join(ctx.out, "spool")
    sock = os.path.join(ctx.out, "cw.sock")
    script = os.path.join(ctx.out, "replay.sh")
    with open(script, "w") as f:
        f.write(REPLAY)
    os.makedirs(sp, exist_ok=True)
    regs = " ".join(shlex.quote(x) for x in _regs(registry, classes))
    q = shlex.quote
    cmd = ("%s daemon --spool %s --store %s --socket %s %s & D=$!; sleep 1; sh %s %s %s %s; sleep 3; "
           "%s status --socket %s; " % (EXE, q(sp), q(_store(ctx)), q(sock), regs, q(script), q(sp), q(source), q(mode),
                                       EXE, q(sock)))
    for h in hosts:
        cmd += "%s check --store-socket %s --host %s; " % (EXE, q(sock), q(h))
    cmd += "kill $D; wait $D 2>/dev/null; true"
    return _r(ctx.run(cmd, timeout=600))


def _ingest(ctx, registry, classes, spool, rules=None, config=None, class_changes=None, extra=()):
    a = ["ingest", "--spool", spool, "--store", _store(ctx)] + _regs(registry, classes, class_changes)
    if rules:
        a += ["--rules", rules, "--alert-spool", os.path.join(ctx.out, "alerts")]
    if config:
        a += ["--config", config]
    return _cw(ctx, a + list(extra))


def act_alerts_run(ctx, registry, classes, spool, rules, config=None, mute=None, router_inbox=None):
    text = ""
    if mute:
        text += _cw(ctx, ["mute", mute["host"], "--until", mute["until"], "--store", _store(ctx)])["result"]
    extra = ["--router-inbox", os.path.join(ctx.out, "inbox.jsonl")] if router_inbox else []
    r = _ingest(ctx, registry, classes, spool, rules, config, extra=extra)
    text += r["result"]
    for root, _, fs in os.walk(ctx.out):
        for f in sorted(fs):
            if f.endswith((".jsonl", ".json", ".log")):
                text += ctx.read(os.path.join(root, f))
    r["result"] = text
    return r


def act_ack_alert(ctx, registry, classes, spool, rules, host, reason):
    _ingest(ctx, registry, classes, spool, rules)
    lst = _cw(ctx, ["alerts", "--store", _store(ctx), "--host", host])["result"]
    aid = lst.split()[0] if lst.split() else "1"
    a = _cw(ctx, ["ack", aid, "--reason", reason, "--store", _store(ctx)])
    h = _cw(ctx, ["alerts", "--store", _store(ctx), "--host", host, "--history"])
    h["result"] = a["result"] + "\n" + h["result"]
    return h


def act_sources(ctx, registry, classes, spools, host):
    for sp in spools:
        _ingest(ctx, registry, classes, sp)
    return _cw(ctx, ["sources", host, "--store", _store(ctx)])


def act_evidence(ctx, registry, classes, spools, host, windows=None, class_changes=None, **kw):
    for sp in spools:
        _ingest(ctx, registry, classes, sp, class_changes=class_changes)
    a = ["evidence", "host=%s" % host, "from=%s" % kw["from"], "to=%s" % kw["to"], "--store", _store(ctx)]
    if windows:
        a += ["--windows", windows]
    return _cw(ctx, a)


def _load_registry(ctx):
    p = os.path.join(ctx.out, "hosts_load.csv")
    with open(p, "w") as f:
        f.write("host,class,team,log\n" + "".join("h%03d,gateway,fpga,chrony\n" % k for k in range(1, 201)))
    return p


def act_load_ingest(ctx, classes, spool):
    return _ingest(ctx, [_load_registry(ctx)], classes, spool)


def act_load_query(ctx, classes, spool, host, minute=None):
    _ingest(ctx, [_load_registry(ctx)], classes, spool)
    a = ["evidence", "host=%s" % host, "from=2025-03-06T08:00:00Z", "to=2025-03-06T10:00:00Z", "--store", _store(ctx)]
    if minute:
        a = ["evidence", "host=%s" % host, "from=2025-03-06T%s:00Z" % minute, "to=2025-03-06T%s:59Z" % minute,
             "--store", _store(ctx), "--per-minute"]
    return _cw(ctx, a)   # this run's own elapsed


def act_store_size(ctx, classes, spool):
    r = _ingest(ctx, [_load_registry(ctx)], classes, spool)
    total = 0
    for root, _, fs in os.walk(ctx.out):
        for f in fs:
            if f != "hosts_load.csv":
                total += os.path.getsize(os.path.join(root, f))
    r["result"] = str(total)
    return r


def act_verify(ctx, registry, classes, spool):
    _ingest(ctx, registry, classes, spool)
    return _cw(ctx, ["verify", "--store", _store(ctx)])


def act_tamper_verify(ctx, registry, classes, spool, host, value):
    _ingest(ctx, registry, classes, spool)
    out = os.path.join(ctx.out, "export_%s.jsonl" % host)
    _cw(ctx, ["export", host, "--store", _store(ctx), "--out", out])
    if os.path.exists(out):
        t = ctx.read(out)
        with open(out, "w") as f:
            f.write(t.replace(value, "98.7", 1))
    return _cw(ctx, ["verify", "--export", out])


def act_run_tests(ctx):
    return _r(ctx.run(["go", "test", "-mod=vendor", "./..."], timeout=900))
