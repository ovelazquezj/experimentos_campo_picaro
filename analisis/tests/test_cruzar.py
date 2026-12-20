"""Pruebas de cruzar.py: emparejamiento microSD <-> servidor (A-10, D-70).

Datos sinteticos, sin nada del laboratorio. El caso central reproduce las
pruebas de banco del 2026-08-29: la microSD guardo -A, -A-2 y -A-3 mientras el
servidor abria -A-2, -A-3 y -A-4. Por nombre, dos de los tres casaban con la
sesion EQUIVOCADA; por tiempo casan todos con la correcta.

    cd analisis && python -m pytest tests -q
"""
import csv
import os
import sys
from datetime import datetime, timedelta, timezone

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cruzar  # noqa: E402

T0 = datetime(2026, 8, 29, 15, 0, tzinfo=timezone.utc)
FPORT_URBANO_A = 11


def _sd(directorio, run_id, inicio, n=10, paso_s=8, fcnt0=0):
    """CSV de la microSD con n uplinks cada paso_s segundos."""
    ruta = os.path.join(directorio, f"{run_id}.csv")
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["run_id", "fcnt", "utc", "lat", "lon", "alt", "sats", "fix",
                    "temp_c", "batt_mV", "batt_mA", "dr", "sf", "airtime_ms",
                    "tx_rc", "tipo", "rafaga"])
        for k in range(n):
            t = inicio + timedelta(seconds=k * paso_s)
            w.writerow([run_id, fcnt0 + k, t.isoformat(), "", "", "", 0, 0, 25.0,
                        4100, "", 1, 9, 185, 0, "", ""])
    return ruta


def _app(directorio, run_label, inicio, n=10, paso_s=8, fport=FPORT_URBANO_A,
         fcnt0=0, perdidos=()):
    """CSV de una sesion tal como lo descarga la app (lado recibido)."""
    ruta = os.path.join(directorio, f"{run_label}.csv")
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["ts", "iso", "dev_eui", "f_cnt", "f_port", "rssi", "snr",
                    "gateway_id", "dr"])
        for k in range(n):
            if k in perdidos:
                continue
            t = inicio + timedelta(seconds=k * paso_s + 1)
            w.writerow([t.timestamp(), t.isoformat(), "0000000000000000",
                        fcnt0 + k, fport, -100, 5.0, "gw", 1])
    return ruta


def _corrida(run_id, inicio, fin, fport=FPORT_URBANO_A):
    return {"run_id": run_id, "fport": fport,
            "utc_inicio": inicio.isoformat(), "utc_fin": fin.isoformat()}


def _sesion(run_label, desde, hasta, fport=FPORT_URBANO_A):
    return {"run_label": run_label, "fport": fport, "desde": desde,
            "hasta": hasta, "n": 10}


# --- emparejar(): logica pura ------------------------------------------------

def test_mismo_nombre_y_solape_es_ok():
    c = _corrida("20260829-URBANO-A", T0, T0 + timedelta(minutes=10))
    s = _sesion("20260829-URBANO-A", T0, T0 + timedelta(minutes=10))
    e = cruzar.emparejar(c, [s], 120)
    assert e["estado"] == "OK"
    assert e["sesion"] is s


def test_mismo_nombre_sin_solape_avisa_y_propone_por_tiempo():
    c = _corrida("20260829-URBANO-A-2", T0, T0 + timedelta(minutes=10))
    mismo = _sesion("20260829-URBANO-A-2", T0 - timedelta(hours=1),
                    T0 - timedelta(minutes=50))
    bueno = _sesion("20260829-URBANO-A-3", T0, T0 + timedelta(minutes=10))
    e = cruzar.emparejar(c, [mismo, bueno], 120)
    assert e["estado"] == "SIN_SOLAPE"
    assert e["sesion"] is mismo
    assert e["propuesta"] is bueno
    assert "NO ES LA MISMA CORRIDA" in e["detalle"]
    assert "20260829-URBANO-A-3" in e["detalle"]


def test_nombre_distinto_propone_la_que_se_solapa():
    c = _corrida("20260829-URBANO-A", T0, T0 + timedelta(minutes=10))
    s = _sesion("20260829-URBANO-A-2", T0 + timedelta(seconds=5),
                T0 + timedelta(minutes=10))
    e = cruzar.emparejar(c, [s], 120)
    assert e["estado"] == "NOMBRE_DISTINTO"
    assert e["propuesta"] is s


def test_por_tiempo_solo_cuenta_el_mismo_fport():
    c = _corrida("20260829-URBANO-A", T0, T0 + timedelta(minutes=10))
    otra_clase = _sesion("20260829-URBANO-C", T0, T0 + timedelta(minutes=10),
                         fport=12)
    e = cruzar.emparejar(c, [otra_clase], 120)
    assert e["estado"] == "SIN_SESION"
    assert e["propuesta"] is None


def test_la_tolerancia_admite_un_hueco_pequeno():
    # La sesion empieza 60 s despues del ultimo uplink de la microSD: dentro de
    # la holgura de 120 s, fuera con 30 s.
    c = _corrida("X-URBANO-A", T0, T0 + timedelta(minutes=10))
    s = _sesion("20260829-URBANO-A", T0 + timedelta(minutes=11),
                T0 + timedelta(minutes=20))
    assert cruzar.emparejar(c, [s], 120)["estado"] == "NOMBRE_DISTINTO"
    assert cruzar.emparejar(c, [s], 30)["estado"] == "SIN_SESION"


def test_varias_candidatas_gana_la_de_mas_solape_y_se_dice():
    c = _corrida("20260829-URBANO-A", T0, T0 + timedelta(minutes=10))
    poca = _sesion("20260829-URBANO-A-2", T0 - timedelta(minutes=9),
                   T0 + timedelta(minutes=1))
    mucha = _sesion("20260829-URBANO-A-3", T0 + timedelta(minutes=1),
                    T0 + timedelta(minutes=10))
    e = cruzar.emparejar(c, [poca, mucha], 120)
    assert e["propuesta"] is mucha
    assert "1 sesion(es) mas" in e["detalle"]


def test_sin_hora_en_la_microsd_no_se_puede_comprobar():
    c = {"run_id": "00000000-URBANO-A", "fport": FPORT_URBANO_A,
         "utc_inicio": "", "utc_fin": ""}
    e = cruzar.emparejar(c, [], 120)
    assert e["estado"] == "SIN_HORA"


# --- leer_sesiones_app() -----------------------------------------------------

def test_leer_sesiones_ignora_los_auxiliares_y_las_vacias(tmp_path):
    _app(tmp_path, "20260829-URBANO-A", T0)
    (tmp_path / "20260829-URBANO-A_dl.csv").write_text("seq,fport,ts,iso,origin\n")
    (tmp_path / "20260829-URBANO-A_pos.csv").write_text("ts,iso,lat,lon\n")
    (tmp_path / "20260829-URBANO-A-2.csv").write_text("ts,f_cnt,f_port\n")
    ses = cruzar.leer_sesiones_app(str(tmp_path))
    assert [s["run_label"] for s in ses] == ["20260829-URBANO-A"]
    assert ses[0]["fport"] == FPORT_URBANO_A
    assert ses[0]["desde"] < ses[0]["hasta"]


# --- extremo a extremo: el caso del banco del 2026-08-29 --------------------

@pytest.fixture
def banco(tmp_path):
    """Tres intentos de URBANO-A separados 30 min. La microSD los llama -A,
    -A-2, -A-3; el servidor, -A-2, -A-3, -A-4 (ya habia gastado -A)."""
    sd, app, sal = tmp_path / "sd", tmp_path / "app", tmp_path / "res"
    sd.mkdir(); app.mkdir()
    # El servidor ya tenia una sesion -A de otro momento del dia.
    _app(app, "20260829-URBANO-A", T0 - timedelta(hours=3), fcnt0=500)
    nombres_sd = ["20260829-URBANO-A", "20260829-URBANO-A-2", "20260829-URBANO-A-3"]
    nombres_srv = ["20260829-URBANO-A-2", "20260829-URBANO-A-3", "20260829-URBANO-A-4"]
    for k, (n_sd, n_srv) in enumerate(zip(nombres_sd, nombres_srv)):
        inicio = T0 + timedelta(minutes=30 * k)
        _sd(sd, n_sd, inicio, fcnt0=100 * k)
        _app(app, n_srv, inicio, fcnt0=100 * k, perdidos=(3,))
    return sd, app, sal


def _correr(monkeypatch, sd, app, sal):
    monkeypatch.setattr(sys, "argv", ["cruzar.py", "--sd", str(sd), "--app", str(app),
                                      "--salida", str(sal)])
    cruzar.main()


def test_banco_20260829_avisa_y_propone_por_tiempo(monkeypatch, banco, capsys):
    sd, app, sal = banco
    _correr(monkeypatch, sd, app, sal)
    salida = capsys.readouterr().out

    with open(sal / "emparejamiento.csv", newline="", encoding="utf-8") as fh:
        filas = {r["run_id"]: r for r in csv.DictReader(fh)}

    assert filas["20260829-URBANO-A"]["estado"] == "SIN_SOLAPE"
    assert filas["20260829-URBANO-A"]["sesion_por_tiempo"] == "20260829-URBANO-A-2"
    assert filas["20260829-URBANO-A-2"]["estado"] == "SIN_SOLAPE"
    assert filas["20260829-URBANO-A-2"]["sesion_por_tiempo"] == "20260829-URBANO-A-3"
    assert filas["20260829-URBANO-A-3"]["estado"] == "SIN_SOLAPE"
    assert filas["20260829-URBANO-A-3"]["sesion_por_tiempo"] == "20260829-URBANO-A-4"

    # El aviso sale por pantalla y en resumen.txt, no solo en un CSV.
    assert "no casan por nombre y tiempo" in salida
    texto = (sal / "resumen.txt").read_text(encoding="utf-8")
    assert "EMPAREJAMIENTO MICROSD <-> SERVIDOR" in texto
    assert "[!] 20260829-URBANO-A " in texto

    # resumen.csv lleva la sesion propuesta y el estado, al final.
    with open(sal / "resumen.csv", newline="", encoding="utf-8") as fh:
        res = {r["run_id"]: r for r in csv.DictReader(fh)}
    assert res["20260829-URBANO-A-2"]["sesion_servidor"] == "20260829-URBANO-A-3"
    assert res["20260829-URBANO-A-2"]["emparejamiento"] == "SIN_SOLAPE"

    # El PDR no dependia del nombre: 9 de 10 en cada intento.
    for r in res.values():
        assert r["recibidos"] == "9" and r["enviados_aire"] == "10"


def test_con_d70_los_nombres_casan_y_no_hay_aviso(monkeypatch, tmp_path, capsys):
    """Con la app fijando el run_id (D-70) los nombres coinciden: todo OK."""
    sd, app, sal = tmp_path / "sd", tmp_path / "app", tmp_path / "res"
    sd.mkdir(); app.mkdir()
    for k, nombre in enumerate(["20260829-URBANO-A-2", "20260829-URBANO-A-3"]):
        inicio = T0 + timedelta(minutes=30 * k)
        _sd(sd, nombre, inicio, fcnt0=100 * k)
        _app(app, nombre, inicio, fcnt0=100 * k)
    _correr(monkeypatch, sd, app, sal)
    assert "no casan" not in capsys.readouterr().out
    with open(sal / "emparejamiento.csv", newline="", encoding="utf-8") as fh:
        assert {r["estado"] for r in csv.DictReader(fh)} == {"OK"}
