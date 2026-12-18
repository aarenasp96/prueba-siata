"""Pruebas de src/modelado.py con series pequeñas inventadas."""

import numpy as np
import pandas as pd

from src.modelado import fuerza, rellenar_por_hora


def test_rellenar_por_hora_solo_toca_los_huecos():
    # Tres días en los que la 01:00 vale 10, 20 y NaN; las demás horas valen 0
    serie = pd.Series(0.0, index=pd.date_range("2026-03-01", periods=72, freq="1h"))
    serie.loc[serie.index.hour == 1] = [10.0, 20.0, np.nan]
    lleno = rellenar_por_hora(serie)
    hueco = pd.Timestamp("2026-03-03 01:00")
    assert lleno[hueco] == 15.0  # la mediana de su hora: entre 10 y 20
    assert lleno.drop(hueco).equals(serie.drop(hueco))  # lo demás no cambia


def test_fuerza_va_de_cero_a_uno():
    ciclo = pd.Series(np.sin(np.arange(240) * 2 * np.pi / 24))
    ruido = pd.Series(np.random.default_rng(0).normal(size=240))
    assert fuerza(ciclo, ciclo * 0) == 1.0  # sin residuo, todo es ciclo
    assert fuerza(ciclo * 0, ruido) == 0.0  # sin ciclo, todo es residuo