"""Pruebas de src/modelado.py con series pequeñas inventadas.

B2: el relleno y la fuerza de STL. B3 y B4: que la validación no deje ver el futuro.
"""

import numpy as np
import pandas as pd

from src.modelado import _intervalo_mezcla, fuerza, origen_movil, rellenar_por_hora, rezagos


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


def test_origen_movil_solo_ve_el_pasado():
    serie = pd.Series(1.0, index=pd.date_range("2026-03-01", periods=24 * 10, freq="1h"))
    vistos = []

    def espia(historia, horas):
        # Un "modelo" que anota hasta dónde llega la historia que recibe
        vistos.append((historia.index.max(), horas.min()))
        return pd.DataFrame({"pronostico": 0.0, "inferior": 0.0, "superior": 0.0}, index=horas)

    origenes = pd.date_range("2026-03-05", "2026-03-08", freq="1D")
    origen_movil(serie, {"espía": espia}, origenes, horizonte=24, periodo=24)
    assert len(vistos) == 4
    for ultimo_visto, primero_pronosticado in vistos:
        assert ultimo_visto < primero_pronosticado


def test_rezagos_no_usan_el_dia_que_se_pronostica():
    horas = pd.date_range("2026-03-01", periods=24 * 9, freq="1h")
    serie = pd.Series(1.0, index=horas)
    serie.iloc[-24:] = 1000.0  # el último día: lo que se quiere pronosticar
    X = rezagos(serie)
    # ninguna variable del último día puede contener sus propios valores
    assert (X.iloc[-24:].drop(columns="hora") < 1000).all().all()


def test_intervalo_de_la_lluvia_empieza_en_cero_si_es_probable_no_llover():
    cantidades = pd.Series([2.0, 5.0, 10.0, 20.0])
    inferior, superior = _intervalo_mezcla(0.3, cantidades)
    assert inferior == 0.0  # con 70 % de no llover, el cuantil 10 es 0 mm
    assert superior == np.quantile(cantidades, (0.9 - 0.7) / 0.3)