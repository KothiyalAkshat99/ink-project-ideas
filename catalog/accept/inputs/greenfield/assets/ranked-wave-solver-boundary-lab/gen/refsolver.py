"""Reference leapfrog solver for wavelab truth (QA side only; stdlib, IEEE double, no FMA).

Implements exactly the scheme of Lucía's notes (samples/metnum/apuntes/tema4_*.txt, tema5_*, tema6_*):
  dx = L/(nx-1); dt0 = cfl*dx/cmax (or dt given); nsteps = ceil(t_end/dt0); dt = t_end/nsteps
  u^{n+1}_i = 2u^n_i - u^{n-1}_i + C_i^2 (u^n_{i+1} - 2u^n_i + u^n_{i-1}),  C_i = c_i dt/dx
  start (zero velocity): u^1 = u^0 + 0.5 C_i^2 lap(u^0); travelling pulse: u^1 from the exact shifted pulse
  fixed: u = 0; free: ghost u_{-1} = u_1; Mur (1st order): u_0^{n+1} = u_1^n + (C-1)/(C+1) (u_1^{n+1} - u_0^n)
  sponge: u_tt + s(x) u_t = c^2 u_xx, s = S (d/W)^2, centred u_t; the outer node of a sponge is fixed
  node on a speed interface: c^2 = mean of both sides
  energy E^n = sum_i dx/2 ((u^{n+1}_i-u^{n-1}_i)/(2dt))^2 + sum_{i<N} dx/2 cbar^2 ((u^n_{i+1}-u^n_i)/dx)^2
"""
import math


class ScenarioError(Exception):
    pass


def parse_ini(text, legacy=False):
    """Return {section: {key: value-string}} plus line numbers; ';' and '#' start comments."""
    out, lines, sec = {}, {}, None
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.split(";", 1)[0].split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            sec = line[1:-1].strip().lower()
            out.setdefault(sec, {})
            continue
        if "=" not in line or sec is None:
            raise ScenarioError(f"line {no}: cannot read {raw!r}")
        k, v = line.split("=", 1)
        out[sec][k.strip().lower()] = v.strip()
        lines[(sec, k.strip().lower())] = no
    return out, lines


def _nums(v):
    return [float(t) for t in v.replace(",", " ").split()]


NEW_KEYS = {
    "grid": {"length", "nx"},
    "time": {"cfl", "dt", "t_end", "snapshots"},
    "medium": {"c", "c_left", "c_right", "interface"},
    "pulse": {"shape", "amplitude", "center", "width", "direction"},
    "boundary": {"left", "right", "sponge_width", "sponge_strength"},
    "sensors": {"x"},
    "report": {"energy_after"},
}


def scenario_from_ini(text):
    d, lines = parse_ini(text)
    for sec, keys in d.items():
        if sec not in NEW_KEYS:
            raise ScenarioError(f"unknown section [{sec}]")
        for k in keys:
            if k not in NEW_KEYS[sec]:
                raise ScenarioError(f"line {lines[(sec, k)]}: unknown key {k!r} in [{sec}]")
    g = d.get("grid", {})
    if "nx" not in g:
        raise ScenarioError("missing key nx in [grid]")
    t, m, p, b = d.get("time", {}), d.get("medium", {}), d.get("pulse", {}), d.get("boundary", {})
    sc = {
        "L": float(g.get("length", "1.0")), "nx": int(g["nx"]),
        "cfl": float(t["cfl"]) if "cfl" in t else None, "dt": float(t["dt"]) if "dt" in t else None,
        "t_end": float(t["t_end"]), "snapshots": _nums(t.get("snapshots", "")),
        "shape": p.get("shape", "gaussian"), "A": float(p.get("amplitude", "1.0")),
        "x0": float(p.get("center", "0.5")), "w": float(p.get("width", "0.05")),
        "direction": p.get("direction", "split"),
        "left": b.get("left", "fixed"), "right": b.get("right", "fixed"),
        "sponge_W": float(b.get("sponge_width", "0")), "sponge_S": float(b.get("sponge_strength", "0")),
        "sensors": _nums(d.get("sensors", {}).get("x", "")),
        "energy_after": float(d["report"]["energy_after"]) if "energy_after" in d.get("report", {}) else None,
    }
    if "c_left" in m:
        sc["c"] = (float(m["c_left"]), float(m["c_right"]), float(m["interface"]))
    else:
        sc["c"] = (float(m.get("c", "1.0")),)
    if sc["nx"] < 3:
        raise ScenarioError("nx must be at least 3")
    if sc["w"] <= 0:
        raise ScenarioError("width must be positive")
    return sc


LEGACY_BC = {"fijo": "fixed", "libre": "free", "absorbente": "mur"}


def scenario_from_legacy(text):
    """2023 files: [malla] longitud, celdas (intervals); [tiempo] courant, t_final, instantes (space list);
    [pulso] centro, anchura (FWHM), amplitud; [contorno] izquierdo, derecho; [medio] velocidad."""
    d, _ = parse_ini(text, legacy=True)
    fwhm = float(d["pulso"]["anchura"])
    return {
        "L": float(d["malla"]["longitud"]), "nx": int(d["malla"]["celdas"]) + 1,
        "cfl": float(d["tiempo"]["courant"]), "dt": None, "t_end": float(d["tiempo"]["t_final"]),
        "snapshots": _nums(d["tiempo"].get("instantes", "")), "shape": "gaussian",
        "A": float(d["pulso"].get("amplitud", "1.0")), "x0": float(d["pulso"]["centro"]),
        "w": fwhm / (2.0 * math.sqrt(math.log(2.0))), "direction": "split",
        "left": LEGACY_BC[d["contorno"]["izquierdo"]], "right": LEGACY_BC[d["contorno"]["derecho"]],
        "sponge_W": 0.0, "sponge_S": 0.0, "sensors": [], "energy_after": None,
        "c": (float(d.get("medio", {}).get("velocidad", "1.0")),),
    }


def time_grid(sc, cmax, dx):
    dt0 = sc["dt"] if sc["dt"] is not None else sc["cfl"] * dx / cmax
    n = math.ceil(sc["t_end"] / dt0 - 1e-9)
    dt = sc["t_end"] / n
    return dt, n, cmax * dt / dx


def run1d(sc, force=False, blowup_factor=1000.0):
    L, nx = sc["L"], sc["nx"]
    N = nx - 1
    dx = L / N
    x = [i * dx for i in range(nx)]
    if len(sc["c"]) == 1:
        c2 = [sc["c"][0] ** 2] * nx
    else:
        cl, cr, xi = sc["c"]
        c2 = []
        for xx in x:
            if abs(xx - xi) <= 1e-9 * L:
                c2.append(0.5 * (cl * cl + cr * cr))
            else:
                c2.append(cl * cl if xx < xi else cr * cr)
    cmax = math.sqrt(max(c2))
    dt, nsteps, courant = time_grid(sc, cmax, dx)
    res = {"dx": dx, "dt": dt, "nsteps": nsteps, "courant": courant, "x": x}
    if courant > 1.0 + 1e-12 and not force:
        res["refused"] = True
        return res
    C2 = [cc * dt * dt / (dx * dx) for cc in c2]
    sig = [0.0] * nx
    W, S = sc["sponge_W"], sc["sponge_S"]
    for i, xx in enumerate(x):
        if sc["right"] == "sponge" and xx > L - W:
            sig[i] = S * ((xx - (L - W)) / W) ** 2
        if sc["left"] == "sponge" and xx < W:
            sig[i] = S * ((W - xx) / W) ** 2
    A, x0, w = sc["A"], sc["x0"], sc["w"]
    f = lambda s: A * math.exp(-((s - x0) / w) ** 2)
    u0 = [f(xx) for xx in x]
    for side, idx in (("left", 0), ("right", N)):
        if sc[side] in ("fixed", "sponge"):
            u0[idx] = 0.0
    if sc["direction"] in ("right", "left"):
        cpulse = math.sqrt(c2[min(range(nx), key=lambda i: abs(x[i] - x0))])
        sgn = 1.0 if sc["direction"] == "right" else -1.0
        u1 = [f(xx - sgn * cpulse * dt) for xx in x]
        for side, idx in (("left", 0), ("right", N)):
            if sc[side] in ("fixed", "sponge"):
                u1[idx] = 0.0
    else:
        u1 = [0.0] * nx
        for i in range(1, N):
            u1[i] = u0[i] + 0.5 * C2[i] * (u0[i + 1] - 2.0 * u0[i] + u0[i - 1])
        _bc(sc, u1, u0, None, C2, N, start=True)
    snaps = {}
    want = {round(t / dt): t for t in sc["snapshots"]}
    if 0 in want:
        snaps[want[0]] = list(u0)
    if 1 in want:
        snaps[want[1]] = list(u1)
    si = [round(s / dx) for s in sc["sensors"]]
    traces = {s: [(0.0, u0[k]), (dt, u1[k])] for s, k in zip(sc["sensors"], si)}
    cbar2 = [0.5 * (c2[i] + c2[i + 1]) for i in range(N)]

    def energy(up, u, un):
        kin = sum((un[i] - up[i]) ** 2 for i in range(nx)) / (4.0 * dt * dt)
        pot = sum(cbar2[i] * (u[i + 1] - u[i]) ** 2 for i in range(N)) / (dx * dx)
        return 0.5 * dx * (kin + pot)

    up, u = u0, u1
    energies = {}
    e_after = round(sc["energy_after"] / dt) if sc["energy_after"] else None
    blow = None
    for n in range(1, nsteps):
        un = [0.0] * nx
        for i in range(1, N):
            lap = u[i + 1] - 2.0 * u[i] + u[i - 1]
            if sig[i] == 0.0:
                un[i] = 2.0 * u[i] - up[i] + C2[i] * lap
            else:
                s = 0.5 * sig[i] * dt
                un[i] = (2.0 * u[i] - (1.0 - s) * up[i] + C2[i] * lap) / (1.0 + s)
        _bc(sc, un, u, up, C2, N)
        if n == 1 or n == e_after:
            energies[n] = energy(up, u, un)
        up, u = u, un
        if n + 1 in want:
            snaps[want[n + 1]] = list(u)
        for s, k in zip(sc["sensors"], si):
            traces[s].append(((n + 1) * dt, u[k]))
        m = max(abs(v) for v in u)
        if not math.isfinite(m) or m > blowup_factor * A:
            blow = n + 1
            break
    res.update(snaps=snaps, traces=traces, energies=energies, blowup_step=blow)
    if e_after and 1 in energies and e_after in energies:
        res["reflected_fraction"] = energies[e_after] / energies[1]
    return res


def _bc(sc, un, u, up, C2, N, start=False):
    for side, b, nb in (("left", 0, 1), ("right", N, N - 1)):
        kind = sc[side]
        if kind in ("fixed", "sponge"):
            un[b] = 0.0
        elif kind == "free":
            if start:
                un[b] = u[b] + 0.5 * C2[b] * 2.0 * (u[nb] - u[b])
            else:
                un[b] = 2.0 * u[b] - up[b] + C2[b] * 2.0 * (u[nb] - u[b])
        elif kind in ("mur", "mur_textbook"):
            C = math.sqrt(C2[b])
            k = (C - 1.0) / (C + 1.0) if kind == "mur" else (1.0 - C) / (1.0 + C)
            un[b] = u[nb] + k * (un[nb] - u[b])
        else:
            raise ScenarioError(f"unknown boundary {kind!r}")


def run2d_mode(L, nx, cfl, t_end, c=1.0, sensor=(0.5, 0.5), init="mode11", A=1.0, x0=0.5, y0=0.5, w=0.08):
    """Square membrane, fixed edges, 5-point leapfrog, zero-velocity Taylor start. Returns trace at sensor."""
    N = nx - 1
    dx = L / N
    dt0 = cfl * dx / c
    n = math.ceil(t_end / dt0 - 1e-9)
    dt = t_end / n
    C2 = (c * dt / dx) ** 2
    if init == "mode11":
        u0 = [[math.sin(math.pi * i * dx / L) * math.sin(math.pi * j * dx / L) for j in range(nx)] for i in range(nx)]
    else:
        u0 = [[A * math.exp(-(((i * dx - x0) ** 2 + (j * dx - y0) ** 2) / (w * w))) for j in range(nx)] for i in range(nx)]
    for k in range(nx):
        u0[0][k] = u0[N][k] = u0[k][0] = u0[k][N] = 0.0
    u1 = [[0.0] * nx for _ in range(nx)]
    for i in range(1, N):
        for j in range(1, N):
            lap = u0[i + 1][j] + u0[i - 1][j] + u0[i][j + 1] + u0[i][j - 1] - 4.0 * u0[i][j]
            u1[i][j] = u0[i][j] + 0.5 * C2 * lap
    si, sj = round(sensor[0] / dx), round(sensor[1] / dx)
    tr = [(0.0, u0[si][sj]), (dt, u1[si][sj])]
    up, u = u0, u1
    for s in range(1, n):
        un = [[0.0] * nx for _ in range(nx)]
        for i in range(1, N):
            ui, uim, uip, upi, uni = u[i], u[i - 1], u[i + 1], up[i], un[i]
            for j in range(1, N):
                lap = uip[j] + uim[j] + ui[j + 1] + ui[j - 1] - 4.0 * ui[j]
                uni[j] = 2.0 * ui[j] - upi[j] + C2 * lap
        up, u = u, un
        tr.append(((s + 1) * dt, u[si][sj]))
    return {"dx": dx, "dt": dt, "nsteps": n, "courant": c * dt / dx, "trace": tr}
