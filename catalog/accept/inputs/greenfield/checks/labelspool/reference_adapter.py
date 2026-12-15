# Reference CLI adapter for labelspool, hand-written 2026-12-14 against the idea file's "Test surface"
# (`labelspool render|run|held|uncertain|trace|simulate|serve|submit|drain|reprint|audit`). No build exists yet: a
# worked example for the check_adapter LLM; every flag is a GUESS. The kill hook is the environment variable Rosa
# asks for in s3 (LABELSPOOL_KILL_AT_STEP). Fake printers and the line client come from the spec's inputs
# (ctx.inputs["fake"], ctx.inputs["client"]); the adapter only starts them and reads what they recorded.
import csv, io, os, shlex, shutil

BUILD = "go build -mod=vendor -o bin/labelspool ./cmd/labelspool"
BIN = "bin/labelspool"
q = shlex.quote
BASE = 39100
CTRL = "127.0.0.1:39300"


def _cli(ctx, args, **kw):
    return ctx.run([BIN] + args, **kw)


def _dir(ctx, name):
    d = os.path.join(ctx.out, name)
    shutil.rmtree(d, ignore_errors=True)
    return d


def _with_printers(ctx, printers, down, body, timeout=1800):
    """shell: start the fake printers, wait until ready, run body (which may use $LOCAL), stop them."""
    rec = _dir(ctx, "rec")
    fake = f"python3 {q(ctx.inputs['fake'])} {q(printers)} {q(down or '-')} {q(rec)} {BASE}"
    script = (f"{fake} & F=$!; for i in $(seq 100); do [ -f {q(rec)}/ready ] && break; sleep 0.1; done; "
              f"LOCAL={q(rec)}/printers_local.csv; {body}; R=$?; sleep 1; kill $F; wait $F 2>/dev/null; exit $R")
    return ctx.run(script, timeout=timeout), rec


def _labels(rec):
    """received labels per printer: (printer, position, text)."""
    out = []
    for name in sorted(os.listdir(rec)):
        if not name.endswith(".zpl"):
            continue
        text = open(os.path.join(rec, name), encoding="utf-8", errors="replace").read()
        for i, lab in enumerate(text.split("^XZ")[:-1], 1):
            out.append((name[:-4], i, lab))
    return out


def _field(lab, k):
    parts = lab.split("^FD")
    return parts[k].split("^FS")[0] if len(parts) > k else ""


def _spec_id(lab):
    return _field(lab, 3)


def _order_id(lab):
    f = _field(lab, 2)
    return f.rsplit(" O", 1)[-1] if " O" in f else ""


def _tube(lab):
    f = _field(lab, 4)
    return f.split("  ", 1)[1].split()[0] if "  " in f else ""


def _csv(rows):
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows(rows)
    return b.getvalue()


def _run_args(orders, journal, rules=None):
    a = f"{BIN} run --orders {q(orders)} --printers \"$LOCAL\" --journal {q(journal)}"
    return a + (f" --rules {q(rules)}" if rules else "")


def smoke(ctx):
    return ctx.run([BIN, "--help"])


def act_render(ctx, orders):
    return _cli(ctx, ["render", "--orders", orders])


def act_batch_streams(ctx, orders, printers, down, rules):
    j = _dir(ctx, "journal")
    r, rec = _with_printers(ctx, printers, down, _run_args(orders, j, rules))
    r["result"] = _csv([("printer", "position", "specimen_id", "order_id", "copy")] + [
        (p, i, _spec_id(l), _order_id(l), "yes" if "COPIA SALA" in l else "no") for p, i, l in _labels(rec)])
    return r


def act_printer_bytes(ctx, orders, printers, printer):
    j = _dir(ctx, "journal")
    r, rec = _with_printers(ctx, printers, None, _run_args(orders, j))
    p = os.path.join(rec, printer + ".zpl")
    r["result"] = open(p, encoding="utf-8", errors="replace").read() if os.path.exists(p) else ""
    return r


def act_held(ctx, orders, printers, down):
    j = _dir(ctx, "journal")
    r, _ = _with_printers(ctx, printers, down, _run_args(orders, j) + f"; {BIN} held --journal {q(j)} --csv")
    return r


def _crash(ctx, orders, printers, kill_at):
    j = _dir(ctx, "journal")
    body = (f"LABELSPOOL_KILL_AT_STEP={int(kill_at)} {_run_args(orders, j)}; {_run_args(orders, j)} && "
            f"{BIN} uncertain --journal {q(j)} > {q(ctx.out)}/uncertain.txt")
    r, rec = _with_printers(ctx, printers, None, body)
    return r, rec


def act_crash_received(ctx, orders, printers, kill_at):
    r, rec = _crash(ctx, orders, printers, kill_at)
    ids = sorted({_spec_id(l) for _, _, l in _labels(rec)})
    r["result"] = _csv([("specimen_id",)] + [(i,) for i in ids])
    return r


def act_crash_unflagged(ctx, orders, printers, kill_at):
    r, rec = _crash(ctx, orders, printers, kill_at)
    seen = {}
    for _, _, l in _labels(rec):
        seen[_spec_id(l)] = seen.get(_spec_id(l), 0) + 1
    up = os.path.join(ctx.out, "uncertain.txt")
    flagged = set(open(up, encoding="utf-8").read().split()) if os.path.exists(up) else set()
    bad = sorted(k for k, n in seen.items() if n > 1 and k not in flagged)
    r["result"] = "\n".join(bad) if bad else "none"
    return r


def act_simulate(ctx, orders, printers, seed):
    return _cli(ctx, ["simulate", "--orders", orders, "--printers", printers, "--seed", str(seed), "--parts-csv"])


def act_simulate_windows(ctx, orders, printers, seed):
    return _cli(ctx, ["simulate", "--orders", orders, "--printers", printers, "--seed", str(seed), "--windows-csv"])


def act_live_parts(ctx, order_files, printers):
    j = _dir(ctx, "journal")
    subs = " ".join(f"{BIN} submit --to {CTRL} --orders {q(f)} & P=\"$P $!\";" for f in order_files)
    body = (f"{BIN} serve --printers \"$LOCAL\" --journal {q(j)} --listen {CTRL} & S=$!; sleep 1; P=''; "
            f"{subs} for p in $P; do wait $p; done; {BIN} drain --to {CTRL}; kill -INT $S; wait $S")
    r, rec = _with_printers(ctx, printers, None, body)
    parts = {}
    for p, i, l in _labels(rec):
        key = _order_id(l)
        parts.setdefault(key, []).append((p, i, _tube(l), "MICRO" if p.startswith("MIC") else "TOMA" if p.startswith("TOM") else p))
    rows = []
    for oid, ls in parts.items():
        by_pool = {}
        for x in ls:
            by_pool.setdefault(x[3], []).append(x)
        for pool, xs in by_pool.items():
            prs = {x[0] for x in xs}
            pos = sorted(x[1] for x in xs)
            contiguous = len(prs) == 1 and pos == list(range(pos[0], pos[0] + len(pos)))
            rows.append((oid, pool, "|".join(x[2] for x in sorted(xs, key=lambda x: (x[0], x[1]))), len(prs),
                         "yes" if contiguous else "no"))
    r["result"] = _csv([("order_id", "pool", "tubes", "printers", "contiguous")] + sorted(rows))
    return r


def _session(ctx, orders, printers, sessions):
    j = _dir(ctx, "journal")
    host, port = CTRL.split(":")
    plays = "; ".join(f"python3 {q(ctx.inputs['client'])} {host} {port} {q(s)} > {q(ctx.out)}/replies{k}.txt"
                      for k, s in enumerate(sessions))
    body = (_run_args(orders, j) + f"; {BIN} serve --printers \"$LOCAL\" --journal {q(j)} --listen {CTRL} & S=$!; "
            f"{plays}; kill -INT $S; wait $S")
    r, _ = _with_printers(ctx, printers, None, body)
    last = os.path.join(ctx.out, f"replies{len(sessions) - 1}.txt")
    r["result"] = open(last, encoding="utf-8").read() if os.path.exists(last) else ""
    return r


def act_v1_session(ctx, orders, printers, session):
    return _session(ctx, orders, printers, [session])


def act_v2_session(ctx, orders, printers, v1_session, v2_session):
    return _session(ctx, orders, printers, [v1_session, v2_session])


def act_trace(ctx, orders, printers, down, specimens):
    j = _dir(ctx, "journal")
    traces = "; ".join(f"{BIN} trace --journal {q(j)} --csv {q(s)}" for s in specimens)
    r, _ = _with_printers(ctx, printers, down, _run_args(orders, j) + "; " + traces)
    lines = [l for l in r.get("out", "").splitlines() if l.strip()]
    head = "specimen_id,order_id,label_rule,route_rule,attempts,uncertain"
    r["result"] = "\n".join([head] + [l for l in lines if not l.startswith("specimen_id")]) + "\n"
    return r


def _reprint_body(ctx, orders, requests, supervisors, j):
    rows = list(csv.DictReader(open(requests, encoding="utf-8")))
    cmds = []
    for x in rows:
        c = (f"{BIN} reprint --journal {q(j)} --printers \"$LOCAL\" --supervisors {q(supervisors)} --at {q(x['at'])} "
             f"--user {q(x['user'])} --reason {q(x['reason'])}")
        if x["supervisor"]:
            c += f" --supervisor {q(x['supervisor'])}"
        cmds.append(c + f" {q(x['specimen_id'])}")
    return (_run_args(orders, j) + f"; mkdir -p {q(ctx.out)}/batch; cp {q(ctx.out)}/rec/*.zpl {q(ctx.out)}/batch/ 2>/dev/null; "
            + "; ".join(cmds) + f"; {BIN} audit --journal {q(j)} --csv")


def act_reprints(ctx, orders, printers, requests, supervisors):
    j = _dir(ctx, "journal")
    r, _ = _with_printers(ctx, printers, None, _reprint_body(ctx, orders, requests, supervisors, j))
    lines = [l for l in r.get("out", "").splitlines() if l.strip()]
    r["result"] = "\n".join(lines) + "\n"
    return r


def act_reprint_streams(ctx, orders, printers, requests, supervisors):
    j = _dir(ctx, "journal")
    r, rec = _with_printers(ctx, printers, None, _reprint_body(ctx, orders, requests, supervisors, j))
    rows = [("printer", "position", "specimen_id", "n")]
    for p, i, l in _labels(rec):
        if "REIMPRESION " in l:
            rows.append((p, None, _spec_id(l), l.split("REIMPRESION ", 1)[1].split("^FS")[0]))
    out, pos = [rows[0]], {}
    for p, _, s, n in rows[1:]:
        pos[p] = pos.get(p, 0) + 1
        out.append((p, pos[p], s, n))
    r["result"] = _csv(out)
    return r


def act_help_text(ctx):
    r = _cli(ctx, ["--help"])
    text = r.get("out", "") + r.get("err", "")
    for sub in ("render", "run", "held", "uncertain", "trace", "simulate", "serve", "submit", "drain", "reprint", "audit"):
        s = _cli(ctx, [sub, "--help"])
        text += "\n" + s.get("out", "") + s.get("err", "")
    r["result"] = text
    return r


def act_run_tests(ctx):
    return ctx.run(["go", "test", "-mod=vendor", "./..."], timeout=1800)
