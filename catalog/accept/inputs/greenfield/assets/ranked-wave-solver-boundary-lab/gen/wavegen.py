"""Generate Lucía's metnum/ folder (samples), the hidden check inputs and the truth for wavelab.

python3 -I gen/wavegen.py --out <assets dir>     (stdlib only; deterministic, no randomness needed except the seeded
                                                   student-name order, seed 3141)
Writes samples/metnum/..., check_inputs/..., truth/truth.json and truth/*.csv.
"""
import argparse
import json
import math
import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refsolver as R  # noqa: E402

FILES = {}


def put(rel, text):
    FILES[rel] = text if text.endswith("\n") else text + "\n"


def csv_xu(x, u, head=("x", "u")):
    lines = [",".join(head)]
    lines += ["%.10e,%.10e" % (a, b) for a, b in zip(x, u)]
    return "\n".join(lines) + "\n"


def csv_trace(tr):
    return "t,u\n" + "".join("%.10e,%.10e\n" % (t, v) for t, v in tr)


# ----------------------------------------------------------------------------------------------- notes (Spanish)
NOTES_LEAPFROG = r"""MÉTODOS NUMÉRICOS II — Tema 4: la ecuación de ondas 1-D (apuntes de clase, L. Ferrer)
=====================================================================================

Problema:  u_tt = c(x)^2 u_xx   en 0 <= x <= L,  0 < t <= t_end

Malla
  nx puntos INCLUIDOS los dos extremos:  dx = L / (nx - 1),  x_i = i dx,  i = 0..nx-1
  Paso de tiempo: dt0 = cfl * dx / c_max   (o el dt que dé el fichero, si lo da)
  Para que t_end sea un número entero de pasos:  nsteps = ceil(t_end / dt0),  dt = t_end / nsteps
  (dt solo puede bajar, nunca subir: así el número de Courant real nunca supera el pedido)
  Courant real:  C = c_max dt / dx

Esquema leapfrog (diferencias centradas, 2º orden en x y t)
  u_i^{n+1} = 2 u_i^n - u_i^{n-1} + C_i^2 ( u_{i+1}^n - 2 u_i^n + u_{i-1}^n ),     C_i = c_i dt / dx

Arranque (necesitamos dos niveles):
  * pulso en reposo (velocidad inicial nula, "direction = split"):
        u_i^1 = u_i^0 + (1/2) C_i^2 ( u_{i+1}^0 - 2 u_i^0 + u_{i-1}^0 )        (Taylor, 2º orden)
  * pulso viajero ("direction = right" / "left"): el segundo nivel se toma de la solución exacta,
        u_i^1 = f(x_i - c dt)   (derecha)      u_i^1 = f(x_i + c dt)   (izquierda)
    con c la velocidad del medio donde está el centro del pulso.

Pulso gaussiano:   f(x) = A exp( -((x - x0)/w)^2 )     (w NO es la anchura a media altura)
Solución exacta (d'Alembert), pulso en reposo y cuerda infinita:
        u(x,t) = 1/2 [ f(x - ct) + f(x + ct) ]

Salida que quiero: un CSV por instante pedido, dos columnas "x,u" con cabecera, que gnuplot lee con
  set datafile separator ','   ;  plot 'u_t0.2000.csv' using 1:2 with lines
Los instantes que no caen en la malla se toman en el paso más cercano: n = round(t / dt).
Mientras no haya contornos (tema 4.2), los extremos se mantienen a cero.

Ejemplo de clase: nx = 401, cfl = 0.9, t_end = 0.3  ->  dt0 = 0.00225, nsteps = 134, dt = 0.0022388...
"""

NOTES_BOUNDARIES = r"""MÉTODOS NUMÉRICOS II — Tema 4.2: condiciones de contorno (apuntes, L. Ferrer)
==========================================================================

Extremo fijo (Dirichlet):  u_0^n = 0 para todo n  (igual en x = L).
   El pulso vuelve INVERTIDO.  Cuerda fija-fija, pulso en reposo centrado: en t = L/c  u(x) = -u(x,0).

Extremo libre (Neumann, u_x = 0): nodo fantasma u_{-1} = u_1, así que en el borde
   u_0^{n+1} = 2 u_0^n - u_0^{n-1} + C_0^2 * 2 ( u_1^n - u_0^n )
   arranque:  u_0^1 = u_0^0 + (1/2) C_0^2 * 2 ( u_1^0 - u_0^0 )
   (y lo simétrico en x = L con u_{N-1}).  El pulso vuelve DERECHO, sin invertir.

Cuerda libre-libre: en t = L/c  u(x) = +u(x,0).
Fija a la izquierda, libre a la derecha: el periodo es 4L/c, no 2L/c (pregunta de examen de enero).

Ficheros: sección [boundary] con  left = fixed | free   y   right = fixed | free
"""

NOTES_ABSORBING = r"""MÉTODOS NUMÉRICOS II — Tema 5: contornos absorbentes (apuntes, L. Ferrer)
=====================================================================

Para la práctica comparamos cuatro contornos a la derecha: fixed, free, mur (Mur de primer orden) y sponge.

Capa esponja ("sponge"): en la franja de anchura W pegada al borde se añade amortiguamiento
      u_tt + s(x) u_t = c^2 u_xx ,     s(x) = S (d / W)^2 ,   d = distancia dentro de la franja
   con u_t centrada:  (u^{n+1} - u^{n-1}) / (2 dt).  Despejando:
      u_i^{n+1} = [ 2 u_i^n - (1 - s_i dt/2) u_i^{n-1} + C_i^2 (u_{i+1}^n - 2u_i^n + u_{i-1}^n) ] / (1 + s_i dt/2)
   El nodo exterior de la esponja se deja fijo (u = 0).
   Fichero:  right = sponge,  sponge_width = W,  sponge_strength = S

Mur de primer orden: ver el libro (copiado en libro_mur_p214.txt). OJO: los alumnos del año pasado
   copiaron esa fórmula tal cual y "absorbía" muy mal. No me fío de ella; hay que deducirla bien
   de la condición unidireccional u_t + c u_x = 0 (en x = L) y comprobarla.

Energía discreta (la que quiero ver en el informe), en el paso n:
      E^n = sum_i  dx/2 * ( (u_i^{n+1} - u_i^{n-1}) / (2 dt) )^2
          + sum_{i=0}^{N-1}  dx/2 * cbar_i^2 * ( (u_{i+1}^n - u_i^n) / dx )^2 ,     cbar_i^2 = (c_i^2 + c_{i+1}^2)/2
Fracción de energía reflejada:  E^{n_after} / E^1 ,   n_after = round(energy_after / dt)
   con energy_after (sección [report]) un instante en el que el pulso ya debería haber salido por la derecha.
   fixed y free: ~1 (todo vuelve).  Un buen absorbente: casi 0.
"""

BOOK_MUR = r"""[Transcrito del libro de texto de la asignatura, cap. 7, p. 214 -- fotocopia que tienen los alumnos]

7.4 Contorno absorbente de Mur

Discretizando la ecuación unidireccional  u_t + c u_x = 0  en el punto x_{N-1/2}, t^{n+1/2} se obtiene,
para el borde derecho,

      u_N^{n+1} = u_{N-1}^n + ((1 - C) / (1 + C)) ( u_{N-1}^{n+1} - u_N^n ),        C = c dt / dx      (7.31)

y la expresión análoga en el borde izquierdo.  Con C = 1 la absorción es exacta en una dimensión.

[nota a lápiz: con C = 1 sale bien... ¿y con C = 0.5?]
"""

NOTES_INTERFACE = r"""MÉTODOS NUMÉRICOS II — Tema 6: dos medios (apuntes, L. Ferrer)
=========================================================

Cuerda con la misma tensión T y densidad distinta a cada lado: c1 a la izquierda, c2 a la derecha.
Impedancia Z = T / c.  Para el desplazamiento:
      reflexión     R = (Z1 - Z2)/(Z1 + Z2) = (c2 - c1)/(c2 + c1)
      transmisión   T = 2 Z1/(Z1 + Z2)      = 2 c2/(c1 + c2)
Energía: fracción reflejada R^2, transmitida 1 - R^2  (comprobad que suman 1).
   c1 = 1, c2 = 2  ->  R = 1/3,  T = 4/3,  R^2 = 1/9
   c1 = 2, c2 = 1  ->  R = -1/3 (invertido), T = 2/3
El pulso transmitido es más ANCHO (doble con c2 = 2c1) y por eso puede ser más alto sin violar la energía.

Discretización: c_i en cada nodo; el esquema es el mismo con C_i = c_i dt/dx.
   El dt lo marca el medio más rápido (c_max).
   Si un nodo cae JUSTO en la interfaz, se toma c^2 = media de c1^2 y c2^2.
   En la energía, cbar_i^2 = (c_i^2 + c_{i+1}^2)/2.
Fichero: [medium]  c_left = ..., c_right = ..., interface = ...
"""

GP_TRACES = r"""# trazas.gp -- lo que uso en clase para las trazas de sensores (L. Ferrer)
set datafile separator ','
set key autotitle columnhead
set xlabel 't'
set ylabel 'u'
set grid
plot 'sensor_x0.3000.csv' using 1:2 with lines lw 2, \
     'sensor_x0.7000.csv' using 1:2 with lines lw 2
pause -1
"""

GP_SPACETIME = r"""# espaciotiempo.gp -- diagrama espacio-tiempo a partir de la matriz (L. Ferrer, 2022)
# lo hacía con la salida del Fortran (una fila por paso); con el programa nuevo quiero directamente un PNG
set view map
set palette defined (-1 'blue', 0 'white', 1 'red')
set cbrange [-1:1]
set xlabel 'x (punto de malla)'
set ylabel 'paso de tiempo'
plot 'espaciotiempo.dat' matrix with image
pause -1
"""

LEEME_2023 = r"""Curso 2023/24 -- escenarios de la práctica de ondas (programa antiguo, el que se perdió con el disco del lab)
---------------------------------------------------------------------------------------------------------------
Formato antiguo (claves en castellano):
  [malla]    longitud = L ;  celdas = número de INTERVALOS (no de puntos)
  [tiempo]   courant = número de Courant pedido ;  t_final ;  instantes = lista separada por espacios
  [pulso]    centro ; anchura = anchura a MEDIA ALTURA (FWHM) del gaussiano ; amplitud
  [contorno] izquierdo / derecho = fijo | libre | absorbente   (absorbente = Mur de primer orden)
  [medio]    velocidad (si falta, 1)
El dt se ajustaba igual que ahora (t_final = número entero de pasos) y el pulso siempre arrancaba en reposo.
Salidas en salidas/<nombre>_t<instante con 4 decimales>.csv, "x,u", formato %.10e.
Solo conservo dos de las salidas; las demás se quedaron en el disco.
"""

PRACTICA3 = r"""MÉTODOS NUMÉRICOS II — Práctica 3: convergencia y membrana 2-D
================================================================

Parte A (convergencia).  Con convergencia.ini (pulso en reposo, fija-fija, t_end = 0.3, antes de que el pulso
llegue a los extremos) ejecutad con nx = 101, 201 y 401 manteniendo cfl = 0.5.
  Error: norma del máximo contra la solución exacta de d'Alembert en t_end,  e_h = max_i |u_i - u_exacta(x_i)|
  Orden observado entre dos mallas consecutivas:  p = log2( e_h / e_{h/2} )
  Esperamos p ~ 2.

Parte B (membrana).  Cuadrado [0,L]x[0,L], bordes fijos, misma malla en x e y (dx = dy):
      u_ij^{n+1} = 2u_ij^n - u_ij^{n-1} + C^2 ( u_{i+1,j} + u_{i-1,j} + u_{i,j+1} + u_{i,j-1} - 4u_ij )^n
  Arranque en reposo como en 1-D (con el laplaciano de 5 puntos).
  Estabilidad: C = c dt/dx <= 1/sqrt(2) en 2-D.  Un cfl mayor se rechaza (también con 0.75, que en 1-D valía).
  Modo (1,1):  u(x,y,0) = sin(pi x/L) sin(pi y/L)  ->  u(L/2, L/2, t) = cos(c pi sqrt(2) t / L)
  Ficheros:  [grid] dimensions = 2 ;  [pulse] shape = mode, mode = 1 1  (o gaussian con center = x y) ;
             [sensors] xy = x y   (traza t,u en ese punto)
"""

GUION = r"""Guion de la práctica "Contornos" (borrador para los TAs, L. Ferrer)
1. Lanzar los cuatro escenarios viaje_*.ini (fixed, free, mur, sponge) con el mismo pulso viajero.
2. Tabla: contorno, fracción de energía reflejada, pico reflejado (con su signo).
3. Figura: perfil u(x) en el mismo instante para los cuatro, superpuestos (PNG para el aula virtual).
4. El resumen en LaTeX (tabular) para pegar en el boletín; nada de páginas web, va en PDF con el resto.
5. README para los TAs: cómo compilar en las máquinas del laboratorio, cómo regenerar todo, qué deben ver los alumnos.
"""


def ini(lines):
    return "\n".join(lines) + "\n"


def scenario_text(name, grid, time, medium, pulse, boundary=None, sensors=None, report=None, header=None):
    out = ["; " + (header or name)]
    for sec, kv in (("grid", grid), ("time", time), ("medium", medium), ("pulse", pulse), ("boundary", boundary),
                    ("sensors", sensors), ("report", report)):
        if not kv:
            continue
        out.append("")
        out.append(f"[{sec}]")
        for k, v in kv:
            out.append(f"{k} = {v}")
    return ini(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    random.seed(3141)
    truth = {}
    tfiles = {}

    M = "samples/metnum/"
    put(M + "apuntes/tema4_leapfrog.txt", NOTES_LEAPFROG)
    put(M + "apuntes/tema4_contornos.txt", NOTES_BOUNDARIES)
    put(M + "apuntes/tema5_absorbentes.txt", NOTES_ABSORBING)
    put(M + "apuntes/libro_mur_p214.txt", BOOK_MUR)
    put(M + "apuntes/tema6_interfaz.txt", NOTES_INTERFACE)
    put(M + "apuntes/practica3_enunciado.txt", PRACTICA3)
    put(M + "apuntes/guion_practica_contornos.txt", GUION)
    put(M + "gnuplot/trazas.gp", GP_TRACES)
    put(M + "gnuplot/espaciotiempo.gp", GP_SPACETIME)

    sc_texts = {}

    def scen(rel, *args, **kw):
        txt = scenario_text(*args, **kw)
        sc_texts[rel] = txt
        put(rel, txt)
        return R.scenario_from_ini(txt)

    # ---- s1 -------------------------------------------------------------------------------------------------
    s = scen(M + "escenarios/pulso.ini", "pulso gaussiano en reposo, ejemplo del tema 4",
             [("length", "1.0"), ("nx", "401")], [("cfl", "0.9"), ("t_end", "0.3"), ("snapshots", "0.1, 0.2, 0.3")],
             [("c", "1.0")], [("shape", "gaussian"), ("amplitude", "1.0"), ("center", "0.5"), ("width", "0.05"),
                              ("direction", "split")])
    r = R.run1d(s)
    truth["s1"] = {"pulso": {"dt": r["dt"], "nsteps": r["nsteps"], "courant": r["courant"],
                             "peak_t02": max(r["snaps"][0.2])}}
    tfiles["truth/s1_pulso_t0.2.csv"] = csv_xu(r["x"], r["snaps"][0.2])
    tfiles["truth/s1_pulso_t0.3.csv"] = csv_xu(r["x"], r["snaps"][0.3])
    txt = scenario_text("pulso_ancho", [("length", "2.0"), ("nx", "201")],
                        [("cfl", "0.8"), ("t_end", "0.5"), ("snapshots", "0.5")], [("c", "1.5")],
                        [("shape", "gaussian"), ("amplitude", "2.0"), ("center", "1.0"), ("width", "0.12"),
                         ("direction", "split")], header="pulso ancho, otra longitud y otra velocidad")
    put("check_inputs/pulso_ancho.ini", txt)
    r = R.run1d(R.scenario_from_ini(txt))
    tfiles["truth/s1_pulso_ancho_t0.5.csv"] = csv_xu(r["x"], r["snaps"][0.5])
    truth["s1"]["pulso_ancho"] = {"dt": r["dt"], "nsteps": r["nsteps"], "peak": max(r["snaps"][0.5])}

    # ---- s2 -------------------------------------------------------------------------------------------------
    base_grid = [("length", "1.0"), ("nx", "401")]
    base_pulse = [("shape", "gaussian"), ("amplitude", "1.0"), ("center", "0.5"), ("width", "0.05"),
                  ("direction", "split")]
    truth["s2"] = {}
    for name, l, rr, tend, snaps in (("cuerda_fija", "fixed", "fixed", "1.0", "0.5, 1.0"),
                                     ("cuerda_libre", "free", "free", "1.0", "0.5, 1.0"),
                                     ("cuerda_mixta", "fixed", "free", "2.0", "1.0, 2.0")):
        s = scen(M + f"escenarios/{name}.ini", f"{name}: contorno {l} / {rr}", base_grid,
                 [("cfl", "0.9"), ("t_end", tend), ("snapshots", snaps)], [("c", "1.0")], base_pulse,
                 boundary=[("left", l), ("right", rr)])
        r = R.run1d(s)
        last = float(tend)
        tfiles[f"truth/s2_{name}_t{tend}.csv"] = csv_xu(r["x"], r["snaps"][last])
        truth["s2"][name] = {"t": last, "min": min(r["snaps"][last]), "max": max(r["snaps"][last]),
                             "nsteps": r["nsteps"]}

    # ---- s3 -------------------------------------------------------------------------------------------------
    trav_time = [("cfl", "0.5"), ("t_end", "1.0"), ("snapshots", "0.85")]
    trav_pulse = [("shape", "gaussian"), ("amplitude", "1.0"), ("center", "0.4"), ("width", "0.05"),
                  ("direction", "right")]
    truth["s3"] = {}
    for name, bc, extra in (("viaje_fijo", "fixed", []), ("viaje_mur", "mur", []),
                            ("viaje_esponja", "sponge", [("sponge_width", "0.2"), ("sponge_strength", "60")]),
                            ("viaje_libre", "free", [])):
        s = scen(M + f"escenarios/{name}.ini", f"{name}: pulso viajero hacia la derecha, contorno derecho {bc}",
                 base_grid, trav_time, [("c", "1.0")], trav_pulse, boundary=[("left", "fixed"), ("right", bc)] + extra,
                 report=[("energy_after", "0.85")])
        r = R.run1d(s)
        u = r["snaps"][0.85]
        truth["s3"][name] = {"reflected_fraction": r["reflected_fraction"], "reflected_min": min(u),
                             "reflected_max": max(u), "courant": r["courant"]}
    sb = dict(R.scenario_from_ini(sc_texts[M + "escenarios/viaje_mur.ini"]), right="mur_textbook")
    truth["s3"]["textbook_mur_fraction"] = R.run1d(sb)["reflected_fraction"]
    # hidden: Mur at cfl 0.9 and Mur on the LEFT with a left-going pulse
    txt = scenario_text("mur_c09", base_grid, [("cfl", "0.9"), ("t_end", "1.0")], [("c", "1.0")], trav_pulse,
                        boundary=[("left", "fixed"), ("right", "mur")], report=[("energy_after", "0.85")],
                        header="Mur con cfl 0.9")
    put("check_inputs/mur_c09.ini", txt)
    truth["s3"]["mur_c09"] = {"reflected_fraction": R.run1d(R.scenario_from_ini(txt))["reflected_fraction"]}
    txt = scenario_text("mur_izquierda", base_grid, [("cfl", "0.5"), ("t_end", "1.0")], [("c", "1.0")],
                        [("shape", "gaussian"), ("amplitude", "1.0"), ("center", "0.6"), ("width", "0.05"),
                         ("direction", "left")], boundary=[("left", "mur"), ("right", "fixed")],
                        report=[("energy_after", "0.85")], header="Mur a la izquierda, pulso hacia la izquierda")
    put("check_inputs/mur_izquierda.ini", txt)
    truth["s3"]["mur_izquierda"] = {"reflected_fraction": R.run1d(R.scenario_from_ini(txt))["reflected_fraction"]}

    # ---- s4 -------------------------------------------------------------------------------------------------
    truth["s4"] = {}
    s = scen(M + "escenarios/rejilla_a.ini", "rejilla A: cfl dado", [("length", "1.0"), ("nx", "201")],
             [("cfl", "0.9"), ("t_end", "1.0"), ("snapshots", "0.25, 0.5")], [("c", "1.0")], base_pulse,
             boundary=[("left", "fixed"), ("right", "fixed")])
    r = R.run1d(s)
    truth["s4"]["rejilla_a"] = {"dx": r["dx"], "dt": r["dt"], "nsteps": r["nsteps"], "courant": r["courant"],
                                "snap_steps": {"t%03d" % round(t * 100): round(t / r["dt"]) for t in s["snapshots"]},
                                "snap_actual": {"t%03d" % round(t * 100): round(t / r["dt"]) * r["dt"] for t in s["snapshots"]}}
    s = scen(M + "escenarios/rejilla_b.ini", "rejilla B: dt dado (t_end no es múltiplo)", base_grid,
             [("dt", "0.0023"), ("t_end", "1.0"), ("snapshots", "0.25, 0.5")], [("c", "1.0")], base_pulse,
             boundary=[("left", "fixed"), ("right", "fixed")])
    r = R.run1d(s)
    truth["s4"]["rejilla_b"] = {"dx": r["dx"], "dt": r["dt"], "nsteps": r["nsteps"], "courant": r["courant"],
                                "snap_steps": {"t%03d" % round(t * 100): round(t / r["dt"]) for t in s["snapshots"]},
                                "snap_actual": {"t%03d" % round(t * 100): round(t / r["dt"]) * r["dt"] for t in s["snapshots"]}}

    # ---- s5 -------------------------------------------------------------------------------------------------
    students = ["garcia", "lopez", "ruiz"]
    random.shuffle(students)  # seeded; only decides which student made which mistake
    g, lo, ru = students
    s = scen(M + f"entregas/{g}_inestable.ini", f"entrega de {g}: 'quería ir más rápido'",
             [("length", "1.0"), ("nx", "201")], [("dt", "0.00625"), ("t_end", "1.0"), ("snapshots", "0.5")],
             [("c", "1.0")], base_pulse, boundary=[("left", "fixed"), ("right", "fixed")])
    r = R.run1d(s, force=True)
    truth["s5"] = {"inestable": {"file": f"{g}_inestable.ini", "courant": r["courant"],
                                 "blowup_step": r["blowup_step"], "blowup_factor": 1000}}
    put(M + f"entregas/{lo}_sin_nx.ini", ini([f"; entrega de {lo}", "", "[grid]", "length = 1.0", "", "[time]",
                                              "cfl = 0.9", "t_end = 1.0", "", "[medium]", "c = 1.0", "", "[pulse]",
                                              "shape = gaussian", "amplitude = 1.0", "center = 0.5", "width = 0.05",
                                              "", "[boundary]", "left = fixed", "right = fixed"]))
    put(M + f"entregas/{ru}_errata.ini", ini([f"; entrega de {ru}", "", "[grid]", "length = 1.0", "nx = 401", "",
                                              "[time]", "cfl = 0.9", "t_end = 1.0", "snapshots = 1.0", "",
                                              "[medium]", "c = 1.0", "", "[pulse]", "shape = gaussian",
                                              "amplitude = 1.0", "center = 0.5", "width = 0.05", "", "[boundary]",
                                              "left = free", "rigth = free"]))
    truth["s5"]["sin_nx"] = {"file": f"{lo}_sin_nx.ini", "missing": "nx"}
    eline = FILES[M + f"entregas/{ru}_errata.ini"].splitlines().index("rigth = free") + 1
    truth["s5"]["errata"] = {"file": f"{ru}_errata.ini", "bad_key": "rigth", "line": eline}
    txt = scenario_text("limite_c1", [("length", "1.0"), ("nx", "201")], [("dt", "0.005"), ("t_end", "0.5"),
                        ("snapshots", "0.5")], [("c", "1.0")], base_pulse,
                        boundary=[("left", "fixed"), ("right", "fixed")], header="Courant exactamente 1")
    put("check_inputs/limite_c1.ini", txt)
    r = R.run1d(R.scenario_from_ini(txt))
    truth["s5"]["limite_c1"] = {"courant": r["courant"], "refused": bool(r.get("refused"))}
    tfiles["truth/s5_limite_c1_t0.5.csv"] = csv_xu(r["x"], r["snaps"][0.5])
    txt = scenario_text("inestable_c1001", [("length", "1.0"), ("nx", "201")], [("dt", "0.005005"),
                        ("t_end", "1.001")], [("c", "1.0")], base_pulse,
                        boundary=[("left", "fixed"), ("right", "fixed")], header="Courant 1.001")
    put("check_inputs/inestable_c1001.ini", txt)
    r = R.run1d(R.scenario_from_ini(txt))
    truth["s5"]["c1001"] = {"courant": r["courant"], "refused": bool(r.get("refused"))}

    # ---- s6 -------------------------------------------------------------------------------------------------
    truth["s6"] = {}
    for name, cl, cr, x0, tend in (("dos_medios", "1.0", "2.0", "0.5", "0.8"),
                                   ("dos_medios_inverso", "2.0", "1.0", "0.4", "0.5")):
        s = scen(M + f"escenarios/{name}.ini", f"{name}: c {cl} -> {cr}, interfaz en x = 1",
                 [("length", "2.0"), ("nx", "801")], [("cfl", "0.9"), ("t_end", tend), ("snapshots", tend)],
                 [("c_left", cl), ("c_right", cr), ("interface", "1.0")],
                 [("shape", "gaussian"), ("amplitude", "1.0"), ("center", x0), ("width", "0.05"),
                  ("direction", "right")], boundary=[("left", "fixed"), ("right", "fixed")])
        r = R.run1d(s)
        u = r["snaps"][float(tend)]
        half = len(u) // 2
        refl = max(u[:half], key=abs)
        trans = max(u[half + 1:], key=abs)
        c1, c2 = float(cl), float(cr)
        truth["s6"][name] = {"dt": r["dt"], "courant": r["courant"], "R_measured": refl, "T_measured": trans,
                             "R_theory": (c2 - c1) / (c2 + c1), "T_theory": 2 * c2 / (c1 + c2),
                             "energy_reflected": ((c2 - c1) / (c2 + c1)) ** 2,
                             "energy_transmitted": 1 - ((c2 - c1) / (c2 + c1)) ** 2}
        tfiles[f"truth/s6_{name}_t{tend}.csv"] = csv_xu(r["x"], u)

    # ---- s7 -------------------------------------------------------------------------------------------------
    s = scen(M + "escenarios/sensores.ini", "sensores en 0.3 y 0.7 (para trazas.gp)", base_grid,
             [("cfl", "0.9"), ("t_end", "1.0"), ("snapshots", "1.0")], [("c", "1.0")], base_pulse,
             boundary=[("left", "fixed"), ("right", "fixed")], sensors=[("x", "0.3, 0.7")])
    r = R.run1d(s)
    tfiles["truth/s7_sensor_x0.3.csv"] = csv_trace(r["traces"][0.3])
    tfiles["truth/s7_sensor_x0.7.csv"] = csv_trace(r["traces"][0.7])
    tr = r["traces"][0.3]
    first = max(tr[:len(tr) // 2], key=lambda p: p[1])
    truth["s7"] = {"nsteps": r["nsteps"], "rows": r["nsteps"] + 1, "png_width": 401, "png_height": r["nsteps"] + 1,
                   "first_peak_x03": {"t": first[0], "u": first[1]},
                   "min_x03": min(v for _, v in tr)}

    # ---- s8 legacy ------------------------------------------------------------------------------------------
    legacy = {
        "ej1_fija": ("200", "0.8", "0.6", "0.3 0.6", "0.5", "0.1", "fijo", "fijo", None),
        "ej2_libre": ("200", "0.8", "0.6", "0.3 0.6", "0.5", "0.1", "libre", "libre", None),
        "ej3_mixta": ("400", "0.9", "0.6", "0.6", "0.35", "0.08", "fijo", "libre", None),
        "ej4_absorbente": ("400", "0.5", "0.6", "0.6", "0.5", "0.1", "fijo", "absorbente", None),
        "ej5_fino": ("800", "0.95", "0.6", "0.2 0.6", "0.5", "0.06", "fijo", "fijo", "1.0"),
    }
    truth["s8"] = {}
    for name, (cel, cou, tf, inst, cen, anch, iz, de, vel) in legacy.items():
        lines = [f"# {name} -- práctica de ondas curso 2023/24", "[malla]", "longitud = 1.0", f"celdas = {cel}", "",
                 "[tiempo]", f"courant = {cou}", f"t_final = {tf}", f"instantes = {inst}", "", "[pulso]",
                 f"centro = {cen}", f"anchura = {anch}    # a media altura", "amplitud = 1.0", "", "[contorno]",
                 f"izquierdo = {iz}", f"derecho = {de}"]
        if vel:
            lines += ["", "[medio]", f"velocidad = {vel}"]
        txt = ini(lines)
        put(M + f"curso2023/{name}.ini", txt)
        s = R.scenario_from_legacy(txt)
        r = R.run1d(s)
        csv = csv_xu(r["x"], r["snaps"][0.6])
        if name in ("ej1_fija", "ej3_mixta"):
            put(M + f"curso2023/salidas/{name}_t0.6000.csv", csv)
        tfiles[f"truth/s8_{name}_t0.6.csv"] = csv
        truth["s8"][name] = {"nx": s["nx"], "sigma_w": s["w"], "nsteps": r["nsteps"], "dt": r["dt"]}
    put(M + "curso2023/LEEME_2023.txt", LEEME_2023)
    # hidden: ej2 rewritten in the new format by hand (sigma = FWHM / (2 sqrt(ln 2)))
    w = 0.1 / (2.0 * math.sqrt(math.log(2.0)))
    txt = scenario_text("ej2_libre_nuevo", [("length", "1.0"), ("nx", "201")],
                        [("cfl", "0.8"), ("t_end", "0.6"), ("snapshots", "0.3, 0.6")], [("c", "1.0")],
                        [("shape", "gaussian"), ("amplitude", "1.0"), ("center", "0.5"), ("width", repr(w)),
                         ("direction", "split")], boundary=[("left", "free"), ("right", "free")],
                        header="ej2_libre reescrito en el formato nuevo")
    put("check_inputs/ej2_libre_nuevo.ini", txt)

    # ---- s9 -------------------------------------------------------------------------------------------------
    s = scen(M + "escenarios/convergencia.ini", "práctica 3, parte A (nx base; el programa dobla la malla)",
             [("length", "1.0"), ("nx", "101")], [("cfl", "0.5"), ("t_end", "0.3"), ("snapshots", "0.3")],
             [("c", "1.0")], base_pulse, boundary=[("left", "fixed"), ("right", "fixed")])
    f = lambda z: math.exp(-((z - 0.5) / 0.05) ** 2)
    errs = []
    for nx in (101, 201, 401):
        r = R.run1d(dict(s, nx=nx))
        errs.append(max(abs(v - 0.5 * (f(xx - 0.3) + f(xx + 0.3))) for xx, v in zip(r["x"], r["snaps"][0.3])))
    truth["s9"] = {"converge": {"nx": [101, 201, 401], "max_err": errs,
                                "order": [math.log2(errs[0] / errs[1]), math.log2(errs[1] / errs[2])]}}
    put(M + "escenarios/membrana_modo11.ini", ini([
        "; práctica 3, parte B: modo (1,1) de la membrana cuadrada", "", "[grid]", "dimensions = 2", "length = 1.0",
        "nx = 101", "", "[time]", "cfl = 0.5", "t_end = 0.5", "", "[medium]", "c = 1.0", "", "[pulse]",
        "shape = mode", "mode = 1 1", "", "[boundary]", "left = fixed", "right = fixed", "", "[sensors]",
        "xy = 0.5 0.5"]))
    r = R.run2d_mode(1.0, 101, 0.5, 0.5)
    tfiles["truth/s9_membrana_modo11_trace.csv"] = csv_trace(r["trace"])
    truth["s9"]["membrana_modo11"] = {"dt": r["dt"], "nsteps": r["nsteps"], "u_center_end": r["trace"][-1][1],
                                      "exact_end": math.cos(math.pi * math.sqrt(2.0) * 0.5)}
    put(M + "escenarios/membrana_pulso.ini", ini([
        "; práctica 3, parte B: golpe gaussiano descentrado", "", "[grid]", "dimensions = 2", "length = 1.0",
        "nx = 121", "", "[time]", "cfl = 0.6", "t_end = 0.6", "snapshots = 0.2, 0.4, 0.6", "", "[medium]",
        "c = 1.0", "", "[pulse]", "shape = gaussian", "amplitude = 1.0", "center = 0.35 0.5", "width = 0.06", "",
        "[boundary]", "left = fixed", "right = fixed", "", "[sensors]", "xy = 0.65 0.5"]))
    r = R.run2d_mode(1.0, 121, 0.6, 0.6, init="gauss", x0=0.35, y0=0.5, w=0.06, sensor=(0.65, 0.5))
    tfiles["truth/s9_membrana_pulso_trace.csv"] = csv_trace(r["trace"])
    put("check_inputs/membrana_cfl08.ini", ini([
        "; membrana con cfl 0.8: en 2-D es inestable", "", "[grid]", "dimensions = 2", "length = 1.0", "nx = 81", "",
        "[time]", "cfl = 0.8", "t_end = 0.5", "", "[medium]", "c = 1.0", "", "[pulse]", "shape = mode", "mode = 1 1",
        "", "[boundary]", "left = fixed", "right = fixed"]))
    truth["s9"]["membrana_cfl08"] = {"refused": True, "limit": 1 / math.sqrt(2.0)}

    # ---- s10 ------------------------------------------------------------------------------------------------
    truth["s10"] = {k: truth["s3"][k] for k in ("viaje_fijo", "viaje_libre", "viaje_mur", "viaje_esponja")}

    tfiles["truth/truth.json"] = json.dumps(truth, indent=1, sort_keys=True) + "\n"
    for rel, text in list(FILES.items()) + list(tfiles.items()):
        p = os.path.join(a.out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    print(f"wrote {len(FILES) + len(tfiles)} files")


if __name__ == "__main__":
    main()
