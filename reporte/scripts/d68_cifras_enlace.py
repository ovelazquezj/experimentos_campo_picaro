#!/usr/bin/env python3
"""
d68_cifras_enlace.py - Cifras del enlace que el reporte citaba como «(bitácora)» (D-68, punto 3).

Recalcula, con entradas que constan en el repositorio, las cifras del presupuesto
de enlace al cerro, el pronóstico con n = 2 y la sensibilidad del receptor, y
registra la procedencia del RTT de red, que no se puede reconstruir con datos
publicados. Deja una fila por cifra en ../datos/cifras_enlace.csv.

Entradas:
  ../datos/telemetria.csv   RSSI del mejor punto de banco (sesión 35) y del cerro (sesión 41)
  ../datos/sitios.csv       distancia publicada del cerro (resolución 0,1 km)
  ../borradores/t1_cifras/rtt_uplink_txack.csv   cota reproducible del tiempo de red
  Constantes documentadas en docs/ y en las hojas de datos de Semtech (abajo, con su fuente).

Uso (desde cualquier carpeta):
    python -I d68_cifras_enlace.py

Es autocontenido: no importa nada fuera de esta carpeta y no lee datos privados.
"""
import math
import os

import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.normpath(os.path.join(AQUI, "..", "datos"))
CIFRAS_T1 = os.path.normpath(os.path.join(AQUI, "..", "borradores", "t1_cifras"))
SALIDA = os.path.join(DATOS, "cifras_enlace.csv")

# ---------------------------------------------------------------------------
# Entradas documentadas en el repositorio (cada una con su fuente)
# ---------------------------------------------------------------------------
F_MHZ = 915.0                    # frecuencia de cálculo; la sub-banda 2 va de 903,9 a 905,3 MHz
D_CERRO_KM = 15.266              # haversine con el punto real de operación (docs/EXPERIMENTO.md §4.3; bitácora 2026-08-29)
D_ESE_KM = 0.229                 # punto de banco ESE, sesión 35 (bitácora A-09; docs/PRUEBA-RF-BANCO.md §9: 0,23 km)
P_TX_DBM = 22.0                  # 30 dBm EIRP de US915 recortados a los 22 dBm del SX1262 por RadioLib (docs/PRUEBA-RF-BANCO.md §1 y §4)
P_TX_ALT_DBM = 20.0              # valor de diseño de docs/EXPERIMENTO.md §4.4
G_TX_DBI = 2.0                   # antena de serie del T-Beam Supreme, valor asumido (docs/EXPERIMENTO.md §4.1 y §4.4)
G_RX_DBI = 5.8                   # RAIGEN de fibra de vidrio del gateway del laboratorio (docs/EXPERIMENTO.md §4.2; bitácora A-01)
L_CABLE_DB = 0.3                 # 90 cm de coaxial (docs/EXPERIMENTO.md §4.1 y §4.4)
RX1_DELAY_S = 5.0                # configuración del servidor (bitácora D-08, R-03)

# Hojas de datos de Semtech (citadas por nombre, revisión y tabla).
DS_SX1276 = ("Semtech, SX1276/77/78/79 Datasheet, Rev. 4, marzo de 2015, Table 10 "
             "«LoRa Receiver Specification», RFS_L125_HF (banda 1, 862-1020 MHz, 125 kHz, "
             "máxima ganancia del LNA, LnaBoost, trayectos Rx/Tx separados)")
DS_SX1276_SNR = ("Semtech, SX1276/77/78/79 Datasheet, Rev. 4, marzo de 2015, Table 13 "
                 "«Range of Spreading Factors», columna «LoRa Demodulator SNR»")
DS_SX1262 = ("Semtech, SX1261/2 Data Sheet, Rev. 1.1 (DS.SX1261-2.W.APP), diciembre de 2017, "
             "Table 3-8 «Receive Mode Specifications», RXS_LB (Rx boosted gain, trayectos RF "
             "separados, sin la pérdida del conmutador)")
SENS_SX1276 = {7: -123.0, 8: -126.0, 9: -129.0, 10: -132.0}      # Table 10, RFS_L125_HF
SNR_LIM = {7: -7.5, 8: -10.0, 9: -12.5, 10: -15.0}               # Table 13
SENS_SX1262_TAB = {7: -124.0, 12: -137.0}                        # Table 3-8: solo SF7 y SF12 a 125 kHz


def fspl_db(d_km, f_mhz=F_MHZ):
    """Pérdida en espacio libre (Friis): 20 log10(d_km) + 20 log10(f_MHz) + 32,44."""
    return 20 * math.log10(d_km) + 20 * math.log10(f_mhz) + 32.44


filas = []


def fila(id_, cifra, valor, unidad, metodo, entradas, fuente, reproducible="sí",
         cita_reporte="", nota=""):
    filas.append({"id": id_, "cifra": cifra,
                  "valor": "" if valor is None else round(valor, 2),
                  "unidad": unidad, "metodo": metodo, "entradas": entradas, "fuente": fuente,
                  "reproducible": reproducible, "cita_reporte": cita_reporte, "nota": nota})


tel = pd.read_csv(os.path.join(DATOS, "telemetria.csv"))
sitios = pd.read_csv(os.path.join(DATOS, "sitios.csv")).set_index("sitio")

# ---------------------------------------------------------------------------
# 1. Presupuesto en espacio libre hasta el cerro
# ---------------------------------------------------------------------------
fspl_c = fspl_db(D_CERRO_KM)
k_enlace = P_TX_DBM + G_TX_DBI + G_RX_DBI - L_CABLE_DB
prx_fs = k_enlace - fspl_c
fila("fspl_cerro", "Pérdida en espacio libre hasta el cerro", fspl_c, "dB",
     "20·log10(d_km) + 20·log10(f_MHz) + 32,44",
     f"d = {D_CERRO_KM} km; f = {F_MHZ:g} MHz",
     "docs/EXPERIMENTO.md §4.3 (distancia); fórmula de Friis",
     cita_reporte="§4.2",
     nota=f"Con la distancia publicada en sitios.csv ({sitios.loc['CERRO16', 'dist_gw_min_km_medida']} km, "
          f"resolución 0,1 km) da {fspl_db(sitios.loc['CERRO16', 'dist_gw_min_km_medida']):.2f} dB.")
fila("constante_enlace", "PIRE + ganancia del gateway − pérdida de cable", k_enlace, "dB",
     "P_tx + G_tx + G_rx − L_cable",
     f"P_tx = {P_TX_DBM:g} dBm; G_tx = {G_TX_DBI:g} dBi; G_rx = {G_RX_DBI:g} dBi; L_cable = {L_CABLE_DB:g} dB",
     "docs/PRUEBA-RF-BANCO.md §1 y §4 (P_tx); docs/EXPERIMENTO.md §4.1, §4.2 y §4.4 (ganancias y cable)",
     nota="G_tx es un valor asumido, no medido. Es la constante que usa t1_analisis.py (K_ENLACE).")
fila("prx_espacio_libre_cerro", "Potencia recibida prevista en el cerro, espacio libre", prx_fs, "dBm",
     "(P_tx + G_tx + G_rx − L_cable) − FSPL",
     f"constante_enlace = {k_enlace:g} dB; fspl_cerro = {fspl_c:.2f} dB",
     "este CSV (filas constante_enlace y fspl_cerro)", cita_reporte="§1, §4.2",
     nota="Coincide con los −85,8 dBm de la bitácora (2026-08-29 tarde).")
prx_fs_alt = P_TX_ALT_DBM + G_TX_DBI + G_RX_DBI - L_CABLE_DB - fspl_c
fila("prx_espacio_libre_cerro_20dbm", "Misma cifra con la potencia de diseño de 20 dBm", prx_fs_alt, "dBm",
     "(20 + G_tx + G_rx − L_cable) − FSPL", f"P_tx = {P_TX_ALT_DBM:g} dBm; resto igual",
     "docs/EXPERIMENTO.md §4.4", reproducible="sí",
     nota="Variante. Es la base del margen de ~44 dB que la bitácora dio el 2026-08-29 (mañana). "
          "La fila principal usa 22 dBm, la potencia que aplica RadioLib.")
margen_fs = prx_fs - SENS_SX1276[10]
fila("margen_sf10_espacio_libre", "Margen SF10 del presupuesto en espacio libre", margen_fs, "dB",
     "prx_espacio_libre_cerro − sensibilidad SF10 (SX1276)",
     f"{prx_fs:.2f} dBm; {SENS_SX1276[10]:g} dBm", "este CSV", cita_reporte="§4.2",
     nota="El reporte decía «unos +44 dB», que corresponde a 20 dBm. Con 22 dBm son +46 dB. "
          "Con la sensibilidad SF10 derivada del SX1262 (−131,5 dBm) serían +45,7 dB.")

# ---------------------------------------------------------------------------
# 2. Pronóstico con n = 2 desde el mejor punto de banco (sesión 35, ESE)
# ---------------------------------------------------------------------------
s35 = tel[tel.session_id == 35]
assert (s35.run_label == "20260830-URBANO-A").all() and len(s35) == 33
rssi_ese = s35.rssi_dbm.mean()
d35_pub = s35.dist_gw_mejor_km.median()
fila("rssi_banco_ese", "RSSI medio del mejor punto de banco (ESE, sesión 35)", rssi_ese, "dBm",
     "media de rssi_dbm de los uplinks de la sesión 35",
     f"n = {len(s35)} uplinks", "datos/telemetria.csv",
     nota=f"Mediana {s35.rssi_dbm.median():g} dBm. Distancia publicada {d35_pub:g} km (resolución 0,1 km); "
          f"la documentada es {D_ESE_KM} km.")
pron = rssi_ese - 20 * math.log10(D_CERRO_KM / D_ESE_KM)
fila("pronostico_n2_cerro", "RSSI previsto en el cerro con n = 2 desde el mejor punto de banco", pron, "dBm",
     "RSSI_ref − 10·n·log10(d_cerro / d_ref), n = 2",
     f"RSSI_ref = {rssi_ese:.2f} dBm; d_ref = {D_ESE_KM} km; d_cerro = {D_CERRO_KM} km",
     "datos/telemetria.csv (RSSI); bitácora A-09 y docs/PRUEBA-RF-BANCO.md §9 (d_ref); docs/EXPERIMENTO.md §4.3 (d_cerro)",
     cita_reporte="§4.2", nota="Coincide con los −108,7 dBm de la bitácora (2026-08-29 tarde).")
d41_pub = sitios.loc["CERRO16", "dist_gw_min_km_medida"]
pron_pub = rssi_ese - 20 * math.log10(d41_pub / d35_pub)
fila("pronostico_n2_cerro_dist_publicada", "Misma cifra solo con las distancias de los CSV publicados",
     pron_pub, "dBm", "igual, con d redondeada a 0,1 km",
     f"d_ref = {d35_pub:g} km; d_cerro = {d41_pub:g} km", "datos/telemetria.csv; datos/sitios.csv",
     nota="Sensibilidad al redondeo de la distancia: a 0,2 km, ±0,05 km equivalen a entre −1,9 y +2,5 dB con n = 2.")
margen_pron = pron - SENS_SX1276[10]
fila("margen_sf10_pronostico", "Margen SF10 del pronóstico con n = 2", margen_pron, "dB",
     "pronostico_n2_cerro − sensibilidad SF10 (SX1276)", f"{pron:.2f} dBm; {SENS_SX1276[10]:g} dBm",
     "este CSV", nota="La bitácora daba +24 dB; el cálculo con −132 dBm da +23,3 dB.")

# Medido en el cerro (para las diferencias que cita el texto)
s41 = tel[tel.session_id == 41]
med41, media41 = s41.rssi_dbm.median(), s41.rssi_dbm.mean()
fila("rssi_cerro_mediana", "RSSI medido en el cerro, mediana (sesión 41)", med41, "dBm",
     "mediana de rssi_dbm", f"n = {len(s41)} uplinks", "datos/telemetria.csv",
     nota=f"Media {media41:.1f} dBm.")
fila("cerro_bajo_espacio_libre", "Diferencia espacio libre − medido (mediana) en el cerro",
     prx_fs - med41, "dB", "prx_espacio_libre_cerro − rssi_cerro_mediana", "", "este CSV",
     cita_reporte="§1, §4.2")
fila("cerro_medido_menos_pronostico", "Diferencia medido (media) − pronóstico n = 2 en el cerro",
     media41 - pron, "dB", "media de rssi_dbm (sesión 41) − pronostico_n2_cerro", "",
     "datos/telemetria.csv; este CSV", cita_reporte="§4.2",
     nota=f"Con la mediana: {med41 - pron:+.1f} dB.")

# ---------------------------------------------------------------------------
# 3. Sensibilidad del receptor y límites de demodulación, SF7-SF10 a 125 kHz
# ---------------------------------------------------------------------------
for sf in (7, 8, 9, 10):
    fila(f"sens_sx1276_sf{sf}", f"Sensibilidad SX1276, SF{sf}, 125 kHz", SENS_SX1276[sf], "dBm",
         "valor típico de la hoja de datos", "banda 1 (862-1020 MHz)", DS_SX1276, cita_reporte="§7")
for sf in (7, 8, 9, 10):
    fila(f"snr_limite_sf{sf}", f"SNR mínimo de demodulación, SF{sf}", SNR_LIM[sf], "dB",
         "valor de la hoja de datos", "", DS_SX1276_SNR, cita_reporte="§2.4")
# SX1262: la Table 3-8 solo da SF7 y SF12 a 125 kHz. SF8-SF10 se derivan con
# S = −174 + 10·log10(BW) + NF + SNR_lim, con el NF implícito en el valor de SF7.
nf_impl = SENS_SX1262_TAB[7] - (-174 + 10 * math.log10(125e3) + SNR_LIM[7])
fila("sens_sx1262_sf7", "Sensibilidad SX1262, SF7, 125 kHz", SENS_SX1262_TAB[7], "dBm",
     "valor típico de la hoja de datos", "", DS_SX1262, cita_reporte="§7")
for sf in (8, 9, 10):
    v = -174 + 10 * math.log10(125e3) + nf_impl + SNR_LIM[sf]
    fila(f"sens_sx1262_sf{sf}", f"Sensibilidad SX1262, SF{sf}, 125 kHz (derivada)", v, "dBm",
         "−174 + 10·log10(125 000) + NF + SNR_lim(SF); NF implícito en la sensibilidad SF7",
         f"NF implícito = {nf_impl:.2f} dB; SNR_lim(SF{sf}) = {SNR_LIM[sf]:g} dB",
         f"{DS_SX1262}; {DS_SX1276_SNR}", reproducible="sí (derivada)",
         nota="No está tabulada en la hoja de datos. Control: la misma fórmula da "
              f"{-174 + 10 * math.log10(125e3) + nf_impl - 20:.1f} dBm en SF12, frente a −137 dBm tabulados.")
fila("nota_receptor_uplink", "Receptor de los uplinks", None, "",
     "", "", "REPORTE-PRUEBAS-TERRENO.md §3.2 (gateways)", reproducible="no aplica",
     nota="En los uplinks el receptor es el gateway (SenseCAP M2), no la radio de la sonda. "
          "Su hoja de datos no está en el repositorio: el SX1276/SX1262 se usa como referencia, "
          "igual que en docs/EXPERIMENTO.md §4.4.")

# ---------------------------------------------------------------------------
# 4. RTT de red (~180 ms): procedencia, cota reproducible y método de medida
# ---------------------------------------------------------------------------
fila("rtt_red_180ms", "RTT gateway ↔ servidor de red (~180 ms)", None, "ms",
     "no consta el método", "", "BITACORA.md, R-01 («El RTT medido entre el gateway y el servidor es "
     "de unos 180 ms»); docs/EXPERIMENTO.md §2, H4 («~180 ms medidos México↔servidor en la nube»)",
     reproducible="no", cita_reporte="§3.3",
     nota="No hay en el repositorio ninguna serie de medidas, fecha, extremo ni herramienta: no se "
          "reconstruye y no se da valor. Para medirlo: desde el host de cada gateway, ping ICMP o TCP "
          "al servidor (≥ 1000 muestras repartidas en varios días, publicar la serie y su mediana y p95); "
          "en el gateway UDP (ITPA-IOT-GW00), tiempo PUSH_DATA → PUSH_ACK del packet forwarder; en Basics "
          "Station, el RTT que registra la propia estación.")
rtt = pd.read_csv(os.path.join(CIFRAS_T1, "rtt_uplink_txack.csv")).set_index("gw_tx")
g00 = rtt.loc["ITPA-IOT-GW00"]
fila("cota_red_uplink_txack_gw00", "Cota superior reproducible del tiempo de red: uplink → txack en ITPA-IOT-GW00",
     g00["median"] * 1000, "ms", "mediana de dt_uplink_txack_s del gateway UDP, que confirma al aceptar la orden",
     f"n = {int(g00['size'])}; rango {g00['min']:g}-{g00['max']:g} s",
     "borradores/t1_cifras/rtt_uplink_txack.csv (de datos/latencias.csv)", reproducible="sí (inferido)",
     cita_reporte="§4.3",
     nota="Incluye subida, deduplicación, proceso y bajada: acota el RTT por arriba, no lo mide.")

df = pd.DataFrame(filas)
df.to_csv(SALIDA, index=False, encoding="utf-8")
print(df[["id", "valor", "unidad", "reproducible"]].to_string(index=False))
print(f"\nescrito: {os.path.relpath(SALIDA, os.path.join(AQUI, '..'))} ({len(df)} filas)")
