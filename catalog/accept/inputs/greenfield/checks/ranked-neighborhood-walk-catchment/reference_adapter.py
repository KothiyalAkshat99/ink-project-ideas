# Reference CLI adapter for walkshed (ranked-neighborhood-walk-catchment), hand-written 2026-12-11 against the idea
# file's "Test surface". No build exists yet: a worked example for the check_adapter LLM; every subcommand and flag
# below is a GUESS.
import os

BUILD = "cargo build --release --offline"
EXE = "./target/release/walkshed"
ENV = {"CARGO_NET_OFFLINE": "true"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _base(osm, services=None):
    a = ["--osm", osm]
    return a + (["--services", services] if services else [])


def act_graph_summary(ctx, osm):
    return _both(ctx.run([EXE, "graph", osm], env=ENV))


def act_catchment(ctx, osm, services, minutes, profile, at=None, **kw):
    a = [EXE, "catchment"] + _base(osm, services) + ["--from", kw["from"], "--minutes", str(minutes),
                                                     "--profile", profile]
    if at:
        a += ["--at", at]
    return _both(ctx.run(a, env=ENV))


def act_catchment_geojson(ctx, osm, services, minutes, profile, **kw):
    out = os.path.join(ctx.out, "catchment.geojson")
    r = ctx.run([EXE, "catchment"] + _base(osm, services) + ["--from", kw["from"], "--minutes", str(minutes),
                                                              "--profile", profile, "--geojson", out], env=ENV)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("out") or "") + (r.get("err") or "")
    return r


def act_lost_addresses(ctx, osm, services, addresses, minutes, address=None, **kw):
    a = [EXE, "why"] + _base(osm, services) + ["--addresses", addresses, "--from", kw["from"],
                                               "--minutes", str(minutes)]
    if address:
        a += ["--address", address]
    return _both(ctx.run(a, env=ENV))


def act_population(ctx, osm, services, grid, kind, minutes, profile):
    return _both(ctx.run([EXE, "population"] + _base(osm, services) + ["--grid", grid, "--kind", kind,
                                                                       "--minutes", str(minutes), "--profile", profile],
                         env=ENV))


def act_scenario_population(ctx, osm, services, grid, kind, minutes, scenarios, report):
    sdir = os.path.join(ctx.out, "scenarios")
    for sc in scenarios:
        a = [EXE, "scenario", "save", sc["name"], "--dir", sdir]
        if sc.get("move"):
            a += ["--move", "%s=%s" % (sc["move"]["service"], sc["move"]["node"])]
        for w in sc.get("close_ways") or []:
            a += ["--close-way", str(w)]
        ctx.run(a, env=ENV)
    out = []
    for prof in ("foot", "wheelchair_verified"):
        a = [EXE, "population"] + _base(osm, services) + ["--grid", grid, "--kind", kind, "--minutes", str(minutes),
                                                          "--profile", prof]
        if report != "baseline":
            a += ["--scenario", os.path.join(sdir, report + ".json")]
        r = ctx.run(a, env=ENV)
        out.append((r.get("out") or "") + (r.get("err") or ""))
    r["result"] = "\n".join(out)
    return r


def act_town_run(ctx, osm, services, grid, minutes):
    return _both(ctx.run([EXE, "town"] + _base(osm, services) + ["--grid", grid, "--minutes", str(minutes)],
                         env=ENV, timeout=300))


def act_worksheet(ctx, osm, services, grid, kind, minutes):
    out = os.path.join(ctx.out, "worksheet.csv")
    r = ctx.run([EXE, "worksheet"] + _base(osm, services) + ["--grid", grid, "--kind", kind,
                                                             "--minutes", str(minutes), "-o", out], env=ENV)
    text = ctx.read(out) if os.path.exists(out) else (r.get("out") or "") + (r.get("err") or "")
    for f in ctx.files():
        if f.endswith((".md", ".txt")):
            text += "\n" + ctx.read(os.path.join(ctx.out, f))
    r["result"] = text
    return r


def act_read_readme(ctx):
    return _both(ctx.run(["cat", "README.md"]))


def act_run_tests(ctx):
    return ctx.run(["cargo", "test", "--offline"], env=ENV, timeout=900)
