"""Pruebas de los indicadores de salud de la red."""

import numpy as np
import pandas as pd
import pytest

from src import indicadores as ind

INICIO = pd.Timestamp("2026-01-01 00:00")
FIN = pd.Timestamp("2026-01-02 23:59")


def test_completitud_compara_estaciones_con_intervalos_distintos():
    # Dos estaciones completas el primer día: una cada minuto y otra cada 5 minutos
    cada_minuto = pd.date_range(INICIO, periods=1440, freq="1min")
    cada_5 = pd.date_range(INICIO, periods=288, freq="5min")
    a = pd.DataFrame({"fecha_hora": cada_minuto, "valor": 1.0})
    b = pd.DataFrame({"fecha_hora": cada_5, "valor": 1.0})
    a = ind.completitud(a, "1min", INICIO, FIN)
    b = ind.completitud(b, "5min", INICIO, FIN)
    assert a["esperados"].iloc[0] == 1440 and b["esperados"].iloc[0] == 288
    assert a["recibidos"].tolist() == [1440, 0]  # el segundo día no llegó nada
    assert b["recibidos"].tolist() == [288, 0]


def test_completitud_no_cuenta_centinelas_ni_repetidos():
    fechas = pd.to_datetime(
        ["2026-01-01 00:00:00", "2026-01-01 00:01:23", "2026-01-01 00:01:00", "2026-01-01 00:02:00"]
    )
    tabla = pd.DataFrame({"fecha_hora": fechas, "valor": [1.0, 2.0, 2.0, -999]})
    salida = ind.completitud(tabla, "1min", INICIO, FIN)
    # 00:00 cuenta; 00:01:23 y 00:01 son la misma posición; 00:02 es centinela
    assert salida["recibidos"].iloc[0] == 2


def test_completitud_solo_espera_la_parte_del_dia_dentro_de_la_ventana():
    # El archivo termina a mediodía del segundo día: esa tarde no se espera
    fechas = pd.date_range(INICIO, "2026-01-02 11:59", freq="1min")
    tabla = pd.DataFrame({"fecha_hora": fechas, "valor": 1.0})
    salida = ind.completitud(tabla, "1min", INICIO, pd.Timestamp("2026-01-02 11:59"))
    assert salida["esperados"].tolist() == [1440, 720]
    assert salida["recibidos"].tolist() == [1440, 720]


def test_conformidad_marca_segundos_repetidos_y_desordenados():
    fechas = pd.Series(
        pd.to_datetime(
            [
                "2026-01-01 00:00:00",
                "2026-01-01 00:01:23",  # con segundos
                "2026-01-01 00:02:00",
                "2026-01-01 00:02:00",  # repetido
                "2026-01-01 00:04:00",
                "2026-01-01 00:03:00",  # desordenado: llega después de las 00:04
            ]
        )
    )
    salida = ind.conformidad(fechas, "1min", INICIO, FIN)
    assert salida.loc["2026-01-01", "registros"] == 6
    assert salida.loc["2026-01-01", "conformes"] == 3


@pytest.mark.parametrize(
    "valor, esperado",
    [
        (0.95, "aceptable"),
        (0.949, "alerta"),
        (0.80, "alerta"),
        (0.799, "crítico"),
        (np.nan, "sin dato"),
    ],
)
def test_semaforo_en_los_umbrales(valor, esperado):
    assert ind.semaforo([valor], "completitud")[0] == esperado


def test_resumir_suma_conteos_en_vez_de_promediar_porcentajes():
    diarios = pd.DataFrame(
        {
            "estación": "nivel",
            "variable": "nivel",
            "esperados": [1440, 1440],
            "recibidos": [1440, 1440],
            "con_valor": [1000, 10],
            "validos": [1000, 0],  # 100 % el primer día y 0 % el segundo
            "registros": [1440, 1440],
            "conformes": [1440, 1440],
        }
    )
    resumen = ind.resumir(diarios)
    # 1000 de 1010 minutos con valor son válidos (99 %), no el 50 % del promedio
    assert resumen["validez"].iloc[0] == pytest.approx(1000 / 1010)
    assert resumen["semáforo validez"].iloc[0] == "aceptable"
