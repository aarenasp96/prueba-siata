"""Pruebas de las funciones de relaciones (Tarea D)."""

import numpy as np
import pandas as pd

from src import relaciones as rel


def test_correlacion_cruzada_encuentra_el_retraso():
    rng = np.random.default_rng(0)
    x = pd.Series(rng.normal(size=500))
    y = x.shift(3)  # y repite a x con 3 pasos de retraso
    cc = rel.correlacion_cruzada(x, y, range(-5, 6))
    assert cc.idxmax() == 3
    assert cc[3] > 0.99


def test_sin_ciclo_diario_quita_un_ciclo_puro():
    horas = pd.date_range("2026-01-01", periods=24 * 10, freq="h")
    ciclo = np.sin(horas.hour.to_numpy() / 24 * 2 * np.pi)
    df = pd.DataFrame({"x": 20 + 5 * ciclo}, index=horas)
    assert rel.sin_ciclo_diario(df)["x"].abs().max() < 1e-9


def test_subida_mide_desde_la_hora_previa():
    minutos = pd.date_range("2026-01-01 10:00", periods=240, freq="min")
    nivel = pd.Series(3.0, index=minutos)
    nivel.loc["2026-01-01 11:20":"2026-01-01 11:40"] = 9.0  # una creciente de 6 cm
    assert rel.subida(nivel, "2026-01-01 11:00") == 6.0
    assert np.isnan(rel.subida(nivel, "2026-01-01 10:10"))  # sin la hora previa completa


def test_permutacion_medianas():
    rng = np.random.default_rng(1)
    _, p_distintos = rel.permutacion_medianas(rng.normal(3, 1, 40), rng.normal(0, 1, 400))
    _, p_iguales = rel.permutacion_medianas(rng.normal(0, 1, 40), rng.normal(0, 1, 400))
    assert p_distintos < 0.01
    assert p_iguales > 0.05


def test_aguaceros_y_horas_secas():
    horas = pd.date_range("2026-01-01", periods=48, freq="h")
    lluvia = pd.Series(0.0, index=horas)
    lluvia.iloc[[15, 16, 17]] = 8.0  # un aguacero de 3 horas: cuenta una vez
    lluvia.iloc[[30]] = 6.0  # otro, 13 h después
    assert list(rel.aguaceros(lluvia, umbral=5)) == [horas[15], horas[30]]
    secas = rel.horas_secas(lluvia, {15}, margen=3)
    assert list(secas) == [horas[39]]  # el día 1 a las 15 h llueve; el día 2 a las 15 h no
