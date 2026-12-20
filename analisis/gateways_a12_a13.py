#!/usr/bin/env python3
"""
gateways_a12_a13.py — Cifras de soporte del informe A-12/A-13
(analisis/resultados/gateways/INFORME-A12-A13.md).

Entradas (privadas, fuera de git):
  --registro DIR   eventos-AAAA-MM-DD.jsonl del grabador del servidor
                   (/opt/picaro-registro/datos/); se bajan con scp.
  --cerro CSV      analisis/datos_app/20260927-CERRO16-A.csv
  --euis JSON      {"GW00": "<eui>", "GW01": "<eui>", "LAB": "<eui>"} (privado)

Salidas (publicas, sin EUIs ni nombres de dispositivo):
  a13_gw00_vs_gw01.csv         uplinks propios oidos por GW00 y/o GW01, por SNR
  a13_gw00_vs_gw01_canal.csv   diferencia de RSSI y SNR por canal (uplinks comunes)
  a12_cerro_por_canal.csv      CERRO16-A en el SenseCap del laboratorio, por canal
                               y ventana (fCnt <= 237 / > 237)
"""
import argparse
import collections
import csv
import glob
import json
import pathlib
import statistics as st

RAIZ = pathlib.Path(__file__).resolve().parent
SALIDA = RAIZ / "resultados" / "gateways"


def leer_registro(d, euis):
    inv = {v: k for k, v in euis.items()}
    filas = []
    for f in sorted(glob.glob(str(pathlib.Path(d) / "eventos-*.jsonl"))):
        for ln in open(f, encoding="utf-8"):
            try:
                e = json.loads(ln)
            except ValueError:
                continue
            if not e["topic"].endswith("/event/up"):
                continue
            ev = e["event"]
            g = {}
            for r in ev.get("rxInfo", []):
                k = inv.get(r["gatewayId"])
                if k and r.get("rssi") is not None and (k not in g or r["rssi"] > g[k][0]):
                    g[k] = (r["rssi"], r.get("snr", 0.0))
            filas.append(dict(freq=ev["txInfo"]["frequency"], g=g))
    return filas


def tramo(s):
    return ("< -10" if s < -10 else "-10..-5" if s < -5 else "-5..0" if s < 0
            else "0..5" if s < 5 else ">= 5")


def a13(filas):
    with open(SALIDA / "a13_gw00_vs_gw01.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["referencia", "tramo_snr_referencia_db", "uplinks_referencia",
                     "tambien_oidos_por_el_otro", "fraccion"])
        for ref, otro in (("GW01", "GW00"), ("GW00", "GW01")):
            b = collections.defaultdict(lambda: [0, 0])
            for r in filas:
                if ref in r["g"]:
                    k = tramo(r["g"][ref][1])
                    b[k][0] += 1
                    b[k][1] += otro in r["g"]
            for k in (">= 5", "0..5", "-5..0", "-10..-5", "< -10"):
                n, m = b[k]
                w.writerow([f"ITPA-IOT-{ref}", k, n, m, f"{m / n:.2f}" if n else ""])
    comunes = [r for r in filas if "GW00" in r["g"] and "GW01" in r["g"]]
    with open(SALIDA / "a13_gw00_vs_gw01_canal.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["canal_mhz", "uplinks_comunes", "mediana_rssi_gw00_menos_gw01_db",
                    "mediana_snr_gw00_menos_gw01_db"])
        por = collections.defaultdict(list)
        for r in comunes:
            por[r["freq"]].append(r)
        por["todos"] = comunes
        for fr, v in sorted(por.items(), key=lambda x: str(x[0])):
            w.writerow([fr if fr == "todos" else f"{fr / 1e6:.1f}", len(v),
                        st.median(x["g"]["GW00"][0] - x["g"]["GW01"][0] for x in v),
                        round(st.median(x["g"]["GW00"][1] - x["g"]["GW01"][1] for x in v), 1)])
    return len(filas), len(comunes)


def a12(cerro, eui_lab):
    vistos = {}
    for r in csv.DictReader(open(cerro, encoding="utf-8")):
        if not r.get("raw_json"):
            continue
        e = json.loads(r["raw_json"])
        lab = [x for x in e["rxInfo"] if x["gatewayId"] == eui_lab]
        if lab:
            vistos[e["fCnt"]] = (e["txInfo"]["frequency"], lab[0].get("rssi"),
                                 lab[0].get("snr", 0.0))
    g = collections.defaultdict(list)
    for fc, (fr, rs, sn) in vistos.items():
        g[(fr, "fCnt<=237 (con perdidas)" if fc <= 237 else "fCnt>237 (sin perdidas)")].append((rs, sn))
    with open(SALIDA / "a12_cerro_por_canal.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["canal_mhz", "ventana", "recibidos", "rssi_mediana_dbm",
                    "snr_mediana_db", "snr_minima_db", "recibidos_con_snr_menor_-8db"])
        for (fr, v), xs in sorted(g.items()):
            w.writerow([f"{fr / 1e6:.1f}", v, len(xs), st.median(x[0] for x in xs),
                        round(st.median(x[1] for x in xs), 2), min(x[1] for x in xs),
                        sum(1 for x in xs if x[1] < -8)])
    return len(vistos)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--registro", required=True)
    ap.add_argument("--cerro", default=str(RAIZ / "datos_app" / "20260927-CERRO16-A.csv"))
    ap.add_argument("--euis", required=True)
    a = ap.parse_args()
    euis = json.loads(pathlib.Path(a.euis).read_text(encoding="utf-8"))
    SALIDA.mkdir(parents=True, exist_ok=True)
    n, c = a13(leer_registro(a.registro, euis))
    print(f"[ok] A-13: {n} uplinks propios, {c} oidos por GW00 y GW01")
    print(f"[ok] A-12: {a12(a.cerro, euis['LAB'])} uplinks de CERRO16-A")


if __name__ == "__main__":
    main()
