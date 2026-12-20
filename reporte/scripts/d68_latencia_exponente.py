#!/usr/bin/env python3
"""
d68_latencia_exponente.py - Dos ángulos de D-68 (punto 1), solo descriptivos.

  A. Latencia del comando en Clase A frente al PDR: distribución por sesión, IC
     bootstrap de la mediana y un modelo simple (el ping espera al siguiente
     uplink RECIBIDO por el servidor y sale en RX1, 5 s después).
  B. Exponente de pérdida de trayecto del ajuste log-distancia: IC, número de
     puntos, rango de distancias y sensibilidad a cada punto y al redondeo de la
     distancia.

Lee SOLO ../datos/ (latencias, telemetria, sesiones). Escribe:
  ../borradores/d68_cifras/*.csv
  ../borradores/d68_figuras/*.png

Uso (desde cualquier carpeta):
    python -I d68_latencia_exponente.py

Semilla fija (20261219) para que el bootstrap y las simulaciones sean reproducibles.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.normpath(os.path.join(AQUI, "..", "datos"))
CIFRAS = os.path.normpath(os.path.join(AQUI, "..", "borradores", "d68_cifras"))
FIGURAS = os.path.normpath(os.path.join(AQUI, "..", "borradores", "d68_figuras"))
os.makedirs(CIFRAS, exist_ok=True)
os.makedirs(FIGURAS, exist_ok=True)

SEMILLA = 20261219
B = 10000            # remuestreos bootstrap
RX1 = 5.0            # rx1_delay del servidor (bitácora D-08)
MENOS = "\u2212"

SUPERFICIE, TINTA, TINTA_2, TENUE, REJILLA, EJE = ("#fcfcfb", "#0b0b0b", "#52514e",
                                                   "#898781", "#e1e0d9", "#c3c2b7")
C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
plt.rcParams.update({
    "figure.facecolor": SUPERFICIE, "axes.facecolor": SUPERFICIE, "savefig.facecolor": SUPERFICIE,
    "axes.edgecolor": EJE, "axes.labelcolor": TINTA_2, "xtick.color": TINTA_2, "ytick.color": TINTA_2,
    "text.color": TINTA, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.grid": True, "grid.color": REJILLA, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "legend.fontsize": 8.5, "font.size": 9.5,
})


def coma(x, d=1):
    return f"{x:.{d}f}".replace(".", ",").replace("-", MENOS)


def tabla(df, nombre):
    df.to_csv(os.path.join(CIFRAS, nombre), index=False, encoding="utf-8")
    print(f"  tabla: {nombre}")


def guardar(fig, nombre):
    fig.savefig(os.path.join(FIGURAS, nombre), dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  figura: {nombre}")


def ic_boot_mediana(v, rng):
    v = np.asarray(v)
    meds = np.median(rng.choice(v, size=(B, len(v)), replace=True), axis=1)
    return np.percentile(meds, [2.5, 97.5])


def seccion(t):
    print("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


rng = np.random.default_rng(SEMILLA)
ses = pd.read_csv(os.path.join(DATOS, "sesiones.csv")).set_index("session_id")
tel = pd.read_csv(os.path.join(DATOS, "telemetria.csv"), parse_dates=["ts_utc"])
lat = pd.read_csv(os.path.join(DATOS, "latencias.csv"),
                  parse_dates=["ts_encolado_utc", "ts_txack_utc", "uplink_previo_utc"])
dls = pd.read_csv(os.path.join(DATOS, "downlinks.csv"), parse_dates=["ts_utc"])

# ===========================================================================
# A. Latencia en Clase A frente al PDR
# ===========================================================================
seccion("A. Latencia del ping en Clase A (lat_tx_estimada_s, inferida)")

# Periodo de uplink: mediana de Δt / ΔfCnt entre uplinks recibidos (igual que t1_analisis.py).
periodo = (tel.sort_values("ts_utc").groupby("session_id")
           .apply(lambda g: (g.ts_utc.diff().dt.total_seconds() / g.f_cnt.diff()).median(),
                  include_groups=False))


def modelo_geometrico(T, q, n=200000):
    """Pérdidas independientes con PDR q: espera U(0,T) + K·T, K ~ Geom (fallos antes del 1.er éxito)."""
    k = rng.geometric(q, n) - 1
    return RX1 + rng.uniform(0, T, n) + k * T


def modelo_traza(ts_up, n=200000):
    """Traza real: encolado uniforme entre el primer y el último uplink recibido;
    espera hasta el siguiente uplink recibido + RX1. Conserva las ráfagas de pérdida."""
    t = np.sort((ts_up - ts_up.min()).dt.total_seconds().to_numpy())
    u = rng.uniform(t[0], t[-1], n)
    sig = t[np.searchsorted(t, u, side="right").clip(max=len(t) - 1)]
    return RX1 + (sig - u)


def replay_cola(ts_up, encolados):
    """Cola FIFO con la traza real: cada uplink recibido abre RX1 y saca a lo sumo
    un ping, el más antiguo encolado antes de ese uplink. Devuelve {seq: emisión}."""
    cola = list(encolados.sort_values("ts_utc")[["seq", "ts_utc"]].itertuples(index=False))
    emision, i = {}, 0
    for u in ts_up.sort_values():
        if i < len(cola) and cola[i].ts_utc < u:
            emision[cola[i].seq] = u + pd.Timedelta(seconds=RX1)
            i += 1
    return emision


filas, saltos, modelos = [], [], {}
for sid in (41, 62, 63, 64):
    g = lat[lat.session_id == sid].sort_values("ts_encolado_utc")
    v = g.lat_tx_estimada_s.to_numpy()
    T = float(periodo[sid])
    q = float(ses.loc[sid, "pdr_fcnt"])
    up = tel[tel.session_id == sid].sort_values("ts_utc")
    enc = dls[dls.session_id == sid]
    em = replay_cola(up.ts_utc, enc)
    # ¿El ping salió con el PRIMER uplink recibido tras encolarse? ¿Cuántos pings
    # anteriores seguían sin emitir cuando se encoló (profundidad de la cola)?
    emit_obs = dict(zip(g.seq, g.uplink_previo_utc))
    for r in g.itertuples():
        ent = up[(up.ts_utc > r.ts_encolado_utc) & (up.ts_utc < r.uplink_previo_utc)]
        prev = enc[enc.ts_utc < r.ts_encolado_utc]
        # Solo cuentan los pings con emisión conocida (txack capturado); los que no
        # tienen txack no se sabe si salieron y no se cuentan.
        pend = sum(1 for p in prev.itertuples()
                   if p.seq in emit_obs and emit_obs[p.seq] > r.ts_encolado_utc)
        pred = em.get(r.seq)
        lat_pred = (pred - r.ts_encolado_utc).total_seconds() if pred is not None else np.nan
        saltos.append({"session_id": sid, "seq": r.seq, "uplinks_recibidos_saltados": len(ent),
                       "pings_pendientes_al_encolar": pend,
                       "lat_medida_s": r.lat_tx_estimada_s, "lat_cola_fifo_s": round(lat_pred, 2)})
    mg = modelo_geometrico(T, q)
    mt = modelo_traza(up.ts_utc)
    modelos[sid] = (mg, mt)
    lo, hi = ic_boot_mediana(v, rng)
    ks_g = stats.kstest(v, lambda x, s=np.sort(mg): np.searchsorted(s, x, side="right") / len(s))
    ks_t = stats.kstest(v, lambda x, s=np.sort(mt): np.searchsorted(s, x, side="right") / len(s))
    t_ping = float(enc[enc.origen == "auto"].ts_utc.diff().dt.total_seconds().median())
    filas.append({
        "session_id": sid, "run_label": ses.loc[sid, "run_label"],
        "valida": int(ses.loc[sid, "valida_para_analisis"]),
        "pdr_fcnt": q, "periodo_uplink_s": T, "periodo_ping_s": t_ping,
        # Ocupación de la cola: tiempo medio entre uplinks recibidos (T/q) entre el
        # periodo del ping. Cerca de 1, los pings se acumulan y la latencia crece.
        "ocupacion_cola": (T / q) / t_ping,
        "pings_encolados": len(enc), "n_pings": len(v),
        "mediana_s": np.median(v), "mediana_ic95_inf": lo, "mediana_ic95_sup": hi,
        "p25_s": np.percentile(v, 25), "p75_s": np.percentile(v, 75), "p90_s": np.percentile(v, 90),
        "media_s": v.mean(), "max_s": v.max(),
        "frac_sobre_T_mas_5": float((v > T + RX1 + 0.5).mean()),
        "espera_norm_mediana": float(np.median((v - RX1) / T)),
        "mod_geom_mediana_s": np.median(mg), "mod_geom_media_s": mg.mean(),
        "mod_geom_p90_s": np.percentile(mg, 90), "mod_geom_frac_sobre_T_mas_5": float((mg > T + RX1 + 0.5).mean()),
        "mod_traza_mediana_s": np.median(mt), "mod_traza_media_s": mt.mean(),
        "mod_traza_p90_s": np.percentile(mt, 90), "mod_traza_frac_sobre_T_mas_5": float((mt > T + RX1 + 0.5).mean()),
        "ks_geom_D": ks_g.statistic, "ks_geom_p": ks_g.pvalue,
        "ks_traza_D": ks_t.statistic, "ks_traza_p": ks_t.pvalue,
    })
lat_ses = pd.DataFrame(filas)
sal = pd.DataFrame(saltos)
sal["acierto_cola_1s"] = (sal.lat_cola_fifo_s - sal.lat_medida_s).abs() <= 1.0
resumen_saltos = sal.groupby("session_id").agg(
    con_salto=("uplinks_recibidos_saltados", lambda s: int((s > 0).sum())),
    max_saltados=("uplinks_recibidos_saltados", "max"),
    con_cola=("pings_pendientes_al_encolar", lambda s: int((s > 0).sum())),
    max_cola=("pings_pendientes_al_encolar", "max"),
    mod_cola_mediana_s=("lat_cola_fifo_s", "median"),
    mod_cola_aciertos_1s=("acierto_cola_1s", "sum")).reset_index()
lat_ses = lat_ses.merge(resumen_saltos, on="session_id")
print(lat_ses.round(3).T.to_string())
tabla(lat_ses.round(4), "latencia_por_sesion.csv")
tabla(sal, "latencia_saltos_por_ping.csv")

# Comparación entre condiciones (válidas: 41 buen enlace, 64 enlace degradado).
# Los periodos difieren (8 s frente a 20 s), así que se compara también la espera
# normalizada (lat − 5 s) / T. Descriptivo: dos sesiones, dos sondas, dos sitios.
v41 = lat[lat.session_id == 41].lat_tx_estimada_s.to_numpy()
v64 = lat[lat.session_id == 64].lat_tx_estimada_s.to_numpy()
T41, T64 = float(periodo[41]), float(periodo[64])
d_med = [np.median(rng.choice(v64, len(v64))) - np.median(rng.choice(v41, len(v41))) for _ in range(B)]
n41, n64 = (v41 - RX1) / T41, (v64 - RX1) / T64
d_norm = [np.median(rng.choice(n64, len(n64))) - np.median(rng.choice(n41, len(n41))) for _ in range(B)]
mw = stats.mannwhitneyu(n64, n41, alternative="two-sided")
comp = pd.DataFrame([
    {"comparacion": "64 − 41, latencia (s)", "diferencia_medianas": np.median(v64) - np.median(v41),
     "ic95_inf": np.percentile(d_med, 2.5), "ic95_sup": np.percentile(d_med, 97.5),
     "mann_whitney_U": stats.mannwhitneyu(v64, v41).statistic, "p": stats.mannwhitneyu(v64, v41).pvalue},
    {"comparacion": "64 − 41, espera normalizada (lat − 5 s)/T", "diferencia_medianas": np.median(n64) - np.median(n41),
     "ic95_inf": np.percentile(d_norm, 2.5), "ic95_sup": np.percentile(d_norm, 97.5),
     "mann_whitney_U": mw.statistic, "p": mw.pvalue},
])
print(comp.round(4).to_string(index=False))
tabla(comp.round(4), "latencia_comparacion_41_64.csv")

# --- Figura A: ECDF observada frente a los dos modelos ----------------------
fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.2))
for ax, sid in zip(axs, (41, 64)):
    v = np.sort(lat[lat.session_id == sid].lat_tx_estimada_s.to_numpy())
    mg, mt = modelos[sid]
    xs = np.linspace(0, max(v.max(), np.percentile(mg, 99)) * 1.05, 400)
    sg, st = np.sort(mg), np.sort(mt)
    ax.plot(xs, np.searchsorted(sg, xs, side="right") / len(sg), color=C2, lw=1.6,
            label="espera al siguiente uplink recibido (pérdidas independientes, PDR)")
    ax.plot(xs, np.searchsorted(st, xs, side="right") / len(st), color=C3, lw=1.6, ls=(0, (5, 3)),
            label="espera al siguiente uplink recibido (traza real)")
    vc = np.sort(sal[sal.session_id == sid].lat_cola_fifo_s.dropna().to_numpy())
    ax.step(vc, np.arange(1, len(vc) + 1) / len(vc), where="post", color=TENUE, lw=1.4,
            label="cola FIFO con la traza real (un ping por uplink)")
    ax.step(v, np.arange(1, len(v) + 1) / len(v), where="post", color=C1, lw=2, label="medido")
    r = lat_ses.set_index("session_id").loc[sid]
    ax.set_title(f"Sesión {sid} · PDR {coma(100 * r.pdr_fcnt)} % · T = {coma(r.periodo_uplink_s)} s · n = {int(r.n_pings)}")
    ax.set_xlabel("Latencia estimada encolado → emisión (s)")
    ax.set_ylim(0, 1.02)
axs[0].set_ylabel("Fracción acumulada de pings")
axs[0].legend(loc="lower right")
fig.text(0.01, -0.04, "Latencia inferida: uplink que abre la ventana + 5 s − encolado (datos/latencias.csv). "
         "Modelos simulados con semilla fija (d68_latencia_exponente.py).", fontsize=8, color=TINTA_2)
fig.tight_layout()
guardar(fig, "d68_latencia_ecdf_modelos.png")

# ===========================================================================
# B. Exponente de pérdida de trayecto (ajuste log-distancia descriptivo)
# ===========================================================================
seccion("B. Exponente del ajuste log-distancia")

# Misma selección que t1_analisis.py: sesiones válidas, mejor gateway = laboratorio,
# sitio estático (banco, terraza, cerro), mediana por sesión, d >= 0,1 km.
val = ses[ses.valida_para_analisis == 1].reset_index()
conpos = tel[tel.session_id.isin(val.session_id) & tel.dist_gw_mejor_km.notna()].merge(
    val[["session_id", "sitio"]], on="session_id")
est = conpos[(conpos.gw_mejor == "picaro-lab-ags-001") &
             conpos.sitio.isin(["LAB_BANCO", "TERRAZA", "CERRO16"])]
med = (est.groupby(["session_id", "sitio"])
       .agg(d=("dist_gw_mejor_km", "median"), rssi=("rssi_dbm", "median"), uplinks=("rssi_dbm", "size"),
            sf=("sf", "first"))
       .reset_index().query("d >= 0.1").reset_index(drop=True))
tabla(med.round(3), "exponente_puntos.csv")


def ajuste(d, rssi):
    x = 10 * np.log10(np.asarray(d, float))
    r = stats.linregress(x, np.asarray(rssi, float))
    res = np.asarray(rssi) - (r.intercept + r.slope * x)
    return -r.slope, r.intercept, r.stderr, res.std(ddof=2), r.rvalue ** 2


n_hat, b_hat, se, sd_res, r2 = ajuste(med.d, med.rssi)
k = len(med)
tcrit = stats.t.ppf(0.975, k - 2)
# Bootstrap por sesión (se remuestrean puntos completos).
boots = []
for _ in range(B):
    idx = rng.integers(0, k, k)
    if med.d.iloc[idx].nunique() < 2:
        continue
    boots.append(ajuste(med.d.iloc[idx], med.rssi.iloc[idx])[0])
boots = np.array(boots)
# Jackknife: se quita un punto cada vez.
jk = []
for i in range(k):
    m = med.drop(index=i)
    jk.append({"sin_session_id": int(med.session_id[i]), "sitio": med.sitio[i], "d_km": med.d[i],
               "n_exponente": ajuste(m.d, m.rssi)[0]})
jk = pd.DataFrame(jk)
tabla(jk.round(3), "exponente_jackknife.csv")
# Subconjuntos por sitio.
sub = []
for nombre, mask in [("todos", med.sitio.notna()),
                     ("sin CERRO16", med.sitio != "CERRO16"),
                     ("sin TERRAZA", med.sitio != "TERRAZA"),
                     ("solo LAB_BANCO", med.sitio == "LAB_BANCO")]:
    m = med[mask]
    if m.d.nunique() >= 2:
        nn, bb, ss, sr, rr = ajuste(m.d, m.rssi)
        tc = stats.t.ppf(0.975, len(m) - 2)
        sub.append({"subconjunto": nombre, "puntos": len(m), "d_min_km": m.d.min(), "d_max_km": m.d.max(),
                    "n_exponente": nn, "ic95_t_inf": nn - tc * ss, "ic95_t_sup": nn + tc * ss,
                    "rssi_1km_dbm": bb, "residuo_sd_db": sr, "r2": rr})
sub = pd.DataFrame(sub)
# Sensibilidad al redondeo de la distancia (0,1 km): d real uniforme en ±0,05 km.
mc = []
for _ in range(B):
    dj = med.d + rng.uniform(-0.05, 0.05, k)
    mc.append(ajuste(dj.clip(lower=0.05), med.rssi)[0])
mc = np.array(mc)
exp_res = pd.DataFrame([{
    "puntos": k, "sitios": med.sitio.nunique(), "distancias_distintas": med.d.nunique(),
    "d_min_km": med.d.min(), "d_max_km": med.d.max(), "uplinks": int(med.uplinks.sum()),
    "n_exponente": n_hat, "error_tipico": se,
    "ic95_t_inf": n_hat - tcrit * se, "ic95_t_sup": n_hat + tcrit * se,
    "ic95_boot_inf": np.percentile(boots, 2.5), "ic95_boot_sup": np.percentile(boots, 97.5),
    "boot_validos": len(boots),
    "jackknife_min": jk.n_exponente.min(), "jackknife_max": jk.n_exponente.max(),
    "redondeo_d_p2_5": np.percentile(mc, 2.5), "redondeo_d_p97_5": np.percentile(mc, 97.5),
    "rssi_1km_dbm": b_hat, "residuo_sd_db": sd_res, "r2": r2,
}])
print(exp_res.round(3).T.to_string())
print(sub.round(3).to_string(index=False))
print(jk.round(2).to_string(index=False))
tabla(exp_res.round(4), "exponente_resumen.csv")
tabla(sub.round(4), "exponente_subconjuntos.csv")

# --- Figura B: puntos, ajuste y jackknife -------------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw={"width_ratios": [1.5, 1]})
col = {"LAB_BANCO": C1, "TERRAZA": C2, "CERRO16": C3}
for s, g in med.groupby("sitio"):
    a1.scatter(g.d, g.rssi, s=36, color=col[s], edgecolor=SUPERFICIE, lw=1, zorder=3, label=s)
dd = np.logspace(np.log10(0.08), np.log10(20), 100)
a1.plot(dd, b_hat - 10 * n_hat * np.log10(dd), color=TINTA, lw=1.4,
        label=f"ajuste: n = {coma(n_hat, 2)} [IC t: {coma(n_hat - tcrit * se, 2)}; {coma(n_hat + tcrit * se, 2)}]")
sc = sub.set_index("subconjunto").loc["sin CERRO16"]
a1.plot(dd, sc.rssi_1km_dbm - 10 * sc.n_exponente * np.log10(dd), color=TENUE, lw=1.2, ls=(0, (4, 3)),
        label=f"sin el cerro: n = {coma(sc.n_exponente, 2)}")
a1.set_xscale("log")
a1.set_xticks([0.1, 0.3, 1, 3, 10, 15])
a1.set_xticklabels(["0,1", "0,3", "1", "3", "10", "15"])
a1.set_xlabel("Distancia al gateway del laboratorio (km, log.)")
a1.set_ylabel("RSSI mediano de la sesión (dBm)")
a1.set_title(f"Ajuste log-distancia descriptivo ({k} sesiones, 3 sitios)")
a1.legend(loc="lower left", fontsize=7.5)
a1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: f"{v:g}".replace("-", MENOS)))
jk_s = jk.sort_values("n_exponente")
a2.barh(range(len(jk_s)), jk_s.n_exponente, color=[col[s] for s in jk_s.sitio], height=0.7)
a2.axvline(n_hat, color=TINTA, lw=1.2)
a2.set_yticks(range(len(jk_s)))
a2.set_yticklabels([f"sin {int(i)}" for i in jk_s.sin_session_id], fontsize=7.5)
a2.set_xlabel("Exponente n al quitar una sesión")
a2.set_title("Jackknife")
a2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: f"{v:g}".replace(".", ",")))
fig.text(0.01, -0.04, "Medianas por sesión de datos/telemetria.csv; distancia con resolución de 0,1 km. "
         "Colores: banco del laboratorio (azul), terraza (naranja), cerro (verde).", fontsize=8, color=TINTA_2)
fig.tight_layout()
guardar(fig, "d68_exponente_ajuste_jackknife.png")
