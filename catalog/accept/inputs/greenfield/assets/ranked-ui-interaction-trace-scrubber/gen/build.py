#!/usr/bin/env python3
"""framescrub asset generator (stdlib only, seeded, deterministic).

Writes Jonas's `captures/` folder into samples/, check-only traces into check_inputs/ and the answers into truth/.
Run from the assets folder:   python3 -I gen/build.py          (committed set, ~10 s)
                              python3 -I gen/build.py --big    (also the ~200 MB multi-window capture, gitignored)

The traces are Chrome Trace Event Format JSON as TandVy's TRACE_SCOPE recorder writes them: an object with
`otherData` first, then `traceEvents`, one event per line, per-thread buffers flushed in end-time order (so the file is
NOT in timestamp order), ts/dur in microseconds. The a11y logs are JSONL from the app's QAccessible update handler
(Windows) or an AT-SPI listener (Linux/Orca), stamped in QElapsedTimer milliseconds (same clock as
otherData.trace_t0_ms).

Every number in truth/ is computed by the reference implementations below (`slices`, `interactions`, `frames`,
`stage_times`, `attach_latest`, `attach_by_results`, `reduce_trace`, `windows_summary`) from the files as written,
using the rules Jonas states in the idea file.
"""
import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "samples", "captures")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
TRUTH = {}

US = 1_000                 # ns per microsecond
MS = 1_000_000             # ns per millisecond
FRAME = 16_666_667         # 60 Hz FrameClock tick, ns
SLOW_MS = 50.0
BIG_MINUTES = 90             # Jonas's "slow interaction" threshold (input to settled present)
STAGES = ["input", "model", "layout", "paint", "present"]
REDACT_KEYS = {"text", "query", "patient_name", "dob", "value", "message"}


def fmt_t(ns):
    """ns -> the recorder's microsecond number (int when whole, else up to 3 decimals)."""
    return ns // 1000 if ns % 1000 == 0 else ns / 1000


def wfile(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def r3(x):
    return None if x is None else round(x + 0.0, 3)


# ===================================================================== trace writer (TandVy TraceScope recorder)
class Trace:
    def __init__(self, pid, pname, threads):
        self.pid, self.pname, self.threads = pid, pname, threads      # threads: [(tid, name)]
        self.ev = []                                                  # (tid, wkey, n, dict)
        self.n = 0

    def _add(self, tid, wkey, d, args):
        d["pid"] = self.pid
        d["tid"] = tid
        if args is not None:
            d["args"] = args
        self.ev.append((tid, wkey, self.n, d))
        self.n += 1
        return d

    def X(self, tid, name, cat, t, dur, args=None):
        self._add(tid, t + dur, {"name": name, "cat": cat, "ph": "X", "ts": fmt_t(t), "dur": fmt_t(dur)}, args)
        return t + dur

    def B(self, tid, name, cat, t, args=None):
        self._add(tid, t, {"name": name, "cat": cat, "ph": "B", "ts": fmt_t(t)}, args)

    def E(self, tid, name, cat, t, args=None):
        self._add(tid, t, {"name": name, "cat": cat, "ph": "E", "ts": fmt_t(t)}, args)

    def I(self, tid, name, cat, t, args=None):
        self._add(tid, t, {"name": name, "cat": cat, "ph": "i", "s": "t", "ts": fmt_t(t)}, args)

    def C(self, tid, name, t, args):
        self._add(tid, t, {"name": name, "cat": "memory", "ph": "C", "ts": fmt_t(t)}, args)

    def A(self, tid, ph, name, cat, ident, t, args=None):
        self._add(tid, t, {"name": name, "cat": cat, "ph": ph, "id": ident, "ts": fmt_t(t)}, args)

    def meta(self):
        out = [{"name": "process_name", "ph": "M", "pid": self.pid, "tid": self.threads[0][0],
                "args": {"name": self.pname}}]
        for i, (tid, nm) in enumerate(self.threads):
            out.append({"name": "thread_name", "ph": "M", "pid": self.pid, "tid": tid, "args": {"name": nm}})
            out.append({"name": "thread_sort_index", "ph": "M", "pid": self.pid, "tid": tid,
                        "args": {"sort_index": i}})
        return out

    def body(self, t_from=None, t_to=None):
        """Events in recorder flush order: thread by thread, each in end-time (write) order."""
        order = {tid: i for i, (tid, _) in enumerate(self.threads)}
        sel = [e for e in self.ev if (t_from is None or t_from <= e[1] < t_to)]
        sel.sort(key=lambda e: (order[e[0]], e[1], e[2]))
        return [e[3] for e in sel]


def dump_line(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))


def trace_text(other, traces, chunk_ns=None, t_end=None):
    lines = []
    for tr in traces:
        lines += [dump_line(m) for m in tr.meta()]
    if chunk_ns is None:
        for tr in traces:
            lines += [dump_line(e) for e in tr.body()]
    else:      # multi-process capture: the collector appends each process's buffer every chunk_ns
        t = 0
        while t < t_end:
            for tr in traces:
                lines += [dump_line(e) for e in tr.body(t, t + chunk_ns)]
            t += chunk_ns
    head = '{"otherData":' + json.dumps(other, ensure_ascii=False, separators=(",", ":")) + \
           ',"displayTimeUnit":"ms","traceEvents":[\n'
    return head + ",\n".join(lines) + "\n]}\n"


def load_text(text):
    return json.loads(text)["traceEvents"]


# ===================================================================== TandVy behaviour model
def jit(rng, base, spread):
    return base + rng.randint(-spread, spread)


class App:
    """Simulates TandVy's GUI thread, search worker and frame clock writing TRACE_SCOPE events."""

    def __init__(self, tr, rng, gui, worker, clock, extra=None):
        self.tr, self.rng = tr, rng
        self.G, self.W, self.CL = gui, worker, clock
        self.extra = extra or {}
        self.g = 0          # GUI thread free from
        self.w = 0          # worker free from
        self.card_paint = (310 * US, 45 * US)
        self.list_paint_extra = 0
        self.filter_spread = 3 * MS
        self.filter_extra = 0

    def vsyncs(self, t0, t1, frame0):
        t, k = t0, 0
        while t < t1:
            self.tr.I(self.CL, "VSync", "frame", t, {"frame": frame0 + k})
            t += FRAME
            k += 1

    def tree(self, tid, name, cat, t, self_ns, kids, args=None):
        """Parent slice with children laid out after a short lead; returns end."""
        lead = min(self_ns // 3, 25 * US)
        c = t + lead
        for kn, kc, kd, ka in kids:
            self.tr.X(tid, kn, kc, c, kd, ka)
            c += kd + 4 * US
        dur = self_ns + sum(k[2] for k in kids) + 4 * US * len(kids)
        return self.tr.X(tid, name, cat, t, dur, args)

    def update_cycle(self, t, paints, widget):
        """notify(UpdateRequest) -> QWidgetRepaintManager::sync -> paint events; then QBackingStore::flush."""
        rng, tr, G = self.rng, self.tr, self.G
        s0 = t + 12 * US
        c = s0 + 9 * US
        for name, self_ns, kids in paints:
            c = self.tree(G, name, "paint", c, self_ns, kids) + 6 * US
        sync_end = c + 8 * US
        tr.X(G, "QWidgetRepaintManager::sync", "paint", s0, sync_end - s0, {"widget": widget})
        f0 = sync_end + 15 * US
        fd = jit(rng, 640 * US, 120 * US)
        tr.X(G, "QBackingStore::flush", "present", f0, fd)
        end = f0 + fd + 11 * US
        tr.X(G, "QApplication::notify", "qt", t, end - t, {"event": "UpdateRequest"})
        return end, f0

    def list_paints(self, rows, detail=False):
        rng = self.rng
        if detail:
            kids = [("PatientDetailCard::paint", "paint", jit(rng, 2600 * US, 200 * US), None)]
        else:
            b, s = self.card_paint
            kids = [("PatientCardDelegate::paint", "paint", jit(rng, b, s), None) for _ in range(min(rows, 9))]
        return [("PatientListView::paintEvent", jit(rng, 180 * US, 40 * US) + self.list_paint_extra, kids)]

    def key(self, t_in, seq, key, text, query, rows, layout_self=None, detail=False, sort_keys=None,
            itype="KeyPress"):
        rng, tr, G, W = self.rng, self.tr, self.G, self.W
        t0 = max(t_in, self.g)
        tr.I(G, "InputEvent", "input", t0, {"type": itype, "key": key, "text": text, "seq": seq})
        dk = jit(rng, 210 * US, 40 * US)
        t = t0 + 31 * US
        tr.X(G, "QApplication::notify", "qt", t, dk, {"event": itype})
        tr.X(G, "PatientSearchField::keyPressEvent", "input", t + 8 * US, dk - 16 * US, {"key": key, "text": text})
        tr.X(G, "QLineEdit::keyPressEvent", "input", t + 15 * US, dk - 41 * US)
        kend = t + dk
        tr.I(G, "UpdateRequest", "paint", kend + 5 * US, {"widget": "PatientSearchField"})
        gA, _ = self.update_cycle(kend + 40 * US, [("PatientSearchField::paintEvent", jit(rng, 330 * US, 60 * US), [])],
                                  "PatientSearchField")
        # search runs on the worker (QtConcurrent), TRACE_BEGIN/TRACE_END around the run
        fs = max(kend + 60 * US, self.w)
        fd = jit(rng, 11 * MS, self.filter_spread) + self.filter_extra
        tr.B(W, "PatientSearchModel::filter", "model", fs, {"query": query, "trigger_seq": seq})
        fe = fs + fd
        tr.E(W, "PatientSearchModel::filter", "model", fe, {"rows": rows})
        self.w = fe + 20 * US
        # results land on the GUI thread (queued MetaCall)
        tm = max(gA, fe + 48 * US) + 3 * US
        sd = jit(rng, 620 * US, 150 * US)
        kids = []
        if sort_keys:
            kids.append(("PatientListModel::refreshSortKeys", "model", sort_keys, {"rows": rows}))
        se_inner = self.tree(G, "PatientListModel::setResults", "model", tm + 9 * US, sd, kids, {"rows": rows})
        se = se_inner + 7 * US
        tr.X(G, "QApplication::notify", "qt", tm, se - tm, {"event": "MetaCall"})
        tr.I(G, "LayoutRequest", "layout", se + 5 * US, {"widget": "PatientListView"})
        tr.I(G, "UpdateRequest", "paint", se + 10 * US, {"widget": "PatientListView"})
        # layout pass
        tl = se + 41 * US
        if detail:
            sk = [("PatientDetailCard::sizeHint", "layout", jit(rng, 2900 * US, 200 * US), None)]
        else:
            sk = [("PatientCardDelegate::sizeHint", "layout", jit(rng, 85 * US, 20 * US), None)
                  for _ in range(min(rows, 40))]
        ug_self = layout_self if layout_self is not None else jit(rng, 2100 * US, 500 * US)
        a0 = tl + 10 * US
        ug0 = a0 + 14 * US
        ug_end = self.tree(G, "PatientListView::updateGeometries", "layout", ug0, ug_self, sk)
        a_end = ug_end + 22 * US
        tr.X(G, "QLayout::activate", "layout", a0, a_end - a0)
        l_end = a_end + 9 * US
        tr.X(G, "QApplication::notify", "qt", tl, l_end - tl, {"event": "LayoutRequest"})
        end, f0 = self.update_cycle(l_end + 38 * US, self.list_paints(rows, detail), "PatientListView")
        self.g = end
        return {"t0": t0, "kend": kend, "filter_end": fe, "set_end": se, "end": end, "flush0": f0}

    def simple(self, t_in, seq, itype, handler, h_ns, paint, p_ns, widget, args=None, cat="input", kids=None):
        """Generic input: notify(type) -> handler -> one repaint + flush."""
        rng, tr, G = self.rng, self.tr, self.G
        t0 = max(t_in, self.g)
        a = {"type": itype, "seq": seq}
        if args:
            a.update(args)
        tr.I(G, "InputEvent", "input", t0, a)
        t = t0 + 29 * US
        hend = self.tree(G, handler, cat, t + 9 * US, h_ns, kids or [])
        tr.X(G, "QApplication::notify", "qt", t, hend + 8 * US - t, {"event": itype})
        tr.I(G, "UpdateRequest", "paint", hend + 13 * US, {"widget": widget})
        end, _ = self.update_cycle(hend + 47 * US, [(paint, p_ns, [])], widget)
        self.g = end
        return {"t0": t0, "end": end}

    def caret_blink(self, t):
        rng, tr, G = self.rng, self.tr, self.G
        t0 = max(t, self.g)
        tr.X(G, "QApplication::notify", "qt", t0, 61 * US, {"event": "Timer"})
        tr.X(G, "QLineEdit::timerEvent", "input", t0 + 9 * US, 40 * US)
        tr.I(G, "UpdateRequest", "paint", t0 + 66 * US, {"widget": "PatientSearchField"})
        end, _ = self.update_cycle(t0 + 101 * US, [("PatientSearchField::paintEvent", jit(rng, 120 * US, 20 * US), [])],
                                   "PatientSearchField")
        self.g = end
        return end


def a11y_line(t0_ms, t_ns, event, obj, cls, role, **kw):
    d = {"t_ms": round(t0_ms + t_ns / MS, 3), "event": event, "object": obj, "class": cls, "role": role}
    d.update(kw)
    return d


def a11y_text(rows):
    return "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows)


def win_threads(base):
    return [(base, "GUI thread"), (base + 172, "PatientSearchWorker"), (base + 438, "ThumbnailLoader"),
            (base + 606, "FrameClock")]


def other(version="4.12.0", build="r18842", os_="Windows 11 Pro 23H2", t0_ms=0.0, **kw):
    d = {"app": "TandVy", "version": version, "build": build, "qt": "6.8.1", "os": os_,
         "recorder": "TraceScope 2.3", "clock": "QElapsedTimer", "trace_t0_ms": t0_ms}
    d.update(kw)
    return d


# ===================================================================== reference implementations (the rules)
def thread_names(evs):
    return {(e["pid"], e["tid"]): e["args"]["name"] for e in evs if e.get("ph") == "M" and e["name"] == "thread_name"}


def slices(evs):
    """X slices + B/E pairs (E closes the latest open B on the same thread, in ts order); unfinished B: dur None."""
    out = []
    per = {}
    for i, e in enumerate(evs):
        ph = e.get("ph")
        if ph == "X":
            out.append({"pid": e["pid"], "tid": e["tid"], "name": e["name"], "cat": e.get("cat", ""),
                        "ts": e["ts"], "dur": e["dur"], "args": e.get("args", {}), "i": i, "ph": "X"})
        elif ph in ("B", "E"):
            per.setdefault((e["pid"], e["tid"]), []).append((e["ts"], i, e))
    for key, lst in per.items():
        lst.sort(key=lambda x: (x[0], x[1]))
        stack = []
        for ts, i, e in lst:
            if e["ph"] == "B":
                stack.append((ts, i, e))
            elif stack:
                bts, bi, be = stack.pop()
                a = dict(be.get("args", {}))
                a.update(e.get("args", {}))
                out.append({"pid": key[0], "tid": key[1], "name": be["name"], "cat": be.get("cat", ""),
                            "ts": bts, "dur": ts - bts, "args": a, "i": bi, "ph": "BE", "e_i": i})
        for bts, bi, be in stack:
            out.append({"pid": key[0], "tid": key[1], "name": be["name"], "cat": be.get("cat", ""), "ts": bts,
                        "dur": None, "args": be.get("args", {}), "i": bi, "ph": "B"})
    return out


def nest(sl):
    """Sets parent index and self time per slice (same thread containment)."""
    by = {}
    for k, s in enumerate(sl):
        by.setdefault((s["pid"], s["tid"]), []).append(k)
    INF = float("inf")
    for key, ks in by.items():
        ks.sort(key=lambda k: (sl[k]["ts"], -(sl[k]["dur"] if sl[k]["dur"] is not None else INF)))
        stack = []
        for k in ks:
            s = sl[k]
            end = s["ts"] + s["dur"] if s["dur"] is not None else INF
            while stack and (sl[stack[-1]]["ts"] + (sl[stack[-1]]["dur"] if sl[stack[-1]]["dur"] is not None else INF)) < end - 1e-9:
                stack.pop()
            s["parent"] = stack[-1] if stack else None
            stack.append(k)
    for s in sl:
        s["self"] = s["dur"]
    for s in sl:
        if s["parent"] is not None and s["dur"] is not None and sl[s["parent"]]["self"] is not None:
            sl[s["parent"]]["self"] -= s["dur"]
    return sl


def instants(evs, name, pid=None):
    return sorted((e for e in evs if e.get("ph") == "i" and e["name"] == name and (pid is None or e["pid"] == pid)),
                  key=lambda e: e["ts"])


def gui_tid(evs, pid):
    for (p, t), n in thread_names(evs).items():
        if p == pid and n == "GUI thread":
            return t


def interactions(evs, sl, pid):
    """Input to settled present: from the InputEvent to the end of the last QBackingStore::flush that starts before
    the next InputEvent. Critical span: largest self time on the GUI thread inside that window."""
    import bisect
    G = gui_tid(evs, pid)
    ins = instants(evs, "InputEvent", pid)
    fl = sorted((s for s in sl if s["pid"] == pid and s["name"] == "QBackingStore::flush"), key=lambda s: s["ts"])
    fts = [s["ts"] for s in fl]
    gs = sorted((s for s in sl if s["pid"] == pid and s["tid"] == G and s["dur"] is not None), key=lambda s: s["ts"])
    gts = [s["ts"] for s in gs]
    out = []
    for k, e in enumerate(ins):
        lo = e["ts"]
        hi = ins[k + 1]["ts"] if k + 1 < len(ins) else float("inf")
        i0, i1 = bisect.bisect_left(fts, lo), bisect.bisect_left(fts, hi)
        if i1 <= i0:
            out.append({"seq": e["args"].get("seq"), "ts": lo, "args": e["args"], "end": None, "latency_ms": None})
            continue
        end = fl[i1 - 1]["ts"] + fl[i1 - 1]["dur"]
        j0, j1 = bisect.bisect_left(gts, lo), bisect.bisect_right(gts, end)
        inside = [s for s in gs[j0:j1] if s["ts"] + s["dur"] <= end + 1e-9]
        crit = max(inside, key=lambda s: (s["self"], -s["ts"])) if inside else None
        out.append({"seq": e["args"].get("seq"), "ts": lo, "args": e["args"], "end": end,
                    "latency_ms": (end - lo) / 1000, "critical": crit["name"] if crit else None,
                    "critical_self_ms": crit["self"] / 1000 if crit else None,
                    "critical_dur_ms": crit["dur"] / 1000 if crit else None})
    return out


def frames(evs, sl, pid):
    """Frame k (1-based from the start of the recording) = [VSync k, VSync k+1). presented: a flush starts in it;
    dropped: an UpdateRequest was already waiting when it began (no flush started between that request and the
    frame start) and no flush started before it ended; else idle."""
    import bisect
    vs = instants(evs, "VSync", pid)
    ups = [e["ts"] for e in instants(evs, "UpdateRequest", pid)]
    fl = sorted(s["ts"] for s in sl if s["pid"] == pid and s["name"] == "QBackingStore::flush")
    out = []
    for k in range(len(vs) - 1):
        a, b = vs[k]["ts"], vs[k + 1]["ts"]
        i = bisect.bisect_left(fl, a)
        if i < len(fl) and fl[i] < b:
            st = "presented"
        else:
            j = bisect.bisect_left(ups, a) - 1           # latest request before the frame began
            last_f = fl[i - 1] if i > 0 else float("-inf")
            st = "dropped" if j >= 0 and last_f < ups[j] else "idle"
        out.append({"frame": k + 1, "clock_frame": vs[k]["args"]["frame"], "start": a, "end": b, "state": st})
    return out


def stage_times(sl, pid, lo, end):
    """Per stage (slice cat) total time of slices starting in [lo, end], on any thread of the process, not counting a
    slice nested inside another slice of the same cat."""
    res = {c: 0.0 for c in STAGES}
    for s in sl:
        if s["pid"] != pid or s["dur"] is None or s["cat"] not in res or not (lo <= s["ts"] <= end):
            continue
        p = s["parent"]
        nested = False
        while p is not None:
            if sl[p]["cat"] == s["cat"]:
                nested = True
                break
            p = sl[p]["parent"]
        if not nested:
            res[s["cat"]] += s["dur"]
    return {c: v / 1000 for c, v in res.items()}


def median(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def key_interactions(evs, sl, pid):
    """Typed keys only (KeyPress with non-empty text), in order."""
    return [x for x in interactions(evs, sl, pid) if x["args"].get("type") == "KeyPress" and x["args"].get("text")]


def compare_builds(ea, eb):
    sa, sb = nest(slices(ea)), nest(slices(eb))
    pa, pb = ea[0]["pid"], eb[0]["pid"]
    ka, kb = key_interactions(ea, sa, pa), key_interactions(eb, sb, pb)
    assert [x["args"]["text"] for x in ka] == [x["args"]["text"] for x in kb]
    sta = [stage_times(sa, pa, x["ts"], x["end"]) for x in ka]
    stb = [stage_times(sb, pb, x["ts"], x["end"]) for x in kb]
    out = {"stages": {}, "pairs": []}
    for c in STAGES:
        ma, mb = median([s[c] for s in sta]), median([s[c] for s in stb])
        d = mb - ma
        out["stages"][c] = {"median_a_ms": r3(ma), "median_b_ms": r3(mb), "delta_ms": r3(d),
                            "moved": abs(d) > 1.0 and abs(d) > 0.10 * ma}
    for n, (x, y) in enumerate(zip(ka, kb)):
        out["pairs"].append({"n": n + 1, "text": x["args"]["text"], "seq_a": x["seq"], "seq_b": y["seq"],
                             "latency_a_ms": r3(x["latency_ms"]), "latency_b_ms": r3(y["latency_ms"]),
                             "delta_ms": r3(y["latency_ms"] - x["latency_ms"])})
    out["latency_median_a_ms"] = r3(median([x["latency_ms"] for x in ka]))
    out["latency_median_b_ms"] = r3(median([x["latency_ms"] for x in kb]))
    return out


def a11y_trace_ms(rows, t0_ms):
    return [(r["t_ms"] - t0_ms) for r in rows]


def attach_latest(evs, rows, t0_ms, window_ms=1000.0):
    """S2 rule: an a11y event belongs to the latest InputEvent at or before it (same clock after subtracting
    trace_t0_ms), if within 1000 ms; before the trace start or later than that: no input."""
    ins = instants(evs, "InputEvent")
    out = []
    for r in rows:
        t = (r["t_ms"] - t0_ms) * 1000   # µs
        cand = [e for e in ins if e["ts"] <= t]
        if t < 0:
            out.append({"t_ms": r["t_ms"], "trace_ms": r3(t / 1000), "seq": None, "why": "before trace"})
        elif not cand or (t - cand[-1]["ts"]) / 1000 > window_ms:
            out.append({"t_ms": r["t_ms"], "trace_ms": r3(t / 1000), "seq": None, "why": "no input within 1 s"})
        else:
            out.append({"t_ms": r["t_ms"], "trace_ms": r3(t / 1000), "seq": cand[-1]["args"]["seq"],
                        "delay_ms": r3((t - cand[-1]["ts"]) / 1000)})
    return out


ANNOUNCE_DELAY_MS = 100.0


def attach_by_results(evs, sl, rows, t0_ms):
    """S6 rule: TandVy announces the result count 100 ms after the results land (PatientListModel::setResults end).
    A 'patients found' announcement belongs to the latest setResults that ended at least 100 ms before it; each typed
    key whose results have no announcement before the next results' +100 ms is 'missing'."""
    pid = evs[0]["pid"]
    sets = sorted((s for s in sl if s["pid"] == pid and s["name"] == "PatientListModel::setResults"), key=lambda s: s["ts"])
    keys = key_interactions(evs, sl, pid)
    # each setResults belongs to the input whose window it starts in
    res = []
    for k, x in enumerate(keys):
        nxt = keys[k + 1]["ts"] if k + 1 < len(keys) else float("inf")
        s = [s for s in sets if x["ts"] <= s["ts"] < nxt]
        res.append((x, s[0]["ts"] + s[0]["dur"]))
    ann = [((r["t_ms"] - t0_ms) * 1000, r) for r in rows if r["event"] == "Announcement" and "found" in r.get("message", "")]
    out = []
    for k, (x, se) in enumerate(res):
        lo = se + ANNOUNCE_DELAY_MS * 1000
        hi = res[k + 1][1] + ANNOUNCE_DELAY_MS * 1000 if k + 1 < len(res) else float("inf")
        got = [(t, r) for t, r in ann if lo <= t < hi]
        if got:
            t, r = got[0]
            out.append({"seq": x["seq"], "text": x["args"]["text"], "message": r["message"],
                        "delay_ms": r3((t - x["ts"]) / 1000)})
        else:
            out.append({"seq": x["seq"], "text": x["args"]["text"], "message": None, "missing": True})
    return out


def reduce_trace(evs, sl, pid, prefix):
    """S8 rule: keep the interaction that contains the longest slice of the component (name prefix); keep every
    event that overlaps [input, settled present] on any thread (B/E pairs and async pairs whole), all metadata."""
    comp = [s for s in sl if s["pid"] == pid and s["name"].startswith(prefix) and s["dur"] is not None]
    worst = max(comp, key=lambda s: s["dur"])
    its = interactions(evs, sl, pid)
    win = [x for x in its if x["end"] is not None and x["ts"] <= worst["ts"] <= x["end"]][0]
    lo, hi = win["ts"], win["end"]
    keep = set()
    for i, e in enumerate(evs):
        if e.get("ph") == "M":
            keep.add(i)
        elif e.get("ph") in ("i", "C") and lo <= e["ts"] <= hi:
            keep.add(i)
    for s in sl:
        end = s["ts"] + s["dur"] if s["dur"] is not None else float("inf")
        if s["ts"] <= hi and end >= lo:
            keep.add(s["i"])
            if s.get("e_i") is not None:
                keep.add(s["e_i"])
    # async b/e pairs (per process, per cat+name+id)
    for a in async_pairs(evs):
        if a["ts"] <= hi and a["ts"] + a["dur"] >= lo:
            keep.add(a["bi"])
            keep.add(a["ei"])
    kept = [evs[i] for i in sorted(keep)]
    return worst, win, kept


def async_pairs(evs, per_process=True):
    """Nestable async b/e pairs: key (pid, cat, name, id) -- or without pid for the naive global reading -- in ts
    order; e closes the latest open b with the same key."""
    order = sorted(((e["ts"], i) for i, e in enumerate(evs) if e.get("ph") in ("b", "e")))
    open_ = {}
    out = []
    unpaired = 0
    for ts, i in order:
        e = evs[i]
        key = ((e["pid"],) if per_process else ()) + (e.get("cat"), e["name"], e["id"])
        if e["ph"] == "b":
            open_.setdefault(key, []).append((ts, i))
        else:
            st = open_.get(key)
            if not st:
                unpaired += 1
                continue
            bts, bi = st.pop()
            out.append({"pid": evs[bi]["pid"], "name": e["name"], "ts": bts, "dur": ts - bts, "bi": bi, "ei": i,
                        "cross": evs[bi]["pid"] != e["pid"]})
    unpaired += sum(len(v) for v in open_.values())
    return out if per_process else (out, unpaired)


# ===================================================================== S1: one keypress
def s1():
    rng = random.Random(4121)
    th = win_threads(11872)
    G, W, TL, CL = (t for t, _ in th)
    tr = Trace(9416, "TandVy", th)
    app = App(tr, rng, G, W, CL)
    app.vsyncs(4_204_311, 118 * MS, 48211)
    tr.B(TL, "ThumbnailCache::warmUp", "io", 2_113_455, {"patients": 214})
    for k in range(4):
        tr.X(TL, "ThumbnailCache::decode", "io", 2_400_000 + k * 9_700_000, 6_120_000 + k * 233_000,
             {"format": "jpeg", "px": "96x96"})
    app.key(21_734_208, 1, "Key_L", "l", "l", 214)
    text = trace_text(other(t0_ms=60211.437), [tr])
    wfile(os.path.join(S, "search_keypress.trace.json"), text)
    evs = load_text(text)
    sl = nest(slices(evs))
    listed = [e for e in evs if e.get("ph") in ("i", "X", "B", "C")]
    fil = [s for s in sl if s["name"] == "PatientSearchModel::filter"][0]
    it = interactions(evs, sl, 9416)[0]
    first_in_file = [e for e in evs if e.get("ph") != "M"][0]
    by_ts = sorted((e for e in evs if e.get("ph") != "M"), key=lambda e: e["ts"])
    TRUTH["s1"] = {
        "file_events": len([e for e in evs if e.get("ph") != "M"]),
        "metadata_events": len([e for e in evs if e.get("ph") == "M"]),
        "listed_events": len(listed),
        "be_pairs": len([s for s in sl if s["ph"] == "BE"]),
        "unfinished": [s["name"] for s in sl if s["ph"] == "B"],
        "filter_ms": r3(fil["dur"] / 1000), "filter_ts_ms": r3(fil["ts"] / 1000),
        "input_ts_ms": r3(it["ts"] / 1000), "latency_ms": r3(it["latency_ms"]),
        "flushes": len([s for s in sl if s["name"] == "QBackingStore::flush"]),
        "first_in_file": first_in_file["name"], "first_by_ts": by_ts[0]["name"],
        "threads": sorted(set(thread_names(evs).values())),
    }
    assert first_in_file["name"] != by_ts[0]["name"] or first_in_file["ts"] != by_ts[0]["ts"]


# ===================================================================== S2: focus change + typing, a11y log
def s2():
    rng = random.Random(4222)
    th = win_threads(11872)
    G, W, TL, CL = (t for t, _ in th)
    tr = Trace(9416, "TandVy", th)
    app = App(tr, rng, G, W, CL)
    t0_ms = 81234.512
    app.vsyncs(7_090_115, 4_600 * MS, 51544)
    a = [a11y_line(t0_ms, -2_310 * MS, "Focus", "MainWindow", "QMainWindow", "Window", name="TandVy - Patients")]
    # Tab into the search field
    tab = app.simple(250_118_402, 1, "KeyPress", "QWidget::focusNextPrevChild", 96 * US, "PatientSearchField::paintEvent",
                     290 * US, "PatientSearchField", {"key": "Key_Tab", "text": ""})
    a.append(a11y_line(t0_ms, tab["t0"] + 4_112_000, "Focus", "PatientSearchField", "QLineEdit", "EditableText",
                       name="Search patients"))
    a.append(a11y_line(t0_ms, tab["t0"] + 38_604_000, "Announcement", "PatientSearchField", "QLineEdit",
                       "EditableText", message="Type a name or patient number", politeness="polite"))
    a.append(a11y_line(t0_ms, tab["t0"] + 61_227_000, "Announcement", "PatientListView", "QListView", "List",
                       message="37 patients in today's list", politeness="polite"))
    q = ""
    for seq, (t_in, ch, rows) in enumerate([(1_100_406_220, "l", 12), (1_421_930_514, "i", 4),
                                            (1_760_212_877, "n", 2)], start=2):
        q += ch
        r = app.key(t_in, seq, "Key_" + ch.upper(), ch, q, rows)
        a.append(a11y_line(t0_ms, r["kend"] + 1_084_000, "ValueChanged", "PatientSearchField", "QLineEdit",
                           "EditableText", value=q))
        msg = "%d patient%s found" % (rows, "" if rows == 1 else "s")
        a.append(a11y_line(t0_ms, r["set_end"] + 100 * MS + rng.randint(200, 1400) * US, "Announcement",
                           "PatientListView", "QListView", "List", message=msg, politeness="polite"))
    a.append(a11y_line(t0_ms, 4_203_551_000, "Announcement", "NoteEditor", "QTextEdit", "EditableText",
                       message="Draft note saved", politeness="polite"))
    text = trace_text(other(t0_ms=t0_ms, a11y="NVDA 2025.3"), [tr])
    wfile(os.path.join(S, "focus_and_type.trace.json"), text)
    wfile(os.path.join(S, "focus_and_type.a11y.jsonl"), a11y_text(a))
    evs = load_text(text)
    att = attach_latest(evs, a, t0_ms)
    TRUTH["s2"] = {"t0_ms": t0_ms, "events": [dict(x, event=r["event"], text=r.get("message") or r.get("name") or r.get("value"))
                                              for x, r in zip(att, a)]}
    TRUTH["s2"]["by_name"] = {}
    for x, r in zip(att, a):
        if r["event"] == "Announcement":
            TRUTH["s2"]["by_name"][r["message"].split()[0] if r["message"][0].isdigit() else r["message"].split()[0].lower()] = x
    # by_name keys: 'type', '37', '12', '4', '2', 'draft'


# ===================================================================== S3: dropped update (frame scrubber)
def s3():
    rng = random.Random(4323)
    th = win_threads(11872)
    G, W, TL, CL = (t for t, _ in th)
    tr = Trace(9416, "TandVy", th)
    app = App(tr, rng, G, W, CL)
    v1 = 3_018_224
    app.vsyncs(v1, v1 + 6 * FRAME + 1, 91237)          # 7 ticks -> frames 1..6
    app.filter_extra = 0
    r = app.key(v1 + 1_204_117, 1, "Key_B", "b", "b", 188, layout_self=19_400 * US)
    for k in range(2):
        tr.X(TL, "ThumbnailCache::decode", "io", v1 + 3 * FRAME + 2_100_000 + k * 6_900_000, 5_310_000 + k * 120_000,
             {"format": "jpeg", "px": "96x96"})
    app.caret_blink(v1 + 4 * FRAME + 4_020_000)
    text = trace_text(other(t0_ms=133780.004), [tr])
    path = os.path.join(S, "search_b_60hz.trace.json")
    wfile(path, text)
    evs = load_text(text)
    sl = nest(slices(evs))
    fr = frames(evs, sl, 9416)
    states = [f["state"] for f in fr]
    assert states == ["presented", "dropped", "presented", "idle", "presented", "idle"], states
    per = {}
    for f in fr:
        ins = [s for s in sl if f["start"] <= s["ts"] < f["end"]]
        per["f%d" % f["frame"]] = {"state": f["state"], "slices": len(ins),
                                    "names": sorted(set(s["name"] for s in ins)),
                                    "start_ms": r3(f["start"] / 1000), "clock_frame": f["clock_frame"]}
    TRUTH["s3"] = {"frames": per, "counts": {s: states.count(s) for s in ("presented", "dropped", "idle")}}
    assert "PatientListView::updateGeometries" not in per["f3"]["names"]
    assert "QBackingStore::flush" in per["f3"]["names"]


# ===================================================================== S4: one slow layout
LINDQVIST = [("l", 214), ("i", 61), ("n", 23), ("d", 11), ("q", 3), ("v", 1), ("i", 1), ("s", 1), ("t", 1)]


def typing(app, t_start, seq0, word_rows, gaps, slow_at=None, slow_self=None, detail_from=None, sort_at=None,
           sort_ns=None, query_prefix=""):
    t = t_start
    q = query_prefix
    out = []
    for n, (ch, rows) in enumerate(word_rows):
        q += ch
        det = detail_from is not None and n >= detail_from
        ls = slow_self if (slow_at is not None and n == slow_at) else None
        sk = sort_ns if (sort_at is not None and n == sort_at) else None
        out.append(app.key(t, seq0 + n, "Key_" + ch.upper(), ch, q, rows, layout_self=ls, detail=det, sort_keys=sk))
        t += gaps[n]
    return out, t


def s4():
    for name, seed, slow in (("lindqvist_typing", 4424, 88_310 * US), ("patient_list_fast", 4425, None)):
        rng = random.Random(seed)
        th = win_threads(11872)
        G, W, TL, CL = (t for t, _ in th)
        tr = Trace(9416, "TandVy", th)
        app = App(tr, rng, G, W, CL)
        app.vsyncs(2_771_090, 4_300 * MS, 60113)
        gaps = [rng.randint(290, 460) * MS + rng.randint(0, 999_999) for _ in LINDQVIST]
        typing(app, 400 * MS + 117_331, 1, LINDQVIST, gaps, slow_at=5 if slow else None, slow_self=slow,
               detail_from=5)
        text = trace_text(other(t0_ms=210455.871), [tr])
        wfile(os.path.join(S if slow else CI, name + ".trace.json"), text)
        evs = load_text(text)
        sl = nest(slices(evs))
        its = interactions(evs, sl, 9416)
        fr = frames(evs, sl, 9416)
        t = {"interactions": [{"seq": x["seq"], "text": x["args"]["text"], "latency_ms": r3(x["latency_ms"]),
                               "critical": x["critical"], "critical_self_ms": r3(x["critical_self_ms"])} for x in its]}
        slow_its = [x for x in its if x["latency_ms"] > SLOW_MS]
        t["slow_count"] = len(slow_its)
        if slow_its:
            w = slow_its[0]
            t["slow"] = {"seq": w["seq"], "text": w["args"]["text"], "latency_ms": r3(w["latency_ms"]),
                         "critical": w["critical"], "critical_self_ms": r3(w["critical_self_ms"]),
                         "critical_dur_ms": r3(w["critical_dur_ms"]),
                         "dropped_frames": len([f for f in fr if f["state"] == "dropped" and w["ts"] <= f["start"] <= w["end"]])}
            others = [x["latency_ms"] for x in its if x is not w]
            t["others_max_ms"] = r3(max(others))
            t["dropped_outside"] = len([f for f in fr if f["state"] == "dropped" and not (w["ts"] <= f["start"] <= w["end"])])
            assert t["dropped_outside"] == 0 and t["slow_count"] == 1
        else:
            t["max_ms"] = r3(max(x["latency_ms"] for x in its))
        TRUTH["s4_slow" if slow else "s4_fast"] = t


# ===================================================================== S5: two builds
def build_trace(seed, version, build, click_first, paint_extra, filter_extra, t0_ms):
    rng = random.Random(seed)
    th = win_threads(14020)
    G, W, TL, CL = (t for t, _ in th)
    tr = Trace(10288 if version == "4.13.0" else 9416, "TandVy", th)
    app = App(tr, rng, G, W, CL)
    app.list_paint_extra = paint_extra
    app.filter_spread = 900 * US      # same database copy, warm cache: the search time barely varies
    app.filter_extra = filter_extra
    app.vsyncs(5_552_918, 4_700 * MS, 30871)
    seq0 = 1
    t = 350 * MS + rng.randint(0, 9_999_999)
    if click_first:
        app.simple(t, 1, "MouseButtonPress", "PatientSearchField::mousePressEvent", 140 * US,
                   "PatientSearchField::paintEvent", 300 * US, "PatientSearchField",
                   {"button": "LeftButton", "pos": [212, 48]})
        seq0 = 2
        t += 620 * MS
    gaps = [rng.randint(300, 430) * MS + rng.randint(0, 999_999) for _ in LINDQVIST]
    # 4.12 and 4.13 both switch to the detail card at 'v' (fixed in neither build; same cost)
    typing(app, t, seq0, LINDQVIST, gaps, slow_at=5, slow_self=9_800 * US, detail_from=5)
    return trace_text(other(version=version, build=build, t0_ms=t0_ms), [tr])


def s5():
    a = build_trace(4512, "4.12.0", "r18842", False, 0, 0, 98213.660)
    b = build_trace(4513, "4.13.0", "r19307", True, 6_150 * US, 400 * US, 77401.208)
    rr = build_trace(4519, "4.12.0", "r18842", True, 0, 0, 104877.093)
    wfile(os.path.join(S, "builds", "keypress_4.12.0.trace.json"), a)
    wfile(os.path.join(S, "builds", "keypress_4.13.0.trace.json"), b)
    wfile(os.path.join(CI, "keypress_4.12.0_rerun.trace.json"), rr)
    ea, eb, er = load_text(a), load_text(b), load_text(rr)
    c = compare_builds(ea, eb)
    assert c["stages"]["paint"]["moved"] and not any(c["stages"][s]["moved"] for s in STAGES if s != "paint"), c
    c2 = compare_builds(ea, er)
    assert not any(v["moved"] for v in c2["stages"].values()), c2
    # what pairing by seq number (not by typed key) would show
    sa, sb = nest(slices(ea)), nest(slices(eb))
    ia, ib = interactions(ea, sa, ea[0]["pid"]), interactions(eb, sb, eb[0]["pid"])
    byseq = [(x["latency_ms"], y["latency_ms"]) for x, y in zip(ia, ib)]
    c["by_seq_max_delta_ms"] = r3(max(abs(y - x) for x, y in byseq))
    TRUTH["s5"] = c
    TRUTH["s5_rerun"] = c2


# ===================================================================== S6: fast typing under Orca, lost announcements
BERGQVIST = [("b", 188), ("e", 41), ("r", 17), ("g", 9), ("q", 2), ("v", 1), ("i", 1), ("s", 1), ("t", 1)]


def s6():
    rng = random.Random(4626)
    th = [(23817, "GUI thread"), (23825, "PatientSearchWorker"), (23826, "ThumbnailLoader"), (23829, "FrameClock")]
    G, W, TL, CL = (t for t, _ in th)
    tr = Trace(23817, "TandVy", th)
    app = App(tr, rng, G, W, CL)
    t0_ms = 5512047.716
    app.vsyncs(1_934_557, 2_400 * MS, 330712)
    gaps = [118, 104, 97, 131, 109, 99, 124, 102, 0]
    t = 600 * MS + 312_004
    a = [a11y_line(t0_ms, 412_550_000, "Focus", "PatientSearchField", "QLineEdit", "EditableText",
                   name="Search patients")]
    q = ""
    lost = {3, 7}           # 0-based: 'g' (seq 4) and 's' (seq 8)
    for n, (ch, rows) in enumerate(BERGQVIST):
        q += ch
        app.filter_extra = -4 * MS
        r = app.key(t + rng.randint(0, 900_000), n + 1, "Key_" + ch.upper(), ch, q, rows, detail=n >= 5)
        a.append(a11y_line(t0_ms, r["kend"] + rng.randint(2_600, 5_900) * US, "ValueChanged", "PatientSearchField",
                           "QLineEdit", "EditableText", value=q))
        if n not in lost:
            msg = "%d patient%s found" % (rows, "" if rows == 1 else "s")
            a.append(a11y_line(t0_ms, r["set_end"] + 100 * MS + rng.randint(3_100, 7_800) * US, "Announcement",
                               "PatientListView", "QListView", "List", message=msg, politeness="polite"))
        t += gaps[n] * MS
    a.sort(key=lambda r: r["t_ms"])
    text = trace_text(other(t0_ms=t0_ms, os_="Ubuntu 24.04 LTS (GNOME 46, Wayland)", a11y="Orca 46.1 via AT-SPI"), [tr])
    wfile(os.path.join(S, "orca", "fast_typing_orca.trace.json"), text)
    wfile(os.path.join(S, "orca", "fast_typing_orca.a11y.jsonl"), a11y_text(a))
    evs = load_text(text)
    sl = nest(slices(evs))
    good = attach_by_results(evs, sl, a, t0_ms)
    naive = attach_latest(evs, a, t0_ms)
    missing = [x["seq"] for x in good if x.get("missing")]
    assert missing == [4, 8], missing
    ins = {e["args"]["seq"]: e["ts"] for e in instants(evs, "InputEvent")}
    ann_naive = [(x, r) for x, r in zip(naive, a) if r["event"] == "Announcement"]
    late = sum(1 for x in good if not x.get("missing") and x["seq"] + 1 in ins and
               ins[x["seq"]] + x["delay_ms"] * 1000 > ins[x["seq"] + 1])
    naive_seqs = [x["seq"] for x, r in ann_naive]
    naive_missing = sorted(set(range(1, 10)) - set(naive_seqs))
    TRUTH["s6"] = {"per_key": {"k%d" % x["seq"]: x for x in good}, "missing": missing,
                   "attached": len([x for x in good if not x.get("missing")]),
                   "arrived_after_next_key": late, "latest_input_rule_missing": naive_missing}
    # crash file: recording cut off when TandVy crashed (SIGSEGV in a delegate paint)
    rng = random.Random(4627)
    tr2 = Trace(24410, "TandVy", [(24410, "GUI thread"), (24418, "PatientSearchWorker"), (24419, "ThumbnailLoader"),
                                  (24422, "FrameClock")])
    app2 = App(tr2, rng, 24410, 24418, 24422)
    app2.vsyncs(3_100_002, 1_500 * MS, 2207)
    q = ""
    t = 300 * MS
    for n, (ch, rows) in enumerate(BERGQVIST[:6]):
        q += ch
        app2.key(t, n + 1, "Key_" + ch.upper(), ch, q, rows, detail=n >= 5)
        t += 140 * MS
    tr2.B(24419, "ThumbnailCache::warmUp", "io", 12_000_000, {"patients": 188})
    full = trace_text(other(t0_ms=5733120.448, os_="Ubuntu 24.04 LTS (GNOME 46, Wayland)",
                            a11y="Orca 46.1 via AT-SPI"), [tr2])
    lines = full.split("\n")
    # the GUI thread's buffer is flushed first; cut inside an event line about 70 % through the events
    cut_line = int(len(lines) * 0.7)
    cut = "\n".join(lines[:cut_line]) + "\n" + lines[cut_line][: len(lines[cut_line]) // 2]
    wfile(os.path.join(S, "orca", "crash_while_typing.trace.json"), cut)
    # reference reading: every complete event line before the cut
    body = lines[1:cut_line]
    complete = [json.loads(l.rstrip(",")) for l in body]
    TRUTH["s6_crash"] = {"complete_events": len([e for e in complete if e.get("ph") != "M"]),
                         "metadata": len([e for e in complete if e.get("ph") == "M"]),
                         "last_complete_name": complete[-1]["name"]}


# ===================================================================== S7: support recording with patient data
def s7():
    rng = random.Random(4727)
    th = win_threads(8840)
    G, W, TL, CL = (t for t, _ in th)
    tr = Trace(6152, "TandVy", th)
    app = App(tr, rng, G, W, CL)
    app.vsyncs(1_200_044, 6_200 * MS, 77110)
    # double-click in the recent list opens a record (old code path still has a debug instant with the name)
    o = app.simple(310 * MS + 40_118, 1, "MouseButtonDblClick", "RecentPatientsList::mouseDoubleClickEvent", 120 * US,
                   "PatientRecordView::paintEvent", 3_400 * US, "PatientRecordView",
                   {"button": "LeftButton", "pos": [96, 311]},
                   kids=[("PatientRecord::load", "model", 18_250_375,
                          {"patient_id": "P-031877", "record": {"patient_name": "Öberg, Sven-Erik", "dob": "1958-11-03",
                                                                "series": 3}})])
    tr.I(G, "Opened record: Öberg, Sven-Erik", "debug", o["end"] - 5_000_000 + 117)
    t = 1_900 * MS + 220_431
    q = ""
    for n, (ch, rows) in enumerate([("l", 214), ("i", 61), ("n", 23), ("d", 11), ("q", 3)]):
        q += ch
        app.key(t, n + 2, "Key_" + ch.upper(), ch, q, rows)
        t += rng.randint(260, 380) * MS
    e = app.simple(t + 900 * MS, 7, "KeyPress", "PatientListView::keyPressEvent", 95 * US,
                   "PatientRecordView::paintEvent", 3_620 * US, "PatientRecordView", {"key": "Key_Return", "text": "\r"},
                   kids=[("PatientRecord::load", "model", 92_114_375,
                          {"patient_id": "P-004812", "record": {"patient_name": "Lindqvist, Maja", "dob": "1991-06-24",
                                                                "series": 2}}),
                         ("DicomSeries::load", "io", 41_806_250, {"series": "Bitewing L", "images": 4})])
    text = trace_text(other(t0_ms=402113.950, ticket="SUP-2291", site="clinic 14 (Borås)",
                            window_title="TandVy 4.12.0 - Lindqvist, Maja (P-004812)"), [tr])
    wfile(os.path.join(S, "support", "SUP-2291_patient_open.trace.json"), text)
    evs = load_text(text)
    sl = nest(slices(evs))
    loads = [s for s in sl if s["name"] == "PatientRecord::load"]
    TRUTH["s7"] = {"events": len(evs),
                   "names_in_args": ["Lindqvist", "Maja", "lindq", "1991-06-24", "1958-11-03"],
                   "name_in_event_name": "Opened record: Öberg, Sven-Erik",
                   "load_lindqvist": {"ts": loads[1]["ts"], "dur": loads[1]["dur"]},
                   "load_oberg": {"ts": loads[0]["ts"], "dur": loads[0]["dur"]},
                   "dicom_dur": [s for s in sl if s["name"] == "DicomSeries::load"][0]["dur"]}


# ===================================================================== S8: 40-second session with a slow model
def s8():
    rng = random.Random(4828)
    th = win_threads(15512) + [(15512 + 911, "DicomImport")]
    G, W, TL, CL, DI = (t for t, _ in th)
    tr = Trace(12704, "TandVy", th)
    app = App(tr, rng, G, W, CL)
    END = 40_000 * MS
    app.vsyncs(6_002_311, END, 140117)
    for s in range(40):
        tr.C(G, "Memory", s * 1000 * MS + 512_003, {"working_set_mb": round(412.5 + 3.1 * s + rng.random(), 1)})
    tr.B(DI, "DicomImportJob::run", "io", 12_004_118_250, {"files": 1260, "source": "\\\\imgsrv02\\import\\clinic14"})
    tr.E(DI, "DicomImportJob::run", "io", 35_311_902_500, {"imported": 1260})
    t = 800 * MS
    seq = 1
    words = [("andersson", [302, 66, 31, 12, 9, 4, 2, 2, 1]), ("lindqvist", [r for _, r in LINDQVIST]),
             ("haddad", [88, 9, 3, 1, 1, 1]), ("nyström", [140, 52, 14, 6, 3, 2, 2])]
    slow_word = 2           # 'haddad': model has to re-key 2,000+ rows after the import changed the list
    for wi, (word, rows) in enumerate(words):
        # clear the field (Ctrl+A, Backspace) -> one interaction
        app.simple(t, seq, "KeyPress", "QLineEdit::keyPressEvent", 160 * US, "PatientSearchField::paintEvent",
                   300 * US, "PatientSearchField", {"key": "Key_Backspace", "text": ""})
        seq += 1
        t += 700 * MS
        wr = list(zip(word, rows))
        gaps = [rng.randint(250, 420) * MS + rng.randint(0, 999_999) for _ in wr]
        typing(app, t, seq, wr, gaps, detail_from=len(wr) - 1 if rows[-1] == 1 else None,
               sort_at=0 if wi == slow_word else None, sort_ns=148_204_125)
        seq += len(wr)
        t += sum(gaps) + 1_200 * MS
        # look at the calendar, scroll the list, thumbnails load
        app.simple(t, seq, "MouseButtonPress", "AppointmentCalendar::mousePressEvent", 210 * US,
                   "AppointmentCalendar::paintEvent", 2_300 * US, "AppointmentCalendar",
                   {"button": "LeftButton", "pos": [880, 140 + 40 * wi]},
                   kids=[("AppointmentCalendar::refresh", "model", jit(rng, 6 * MS, 1 * MS), {"day": "2026-11-%02d" % (16 + wi)})])
        seq += 1
        t += 1_500 * MS
        for k in range(3):
            st = app.simple(t, seq, "Wheel", "PatientListView::wheelEvent", 140 * US, "PatientListView::paintEvent",
                            2_900 * US, "PatientListView", {"delta": -120},
                            kids=[("PatientListView::scrollContentsBy", "layout", jit(rng, 900 * US, 100 * US), None),
                                  ("PatientListModel::data", "model", jit(rng, 700 * US, 150 * US), {"rows": 9})])
            for j in range(3):
                tr.X(TL, "ThumbnailCache::decode", "io", st["end"] + 2 * MS + j * 7 * MS, jit(rng, 5_800 * US, 400 * US),
                     {"format": "jpeg", "px": "96x96"})
            seq += 1
            t += 380 * MS
        t += 2_400 * MS
    assert t < END, t
    text = trace_text(other(t0_ms=1902377.120), [tr])
    wfile(os.path.join(S, "long", "session_40s.trace.json"), text)
    evs = load_text(text)
    sl = nest(slices(evs))
    worst, win, kept = reduce_trace(evs, sl, 12704, "PatientListModel::")
    names_kept = set(e["name"] for e in kept)
    names_all = set(e["name"] for e in evs)
    its = interactions(evs, sl, 12704)
    TRUTH["s8"] = {"events": len(evs), "kept_events": len(kept),
                   "slow_slice": {"name": worst["name"], "ts": worst["ts"], "dur": worst["dur"]},
                   "window": {"seq": win["seq"], "text": win["args"].get("text"), "input_ts": win["ts"],
                              "end": win["end"], "latency_ms": r3(win["latency_ms"])},
                   "not_kept": sorted(n for n in names_all - names_kept if not n.startswith("Opened")),
                   "kept_names": sorted(names_kept),
                   "interactions": len(its), "slow_interactions": len([x for x in its if x["latency_ms"] > SLOW_MS])}
    assert "DicomImportJob::run" in names_kept and "AppointmentCalendar::refresh" not in names_kept
    assert "ThumbnailCache::decode" not in names_kept


# ===================================================================== S9: three windows (processes) in one capture
KINDS = ("main", "viewer", "editor")


def make_proc(kind, seed, END):
    """One TandVy process of the multi-window capture. Query ids come from a per-process pool of four QSqlQuery
    slots ("0x1".."0x4"), so all three processes use the same ids at the same time."""
    if kind == "main":
        rng = random.Random(seed)
        th = win_threads(7312) + [(7312 + 50, "DbWorker")]
        tr = Trace(7312, "TandVy", th)
        app = App(tr, rng, th[0][0], th[1][0], th[3][0])
        app.vsyncs(2_118_440, END, 701)
        db = th[4][0]
    elif kind == "viewer":
        th = [(7340, "GUI thread"), (7340 + 18, "DicomTileDecoder"), (7340 + 26, "FrameClock"), (7340 + 33, "DbWorker")]
        tr = Trace(7340, "TandVy ImageViewer", th)
        app = App(tr, random.Random(seed + 1), 7340, 7358, 7366)
        app.vsyncs(9_407_115, END, 455)
        db = 7373
    else:
        th = [(7355, "GUI thread"), (7355 + 21, "SpellCheck"), (7355 + 29, "FrameClock"), (7355 + 40, "DbWorker")]
        tr = Trace(7355, "TandVy ReportEditor", th)
        app = App(tr, random.Random(seed + 2), 7355, 7376, 7384)
        app.vsyncs(13_550_871, END, 3012)
        db = 7395
    r = app.rng
    slots = [0, 0, 0, 0]

    def query(t, ms_base, what, spread=None):
        d = jit(r, ms_base * MS, (spread if spread is not None else ms_base // 3) * MS)
        k = min(range(4), key=lambda i: (slots[i] > t, i))
        if slots[k] > t:
            t = slots[k] + 50 * US
        slots[k] = t + d + 10 * US
        ident = "0x%x" % (k + 1)
        tr.A(db, "b", "QSqlQuery::exec", "sql", ident, t, {"what": what})
        tr.A(db, "e", "QSqlQuery::exec", "sql", ident, t + d)
        return t + d

    # background sync of the shared patient cache: every ~5 s, ~300 ms, in every process
    ts_ = 1_000 * MS + r.randint(0, 4_000) * MS
    while ts_ < END - 1_000 * MS:
        query(ts_, 300, "cache sync", 60)
        ts_ += r.randint(4_200, 5_800) * MS
    seq = 1
    t = 500 * MS + r.randint(0, 300) * MS
    while t < END - 3_000 * MS:
        if kind == "main":
            word = r.choice(["andersson", "berg", "haddad", "lind", "nyström", "öberg", "karlsson", "mäkelä"])
            q = ""
            for ch in word:
                q += ch
                rows = max(1, int(300 / (len(q) ** 1.6)))
                x = app.key(t, seq, "Key_" + ch.upper(), ch, q, rows,
                            layout_self=(61 * MS if r.random() < 0.03 else None))
                query(x["kend"] + 90 * US, 9, "patients")
                seq += 1
                t += r.randint(180, 420) * MS
            t += r.randint(800, 4000) * MS
        elif kind == "viewer":
            for _ in range(r.randint(3, 9)):
                x = app.simple(t, seq, "Wheel", "ImageView::wheelEvent", 120 * US, "ImageView::paintEvent",
                               jit(r, 7_200 * US, 1_500 * US), "ImageView", {"delta": r.choice([120, -120])},
                               kids=[("DicomTileCache::lookup", "model", jit(r, 900 * US, 300 * US), None)]
                               + ([("DicomTileCache::decodeMissing", "model", jit(r, 58 * MS, 6 * MS), None)]
                                  if r.random() < 0.04 else []))
                for j in range(r.randint(0, 3)):
                    tr.X(app.W, "DicomTileDecoder::decode", "io", x["end"] + j * 4 * MS, jit(r, 3_500 * US, 900 * US),
                         {"tile": r.randint(0, 63)})
                if r.random() < 0.35:
                    query(x["end"] + 200 * US, 22, "series")
                seq += 1
                t += r.randint(30, 90) * MS
            t += r.randint(1500, 6000) * MS
        else:
            for _ in range(r.randint(10, 30)):
                app.simple(t, seq, "KeyPress", "ReportTextEdit::keyPressEvent", jit(r, 260 * US, 60 * US),
                           "ReportTextEdit::paintEvent", jit(r, 1_900 * US, 400 * US), "ReportTextEdit",
                           {"key": "Key_A", "text": "a"},
                           kids=[("ReportDocument::layout", "layout", jit(r, 3 * MS, 1 * MS), None)])
                seq += 1
                t += r.randint(90, 260) * MS
            query(t, 35, "autosave")
            t += r.randint(2000, 7000) * MS
    for sec in range(0, END // (1000 * MS)):
        tr.C(tr.threads[0][0], "Memory", sec * 1000 * MS + 250_000, {"working_set_mb": round(300 + r.random() * 40, 1)})
    return (tr, app, db, kind)


def window_procs(seed, minutes):
    END = int(minutes * 60_000 * MS)
    return [make_proc(k, seed, END) for k in KINDS], END


def window_one(pe, tr, kind):
    pid = tr.pid
    sl = nest(slices(pe))
    its = interactions(pe, sl, pid)
    lat = [x["latency_ms"] for x in its if x["latency_ms"] is not None]
    ap = [a for a in async_pairs(pe) if a["name"] == "QSqlQuery::exec"]
    fr = frames(pe, sl, pid)
    return {"pid": pid, "name": tr.pname, "interactions": len(its), "slow": len([v for v in lat if v > SLOW_MS]),
            "max_latency_ms": r3(max(lat)), "queries": len(ap), "max_query_ms": r3(max(a["dur"] for a in ap) / 1000),
            "dropped_frames": len([f for f in fr if f["state"] == "dropped"]), "frames": len(fr)}


def naive_windows(inputs, flush_spans, async_evs, vsyncs):
    """What a reader that ignores pid gets: one input stream, one flush stream, async ids paired globally."""
    import bisect
    inputs.sort()
    flush_spans.sort()
    fts = [f[0] for f in flush_spans]
    slow = 0
    n = 0
    for k, t in enumerate(inputs):
        hi = inputs[k + 1] if k + 1 < len(inputs) else float("inf")
        i0, i1 = bisect.bisect_left(fts, t), bisect.bisect_left(fts, hi)
        n += 1
        if i1 > i0 and (flush_spans[i1 - 1][1] - t) / 1000 > SLOW_MS:
            slow += 1
    pairs, unp = async_pairs(async_evs, per_process=False)
    return {"interactions": n, "slow": slow, "queries": len(pairs), "cross_window": len([a for a in pairs if a["cross"]]),
            "max_query_ms": r3(max(a["dur"] for a in pairs) / 1000), "unpaired": unp, "frames": vsyncs - 1}


def naive_feed(pe, acc):
    for e in pe:
        ph = e.get("ph")
        if ph == "i" and e["name"] == "InputEvent":
            acc["in"].append(e["ts"])
        elif ph == "i" and e["name"] == "VSync":
            acc["vs"] += 1
        elif ph == "X" and e["name"] == "QBackingStore::flush":
            acc["fl"].append((e["ts"], e["ts"] + e["dur"]))
        elif ph in ("b", "e"):
            acc["as"].append(e)


def window_truth(evs, procs):
    out = {}
    acc = {"in": [], "fl": [], "as": [], "vs": 0}
    for tr, app, db, kind in procs:
        pe = [e for e in evs if e.get("pid") == tr.pid]
        out[kind] = window_one(pe, tr, kind)
        naive_feed(pe, acc)
    out["naive"] = naive_windows(acc["in"], acc["fl"], acc["as"], acc["vs"])
    return out


def s9_small():
    procs, END = window_procs(4929, 1.0)
    text = trace_text(other(t0_ms=3307611.502, capture="3 processes"), [p[0] for p in procs],
                      chunk_ns=2_000 * MS, t_end=END)
    wfile(os.path.join(S, "multiwindow", "three_windows_60s.trace.json"), text)
    evs = load_text(text)
    TRUTH["s9_small"] = window_truth(evs, procs)


def s9_big(minutes=BIG_MINUTES):
    """~200 MB capture, built one process at a time (memory), merged in 2-second collector chunks."""
    END = int(minutes * 60_000 * MS)
    CH = 2_000 * MS
    d = os.path.join(S, "multiwindow")
    os.makedirs(d, exist_ok=True)
    out = {}
    acc = {"in": [], "fl": [], "as": [], "vs": 0}
    metas = []
    parts = []
    n_events = 0
    for kind in KINDS:
        proc = make_proc(kind, 4930, END)
        tr = proc[0]
        order = {tid: i for i, (tid, _) in enumerate(tr.threads)}
        tr.ev.sort(key=lambda e: (e[1] // CH, order[e[0]], e[1], e[2]))
        pe = tr.meta() + [e[3] for e in tr.ev]
        out[kind] = window_one(pe, tr, kind)
        naive_feed(pe, acc)
        metas += [dump_line(m) for m in tr.meta()]
        tmp = os.path.join(d, ".part_%s" % kind)
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            for e in tr.ev:
                f.write("%d\t%s\n" % (e[1] // CH, dump_line(e[3])))
        n_events += len(pe)
        parts.append(tmp)
        del pe, proc, tr
    out["naive"] = naive_windows(acc["in"], acc["fl"], acc["as"], acc["vs"])
    path = os.path.join(d, "three_windows_full.trace.json")
    head = '{"otherData":' + json.dumps(other(t0_ms=3412277.031, capture="3 processes"), separators=(",", ":")) + \
           ',"displayTimeUnit":"ms","traceEvents":[\n'
    fs = [open(p, encoding="utf-8") for p in parts]
    pend = [f.readline() for f in fs]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(head + ",\n".join(metas))
        c = 0
        while any(pend):
            for k in range(3):
                while pend[k] and int(pend[k].split("\t", 1)[0]) == c:
                    f.write(",\n" + pend[k].split("\t", 1)[1].rstrip("\n"))
                    pend[k] = fs[k].readline()
            c += 1
        f.write("\n]}\n")
    for x in fs:
        x.close()
    for p in parts:
        os.remove(p)
    out["bytes"] = os.path.getsize(path)
    out["events"] = n_events
    out["minutes"] = minutes
    wfile(os.path.join(T, "multiwindow_full.json"), json.dumps(out, indent=1, ensure_ascii=False) + "\n")


# ===================================================================== S10: replay case from the two builds
def s10():
    t5 = TRUTH["s5"]
    w = [p for p in t5["pairs"] if p["n"] == 6][0]          # the 'v' keystroke: the detail card appears
    TRUTH["s10"] = {"pair": w, "paint_delta_ms": t5["stages"]["paint"]["delta_ms"],
                    "names_in_builds": ["lindq", "lindqvist"]}
    # the slices of that pair in each build: what the case must keep (durations unchanged)
    for tag, fn, seqk in (("a", "keypress_4.12.0.trace.json", "seq_a"), ("b", "keypress_4.13.0.trace.json", "seq_b")):
        with open(os.path.join(S, "builds", fn), encoding="utf-8") as f:
            evs = load_text(f.read())
        sl = nest(slices(evs))
        pid = evs[0]["pid"]
        x = [i for i in interactions(evs, sl, pid) if i["seq"] == w[seqk]][0]
        inside = [s for s in sl if s["pid"] == pid and x["ts"] <= s["ts"] <= x["end"]]
        paints = [s for s in inside if s["name"] == "PatientListView::paintEvent"]
        TRUTH["s10"]["paint_" + tag] = {"dur": paints[-1]["dur"], "rel_ts": r3(paints[-1]["ts"] - x["ts"]),
                                        "latency_ms": r3(x["latency_ms"])}


# ===================================================================== persona's own files
TRACESCOPE_H = r"""// tracescope.h -- TandVy tracing macros (excerpt, src/common/tracing/)
// Owner: UI platform team. Copied here so I remember what the recorder writes.
//
// TRACE_SCOPE(cat, name[, args])   -> one "X" event written when the scope ends (ts = start, dur)
// TRACE_BEGIN(cat, name[, args])   -> "B" event; TRACE_END(cat, name[, args]) -> "E" event on the same thread
//                                     (used where a scope crosses functions, e.g. QRunnable::run in the search pool)
// TRACE_INSTANT(cat, name[, args]) -> "i" event, thread scope ("s":"t")
// TRACE_COUNTER(name, args)        -> "C" event (memory sampler, 1 Hz)
// TRACE_ASYNC_BEGIN/END(cat, name, id) -> "b"/"e" nestable async events; id is a per-process counter
//
// Timestamps: microseconds since the recording started (QElapsedTimer); otherData.trace_t0_ms holds the
// QElapsedTimer value in milliseconds when recording started, so other logs on that clock can be lined up.
// Each thread has its own buffer; buffers are appended to the file when they fill up or the recording stops,
// so the file is grouped by thread and is NOT sorted by ts.
//
// Input: an application-wide event filter writes TRACE_INSTANT("input", "InputEvent") with
//   args {type, key, text, seq, button, pos, delta} -- seq counts inputs from 1 per process.
// Frames: FrameClock thread writes TRACE_INSTANT("frame", "VSync") on every display refresh,
//   args.frame = refresh counter since the app started.
// Repaints: QWidget::update() -> TRACE_INSTANT("paint", "UpdateRequest", {widget});
//   QBackingStore::flush is wrapped as TRACE_SCOPE("present", "QBackingStore::flush").
//
// Categories used: input, model, layout, paint, present, qt, io, sql, frame, memory, debug

#pragma once
#include "tracescope/recorder.h"

#define TRACE_SCOPE(cat, name, ...) \
    ::tracescope::Scope TS_CONCAT(_trace_scope_, __LINE__)(cat, name, ##__VA_ARGS__)
#define TRACE_BEGIN(cat, name, ...)   ::tracescope::begin(cat, name, ##__VA_ARGS__)
#define TRACE_END(cat, name, ...)     ::tracescope::end(cat, name, ##__VA_ARGS__)
#define TRACE_INSTANT(cat, name, ...) ::tracescope::instant(cat, name, ##__VA_ARGS__)
#define TRACE_COUNTER(name, ...)      ::tracescope::counter(name, ##__VA_ARGS__)
#define TRACE_ASYNC_BEGIN(cat, name, id, ...) ::tracescope::asyncBegin(cat, name, id, ##__VA_ARGS__)
#define TRACE_ASYNC_END(cat, name, id, ...)   ::tracescope::asyncEnd(cat, name, id, ##__VA_ARGS__)
"""

A11Y_NOTES = """A11y logs
=========

Windows (NVDA): TandVy's own QAccessible update handler (A11yEventLog, debug builds and -a11ylog) writes one JSON
object per line when the app raises an accessibility event: t_ms (QElapsedTimer ms, same clock as the trace's
otherData.trace_t0_ms), event (Focus, ValueChanged, NameChanged, Announcement), object (objectName), class, role, and
name / value / message.

Linux (Orca): the same fields, but written by the AT-SPI listener script on the Orca side (a11y-listen.py), so it is
what the screen reader actually got. The bus drops events when it is busy.

Search announcements come from PatientListView: after results land, a QTimer::singleShot(100) raises a polite
QAccessibleAnnouncementEvent "N patients found" (so the screen reader is not flooded while typing).

Recordings
----------
search_keypress        4.12.0, Windows 11, one 'l' in patient search, NVDA off
focus_and_type         4.12.0, Windows 11, NVDA 2025.3: Tab into search, type "lin"
search_b_60hz          4.12.0, Windows 11, one keypress (b) on the 60 Hz panel
lindqvist_typing       4.12.0, Windows 11, typing "lindqvist" in the full patient list (clinic 14 copy)
builds/                4.12.0 r18842 vs 4.13.0 r19307, same laptop, same database copy, typing "lindqvist"
orca/                  4.12.0, Ubuntu 24.04 + Orca 46.1, Eva typing fast; second file is the one that crashed
support/               SUP-2291 from clinic 14, recorded by support with -trace
long/                  40 s of normal use after a DICOM import (4.12.0)
multiwindow/           main window + image viewer + report editor processes, collector merges them
"""


def main():
    big = "--big" in sys.argv
    s1(); s2(); s3(); s4(); s5(); s6(); s7(); s8(); s9_small(); s10()
    wfile(os.path.join(S, "tracescope.h"), TRACESCOPE_H)
    wfile(os.path.join(S, "NOTES.txt"), A11Y_NOTES)
    wfile(os.path.join(T, "truth.json"), json.dumps(TRUTH, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    if big:
        s9_big()


if __name__ == "__main__":
    main()
