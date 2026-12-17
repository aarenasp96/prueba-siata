"""Pruebas de src/perfilamiento.py con una serie pequeña inventada."""

import pandas as pd
import pytest

from src.perfilamiento import (
    completitud,
    contar_centinelas,
    listar_huecos,
    revisar_tiempo,
)

# Rejilla de prueba: 10 minutos, de 00:00 a 00:09
INICIO = pd.Timestamp("2025-12-01 00:00")
FIN = pd.Timestamp("2025-12-01 00:09")


@pytest.fixture
def serie():
    """8 filas con problemas conocidos:
    - 00:01 aparece dos veces con los mismos valores (duplicado idéntico)
    - 00:02 aparece dos veces con valores distintos (conflicto)
    - faltan 00:03, 00:04, 00:07 y 00:08 (dos huecos de 2 minutos)
    - en 00:05 hay un -999 (centinela)
    """
    filas = [
        ("00:00", 1.0, 1),
        ("00:01", 2.0, 1),
        ("00:01", 2.0, 1),
        ("00:02", 3.0, 1),
        ("00:02", 9.9, 151),
        ("00:05", -999.0, 151),
        ("00:06", 4.0, 1),
        ("00:09", 5.0, 1),
    ]
    return pd.DataFrame(
        {
            "codigo": 803,
            "fecha_hora": pd.to_datetime(["2025-12-01 " + h for h, _, _ in filas]),
            "nivel": [v for _, v, _ in filas],
            "calidad": [c for _, _, c in filas],
        }
    )


def test_cuenta_duplicados_y_conflictos(serie):
    r = revisar_tiempo(serie, INICIO, FIN)
    assert r["filas"] == 8
    assert r["fechas_unicas"] == 6
    assert r["filas_duplicadas_identicas"] == 1
    assert r["filas_en_conflicto"] == 1


def test_cuenta_minutos_faltantes(serie):
    r = revisar_tiempo(serie, INICIO, FIN)
    assert r["minutos_esperados"] == 10
    assert r["minutos_presentes"] == 6
    assert r["minutos_faltantes"] == 4


def test_detecta_desorden(serie):
    desordenada = serie.iloc[[0, 3, 1]]  # 00:00, 00:02, 00:01
    r = revisar_tiempo(desordenada, INICIO, FIN)
    assert not r["ordenado"]
    assert r["saltos_hacia_atras"] == 1


def test_lista_huecos_con_inicio_fin_y_duracion(serie):
    huecos = listar_huecos(serie, INICIO, FIN)
    assert len(huecos) == 2
    assert list(huecos["minutos"]) == [2, 2]
    assert huecos.loc[0, "inicio"] == pd.Timestamp("2025-12-01 00:03")
    assert huecos.loc[1, "fin"] == pd.Timestamp("2025-12-01 00:08")


def test_completitud_por_hora(serie):
    tabla = completitud(serie, "hora", INICIO, FIN)
    assert tabla.loc[0, "pct_completitud"] == 60.0  # 6 de 10 minutos


def test_cuenta_centinelas(serie):
    tabla = contar_centinelas(serie)
    assert tabla.loc["nivel", "-999"] == 1
    assert tabla.loc["nivel", "9999"] == 0