"""Pruebas de las reglas de calidad (src/calidad.py) con series pequeñas inventadas."""

import numpy as np
import pandas as pd

from src import calidad as cal


def por_minuto(valores, inicio="2026-03-01 00:00"):
    """Una serie con un valor por minuto, como la rejilla de los datos."""
    fechas = pd.date_range(inicio, periods=len(valores), freq="1min")
    return pd.Series(valores, index=fechas, dtype=float)


def test_fuera_de_rango_marca_los_extremos_pero_no_los_faltantes():
    serie = por_minuto([-1, 0, 50, 100, 101, np.nan])
    assert cal.fuera_de_rango(serie, 0, 100).tolist() == [True, False, False, False, True, False]


def test_salto_marca_el_minuto_del_cambio():
    serie = por_minuto([20.0, 20.5, 24.0, 24.2])
    assert cal.salto(serie, 3).tolist() == [False, False, True, False]


def test_sin_variacion_marca_desde_el_minuto_60():
    serie = por_minuto([15.0] * 70 + [16.0])
    marca = cal.sin_variacion(serie, minima=0.1)
    assert not marca.iloc[:59].any()  # aún no se completa una hora
    assert marca.iloc[59:70].all()  # una hora o más sin variar
    assert not marca.iloc[70]  # en la última hora ya varió 1 °C


def test_radiacion_de_noche_solo_se_marca_de_noche():
    horas = pd.to_datetime(
        ["2026-03-01 04:30", "2026-03-01 05:00", "2026-03-01 12:00", "2026-03-01 19:00"]
    )
    radiacion = pd.Series(50.0, index=horas)
    assert cal.radiacion_de_noche(radiacion).tolist() == [True, False, False, True]


def test_pluviometros_en_desacuerdo_desde_tres_vuelcos():
    p2 = por_minuto([0.0] * 10)
    dos = por_minuto([cal.VUELCO] * 2 + [0.0] * 8)
    tres = por_minuto([cal.VUELCO] * 3 + [0.0] * 7)
    assert not cal.pluviometros_en_desacuerdo(dos, p2).any()
    assert cal.pluviometros_en_desacuerdo(tres, p2).any()


def test_lluvia_sin_respaldo_necesita_aire_seco_y_vecina_seca():
    lluvia = por_minuto([0.0] * 30 + [cal.VUELCO] + [0.0] * 30)  # un vuelco en el minuto 30
    aire_seco, aire_humedo = por_minuto([50.0] * 61), por_minuto([90.0] * 61)
    vecina_seca = por_minuto([0.0] * 61)
    vecina_con_lluvia = por_minuto([0.0] * 10 + [0.2] + [0.0] * 50)  # llueve 20 min antes
    assert cal.lluvia_sin_respaldo(lluvia, aire_seco, vecina_seca).sum() == 1
    assert cal.lluvia_sin_respaldo(lluvia, aire_humedo, vecina_seca).sum() == 0
    assert cal.lluvia_sin_respaldo(lluvia, aire_seco, vecina_con_lluvia).sum() == 0


def test_atipicos_mad_encuentra_solo_el_pico():
    ruido = np.random.default_rng(0).normal(0, 0.1, 300)
    serie = por_minuto(5 + ruido)
    serie.iloc[150] = 15.0  # un pico de 10 cm en un minuto
    marca, _ = cal.atipicos_mad(serie)
    assert marca.sum() == 1 and marca.iloc[150]


def test_cambio_de_regimen_encuentra_el_dia_del_cambio():
    dias = pd.date_range("2026-01-01", periods=60, freq="1D")
    ruido = np.random.default_rng(0).normal(0, 0.1, 60)
    serie = pd.Series(np.r_[np.full(40, 2.0), np.full(20, 1.0)] + ruido, index=dias)
    fecha, reduccion = cal.cambio_de_regimen(serie)
    assert fecha == pd.Timestamp("2026-02-10")  # el día 41, el primero del segundo tramo
    assert reduccion > 0.9


def test_banderas_toma_la_mas_grave_y_marca_los_faltantes():
    valores = pd.DataFrame({"t": [20.0, 45.0, 90.0, np.nan]}, index=por_minuto([0] * 4).index)
    marcas = pd.DataFrame(
        {
            "temperatura con salto": [False, True, True, False],  # bandera 3
            "temperatura fuera de rango": [False, False, True, False],  # bandera 4
        },
        index=valores.index,
    )
    assert cal.banderas(marcas, valores)["t"].tolist() == [1, 3, 4, 9]


def test_eventos_une_los_minutos_cercanos():
    marca = por_minuto([0] * 30).astype(bool)
    marca.iloc[[2, 3, 6, 25]] = True  # del 3 al 6 hay 3 minutos: el mismo evento
    eventos = cal.eventos(marca.to_frame("nivel con salto"), "nivel", tolerancia=5)
    assert eventos["minutos marcados"].tolist() == [3, 1]
