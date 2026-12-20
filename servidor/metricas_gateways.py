#!/usr/bin/env python3
"""
metricas_gateways.py — Descarga, en SOLO LECTURA, el estado y las estadisticas
de los gateways del LNS (ChirpStack v4) y las deja en CSV sin identificadores.

QUE LEE
-------
ChirpStack v4 guarda las estadisticas de cada gateway en Redis, agregadas por
HOUR (48 h), DAY (~2 meses) y MONTH (~2 anios), con estos campos:

    rx_count, tx_count             paquetes con CRC_OK recibidos / emitidos
    rx_freq_<Hz>, tx_freq_<Hz>     los mismos, por frecuencia
    rx_dr_<n>,   tx_dr_<n>         por data rate
    tx_status_<ESTADO>             resultado de cada downlink (OK, TOO_EARLY...)

Para los forwarders Semtech UDP y Basics Station NO hay metricas de ruido por
canal (ni RSSI de fondo ni ocupacion): ChirpStack no las recibe. Lo mas fino
que existe es el conteo de paquetes por frecuencia.

El script entra por SSH al servidor y solo ejecuta:
  - `psql ... SELECT` sobre la tabla `gateway`;
  - `redis-cli --scan` y `redis-cli HGETALL` sobre las claves `metrics:{gw:*}`.
No escribe nada en el servidor.

SALIDA (en --salida, por defecto analisis/resultados/gateways/)
------
  gateways_estado.csv        nombre, alta, ultima conexion, intervalo, region
  gateways_metricas_largo.csv  gateway, agregacion, periodo, metrica, valor
  gateways_dia.csv           una fila por gateway y dia: rx, tx y rx por canal
  gateways_mes.csv           lo mismo por mes

Los gateways salen por su NOMBRE de ChirpStack (o por el alias publico de
"alias_gateways" en ids_privados.json); el EUI no se escribe nunca.

CREDENCIALES (fuera del repositorio)
------------------------------------
Se leen de servidor/ids_privados.json (en .gitignore; ver privado.py), clave
opcional "ssh":

    "ssh": {"destino": "usuario@host", "llave": "C:/ruta/a/la/llave",
            "dir_stack": "/opt/picaro-chirpstack"}

o de las variables de entorno PICARO_SSH_DESTINO, PICARO_SSH_LLAVE y
PICARO_SSH_DIR_STACK. En Windows usa el OpenSSH del sistema (el de Git Bash no
lee las ACL de la llave).

USO
---
    python servidor/metricas_gateways.py
    python servidor/metricas_gateways.py --salida /otra/carpeta
"""
import argparse
import csv
import json
import os
import pathlib
import shutil
import subprocess
import sys
from collections import defaultdict

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
PRIVADO = AQUI / "ids_privados.json"

# Plan de canales del LNS: US915, sub-banda 2 (canales 8-15 + 65)
CANALES_125 = [903_900_000 + 200_000 * i for i in range(8)]
CANAL_500 = 904_600_000

# Script remoto: solo lecturas. Emite lineas con prefijo:
#   G<TAB>eui<TAB>nombre<TAB>alta<TAB>ultima<TAB>intervalo<TAB>propiedades
#   K<TAB>clave           (clave de Redis que sigue)
#   F<TAB>campo<TAB>valor
REMOTO = r"""
set -eu
cd "$DIR_STACK"
docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d chirpstack -At -F "	" -c "
  select encode(gateway_id, '"'"'hex'"'"'), name, created_at, coalesce(last_seen_at::text, '"'"''"'"'),
         stats_interval_secs, properties::text
  from gateway order by name"' </dev/null | sed 's/^/G\t/'
R="docker compose exec -T redis redis-cli"
# </dev/null: si no, `docker compose exec` se come el resto de este script (stdin)
for k in $($R --scan --pattern 'metrics:{gw:*' </dev/null | sort); do
  printf 'K\t%s\n' "$k"
  $R hgetall "$k" </dev/null | paste - - | sed 's/^/F\t/'
done
"""


def config_ssh():
    cfg = {}
    if PRIVADO.exists():
        cfg = json.loads(PRIVADO.read_text(encoding="utf-8")).get("ssh", {})
    destino = os.environ.get("PICARO_SSH_DESTINO", cfg.get("destino"))
    llave = os.environ.get("PICARO_SSH_LLAVE", cfg.get("llave"))
    dir_stack = os.environ.get("PICARO_SSH_DIR_STACK",
                               cfg.get("dir_stack", "/opt/picaro-chirpstack"))
    if not destino or not llave:
        raise SystemExit("[x] Falta el acceso SSH: pon \"ssh\" en "
                         "servidor/ids_privados.json o PICARO_SSH_DESTINO/"
                         "PICARO_SSH_LLAVE (ver la cabecera de este script)")
    return destino, str(pathlib.Path(llave).expanduser()), dir_stack


def binario_ssh():
    win = pathlib.Path(r"C:\Windows\System32\OpenSSH\ssh.exe")
    if os.name == "nt" and win.exists():
        return str(win)
    return shutil.which("ssh") or "ssh"


def leer_remoto():
    destino, llave, dir_stack = config_ssh()
    cmd = [binario_ssh(), "-i", llave, "-o", "BatchMode=yes", destino,
           f"DIR_STACK='{dir_stack}' bash -s"]
    r = subprocess.run(cmd, input=REMOTO.encode(), capture_output=True,
                       timeout=600)
    if r.returncode != 0:
        raise SystemExit("[x] Fallo la consulta remota:\n"
                         + r.stderr.decode(errors="replace")[-800:])
    return r.stdout.decode(errors="replace").splitlines()


def alias_gateways():
    """Nombre publico de cada gateway: clave opcional "alias_gateways" de
    ids_privados.json ({"nombre en ChirpStack": "nombre publico"})."""
    if PRIVADO.exists():
        return json.loads(PRIVADO.read_text(encoding="utf-8")).get("alias_gateways", {})
    return {}


def parsear(lineas):
    alias = alias_gateways()
    gws = {}                                  # eui -> dict
    metr = defaultdict(dict)                  # (eui, agg, periodo) -> {campo: v}
    actual = None
    for ln in lineas:
        p = ln.rstrip("\r").split("\t")
        if p[0] == "G" and len(p) >= 7:
            gws[p[1]] = dict(nombre=alias.get(p[2], p[2]), alta=p[3], ultima=p[4],
                             intervalo=p[5], propiedades=p[6])
        elif p[0] == "K":
            # metrics:{gw:<eui>}:<AGG>:<AAAAMMDDhhmm>
            k = p[1]
            eui = k.split("{gw:")[1].split("}")[0]
            _, agg, ts = k.rsplit(":", 2)
            actual = (eui, agg, ts)
        elif p[0] == "F" and actual and len(p) == 3:
            metr[actual][p[1]] = float(p[2])
    return gws, metr


def periodo(agg, ts):
    if agg == "MONTH":
        return f"{ts[:4]}-{ts[4:6]}"
    if agg == "DAY":
        return f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}"
    return f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}T{ts[8:10]}:{ts[10:12]}"


def escribir(gws, metr, salida):
    salida.mkdir(parents=True, exist_ok=True)
    nombre = lambda e: gws.get(e, {}).get("nombre", "gateway-desconocido")

    with open(salida / "gateways_estado.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["gateway", "alta_utc", "ultima_conexion_utc",
                    "intervalo_estadisticas_s", "region"])
        for e, g in sorted(gws.items(), key=lambda x: x[1]["nombre"]):
            try:
                reg = json.loads(g["propiedades"]).get("region_config_id", "")
            except ValueError:
                reg = ""
            w.writerow([g["nombre"], g["alta"], g["ultima"], g["intervalo"], reg])

    with open(salida / "gateways_metricas_largo.csv", "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["gateway", "agregacion", "periodo", "metrica", "valor"])
        for (e, agg, ts), campos in sorted(metr.items()):
            for c, v in sorted(campos.items()):
                w.writerow([nombre(e), agg, periodo(agg, ts), c, int(v)])

    cols_rx = [f"rx_{f / 1e6:.1f}" for f in CANALES_125] + ["rx_904.6_500k"]
    for agg, fich in (("DAY", "gateways_dia.csv"), ("MONTH", "gateways_mes.csv")):
        with open(salida / fich, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["gateway", "periodo", "rx", "tx"] + cols_rx
                       + ["rx_fuera_de_plan", "frac_905.3"])
            for (e, a, ts), c in sorted(metr.items(),
                                        key=lambda x: (nombre(x[0][0]), x[0][2])):
                if a != agg:
                    continue
                por = [int(c.get(f"rx_freq_{fr}", 0)) for fr in CANALES_125]
                c500 = int(c.get(f"rx_freq_{CANAL_500}", 0))
                fuera = sum(int(v) for k, v in c.items() if k.startswith("rx_freq_")
                            and int(k[8:]) not in CANALES_125 + [CANAL_500])
                s125 = sum(por)
                frac = f"{por[-1] / s125:.3f}" if s125 else ""
                w.writerow([nombre(e), periodo(a, ts), int(c.get("rx_count", 0)),
                            int(c.get("tx_count", 0))] + por + [c500, fuera, frac])
    return [salida / n for n in ("gateways_estado.csv", "gateways_metricas_largo.csv",
                                 "gateways_dia.csv", "gateways_mes.csv")]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--salida", type=pathlib.Path,
                    default=RAIZ / "analisis" / "resultados" / "gateways")
    a = ap.parse_args()
    gws, metr = parsear(leer_remoto())
    if not gws:
        raise SystemExit("[x] La consulta no devolvio gateways")
    for p in escribir(gws, metr, a.salida):
        print("[ok]", p)


if __name__ == "__main__":
    sys.exit(main())
