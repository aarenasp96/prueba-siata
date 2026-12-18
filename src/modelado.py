"""Modelado de series de tiempo (Tarea B).

B2: diagnóstico de las series (descomposición, estacionariedad, autocorrelación).
"""

import warnings

import pandas as pd
from statsmodels.tools.sm_exceptions import InterpolationWarning
from statsmodels.tsa.stattools import adfuller, kpss

UMBRAL_LLUVIA = 1.0  # mm: día con lluvia, la convención usual en climatología


# ---------------------------------------------------------------- B2
def rellenar_por_hora(serie: pd.Series) -> pd.Series:
    """Rellena las horas sin dato con la mediana de esa hora del día.

    Solo para métodos que no aceptan huecos (STL, ADF, KPSS, ACF). Es un
    relleno grueso: sirve para describir la serie, no para medir pronósticos.
    """
    perfil = serie.groupby(serie.index.hour).transform("median")
    return serie.fillna(perfil)


def fuerza(componente: pd.Series, residuo: pd.Series) -> float:
    """Qué tanto pesa un componente de STL frente al residuo (0 = nada, 1 = todo).

    F = max(0, 1 - Var(residuo) / Var(componente + residuo)), la medida de
    Wang, Smith y Hyndman (2006) que usa el libro FPP3 (sección 4.3).
    """
    return max(0.0, 1 - residuo.var() / (componente + residuo).var())


def estacionariedad(serie: pd.Series) -> dict:
    """Pruebas ADF y KPSS, que tienen hipótesis nulas opuestas.

    ADF:  H0 = la serie tiene raíz unitaria (no es estacionaria).
    KPSS: H0 = la serie es estacionaria.
    KPSS solo reporta p entre 0,01 y 0,10; fuera de ese rango devuelve el
    extremo y avisa. El aviso se silencia porque ya se sabe: 0,01 es "0,01 o menos".
    """
    serie = serie.dropna()
    p_adf = adfuller(serie, autolag="AIC", result_object=True).pvalue
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", InterpolationWarning)
        p_kpss = kpss(serie, regression="c", nlags="auto", result_object=True).pvalue
    if p_adf < 0.05 and p_kpss > 0.05:
        lectura = "estacionaria"
    elif p_adf >= 0.05 and p_kpss <= 0.05:
        lectura = "no estacionaria"
    elif p_adf < 0.05:
        lectura = "sin raíz unitaria, pero su nivel cambia"
    else:
        lectura = "las pruebas no deciden"
    return {"p ADF": round(p_adf, 4), "p KPSS": round(p_kpss, 3), "lectura": lectura}