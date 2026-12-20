#!/usr/bin/env python3
"""
escucha_gateways.py — Escucha, en SOLO LECTURA, todas las tramas que los
gateways entregan al LNS (no solo las de nuestros dispositivos) y las resume por
gateway y por canal.

PARA QUE
--------
Las estadisticas de ChirpStack solo cuentan paquetes por frecuencia. Para saber
con que senal llega el trafico AJENO a cada gateway (y comparar dos gateways del
mismo sitio, o vigilar un canal como 905,3 MHz durante una corrida) hace falta
ver cada trama: frecuencia, SF, RSSI, SNR, CRC y tipo de mensaje LoRaWAN.

COMO
----
Entra por SSH al servidor y, dentro del contenedor de Mosquitto, ejecuta
`mosquitto_sub` sobre `us915_1/gateway/+/event/up` con el usuario MQTT de
ChirpStack (lo lee del .env del servidor; nunca sale de alli). Es una
suscripcion con sesion limpia y un tiempo maximo (-W): no deja nada atras ni
cambia nada. Las tramas vienen en Protobuf (chirpstack-api gw.UplinkFrame) y se
decodifican aqui con un lector minimo, sin dependencias.

SALIDA (en --salida, por defecto analisis/resultados/gateways/)
------
  escucha_<AAAAMMDD-hhmm>_tramas.csv   una fila por trama y gateway
  escucha_<AAAAMMDD-hhmm>_resumen.csv  gateway x canal: n, % CRC_OK, % LoRaWAN
                                       valido, mediana de RSSI y SNR
Ni EUIs ni DevAddr: el gateway sale por nombre y la trama solo por su tipo.

USO
---
    python servidor/escucha_gateways.py --minutos 30
    python servidor/escucha_gateways.py --crudo captura.txt   # reanaliza una captura

Credenciales: las mismas que metricas_gateways.py (servidor/ids_privados.json,
clave "ssh", o variables PICARO_SSH_*).
"""
import argparse
import collections
import csv
import datetime as dt
import pathlib
import statistics as st
import struct
import subprocess
import sys

import metricas_gateways as mg

TOPICO = "us915_1/gateway/+/event/up"
CRC = {0: "NO_CRC", 1: "BAD_CRC", 2: "CRC_OK"}
MTYPE = ["JoinRequest", "JoinAccept", "UnconfirmedDataUp", "UnconfirmedDataDown",
         "ConfirmedDataUp", "ConfirmedDataDown", "RejoinRequest", "Proprietary"]


# --- Protobuf minimo ---------------------------------------------------------
def _varint(b, i):
    v = s = 0
    while True:
        x = b[i]
        i += 1
        v |= (x & 0x7F) << s
        s += 7
        if not x & 0x80:
            return v, i


def campos(b):
    """{numero: [valores]} de un mensaje Protobuf (sin esquema)."""
    out = collections.defaultdict(list)
    i = 0
    while i < len(b):
        k, i = _varint(b, i)
        n, t = k >> 3, k & 7
        if t == 0:
            v, i = _varint(b, i)
        elif t == 1:
            v, i = b[i:i + 8], i + 8
        elif t == 2:
            ln, i = _varint(b, i)
            v, i = b[i:i + ln], i + ln
        elif t == 5:
            v, i = b[i:i + 4], i + 4
        else:
            raise ValueError("tipo de cable no soportado")
        out[n].append(v)
    return out


def _int32(v):
    return v - (1 << 64) if v >= 1 << 63 else v


def decodificar(hexa):
    """gw.UplinkFrame -> dict. Campos (chirpstack-api v4, gw.proto):
    UplinkFrame: 1 phy_payload, 4 tx_info, 5 rx_info
    UplinkTxInfo: 1 frequency, 2 modulation{3 lora{1 bandwidth, 2 sf}}
    UplinkRxInfo: 1 gateway_id, 6 rssi, 7 snr, 16 crc_status"""
    f = campos(bytes.fromhex(hexa))
    phy = f[1][0] if f[1] else b""
    tx = campos(f[4][0]) if f[4] else {}
    rx = campos(f[5][0]) if f[5] else {}
    sf = bw = None
    if tx.get(2):
        mod = campos(tx[2][0])
        if mod.get(3):
            lora = campos(mod[3][0])
            bw = lora.get(1, [None])[0]
            sf = lora.get(2, [None])[0]
    mtype = MTYPE[phy[0] >> 5] if phy else ""
    largo_ok = {"JoinRequest": len(phy) == 23}.get(mtype, len(phy) >= 12)
    valido = bool(phy) and (phy[0] & 0x03) == 0 and largo_ok \
        and mtype in ("JoinRequest", "UnconfirmedDataUp", "ConfirmedDataUp", "RejoinRequest")
    return dict(
        eui=rx.get(1, [b""])[0].decode(errors="replace"),
        freq=tx.get(1, [0])[0],
        sf=sf, bw=bw,
        rssi=_int32(rx[6][0]) if rx.get(6) else None,
        # proto3 omite los valores 0: sin campo 7, el SNR es 0,0 dB
        snr=round(struct.unpack("<f", rx[7][0])[0], 2) if rx.get(7) else 0.0,
        crc=CRC.get(rx.get(16, [0])[0], "?"),
        mtype=mtype, largo=len(phy), lorawan_valido=valido)


# --- Captura -----------------------------------------------------------------
def capturar(minutos):
    destino, llave, dir_stack = mg.config_ssh()
    remoto = (f"cd '{dir_stack}' && set -a && . ./.env && set +a && "
              "docker compose exec -T mosquitto mosquitto_sub -h localhost -p 1883 "
              "-u \"$MQTT_CHIRPSTACK_USER\" -P \"$MQTT_CHIRPSTACK_PASSWORD\" "
              f"-i lectura-escucha-$$ -t '{TOPICO}' -F '%U %t %x' -W {int(minutos * 60)} "
              "</dev/null")
    r = subprocess.run([mg.binario_ssh(), "-i", llave, "-o", "BatchMode=yes",
                        destino, remoto], capture_output=True,
                       timeout=minutos * 60 + 120)
    # mosquitto_sub sale con codigo 27 al vencer -W: no es un error
    if r.returncode not in (0, 27) and not r.stdout:
        raise SystemExit("[x] Fallo la captura:\n" + r.stderr.decode(errors="replace")[-800:])
    return r.stdout.decode(errors="replace").splitlines()


def nombres_gateways():
    gws, _ = mg.parsear(l for l in mg.leer_remoto() if l.startswith("G\t"))
    return {e: g["nombre"] for e, g in gws.items()}


def analizar(lineas, nombres):
    tramas = []
    for ln in lineas:
        p = ln.split(" ")
        if len(p) != 3 or "/event/up" not in p[1]:
            continue
        try:
            d = decodificar(p[2])
        except (ValueError, IndexError, struct.error):
            continue
        d["t"] = dt.datetime.fromtimestamp(float(p[0]), dt.timezone.utc).isoformat()[:23]
        d["gateway"] = nombres.get(d.pop("eui"), "gateway-desconocido")
        tramas.append(d)
    return tramas


def resumir(tramas):
    g = collections.defaultdict(list)
    for t in tramas:
        g[(t["gateway"], t["freq"])].append(t)
        g[(t["gateway"], "todos")].append(t)
    filas = []
    for (gw, fr), v in sorted(g.items(), key=lambda x: (x[0][0], str(x[0][1]))):
        ok = [x for x in v if x["crc"] == "CRC_OK"]
        val = [x for x in ok if x["lorawan_valido"]]
        med = lambda xs, k: (st.median(x[k] for x in xs if x[k] is not None)
                             if any(x[k] is not None for x in xs) else "")
        filas.append(dict(
            gateway=gw, canal_mhz=fr if fr == "todos" else f"{fr / 1e6:.1f}",
            tramas=len(v), crc_ok_pct=round(100 * len(ok) / len(v), 1),
            lorawan_valido_pct=round(100 * len(val) / len(v), 1),
            rssi_mediana_validas=med(val, "rssi"), snr_mediana_validas=med(val, "snr"),
            rssi_mediana_invalidas=med([x for x in v if x not in val], "rssi"),
            snr_mediana_invalidas=med([x for x in v if x not in val], "snr")))
    return filas


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--minutos", type=float, default=30)
    ap.add_argument("--crudo", type=pathlib.Path,
                    help="reanalizar una captura guardada (lineas '%%U %%t %%x')")
    ap.add_argument("--guardar-crudo", type=pathlib.Path,
                    help="guardar la captura cruda (CONTIENE EUIs: fuera del repo)")
    ap.add_argument("--salida", type=pathlib.Path,
                    default=mg.RAIZ / "analisis" / "resultados" / "gateways")
    a = ap.parse_args()

    lineas = (a.crudo.read_text(encoding="utf-8").splitlines() if a.crudo
              else capturar(a.minutos))
    if a.guardar_crudo:
        a.guardar_crudo.write_text("\n".join(lineas), encoding="utf-8")
    tramas = analizar(lineas, nombres_gateways())
    if not tramas:
        raise SystemExit("[x] Sin tramas")
    a.salida.mkdir(parents=True, exist_ok=True)
    sello = tramas[0]["t"][:16].replace("-", "").replace(":", "").replace("T", "-")
    f1 = a.salida / f"escucha_{sello}_tramas.csv"
    f2 = a.salida / f"escucha_{sello}_resumen.csv"
    cols = ["t", "gateway", "freq", "sf", "bw", "rssi", "snr", "crc", "mtype",
            "largo", "lorawan_valido"]
    with open(f1, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(tramas)
    filas = resumir(tramas)
    with open(f2, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"[ok] {len(tramas)} tramas, {tramas[0]['t']} -> {tramas[-1]['t']} UTC")
    print("[ok]", f1)
    print("[ok]", f2)


if __name__ == "__main__":
    sys.exit(main())
