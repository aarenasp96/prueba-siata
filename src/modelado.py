"""Modelado de series de tiempo (Tarea B).

B2: diagnóstico de las series (descomposición, estacionariedad, autocorrelación).
B3: modelos, todos con la misma forma: (historia, fechas) -> pronóstico e intervalo.
B4: validación de origen móvil y métricas (MAE, RMSE, MASE).
B5: intervalos del 80 % y su cobertura.
"""

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from statsmodels.tools.sm_exceptions import InterpolationWarning
from statsmodels.tsa.exponential_smoothing.ets import ETSModel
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


# ---------------------------------------------------------------- B3: modelos
# Todos los modelos tienen la misma forma: reciben la historia (todo lo que
# hay antes del origen) y las fechas a pronosticar, y devuelven un DataFrame
# con pronostico, inferior y superior (intervalo del 80 %). Así se evalúan
# todos con el mismo código y ninguno puede ver el futuro.
NIVEL_INTERVALO = 0.80
CUANTILES = ((1 - NIVEL_INTERVALO) / 2, 0.5, (1 + NIVEL_INTERVALO) / 2)  # 0,10; 0,50; 0,90


def ingenuo_estacional(historia: pd.Series, horas: pd.DatetimeIndex) -> pd.DataFrame:
    """Referencia: cada hora de mañana, lo mismo que ayer a esa hora.

    El intervalo sale de los errores que este mismo método cometió en la
    historia, a esa misma hora del día (cuantiles 10 y 90).
    """
    h = rellenar_por_hora(historia)
    pronostico = pd.Series(h.iloc[-24:].to_numpy(), index=horas)
    errores = (h - h.shift(24)).dropna()
    q = errores.groupby(errores.index.hour).quantile([CUANTILES[0], CUANTILES[2]]).unstack()
    return pd.DataFrame(
        {
            "pronostico": pronostico,
            "inferior": pronostico + q.iloc[:, 0].reindex(horas.hour).to_numpy(),
            "superior": pronostico + q.iloc[:, 1].reindex(horas.hour).to_numpy(),
        }
    )


def ets(historia: pd.Series, horas: pd.DatetimeIndex) -> pd.DataFrame:
    """ETS con error aditivo, sin tendencia y con un ciclo aditivo de 24 h.

    ETS no acepta huecos: la historia se rellena con la mediana de cada hora.
    El arranque es heurístico: el nivel y el ciclo iniciales salen de una
    media móvil de 24 h sobre los primeros 5 días, y solo se estiman las
    constantes de suavizado. Estimar también los 24 valores iniciales del
    ciclo tarda unas 50 veces más y a veces no converge.
    El intervalo es el del propio modelo: supone errores normales y se
    ensancha con cada hora de horizonte.
    """
    h = rellenar_por_hora(historia)
    modelo = ETSModel(
        h,
        error="add",
        trend=None,
        seasonal="add",
        seasonal_periods=24,
        initialization_method="heuristic",
    )
    ajuste = modelo.fit(disp=False)
    marco = ajuste.get_prediction(start=len(h), end=len(h) + len(horas) - 1).summary_frame(
        alpha=1 - NIVEL_INTERVALO
    )
    return pd.DataFrame(
        {
            "pronostico": marco["mean"].to_numpy(),
            "inferior": marco["pi_lower"].to_numpy(),
            "superior": marco["pi_upper"].to_numpy(),
        },
        index=horas,
    )


def rezagos(serie: pd.Series) -> pd.DataFrame:
    """Variables del gradient boosting: solo información de 24 h o más atrás.

    A medianoche aún no se conoce ninguna hora de mañana, así que el rezago
    más corto que se puede usar para todo el día es el de 24 h.
    """
    dia_anterior = serie.resample("1D").mean().shift(1)
    return pd.DataFrame(
        {
            "hora": serie.index.hour,
            "hace_24h": serie.shift(24),
            "hace_48h": serie.shift(48),
            "hace_168h": serie.shift(168),
            "media_dia_anterior": dia_anterior.reindex(serie.index.normalize()).to_numpy(),
        },
        index=serie.index,
    )


def gradient_boosting(historia: pd.Series, horas: pd.DatetimeIndex) -> pd.DataFrame:
    """Gradient boosting con rezagos (24, 48 y 168 h) y la media del día anterior.

    Se entrenan tres modelos con pérdida cuantílica (cuantiles 10, 50 y 90):
    el del 50 da el pronóstico y los otros dos, el intervalo. Las hojas de al
    menos 50 horas y el aprendizaje lento evitan que memorice la historia; sin
    eso, los intervalos salen demasiado estrechos fuera de la muestra.
    """
    completa = pd.concat([historia, pd.Series(np.nan, index=horas)])
    X = rezagos(completa)
    entrenar = completa.notna()  # las horas de mañana son NaN: no entran
    cuantiles = []
    for q in CUANTILES:
        modelo = HistGradientBoostingRegressor(
            loss="quantile",
            quantile=q,
            max_iter=100,
            learning_rate=0.05,
            min_samples_leaf=50,
            max_leaf_nodes=15,
            random_state=0,
        )
        modelo.fit(X[entrenar], completa[entrenar])
        cuantiles.append(modelo.predict(X.loc[horas]))
    # se ordenan los tres cuantiles de cada hora, por si alguno se cruza
    inferior, pronostico, superior = np.sort(np.column_stack(cuantiles), axis=1).T
    return pd.DataFrame(
        {"pronostico": pronostico, "inferior": inferior, "superior": superior}, index=horas
    )


# ---------------------------------------------------------------- B3: lluvia diaria
# La lluvia es intermitente: muchos días en 0 y unos pocos con mucho. En vez
# de pronosticar un número, se separa en dos preguntas: ¿llueve mañana?
# (probabilidad) y, si llueve, ¿cuánto? (la cantidad de los días lluviosos de
# la historia). El pronóstico es el valor esperado: probabilidad × cantidad media.


def _intervalo_mezcla(p: float, cantidades: pd.Series) -> tuple[float, float]:
    """Cuantiles 10 y 90 de 'llueve con probabilidad p y, si llueve, una cantidad típica'."""
    extremos = []
    for q in (CUANTILES[0], CUANTILES[2]):
        extremos.append(0.0 if q <= 1 - p else float(np.quantile(cantidades, (q - (1 - p)) / p)))
    return extremos[0], extremos[1]


def _pronostico_lluvia(p: float, historia: pd.Series, dias: pd.DatetimeIndex) -> pd.DataFrame:
    """Arma la salida común de los modelos de lluvia a partir de la probabilidad."""
    cantidades = historia[historia >= UMBRAL_LLUVIA]
    inferior, superior = _intervalo_mezcla(p, cantidades)
    return pd.DataFrame(
        {
            "pronostico": p * cantidades.mean(),
            "inferior": inferior,
            "superior": superior,
            "prob_lluvia": p,
        },
        index=dias,
    )


def lluvia_ingenuo(historia: pd.Series, dias: pd.DatetimeIndex) -> pd.DataFrame:
    """Referencia: mañana llueve lo mismo que hoy (y llueve si hoy llovió)."""
    errores = (historia - historia.shift(1)).dropna()
    pronostico = historia.iloc[-1]
    return pd.DataFrame(
        {
            "pronostico": pronostico,
            "inferior": max(0.0, pronostico + errores.quantile(CUANTILES[0])),
            "superior": pronostico + errores.quantile(CUANTILES[2]),
            "prob_lluvia": float(pronostico >= UMBRAL_LLUVIA),
        },
        index=dias,
    )


def lluvia_climatologia(historia: pd.Series, dias: pd.DatetimeIndex) -> pd.DataFrame:
    """Referencia: la probabilidad es la fracción de días con lluvia de la historia."""
    return _pronostico_lluvia((historia >= UMBRAL_LLUVIA).mean(), historia, dias)


def lluvia_markov(historia: pd.Series, dias: pd.DatetimeIndex) -> pd.DataFrame:
    """Cadena de Markov de dos estados: la probabilidad depende de si ayer llovió."""
    llueve = (historia >= UMBRAL_LLUVIA).astype(float)
    ayer = llueve.shift(1)
    p = llueve[ayer == llueve.iloc[-1]].mean()  # P(lluvia | ayer como el último día)
    return _pronostico_lluvia(p, historia, dias)


def lluvia_logistica(historia: pd.Series, dias: pd.DatetimeIndex) -> pd.DataFrame:
    """Regresión logística con rezagos para la probabilidad de lluvia.

    Variables: si llovió ayer, cuánto llovió ayer (en log) y cuántos de los
    últimos 7 días tuvieron lluvia. Con unos 100 días de historia, un modelo
    simple es más sensato que un bosque o un boosting.
    """
    completa = pd.concat([historia, pd.Series(np.nan, index=dias)])
    llueve = (completa >= UMBRAL_LLUVIA).astype(float).where(completa.notna())
    X = pd.DataFrame(
        {
            "llovio_ayer": llueve.shift(1),
            "lluvia_ayer_log": np.log1p(completa.shift(1)),
            "dias_con_lluvia_7": llueve.shift(1).rolling(7).sum(),
        }
    )
    entrenar = X.notna().all(axis=1) & llueve.notna()
    modelo = LogisticRegression().fit(X[entrenar], llueve[entrenar])
    p = modelo.predict_proba(X.loc[dias])[0, 1]
    return _pronostico_lluvia(p, historia, dias)


# ---------------------------------------------------------------- B4: origen móvil
def origen_movil(serie, modelos, origenes, horizonte, periodo, no_negativa=False):
    """Validación de origen móvil sin fuga de información.

    En cada origen, cada modelo ve solo la historia anterior y pronostica los
    `horizonte` pasos siguientes. `periodo` (24 por hora, 1 por día) define el
    ingenuo con el que se escala el MASE, calculado sobre esa misma historia.
    Devuelve una fila por fecha pronosticada y modelo.
    """
    filas = []
    for origen in origenes:
        historia = serie[serie.index < origen]
        fechas = pd.date_range(origen, periods=horizonte, freq=serie.index.freq)
        # MASE: el error se divide por el MAE que tuvo el ingenuo en la historia
        escala = (historia - historia.shift(periodo)).abs().mean()
        for nombre, modelo in modelos.items():
            p = modelo(historia, fechas)
            if no_negativa:  # la radiación y la lluvia no pueden ser negativas
                columnas = ["pronostico", "inferior", "superior"]
                p[columnas] = p[columnas].clip(lower=0)
            observado = serie.reindex(fechas).to_numpy()
            filas.append(p.assign(modelo=nombre, origen=origen, observado=observado, escala=escala))
    return pd.concat(filas).rename_axis("fecha").reset_index()


def metricas(resultados: pd.DataFrame) -> pd.DataFrame:
    """MAE, RMSE, MASE y el intervalo por modelo, solo donde hay dato observado."""
    r = resultados.dropna(subset=["observado"])
    error = r["observado"] - r["pronostico"]
    dentro = (r["observado"] >= r["inferior"]) & (r["observado"] <= r["superior"])
    por_modelo = r["modelo"]
    tabla = pd.DataFrame(
        {
            "MAE": error.abs().groupby(por_modelo).mean(),
            "RMSE": (error**2).groupby(por_modelo).mean() ** 0.5,
            "MASE": (error.abs() / r["escala"]).groupby(por_modelo).mean(),
            "cobertura del 80 %": dentro.groupby(por_modelo).mean(),
            "ancho medio": (r["superior"] - r["inferior"]).groupby(por_modelo).mean(),
        }
    )
    if "prob_lluvia" in r:
        llovio = (r["observado"] >= UMBRAL_LLUVIA).astype(float)
        tabla["Brier"] = ((r["prob_lluvia"] - llovio) ** 2).groupby(por_modelo).mean()
    return tabla.sort_values("MASE")