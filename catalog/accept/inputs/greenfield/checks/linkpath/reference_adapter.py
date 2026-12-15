# Reference CLI adapter for linkpath, hand-written 2026-12-12 against the idea file's "Test surface"
# (`linkpath elev|summary|profile|clear|at|chart|heights|uls near|uls show|uls colo|screen|geo|sites import|plan|refresh|pcn`).
# No build exists yet: a worked example for the check_adapter LLM; every flag is a GUESS.
import os

BUILD = "cargo build --release --offline"
EXE = "./target/release/linkpath"
ENV = {"CARGO_NET_OFFLINE": "true"}


def smoke(ctx):
    return ctx.run([EXE, "--help"], env=ENV)


def _both(r):
    r["result"] = (r.get("out") or "") + (r.get("err") or "")
    return r


def _sites(sites):
    a = []
    for s in sites or []:
        a += ["--sites", s]
    return a


def act_elevation(ctx, tiles, lat, lon):
    return _both(ctx.run([EXE, "elev", "--tiles", tiles, "--", str(lat), str(lon)], env=ENV))


def act_path_summary(ctx, links, sites, tiles):
    return _both(ctx.run([EXE, "summary", links, "--tiles", tiles] + _sites(sites), env=ENV))


def act_profile(ctx, link, links, sites, tiles):
    out = os.path.join(ctx.out, f"{link}_profile.csv")
    r = ctx.run([EXE, "profile", links, link, "--tiles", tiles, "-o", out] + _sites(sites), env=ENV)
    r["result"] = (ctx.read(out) if os.path.exists(out) else "") + (r.get("out") or "") + (r.get("err") or "")
    return r


def act_clearance(ctx, link, links, sites, tiles, criteria):
    a = [EXE, "clear", links] + ([] if link == "all" else [link])
    return _both(ctx.run(a + ["--tiles", tiles, "--criteria", criteria] + _sites(sites), env=ENV))


def act_point_detail(ctx, link, km, links, sites, tiles, criteria):
    return _both(ctx.run([EXE, "at", links, link, str(km), "--tiles", tiles, "--criteria", criteria] + _sites(sites), env=ENV))


def act_profile_chart(ctx, link, links, sites, tiles, criteria):
    out = os.path.join(ctx.out, f"{link}.svg")
    r = ctx.run([EXE, "chart", links, link, "--tiles", tiles, "--criteria", criteria, "-o", out] + _sites(sites), env=ENV)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r


def act_min_heights(ctx, link, mode, links, sites, tiles, criteria, height=None, towers=None):
    a = [EXE, "heights", links, link, "--tiles", tiles, "--criteria", criteria] + _sites(sites)
    a += {"equal": ["--equal"], "fix_a": ["--fix-a", str(height)], "fix_b": ["--fix-b", str(height)],
          "min_total": ["--min-total"]}[mode]
    a += ["--towers", towers] if towers else []
    return _both(ctx.run(a, env=ENV))


def act_uls_near(ctx, uls, site, sites, radius_km):
    return _both(ctx.run([EXE, "uls", "near", uls, site, "--radius-km", str(radius_km)] + _sites(sites), env=ENV))


def act_uls_licence(ctx, uls, call_sign):
    return _both(ctx.run([EXE, "uls", "show", uls, call_sign], env=ENV))


def act_colocated(ctx, uls, sites, within_m):
    return _both(ctx.run([EXE, "uls", "colo", uls, "--within-m", str(within_m)] + _sites(sites), env=ENV))


def act_screen(ctx, link, links, sites, channels, equipment, config, uls, options=None):
    a = [EXE, "screen", links] + ([] if link == "all" else [link])
    a += ["--channels", channels, "--equipment", equipment, "--config", config, "--uls", uls] + _sites(sites)
    return _both(ctx.run(a + list(options or []), env=ENV))


def act_geodesy(ctx, **kw):
    a = [EXE, "geo", kw["from"]]
    if kw.get("to"):
        a += [kw["to"]]
    else:
        a += ["--azimuth", str(kw["azimuth_deg"]), "--km", str(kw["km"])]
    return _both(ctx.run(a, env=ENV))


def act_import_sites(ctx, file, sites):
    return _both(ctx.run([EXE, "sites", "import", file, "--dry-run"] + _sites(sites), env=ENV))


def act_plan_run(ctx, links, sites, tiles, criteria, equipment, config, uls):
    out = os.path.join(ctx.out, "plan_hits.csv")
    r = ctx.run([EXE, "plan", links, "--tiles", tiles, "--criteria", criteria, "--equipment", equipment, "--config", config,
                 "--uls", uls, "-o", out] + _sites(sites), env=ENV, timeout=400)
    r["result"] = (r.get("out") or "") + (ctx.read(out) if os.path.exists(out) else "")
    return r


def act_refresh(ctx, baseline, dailies, links, sites, channels, equipment, config):
    a = [EXE, "refresh", baseline] + list(dailies)
    for lf in links:
        a += ["--plan", lf]
    a += ["--channels", channels, "--equipment", equipment, "--config", config] + _sites(sites)
    return _both(ctx.run(a, env=ENV, timeout=400))


def act_pcn_sheet(ctx, link, links, sites, tiles, criteria, channels, equipment, towers=None):
    out = os.path.join(ctx.out, f"pcn_{link}.md")
    a = [EXE, "pcn", links, link, "--tiles", tiles, "--criteria", criteria, "--channels", channels, "--equipment",
         equipment, "-o", out] + _sites(sites) + (["--towers", towers] if towers else [])
    r = ctx.run(a, env=ENV)
    r["result"] = ctx.read(out) if os.path.exists(out) else (r.get("err") or "")
    return r
