#!/usr/bin/env python3
"""qsplit asset generator (Python 3 stdlib only, seeded, deterministic).

Simulates one day (Wednesday 2026-11-18, Europe/Berlin = UTC+1) of the checkout-confirmation pipeline of a fictional
ticketing company: checkout-api (Java, OpenTelemetry Java agent) publishes a confirm message to the RabbitMQ
`confirmations` exchange; eight confirm-worker hosts (Go, one consumer each, prefetch 1) process it, call the payment
service provider (PSP), hand the e-mail to the `emails` queue and ack. Failed attempts are nacked into TTL retry
queues (5 s, 15 s, 45 s); the 4th failure is rejected into `confirmations.dlq`. Spans pass through a per-host
collector agent to a gateway collector whose file exporter writes OTLP/JSON lines, rotated at ~10 MB.

Planted: worker clock skew (wrk-07 1.84 s slow, wrk-03 0.61 s fast, wrk-08 not in the offsets file), a PSP blip at
09:04 local, the 14:00 on-sale with a degraded PSP (retry storm), wrk-05 OOM-killed at 14:06:41 local with its
agent's last 38 s of spans lost and in-flight messages redelivered, wrk-02's agent backlog 10:31-10:44 local flushed
late (day files only), three gateway batches written twice (day files only).

Run from the assets folder:
    python3 -I gen/build.py          samples (committed), check_inputs/, truth/   (~1-2 min: simulates the day)
    python3 -I gen/build.py --day    + samples/confirm-p99/day-2026-11-18/*.jsonl.zst (gitignored, needs Python
                                     3.14 compression.zstd; byte-identical only with the same libzstd, 1.5.7 here)

Every number in truth/ is computed by `analyse()` below, a reference implementation of the rules Lena states in the
idea file, run on the files exactly as written.
"""
import heapq
import json
import math
import os
import random
import sys
from collections import deque
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "samples", "confirm-p99")
T = os.path.join(ROOT, "truth")
CI = os.path.join(ROOT, "check_inputs")
UTC = timezone.utc
SEED = 181126
NS = 1_000_000_000


def ns_of(y, mo, d, h=0, mi=0, s=0.0):
    whole = int(s)
    return int(datetime(y, mo, d, h, mi, whole, tzinfo=UTC).timestamp()) * NS + round((s - whole) * NS)


DAY0 = ns_of(2026, 11, 17, 23)            # 00:00 local (CET, UTC+1) on 18 Nov
DAY1 = DAY0 + 86400 * NS
CRASH = ns_of(2026, 11, 18, 13, 6, 41.218)   # wrk-05 OOM kill (14:06:41.218 local)
CRASH_LOST_FROM = CRASH - 38 * NS            # agent sending queue lost with the process
WRK05_BACK = ns_of(2026, 11, 18, 13, 9, 12.5)
BLIP = (ns_of(2026, 11, 18, 8, 4, 10), ns_of(2026, 11, 18, 8, 5, 20))       # PSP 503 blip, 09:04 local
DEGRADED = (ns_of(2026, 11, 18, 12, 58, 30), ns_of(2026, 11, 18, 13, 27))    # PSP degraded around the on-sale
LATE_WRK02 = (ns_of(2026, 11, 18, 9, 31), ns_of(2026, 11, 18, 9, 44), ns_of(2026, 11, 18, 9, 44, 20.4))
W0900 = (ns_of(2026, 11, 18, 8, 0), ns_of(2026, 11, 18, 8, 10))
W1400 = (ns_of(2026, 11, 18, 13, 0), ns_of(2026, 11, 18, 13, 10))
WCRASH = (ns_of(2026, 11, 18, 13, 4), ns_of(2026, 11, 18, 13, 8))
TTL = [5, 15, 45]
MAX_ATTEMPTS = 4
PSP_TIMEOUT = 8.0

# true clock error of each host = recorded - true (seconds); positive = fast (chrony "seconds fast of NTP time")
SKEW_US = {"api-1": 38, "api-2": -412, "wrk-01": 851, "wrk-02": -94, "wrk-03": 611274, "wrk-04": 1920,
           "wrk-05": -267, "wrk-06": 505, "wrk-07": -1842317, "wrk-08": 3150, "mailer-1": 212}
IN_TOML = [h for h in SKEW_US if h != "wrk-08"]     # wrk-08 joined the pool on 16 Nov, never got a chrony reading
WORKERS = ["wrk-%02d" % i for i in range(1, 9)]


def skew_ns(host):
    return SKEW_US[host] * 1000


def iso_ms(t):
    return datetime.fromtimestamp(t // NS, UTC).strftime("%Y-%m-%dT%H:%M:%S") + ".%03dZ" % ((t % NS) // 1_000_000)


def wfile(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


# ---------------------------------------------------------------- arrivals
RATE = [(0, 0.06), (5, 0.03), (7, 0.35), (9, 0.95), (11, 1.0), (13, 1.1), (13.999, 1.1), (14.0, 2.6),
        (14.25, 2.21), (14.6, 1.3), (17, 1.2), (19, 1.5), (21, 1.0), (23, 0.3), (24, 0.08)]


def rate_at(t):
    h = (t - DAY0) / NS / 3600
    for (h0, r0), (h1, r1) in zip(RATE, RATE[1:]):
        if h0 <= h <= h1:
            return r0 + (r1 - r0) * (h - h0) / (h1 - h0)
    return RATE[-1][1]


FIRST = ["lena", "jonas", "mia", "felix", "emma", "paul", "hannah", "lukas", "sophie", "noah", "lea", "ben",
         "clara", "elias", "marie", "finn", "ida", "theo", "nele", "anton", "greta", "milan", "frieda", "oskar"]
LAST = ["schroeder", "petersen", "hansen", "meier", "jansen", "wolff", "kruse", "brandt", "lange", "vogt",
        "koehler", "berger", "fuchs", "lorenz", "hartmann", "kuehn", "seidel", "ziegler", "busch", "engel"]
DOMS = ["example.net", "example.org", "example.com"]
B32 = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


class Job:
    __slots__ = ("i", "trace", "api", "pub_start", "pub_end", "msg_id", "order", "customer", "email", "event",
                 "poison", "attempts", "outcome", "srv_span", "pub_span", "tag")


def make_jobs(rng):
    jobs = []
    t = DAY0
    lam_max = 2.8
    i = 0
    while True:
        t += int(rng.expovariate(lam_max) * NS)
        if t >= DAY1:
            break
        if rng.random() > rate_at(t) / lam_max:
            continue
        j = Job()
        j.i = i
        i += 1
        j.trace = "%032x" % rng.getrandbits(128)
        j.api = "api-1" if rng.random() < 0.5 else "api-2"
        j.pub_start = t
        j.pub_end = t + int(rng.uniform(1.1, 4.2) * 1e6)
        j.msg_id = "%08x-%04x-4%03x-%04x-%012x" % (rng.getrandbits(32), rng.getrandbits(16), rng.getrandbits(12),
                                                    0x8000 | rng.getrandbits(14), rng.getrandbits(48))
        j.order = "TX-" + "".join(rng.choice(B32) for _ in range(6))
        j.customer = "C-%07d" % rng.randint(1000000, 4999999)
        j.email = "%s.%s%02d@%s" % (rng.choice(FIRST), rng.choice(LAST), rng.randint(60, 99), rng.choice(DOMS))
        j.event = "EV-2611-%s-%04d" % (rng.choice(["HAM", "HAM", "BRE", "KIE", "LUB"]), rng.randint(100, 2400))
        j.poison = rng.random() < 0.0009
        j.attempts = []
        j.outcome = None
        j.srv_span = "%016x" % rng.getrandbits(64)
        j.pub_span = "%016x" % rng.getrandbits(64)
        jobs.append(j)
    return jobs


# ---------------------------------------------------------------- queue + worker simulation
def p_fail(t):
    if BLIP[0] <= t < BLIP[1]:
        return 0.70, 0.0
    if DEGRADED[0] <= t < DEGRADED[1]:
        return 0.34, 0.56          # (probability, share of failures that are 8 s client timeouts)
    return 0.012, 0.15


def simulate(jobs, rng):
    """Discrete-event FIFO queue, one consumer per worker host, prefetch 1. Attempt dict fields (true times, ns):
    host, start, end, n (attempt number), redelivered, result ok|503|timeout|invalid|lost, settle (ack/nack/reject),
    psp (start, end, status) or None."""
    ev = []          # (time, seq, kind, payload)
    seq = 0

    def push(t, kind, payload):
        nonlocal seq
        heapq.heappush(ev, (t, seq, kind, payload))
        seq += 1

    for j in jobs:
        push(j.pub_end + int(rng.uniform(0.3, 1.4) * 1e6), "arrive", (j, 1, False))
    queue = deque()
    free = {h: True for h in WORKERS}
    busy = {}        # host -> (job, attempt dict)
    down = set()
    push(CRASH, "crash", "wrk-05")
    push(WRK05_BACK, "back", "wrk-05")
    tag = {h: 0 for h in WORKERS}
    rr = 0

    def dispatch(now):
        nonlocal rr
        while queue:
            idle = [h for h in WORKERS if free[h] and h not in down]
            if not idle:
                return
            # RabbitMQ round-robins deliveries over idle consumers
            h = idle[rr % len(idle)]
            rr += 1
            j, n, redel = queue.popleft()
            free[h] = False
            tag[h] += 1
            start = now + int(rng.uniform(0.4, 2.6) * 1e6)
            a = {"host": h, "start": start, "n": n, "redelivered": redel, "tag": tag[h]}
            pf, pto = p_fail(start)
            if j.poison:
                a["result"] = "invalid"
                dur = rng.uniform(0.009, 0.021)
                a["psp"] = None
            else:
                pst = start + int(rng.uniform(0.004, 0.014) * NS)
                if rng.random() < pf:
                    if rng.random() < pto:
                        a["result"] = "timeout"
                        pdur = PSP_TIMEOUT + rng.uniform(0.0002, 0.0011)
                    else:
                        a["result"] = "503"
                        pdur = rng.uniform(0.25, 1.2)
                else:
                    a["result"] = "ok"
                    pdur = rng.lognormvariate(math.log(0.21), 0.38)
                a["psp"] = (pst, pst + int(pdur * NS), 200 if a["result"] == "ok" else 503)
                dur = (pst - start) / NS + pdur + rng.uniform(0.003, 0.009)
            a["end"] = start + int(dur * NS)
            busy[h] = (j, a)
            push(a["end"], "done", h)

    while ev:
        now, _, kind, payload = heapq.heappop(ev)
        if kind == "arrive":
            queue.append(payload)
        elif kind == "requeue_head":
            queue.appendleft(payload)
        elif kind == "done":
            h = payload
            if h not in busy:
                continue
            j, a = busy.pop(h)
            if a["end"] != now:
                continue
            free[h] = True
            j.attempts.append(a)
            if a["result"] == "ok":
                a["settle"] = "ack"
                j.outcome = "confirmed"
            elif a["n"] >= MAX_ATTEMPTS:
                a["settle"] = "reject"
                j.outcome = "dead-lettered"
            else:
                a["settle"] = "nack"
                ttl = TTL[a["n"] - 1]
                push(now + int((ttl + rng.uniform(0.001, 0.009)) * NS), "arrive", (j, a["n"] + 1, False))
        elif kind == "crash":
            h = payload
            down.add(h)
            free[h] = False
            if h in busy:
                j, a = busy.pop(h)
                a["result"] = "lost"
                a["end"] = None
                j.attempts.append(a)
                # connection closed by the kernel: unacked message goes back to the head with redelivered=true
                push(now + int(rng.uniform(0.003, 0.02) * NS), "requeue_head", (j, a["n"], True))
        elif kind == "back":
            down.discard(payload)
            free[payload] = True
        dispatch(now)
    return jobs


# ---------------------------------------------------------------- OTLP/JSON spans
def sv(v):
    if isinstance(v, bool):
        return {"boolValue": v}
    if isinstance(v, int):
        return {"intValue": str(v)}
    if isinstance(v, float):
        return {"doubleValue": v}
    return {"stringValue": v}


def attrs(d):
    return [{"key": k, "value": sv(v)} for k, v in d.items()]


def span(host, scope, trace, sid, parent, name, kind, start, end, a, events=None, status=None):
    """One span as the file exporter writes it; times recorded on the host's own (skewed) clock."""
    off = skew_ns(host)
    s = {"traceId": trace, "spanId": sid}
    if parent:
        s["parentSpanId"] = parent
    s.update({"flags": 257, "name": name, "kind": kind, "startTimeUnixNano": str(start + off),
              "endTimeUnixNano": str(end + off), "attributes": attrs(a)})
    if events:
        s["events"] = [{"timeUnixNano": str(t + off), "name": n, "attributes": attrs(ea)} for t, n, ea in events]
    s["status"] = status or {}
    return (host, scope, end, s)


RES = {}


def resource(host):
    if host not in RES:
        if host.startswith("api"):
            d = {"service.name": "checkout-api", "service.version": "2026.11.3", "service.namespace": "checkout",
                 "deployment.environment.name": "prod", "host.name": host, "telemetry.sdk.language": "java",
                 "telemetry.sdk.name": "opentelemetry", "telemetry.sdk.version": "1.44.1",
                 "telemetry.distro.name": "opentelemetry-java-instrumentation", "telemetry.distro.version": "2.10.0"}
        elif host.startswith("wrk"):
            d = {"service.name": "confirm-worker", "service.version": "1.18.2", "service.namespace": "checkout",
                 "deployment.environment.name": "prod", "host.name": host, "telemetry.sdk.language": "go",
                 "telemetry.sdk.name": "opentelemetry", "telemetry.sdk.version": "1.32.0"}
        else:
            d = {"service.name": "mailer", "service.version": "0.9.7", "service.namespace": "checkout",
                 "deployment.environment.name": "prod", "host.name": host, "telemetry.sdk.language": "go",
                 "telemetry.sdk.name": "opentelemetry", "telemetry.sdk.version": "1.32.0"}
        RES[host] = {"attributes": attrs(d)}
    return RES[host]


SCOPES = {
    "tomcat": {"name": "io.opentelemetry.tomcat-10.0", "version": "2.10.0-alpha"},
    "rabbit": {"name": "io.opentelemetry.rabbitmq-2.7", "version": "2.10.0-alpha"},
    "queue": {"name": "confirm-worker/internal/queue", "version": "1.18.2"},
    "otelhttp": {"name": "go.opentelemetry.io/contrib/instrumentation/net/http/otelhttp", "version": "0.57.0"},
    "mail": {"name": "mailer/internal/consume", "version": "0.9.7"},
}

ERRMSG = {
    "503": "confirm order {o} for customer {c}: psp: capture failed: 503 Service Unavailable (upstream_overloaded)",
    "timeout": "confirm order {o} for customer {c}: psp: Post \"https://psp-gateway.payments.svc/v2/captures\": "
               "context deadline exceeded (Client.Timeout exceeded while awaiting headers)",
    "invalid": "confirm order {o} for customer {c}: validate: seat block missing for event {e}",
}
ERRTYPE = {"503": "*psp.APIError", "timeout": "*url.Error", "invalid": "*validate.FieldError"}


def job_spans(j, rng):
    out = []
    srv_start = j.pub_start - int(rng.uniform(0.012, 0.045) * NS)
    srv_end = j.pub_end + int(rng.uniform(0.0015, 0.004) * NS)
    out.append(span(j.api, "tomcat", j.trace, j.srv_span, None, "POST /v1/orders/{orderId}/confirm", 2,
                    srv_start, srv_end,
                    {"http.request.method": "POST", "http.route": "/v1/orders/{orderId}/confirm",
                     "url.path": "/v1/orders/%s/confirm" % j.order, "url.scheme": "https",
                     "http.response.status_code": 202, "server.address": "checkout-api.shop.svc",
                     "network.protocol.version": "1.1", "app.customer.id": j.customer}))
    out.append(span(j.api, "rabbit", j.trace, j.pub_span, j.srv_span, "confirmations publish", 4,
                    j.pub_start, j.pub_end,
                    {"messaging.system": "rabbitmq", "messaging.operation": "publish",
                     "messaging.destination.name": "confirmations",
                     "messaging.rabbitmq.destination.routing_key": "confirm.v2",
                     "messaging.message.id": j.msg_id, "messaging.message.body.size": rng.randint(610, 980),
                     "network.peer.address": "10.40.12.21", "network.peer.port": 5672,
                     "app.order.id": j.order, "app.customer.id": j.customer, "app.customer.email": j.email,
                     "app.event.id": j.event}))
    for a in j.attempts:
        if a["end"] is None:
            continue           # crashed mid-attempt: the span never ended, never exported
        h = a["host"]
        pid = "%016x" % rng.getrandbits(64)
        ok = a["result"] == "ok"
        ev = None
        st = {}
        if not ok:
            msg = ERRMSG[a["result"]].format(o=j.order, c=j.customer, e=j.event)
            ev = [(a["end"] - int(rng.uniform(0.0004, 0.0012) * NS), "exception",
                   {"exception.type": ERRTYPE[a["result"]], "exception.message": msg})]
            st = {"code": 2, "message": msg}
        out.append(span(h, "queue", j.trace, pid, j.pub_span, "confirmations process", 5, a["start"], a["end"],
                        {"messaging.system": "rabbitmq", "messaging.operation.type": "process",
                         "messaging.operation.name": "process", "messaging.destination.name": "confirmations",
                         "messaging.consumer.group.name": "confirm-worker", "messaging.message.id": j.msg_id,
                         "messaging.rabbitmq.message.delivery_tag": a["tag"], "app.attempt": a["n"],
                         "app.redelivered": a["redelivered"], "app.order.id": j.order}, ev, st))
        if a["psp"]:
            ps, pe, code = a["psp"]
            pa = {"http.request.method": "POST", "server.address": "psp-gateway.payments.svc", "server.port": 443,
                  "url.full": "https://psp-gateway.payments.svc/v2/captures"}
            pst = {}
            if a["result"] == "timeout":
                pa["error.type"] = "timeout"
                pst = {"code": 2, "message": "context deadline exceeded"}
            else:
                pa["http.response.status_code"] = code
                if code >= 500:
                    pa["error.type"] = str(code)
                    pst = {"code": 2}
            out.append(span(h, "otelhttp", j.trace, "%016x" % rng.getrandbits(64), pid, "POST", 3, ps, pe, pa,
                            None, pst))
        settle_end = a["end"] - int(rng.uniform(0.00005, 0.0003) * NS)
        settle_start = settle_end - int(rng.uniform(0.0003, 0.0012) * NS)
        if ok:
            ep_end = settle_start - int(rng.uniform(0.0002, 0.0008) * NS)
            ep_start = ep_end - int(rng.uniform(0.0011, 0.0032) * NS)
            ep_id = "%016x" % rng.getrandbits(64)
            out.append(span(h, "queue", j.trace, ep_id, pid, "emails publish", 4, ep_start, ep_end,
                            {"messaging.system": "rabbitmq", "messaging.operation.type": "send",
                             "messaging.operation.name": "publish", "messaging.destination.name": "emails",
                             "messaging.rabbitmq.destination.routing_key": "confirmation"}))
            ms = ep_end + int(rng.uniform(0.004, 0.06) * NS)
            out.append(span("mailer-1", "mail", j.trace, "%016x" % rng.getrandbits(64), ep_id, "emails process", 5,
                            ms, ms + int(rng.uniform(0.03, 0.14) * NS),
                            {"messaging.system": "rabbitmq", "messaging.operation.type": "process",
                             "messaging.destination.name": "emails", "messaging.consumer.group.name": "mailer",
                             "app.template": "order-confirmation-v4"}))
        out.append(span(h, "queue", j.trace, "%016x" % rng.getrandbits(64), pid, "confirmations " + a["settle"], 3,
                        settle_start, settle_end,
                        {"messaging.system": "rabbitmq", "messaging.operation.type": "settle",
                         "messaging.operation.name": a["settle"], "messaging.destination.name": "confirmations",
                         "messaging.rabbitmq.message.delivery_tag": a["tag"]}
                        | ({"app.retry.queue": "confirmations.retry.%ds" % TTL[a["n"] - 1]} if a["settle"] == "nack"
                           else {})
                        | ({"app.dead_letter.queue": "confirmations.dlq"} if a["settle"] == "reject" else {})))
    return out


def noise_spans(rng):
    out = []
    for host, ph in (("api-1", 3.1), ("api-2", 10.7)):
        t = DAY0 + int(ph * NS)
        while t < DAY1:
            out.append(span(host, "tomcat", "%032x" % rng.getrandbits(128), "%016x" % rng.getrandbits(64), None,
                            "GET /actuator/health", 2, t, t + int(rng.uniform(0.0008, 0.003) * NS),
                            {"http.request.method": "GET", "http.route": "/actuator/health",
                             "url.path": "/actuator/health", "http.response.status_code": 200}))
            t += 15 * NS
    t = DAY0
    while True:
        t += int(rng.expovariate(0.12) * NS)
        if t >= DAY1:
            break
        oid = "TX-" + "".join(rng.choice(B32) for _ in range(6))
        out.append(span(rng.choice(["api-1", "api-2"]), "tomcat", "%032x" % rng.getrandbits(128),
                        "%016x" % rng.getrandbits(64), None, "GET /v1/orders/{orderId}", 2, t,
                        t + int(rng.uniform(0.006, 0.04) * NS),
                        {"http.request.method": "GET", "http.route": "/v1/orders/{orderId}",
                         "url.path": "/v1/orders/" + oid, "http.response.status_code": 200}))
    return out


# ---------------------------------------------------------------- collector batching
def export_batches(spans, rng, day=True):
    """Agent: per host, flush spans ended in each 5 s bucket at bucket end + jitter. Gateway: everything arriving in
    the same 2 s tick becomes one file line (several resourceSpans). Returns [(write_time, [(host, scope, span)])]."""
    agents = {}
    for host, scope, end, s in spans:
        if host == "wrk-05" and CRASH_LOST_FROM <= end < CRASH:
            continue                       # in the agent's sending queue when the host was OOM-killed
        b = end // (5 * NS)
        agents.setdefault((host, b), []).append((scope, s, end))
    arrivals = []
    hj = {h: ((sum(map(ord, h)) * 7919) % 997) / 997 for h in SKEW_US}
    for (host, b), lst in agents.items():
        t = (b + 1) * 5 * NS + int((0.15 + hj[host] * 0.8 + rng.uniform(0, 0.3)) * NS)
        if day and host == "wrk-02" and LATE_WRK02[0] <= b * 5 * NS < LATE_WRK02[1]:
            t = LATE_WRK02[2] + int(rng.uniform(0, 4.0) * NS)   # backlog flushed after the network came back
        arrivals.append((t, host, lst))
    arrivals.sort(key=lambda x: (x[0], x[1]))
    lines = {}
    for t, host, lst in arrivals:
        tick = t // (2 * NS)
        lines.setdefault(tick, []).append((t, host, lst))
    out = []
    for tick in sorted(lines):
        group = lines[tick]
        out.append((max(x[0] for x in group), group))
    return out


def line_json(group, keep=None):
    rs = []
    for _, host, lst in group:
        scopes = {}
        for scope, s, _end in lst:
            if keep is not None and s["traceId"] not in keep[0] and not keep[1](s):
                continue
            scopes.setdefault(scope, []).append(s)
        if not scopes:
            continue
        rs.append({"resource": resource(host),
                   "scopeSpans": [{"scope": SCOPES[k], "spans": v} for k, v in scopes.items()]})
    if not rs:
        return None
    return json.dumps({"resourceSpans": rs}, separators=(",", ":"))


# ---------------------------------------------------------------- reference analysis (the persona's rules)
def parse(lines):
    """OTLP/JSON lines -> spans (dicts). Duplicate (traceId, spanId) pairs are kept once."""
    seen = set()
    spans = []
    dups = 0
    for ln in lines:
        if not ln.strip():
            continue
        d = json.loads(ln)
        for rs in d.get("resourceSpans", []):
            ra = {a["key"]: list(a["value"].values())[0] for a in rs["resource"].get("attributes", [])}
            for ss in rs.get("scopeSpans", []):
                for s in ss.get("spans", []):
                    k = (s["traceId"], s["spanId"])
                    if k in seen:
                        dups += 1
                        continue
                    seen.add(k)
                    a = {}
                    for kv in s.get("attributes", []):
                        (typ, v), = kv["value"].items()
                        a[kv["key"]] = int(v) if typ == "intValue" else v
                    spans.append({"trace": s["traceId"], "id": s["spanId"], "parent": s.get("parentSpanId"),
                                  "name": s["name"], "kind": s["kind"], "start": int(s["startTimeUnixNano"]),
                                  "end": int(s["endTimeUnixNano"]), "a": a, "host": ra.get("host.name"),
                                  "service": ra.get("service.name")})
    return spans, dups


def jobs_of(spans, offsets):
    """Rebuild jobs: a job is a trace with a publish to `confirmations`; attempts are its `confirmations` process
    spans; each attempt's settle is the settle span whose parent is that attempt. Times aligned with offsets
    (host clock minus offset; host not in the table = 0)."""
    by_trace = {}
    for s in spans:
        by_trace.setdefault(s["trace"], []).append(s)
    jobs = []
    for tr, lst in by_trace.items():
        pub = [s for s in lst if s["kind"] == 4 and s["a"].get("messaging.destination.name") == "confirmations"]
        if not pub:
            continue
        p = pub[0]
        off = lambda s: offsets.get(s["host"], 0)
        att = sorted([s for s in lst if s["kind"] == 5 and s["a"].get("messaging.destination.name") == "confirmations"],
                     key=lambda s: s["start"] - off(s))
        settle = {s["parent"]: (s["a"].get("messaging.operation.name"), s["a"].get("app.retry.queue")) for s in lst
                  if s["a"].get("messaging.operation.type") == "settle"}
        jobs.append({"trace": tr, "enqueue": p["end"] - off(p), "customer": p["a"].get("app.customer.id"),
                     "email": p["a"].get("app.customer.email"), "pub_start": p["start"],
                     "attempts": [{"start": s["start"] - off(s), "end": s["end"] - off(s), "host": s["host"],
                                   "n": s["a"].get("app.attempt"), "redelivered": s["a"].get("app.redelivered"),
                                   "settle": settle.get(s["id"], (None, None))[0],
                                   "ttl": ttl_of(settle.get(s["id"], (None, None))[1])} for s in att]})
    jobs.sort(key=lambda j: (j["enqueue"], j["trace"]))
    return jobs


def ttl_of(q):
    """confirmations.retry.15s -> 15 s in ns (the queue's x-message-ttl)"""
    if not q:
        return None
    return int(q.rsplit(".", 1)[1].rstrip("s")) * NS


def phases(j, cap_rule=True, lost_rule=True, split_rule=True):
    """queued / working / retry / cancelled / lost seconds and total, or None total when unknown.
    known  <=> the last attempt was settled with ack or reject.
    queued  = first attempt start - enqueue (publish span end)
    working = sum of attempt durations;  cancelled = that work instead when the job was dead-lettered (4th failure)
    retry   = sum of gaps between one attempt's end and the next attempt's start
    lost    = (lost_rule) a gap before a redelivered attempt, or before an attempt whose number is not previous+1,
              is lost instead of queued/retry.
    split   = (split_rule) of a retry gap only the TTL of the retry queue named on the nack span is retry-backoff;
              the rest (waiting in `confirmations` again after the TTL) is queued."""
    at = j["attempts"]
    r = {"queued": 0, "working": 0, "retry": 0, "cancelled": 0, "lost": 0}
    known = bool(at) and at[-1]["settle"] in ("ack", "reject")
    dlq = known and at[-1]["settle"] == "reject"
    prev_end, prev_n = j["enqueue"], 0
    for k, a in enumerate(at):
        gap = a["start"] - prev_end
        broken = lost_rule and (a["redelivered"] or a["n"] != prev_n + 1)
        if broken:
            r["lost"] += gap
        elif k == 0:
            r["queued"] += gap
        elif split_rule and at[k - 1]["ttl"] is not None:
            b = min(gap, at[k - 1]["ttl"])
            r["retry"] += b
            r["queued"] += gap - b
        else:
            r["retry"] += gap
        d = a["end"] - a["start"]
        if dlq and cap_rule:
            r["cancelled"] += d
        else:
            r["working"] += d
        prev_end, prev_n = a["end"], a["n"]
    out = {k: v / NS for k, v in r.items()}
    out["total"] = (at[-1]["end"] - j["enqueue"]) / NS if known else None
    out["known"] = known
    out["outcome"] = ("dead-lettered" if dlq else "confirmed") if known else "unknown"
    out["attempts"] = len(at)
    out["last_host"] = at[-1]["host"] if at else None
    assert not known or abs(sum(r.values()) / NS - out["total"]) < 1e-9
    return out


PH = ["queued", "working", "retry", "cancelled", "lost"]


def summary(jobs, **kw):
    rows = [(j, phases(j, **kw)) for j in jobs]
    known = [p for _, p in rows if p["known"]]
    s = {"jobs": len(rows), "known": len(known), "unknown": len(rows) - len(known),
         "confirmed": sum(p["outcome"] == "confirmed" for p in known),
         "dead_lettered": sum(p["outcome"] == "dead-lettered" for p in known),
         "attempts": sum(p["attempts"] for _, p in rows),
         "jobs_with_retry": sum(p["attempts"] > 1 for _, p in rows)}
    for k in PH + ["total"]:
        tot = sum(p[k] for p in known)
        s[k + "_sum_s"] = round(tot, 6)
        s[k + "_mean_s"] = round(tot / len(known), 6) if known else None
    return s, rows


def nearest_rank(vals, q):
    v = sorted(vals)
    return v[max(1, math.ceil(q * len(v))) - 1]


def load_offsets_toml(text):
    off, sect = {}, None
    for ln in text.splitlines():
        ln = ln.split("#")[0].strip()
        if not ln:
            continue
        if ln.startswith("["):
            sect = ln.strip("[]")
            continue
        if sect == "offsets" and "=" in ln:
            k, v = ln.split("=", 1)
            off[k.strip().strip('"')] = round(float(v) * NS)
    return off


# ---------------------------------------------------------------- persona files
OFFSETS_TOML = """# Clock offsets of the hosts in the confirm pipeline on 2026-11-18.
# Taken from `chronyc tracking` ("System time : X seconds fast/slow of NTP time") on each host at 08:55 and 13:55
# local, both readings agreed to the microsecond. Value = how far the host clock is AHEAD of true time, in seconds:
# positive = fast, negative = slow. To get true time, subtract the offset from the host's timestamps.
# wrk-07: chronyd was stopped after the 12 Nov kernel update (INC-4471). wrk-03: wrong NTP pool in its image.

[measured]
date = "2026-11-18"
by = "lbr"

[offsets]
"""
for _h in IN_TOML:
    OFFSETS_TOML += '"%s" = %s%.6f\n' % (_h, "+" if SKEW_US[_h] >= 0 else "-", abs(SKEW_US[_h]) / 1e6)

COLLECTOR_YAML = """# gateway collector (otelcol-contrib 0.114.0) on obs-gw-1, trimmed to the traces pipeline
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317

processors:
  memory_limiter:
    check_interval: 1s
    limit_mib: 1536
  batch:
    timeout: 2s
    send_batch_size: 8192

exporters:
  file/traces:
    path: /var/lib/otelcol/export/traces.jsonl
    format: json
    rotation:
      max_megabytes: 10
      max_days: 3
      localtime: false
    flush_interval: 1s

service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, batch]
      exporters: [file/traces]

# Agents (one otelcol per host) export with batch timeout 5s and an in-memory sending queue.
# Nightly archive job (cron 00:20 on obs-gw-1): every rotated file is compressed with `zstd -3 --rm` and renamed
# traces-<rotation time UTC>.jsonl.zst, then copied to the incident share.
"""

TOPOLOGY = {
    "rabbit_version": "3.13.7",
    "vhosts": [{"name": "checkout"}],
    "exchanges": [
        {"name": "confirmations", "vhost": "checkout", "type": "direct", "durable": True},
        {"name": "confirmations.retry", "vhost": "checkout", "type": "direct", "durable": True},
        {"name": "confirmations.dlx", "vhost": "checkout", "type": "fanout", "durable": True},
        {"name": "emails", "vhost": "checkout", "type": "direct", "durable": True}],
    "queues": [
        {"name": "confirmations", "vhost": "checkout", "durable": True,
         "arguments": {"x-queue-type": "quorum"}},
        {"name": "confirmations.retry.5s", "vhost": "checkout", "durable": True,
         "arguments": {"x-message-ttl": 5000, "x-dead-letter-exchange": "confirmations",
                       "x-dead-letter-routing-key": "confirm.v2"}},
        {"name": "confirmations.retry.15s", "vhost": "checkout", "durable": True,
         "arguments": {"x-message-ttl": 15000, "x-dead-letter-exchange": "confirmations",
                       "x-dead-letter-routing-key": "confirm.v2"}},
        {"name": "confirmations.retry.45s", "vhost": "checkout", "durable": True,
         "arguments": {"x-message-ttl": 45000, "x-dead-letter-exchange": "confirmations",
                       "x-dead-letter-routing-key": "confirm.v2"}},
        {"name": "confirmations.dlq", "vhost": "checkout", "durable": True, "arguments": {}},
        {"name": "emails", "vhost": "checkout", "durable": True, "arguments": {"x-queue-type": "quorum"}}],
    "bindings": [
        {"source": "confirmations", "vhost": "checkout", "destination": "confirmations",
         "destination_type": "queue", "routing_key": "confirm.v2", "arguments": {}},
        {"source": "confirmations.retry", "vhost": "checkout", "destination": "confirmations.retry.5s",
         "destination_type": "queue", "routing_key": "retry.1", "arguments": {}},
        {"source": "confirmations.retry", "vhost": "checkout", "destination": "confirmations.retry.15s",
         "destination_type": "queue", "routing_key": "retry.2", "arguments": {}},
        {"source": "confirmations.retry", "vhost": "checkout", "destination": "confirmations.retry.45s",
         "destination_type": "queue", "routing_key": "retry.3", "arguments": {}},
        {"source": "confirmations.dlx", "vhost": "checkout", "destination": "confirmations.dlq",
         "destination_type": "queue", "routing_key": "", "arguments": {}},
        {"source": "emails", "vhost": "checkout", "destination": "emails", "destination_type": "queue",
         "routing_key": "confirmation", "arguments": {}}],
    "policies": [],
}

WORKER_NOTES = """# confirm-worker: how a message is handled (from the service README, v1.18)

- One consumer per host (wrk-01 .. wrk-08), prefetch 1, manual ack.
- `app.attempt` comes from the x-death count of the message + 1. A redelivery after a dropped connection does not
  change it; `app.redelivered` carries the AMQP redelivered flag.
- Success: capture at the PSP, publish the e-mail to `emails`, ack.
- Failure on attempt 1, 2, 3: nack into confirmations.retry.5s / .15s / .45s (dead-lettered back to
  `confirmations` when the TTL runs out, at the tail of the queue).
- Failure on attempt 4: reject into confirmations.dlq; support re-drives those by hand.
- PSP client timeout 8 s. Settle (ack / nack / reject) happens inside the process span, as its child span.
"""

POSTMORTEM = """# Post-mortem draft: slow order confirmations, 2026-11-04 (INC-4419)

Status: draft, not agreed. Author: on-call (lbr). Reviewers: checkout team, payments team.

## What happened
Between 18:02 and 18:31 the time from "order placed" to "confirmation e-mail" went from the usual 1-2 s to a p99 of
about 70 s (checkout-api Grafana panel `confirm_e2e_seconds`, which is a histogram from the mailer side, not per job).

## Where the time went (disputed)
- Payments: "the PSP had a 503 burst for 6 minutes, retries were working as designed; this is retry delay".
- Checkout: "the queue depth on `confirmations` peaked at 1.9k (RabbitMQ management UI), so it's queueing; retries
  would not show up as queue depth".
- Nobody could split one job's time into waiting, working and retrying across thousands of jobs: the tracing UI
  shows one trace at a time and the RabbitMQ graphs show depth, not per-message waits.

## Action items
- [ ] lbr: tool that splits every job into queued / working / retry from the collector's trace export.
- [ ] fix chrony on the worker image (wrk timestamps looked off in single traces).
- [ ] decide whether retry queue waits count as "queueing" for the SLO (open).
"""

ONE_JOB_TIMES = None


def craft_one_job(rng):
    """One job (two attempts: PSP 503 on wrk-02, then success on wrk-06) as Lena copied it out with jq: the four
    file lines the collector wrote for it, not in time order."""
    j = Job()
    j.i = -1
    j.trace = "7d3a91c0e45b4f2a9c18e06b5f2d4a73"
    j.api = "api-1"
    j.pub_start = ns_of(2026, 11, 18, 8, 21, 7.402816)
    j.pub_end = ns_of(2026, 11, 18, 8, 21, 7.405139)
    j.msg_id = "6f1c2a9e-3b7d-4c02-9a51-d2e8b0c47f13"
    j.order = "TX-K7M4QZ"
    j.customer = "C-3184227"
    j.email = "jonas.petersen81@example.org"
    j.event = "EV-2611-HAM-0412"
    j.poison = False
    j.srv_span = "9c18e06b5f2d4a73"
    j.pub_span = "00f067aa0ba902b7"
    a1s = ns_of(2026, 11, 18, 8, 21, 7.583412)
    a1e = ns_of(2026, 11, 18, 8, 21, 8.311305)
    a2s = ns_of(2026, 11, 18, 8, 21, 13.343750)
    a2e = ns_of(2026, 11, 18, 8, 21, 13.631750)
    j.attempts = [
        {"host": "wrk-02", "start": a1s, "end": a1e, "n": 1, "redelivered": False, "tag": 18842, "result": "503",
         "settle": "nack", "psp": (a1s + 9_120_000, a1e - 6_250_000, 503)},
        {"host": "wrk-06", "start": a2s, "end": a2e, "n": 2, "redelivered": False, "tag": 17305, "result": "ok",
         "settle": "ack", "psp": (a2s + 7_480_000, a2e - 8_310_000, 200)}]
    j.outcome = "confirmed"
    sp = job_spans(j, rng)
    by_host = {}
    for host, scope, end, s in sp:
        by_host.setdefault(host, []).append((scope, s, end))
    order = ["wrk-06", "api-1", "mailer-1", "wrk-02"]     # export order as found in the file, not time order
    lines = [line_json([(0, h, by_host[h])]) for h in order]
    return "\n".join(lines) + "\n", j


# ---------------------------------------------------------------- main
def main():
    rng = random.Random(SEED)
    jobs = make_jobs(rng)
    simulate(jobs, random.Random(SEED + 1))
    srng = random.Random(SEED + 2)
    spans = []
    for j in jobs:
        spans.extend(job_spans(j, srng))
    spans.extend(noise_spans(random.Random(SEED + 3)))
    batches = export_batches(spans, random.Random(SEED + 4))
    print("jobs", len(jobs), "spans", len(spans), "lines", len(batches), file=sys.stderr)

    truth = {}
    offsets = load_offsets_toml(OFFSETS_TOML)
    wfile(os.path.join(S, "clock_offsets.toml"), OFFSETS_TOML)
    wfile(os.path.join(S, "collector", "otelcol-gateway.yaml"), COLLECTOR_YAML)
    wfile(os.path.join(S, "rabbitmq", "definitions-checkout.json"), json.dumps(TOPOLOGY, indent=2) + "\n")
    wfile(os.path.join(S, "notes", "confirm-worker.md"), WORKER_NOTES)
    wfile(os.path.join(S, "notes", "postmortem-2026-11-04-draft.md"), POSTMORTEM)

    # ---- S1 one job
    text, oj = craft_one_job(random.Random(SEED + 5))
    wfile(os.path.join(S, "one_job.jsonl"), text)
    sp, _ = parse(text.splitlines())
    (jj,) = jobs_of(sp, {})
    p = phases(jj, cap_rule=False, lost_rule=False, split_rule=False)
    truth["s1"] = {"trace_id": oj.trace, "attempts": 2, "outcome": "confirmed", "spans": len(sp),
                   "enqueue": iso_ms(jj["enqueue"]),
                   "attempt1": {"host": "wrk-02", "start": iso_ms(jj["attempts"][0]["start"]),
                                "end": iso_ms(jj["attempts"][0]["end"]), "settle": "nack"},
                   "attempt2": {"host": "wrk-06", "start": iso_ms(jj["attempts"][1]["start"]),
                                "end": iso_ms(jj["attempts"][1]["end"]), "settle": "ack"},
                   "phases": {k: round(p[k], 6) for k in ["queued", "working", "retry", "total"]}}

    # ---- windows
    pub_rec = {j.trace: j.pub_start + skew_ns(j.api) for j in jobs}

    def window_text(win):
        keep_tr = {tr for tr, t in pub_rec.items() if win[0] <= t < win[1]}

        def noise(s):
            return s["name"].startswith("GET ") and win[0] <= int(s["startTimeUnixNano"]) < win[1]
        out = []
        for _t, group in batches:
            ln = line_json(group, (keep_tr, noise))
            if ln:
                out.append(ln)
        return "\n".join(out) + "\n"

    wins = {}
    for name, win in (("window_0900", W0900), ("window_1400", W1400), ("crash_wrk05_1404", WCRASH)):
        txt = window_text(win)
        wfile(os.path.join(S, name + ".jsonl"), txt)
        sp, d = parse(txt.splitlines())
        assert d == 0
        wins[name] = sp
        print(name, len(txt) / 1e6, "MB", file=sys.stderr)

    # ---- S2 (raw clocks, S2 rules: no cap, no lost)
    raw = jobs_of(wins["window_0900"], {})
    s2, rows2 = summary(raw, cap_rule=False, lost_rule=False, split_rule=False)
    small = {h for h in SKEW_US if abs(SKEW_US[h]) < 1000}
    sample = next(j for j, pp in rows2 if pp["attempts"] == 2 and pp["outcome"] == "confirmed"
                  and all(a["host"] in small for a in j["attempts"]))
    ps = phases(sample, cap_rule=False, lost_rule=False, split_rule=False)
    truth["s2"] = {"jobs": s2["jobs"], "jobs_with_retry": s2["jobs_with_retry"], "attempts": s2["attempts"],
                   "working_sum_s": round(sum(pp["working"] + pp["cancelled"] for _, pp in rows2), 6),
                   "raw_queued_sum_s": s2["queued_sum_s"], "raw_total_sum_s": s2["total_sum_s"],
                   "sample_job": {"trace_id": sample["trace"],
                                  **{k: round(ps[k], 6) for k in ["queued", "working", "retry", "total"]}}}

    # ---- S3 (cap rule, raw clocks)
    s3, rows3 = summary(raw, lost_rule=False, split_rule=False)
    four_ok = sum(1 for _, pp in rows3 if pp["attempts"] == 4 and pp["outcome"] == "confirmed")
    dl = next(j for j, pp in rows3 if pp["outcome"] == "dead-lettered")
    pdl = phases(dl, lost_rule=False, split_rule=False)
    truth["s3"] = {"confirmed": s3["confirmed"], "dead_lettered": s3["dead_lettered"], "succeeded_on_4th": four_ok,
                   "cancelled_sum_s": s3["cancelled_sum_s"], "working_sum_s": s3["working_sum_s"],
                   "attempts_hist": {str(n): sum(1 for _, pp in rows3 if pp["attempts"] == n) for n in range(1, 5)},
                   "dead_lettered_job": {"trace_id": dl["trace"], "cancelled": round(pdl["cancelled"], 6),
                                         "working": round(pdl["working"], 6)}}

    # ---- S4 (offsets)
    al = jobs_of(wins["window_0900"], offsets)
    s4, rows4 = summary(al, lost_rule=False, split_rule=False)
    neg_raw = sum(1 for _, pp in rows3 if pp["queued"] < 0)
    w7 = next(j for j, pp in rows4 if pp["attempts"] == 1 and j["attempts"][0]["host"] == "wrk-07"
              and pp["outcome"] == "confirmed")
    w7raw = next(j for j in raw if j["trace"] == w7["trace"])
    truth["s4"] = {"negative_queued_raw": neg_raw,
                   "negative_queued_aligned": sum(1 for _, pp in rows4 if pp["queued"] < 0),
                   "queued_sum_s": s4["queued_sum_s"], "retry_sum_s": s4["retry_sum_s"],
                   "total_sum_s": s4["total_sum_s"], "queued_mean_s": s4["queued_mean_s"],
                   "hosts_without_offset": ["wrk-08"],
                   "wrk07_job": {"trace_id": w7["trace"], "queued_raw": round(phases(w7raw, split_rule=False)["queued"], 6),
                                 "queued": round(phases(w7, split_rule=False)["queued"], 6),
                                 "total": round(phases(w7)["total"], 6)}}
    assert truth["s4"]["negative_queued_aligned"] == 0 and neg_raw > 10

    # ---- S5 crash slice (offsets, all rules)
    cj = jobs_of(wins["crash_wrk05_1404"], offsets)
    s5, rows5 = summary(cj, split_rule=False)
    s5b, _ = summary(cj, lost_rule=False, split_rule=False)
    lostj = [pp for _, pp in rows5 if pp["known"] and pp["lost"] > 0]
    truth["s5"] = {"jobs": s5["jobs"], "known": s5["known"], "unknown": s5["unknown"],
                   "total_mean_s": s5["total_mean_s"], "total_sum_s": s5["total_sum_s"],
                   "zero_filled_mean_s": round(s5["total_sum_s"] / s5["jobs"], 6),
                   "jobs_with_lost_stretch": len(lostj), "lost_sum_s": s5["lost_sum_s"],
                   "queued_sum_s": s5["queued_sum_s"], "queued_sum_without_lost_rule_s": s5b["queued_sum_s"],
                   "unknown_traces": sorted(j["trace"] for j, pp in rows5 if not pp["known"])}

    # ---- S6 compare
    w14 = jobs_of(wins["window_1400"], offsets)
    s6a, _ = summary(al)
    s6b, rows6 = summary(w14)
    n6a, _ = summary(al, split_rule=False)
    n6b, _ = summary(w14, split_rule=False)
    truth["s6"] = {"w0900": s6a, "w1400": s6b, "w0900_unsplit": n6a, "w1400_unsplit": n6b,
                   "delta_mean_unsplit_s": {k: round(n6b[k + "_mean_s"] - n6a[k + "_mean_s"], 6) for k in PH},
                   "delta_mean_s": {k: round(s6b[k + "_mean_s"] - s6a[k + "_mean_s"], 6) for k in PH + ["total"]},
                   "share_pct": {w: {k: round(100 * s[k + "_sum_s"] / s["total_sum_s"], 3) for k in PH}
                                 for w, s in (("w0900", s6a), ("w1400", s6b))}}
    d = truth["s6"]["delta_mean_s"]
    truth["s6"]["grew_most"] = max(PH, key=lambda k: d[k])
    du = truth["s6"]["delta_mean_unsplit_s"]
    truth["s6"]["grew_most_unsplit"] = max(PH, key=lambda k: du[k])

    # ---- S7 tail (window_1400, offsets), nearest rank
    known = [(j, pp) for j, pp in rows6 if pp["known"]]
    tot = [pp["total"] for _, pp in known]
    p99 = nearest_rank(tot, 0.99)
    above = [(j, pp) for j, pp in known if pp["total"] > p99]
    per_w = {}
    for j, pp in above:
        per_w[pp["last_host"]] = per_w.get(pp["last_host"], 0) + 1
    srt = sorted(tot)
    n = len(srt)
    lin = srt[int(math.floor(0.99 * (n - 1)))] + (0.99 * (n - 1) % 1) * (srt[min(n - 1, int(0.99 * (n - 1)) + 1)]
                                                                     - srt[int(0.99 * (n - 1))])
    own = {}
    for h in sorted({pp["last_host"] for _, pp in known}):
        tv = [pp["total"] for _, pp in known if pp["last_host"] == h]
        ph = nearest_rank(tv, 0.99)
        own[h] = {"jobs": len(tv), "p99_s": round(ph, 6), "above": sum(1 for v in tv if v > ph)}
    truth["s7"] = {"n_known": n, "rank": math.ceil(0.99 * n), "p99_s": round(p99, 6), "above": len(above),
                   "above_per_worker": dict(sorted(per_w.items())), "linear_interp_p99_s": round(lin, 6),
                   "above_linear": sum(1 for v in tot if v > lin), "p50_s": round(nearest_rank(tot, 0.5), 6),
                   "per_worker_own_p99": own, "max_s": round(max(tot), 6)}

    # ---- S8 case = the S7 tail jobs, redacted
    cs = {"jobs": len(above)}
    for k in PH + ["total"]:
        cs[k + "_sum_s"] = round(sum(pp[k] for _, pp in above), 6)
    cs["traces"] = sorted(j["trace"] for j, _ in above)
    cs["customer_ids"] = sorted({j["customer"] for j, _ in above})
    cs["emails"] = sorted({j["email"] for j, _ in above})
    cs["dead_lettered"] = sum(1 for _, pp in above if pp["outcome"] == "dead-lettered")
    truth["s8"] = cs

    # ---- S9 day
    day_lines = []
    for _t, group in batches:
        day_lines.append((_t, line_json(group)))
    # three gateway batches written twice (exporter retry after a slow write), ~17:20 local
    dupe_at = [ns_of(2026, 11, 18, 16, 20, 4), ns_of(2026, 11, 18, 16, 21, 30), ns_of(2026, 11, 18, 16, 23, 12)]
    extra = []
    for da in dupe_at:
        k = min(range(len(day_lines)), key=lambda i: abs(day_lines[i][0] - da))
        extra.append((day_lines[k][0] + 3 * NS, day_lines[k][1]))
    day_lines = sorted(day_lines + extra, key=lambda x: x[0])
    sp9, dups = parse(ln for _, ln in day_lines)
    dj = jobs_of(sp9, offsets)
    s9, rows9 = summary(dj)
    s9["duplicate_spans"] = dups
    # files: rotate at 10,000,000 bytes of JSON
    files, cur, size = [], [], 0
    for t, ln in day_lines:
        cur.append(ln)
        size += len(ln) + 1
        if size >= 10_000_000:
            files.append((t, cur))
            cur, size = [], 0
    if cur:
        files.append((DAY1 + 20 * 60 * NS, cur))
    names = []
    for t, _ in files:
        names.append("traces-" + datetime.fromtimestamp(t // NS, UTC).strftime("%Y-%m-%dT%H-%M-%S")
                     + ".%03d.jsonl.zst" % ((t % NS) // 1_000_000))
    # late records: job spans in a later file than their publish span's file
    where = {}
    for fi, (_, lns) in enumerate(files):
        for ln in lns:
            for rs in json.loads(ln)["resourceSpans"]:
                for ss in rs["scopeSpans"]:
                    for s in ss["spans"]:
                        where.setdefault(s["traceId"], set()).add(fi)
    split_jobs = sum(1 for j in dj if len(where.get(j["trace"], ())) > 1)
    s9.update({"files": len(files), "split_jobs": split_jobs,
               "raw_mb": round(sum(len(ln) + 1 for _, ln in day_lines) / 1e6, 1)})
    truth["s9"] = s9
    print("day", s9["files"], "files", s9["raw_mb"], "MB, split jobs", split_jobs, file=sys.stderr)

    # ---- S10 recipe = window_1400 + offsets + p99 tail
    truth["s10"] = {"window": "window_1400", "tail_jobs": len(above), "p99_s": round(p99, 6),
                    "tail_total_sum_s": cs["total_sum_s"], "tail_queued_sum_s": cs["queued_sum_s"],
                    "jobs": s6b["jobs"], "unknown": s6b["unknown"]}

    # ---- check inputs: window_0900 with one span end edited (for the recipe's changed-input check)
    lines14 = window_text(W0900).splitlines()
    k = len(lines14) // 2
    d14 = json.loads(lines14[k])
    s0 = d14["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
    s0["endTimeUnixNano"] = str(int(s0["endTimeUnixNano"]) + 250_000_000)
    lines14[k] = json.dumps(d14, separators=(",", ":"))
    wfile(os.path.join(CI, "window_0900.jsonl"), "\n".join(lines14) + "\n")

    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "truth.json"), "w") as f:
        json.dump(truth, f, indent=1, sort_keys=True)
        f.write("\n")

    if "--day" in sys.argv:
        from compression import zstd
        dd = os.path.join(S, "day-2026-11-18")
        os.makedirs(dd, exist_ok=True)
        for nm, (_, lns) in zip(names, files):
            data = ("\n".join(lns) + "\n").encode()
            with open(os.path.join(dd, nm), "wb") as f:
                f.write(zstd.compress(data, level=3))
        print("libzstd", zstd.zstd_version, file=sys.stderr)


if __name__ == "__main__":
    main()
