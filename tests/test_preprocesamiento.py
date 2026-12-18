"""Pruebas de src/preprocesamiento.py con datos pequeños inventados."""

import numpy as np
import pandas as pd

from src.preprocesamiento import agregar, limpiar, regularizar

# Rejilla de prueba: 5 minutos, de 00:00 a 00:04 (hora local)
INICIO = pd.Timestamp("2025-12-01 00:00")
FIN = pd.Timestamp("2025-12-01 00:04")


def tabla(filas):
    """Un DataFrame con la forma de los CSV a partir de (fecha_hora, valor, calidad)."""
    df = pd.DataFrame(filas, columns=["fecha_hora", "valor", "calidad"])
    df["fecha_hora"] = pd.to_datetime(df["fecha_hora"])
    return df


def test_regularizar_corre_el_reloj_y_lleva_al_minuto():
    # Reloj 5 h adelantado: las 05:00 del registro son las 00:00 locales.
    # 05:01:40 cae en el minuto 05:01, que ya tiene registro: se queda el primero (2.0).
    # 05:03:20 cae en un minuto vacío y lo llena.
    df = tabla(
        [
            ("2025-12-01 05:00:00", 1.0, 1),
            ("2025-12-01 05:01:00", 2.0, 1),
            ("2025-12-01 05:01:40", 9.0, 1),
            ("2025-12-01 05:03:20", 4.0, 1),
        ]
    )
    out = regularizar(df, restar_horas=5, inicio=INICIO, fin=FIN)
    assert list(out.index) == list(pd.date_range(INICIO, FIN, freq="1min"))
    # 00:02 y 00:04 no tienen registro: quedan NaN, a la vista
    np.testing.assert_array_equal(out["valor"], [1.0, 2.0, np.nan, 4.0, np.nan])


def test_centinela_queda_nan_y_no_cero():
    df = tabla(
        [
            ("2025-12-01 00:00", 0.254, 1),
            ("2025-12-01 00:01", -999.0, 151),
            ("2025-12-01 00:02", 0.0, 1),
        ]
    )
    out = limpiar(regularizar(df, inicio=INICIO, fin=FIN), ["valor"])
    # el -999 pasa a NaN; el 0 de verdad se queda como 0
    np.testing.assert_array_equal(out["valor"], [0.254, np.nan, 0.0, np.nan, np.nan])


def test_calidad_no_aceptada_queda_nan():
    df = tabla(
        [
            ("2025-12-01 00:00", 2.6, 1),
            ("2025-12-01 00:01", 164.9, 151),
            ("2025-12-01 00:02", 2.7, 1),
        ]
    )
    out = limpiar(regularizar(df, inicio=INICIO, fin=FIN), ["valor"], calidades_validas=[1])
    np.testing.assert_array_equal(out["valor"], [2.6, np.nan, 2.7, np.nan, np.nan])


def test_hora_con_menos_de_30_minutos_queda_nan():
    minutos = pd.date_range("2025-12-01 00:00", periods=120, freq="1min")
    valores = pd.Series(1.0, index=minutos)
    valores.iloc[30:60] = np.nan  # primera hora: 30 minutos válidos
    valores.iloc[60:91] = np.nan  # segunda hora: 29 minutos válidos
    out = agregar(valores, "1h", "mean", minimo=30)
    np.testing.assert_array_equal(out, [1.0, np.nan])


def test_suma_diaria_pide_el_dia_casi_completo():
    minutos = pd.date_range("2025-12-01 00:00", periods=2 * 1440, freq="1min")
    lluvia = pd.Series(0.0, index=minutos)
    lluvia.iloc[100] = 0.254  # día 1: completo, con un vuelco
    lluvia.iloc[1440 : 1440 + 73] = np.nan  # día 2: 1367 minutos válidos, uno menos del mínimo
    out = agregar(lluvia, "1D", "sum", minimo=1368)
    np.testing.assert_array_equal(out, [0.254, np.nan])