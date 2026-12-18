"""Relaciones entre variables y entre estaciones (Tarea D).

Tres ideas guían este módulo:
- comparar en una resolución común (la hora; 10 minutos para lluvia y nivel),
- separar lo que es solo un ciclo diario compartido de una relación real,
- medir retrasos con la correlación cruzada.
"""

import numpy as np
import pandas as pd

from src import preprocesamiento as pre

# Minutos válidos que necesita la suma de lluvia de una hora: el 95 % de 60,
# el mismo criterio que MINIMO_DIA_SUMA para la lluvia diaria de B1.
MINIMO_HORA_SUMA = 57

NOMBRES = {
    "t": "temperatura",
    "h": "humedad",
    "pr": "presión",
    "vv": "viento",
    "radiacion": "radiación",
    "p": "lluvia 367",
    "p1": "lluvia 35",
    "nivel": "nivel",
}


def por_minuto(datos: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Las variables de las cuatro estaciones en la rejilla de minutos, en hora local.

    Sin centinelas; el piranómetro con 5 h menos y el nivel solo con calidad 1,
    como en B1. Incluye la ráfaga y las direcciones del viento para D1.
    """
    met = pre.regularizar(datos["meteorologica"])
    met = pre.limpiar(met, ["t", "h", "pr", "vv", "vv_max", "dv", "dv_max", "p"])
    plu = pre.limpiar(pre.regularizar(datos["pluviometrica"]), ["p1", "p2"])
    pir = pre.limpiar(pre.regularizar(datos["piranometro"], restar_horas=5), ["radiacion"])
    niv = pre.limpiar(pre.regularizar(datos["nivel"]), ["nivel"], calidades_validas=[1])
    return pd.concat([met, plu, pir, niv], axis=1)


def a_horas(minutos: pd.DataFrame) -> pd.DataFrame:
    """Tabla por hora: medias, sumas de lluvia y la mediana del nivel, como en B1."""
    horas = {}
    for col in ["t", "h", "pr", "vv", "radiacion"]:
        horas[col] = pre.agregar(minutos[col], "1h", "mean", pre.MINIMO_HORA)
    for col in ["p", "p1"]:
        horas[col] = pre.agregar(minutos[col], "1h", "sum", MINIMO_HORA_SUMA)
    horas["nivel"] = pre.agregar(minutos["nivel"], "1h", "median", pre.MINIMO_HORA)
    return pd.DataFrame(horas)[list(NOMBRES)].rename(columns=NOMBRES)


def sin_ciclo_diario(df: pd.DataFrame) -> pd.DataFrame:
    """Resta a cada valor la media de su hora del día (el ciclo diario medio).

    Queda la anomalía: cuánto se aparta cada hora de lo normal a esa hora.
    Si dos variables solo se parecen porque las dos suben y bajan con el sol,
    su correlación cae al quitar el ciclo.
    """
    return df - df.groupby(df.index.hour).transform("mean")


def correlacion_cruzada(x: pd.Series, y: pd.Series, rezagos) -> pd.Series:
    """Correlación de Pearson entre x en el instante t e y en t + k, para cada rezago k.

    Un pico en k > 0 significa que y responde a x con k pasos de retraso.
    """
    return pd.Series({k: x.corr(y.shift(-k)) for k in rezagos}, name="correlación")


def subida(serie: pd.Series, momento, antes="1h", despues="2h", minimo=30) -> float:
    """Cuánto sube la serie desde `momento`: el máximo de las `despues` siguientes
    menos la mediana de la `antes` previa.

    NaN si alguno de los dos tramos tiene menos de `minimo` minutos con dato.
    """
    momento = pd.Timestamp(momento)
    previo = serie.loc[momento - pd.Timedelta(antes) : momento - pd.Timedelta("1min")].dropna()
    siguiente = serie.loc[momento : momento + pd.Timedelta(despues)].dropna()
    if len(previo) < minimo or len(siguiente) < minimo:
        return np.nan
    return siguiente.max() - previo.median()


def aguaceros(lluvia: pd.Series, umbral: float = 5, separacion: str = "3h") -> pd.DatetimeIndex:
    """Horas en que empieza un aguacero: lluvia de `umbral` mm o más en la hora.

    Las horas fuertes que siguen a otra a `separacion` o menos son el mismo
    aguacero: así cada aguacero cuenta una sola vez.
    """
    fuertes = lluvia.index[lluvia >= umbral]
    nuevo = [i == 0 or t - fuertes[i - 1] > pd.Timedelta(separacion) for i, t in enumerate(fuertes)]
    return fuertes[nuevo]


def horas_secas(lluvia: pd.Series, horas_del_dia, margen: int = 3) -> pd.DatetimeIndex:
    """Horas sin lluvia desde `margen` horas antes hasta `margen` horas después,
    solo a las horas del día dadas (el grupo de control de D5).
    """
    ventana = 2 * margen + 1
    seca = lluvia.rolling(ventana, center=True, min_periods=ventana).sum() == 0
    return lluvia.index[seca.to_numpy() & lluvia.index.hour.isin(list(horas_del_dia))]


def permutacion_medianas(a, b, veces: int = 2000, semilla: int = 0) -> tuple[float, float]:
    """Prueba de permutación de una cola: ¿la mediana de `a` supera a la de `b`?

    Si los dos grupos vinieran de lo mismo, sus etiquetas serían
    intercambiables: se mezclan `veces` veces y se cuenta cuántas diferencias
    al azar igualan o superan la observada. Devuelve (diferencia, p).
    """
    rng = np.random.default_rng(semilla)
    todo = np.concatenate([np.asarray(a, float), np.asarray(b, float)])
    n = len(a)
    observada = np.median(todo[:n]) - np.median(todo[n:])
    azar = []
    for _ in range(veces):
        mezcla = rng.permutation(todo)
        azar.append(np.median(mezcla[:n]) - np.median(mezcla[n:]))
    p = (np.sum(np.array(azar) >= observada) + 1) / (veces + 1)
    return float(observada), float(p)


def matriz_larga(df: pd.DataFrame, metodo: str = "pearson") -> pd.DataFrame:
    """La matriz de correlación en formato largo: una fila por par de variables."""
    matriz = df.corr(method=metodo).rename_axis("variable 1").reset_index()
    return matriz.melt(id_vars="variable 1", var_name="variable 2", value_name="correlación")


def guardar(correlaciones: pd.DataFrame, cruzadas: pd.DataFrame, carpeta=pre.RUTA_TABLAS) -> None:
    """Escribe las salidas de D para el tablero, como las de B1 y C (4 decimales)."""
    for tabla, nombre in [(correlaciones, "correlaciones.csv"), (cruzadas, "correlacion_cruzada.csv")]:
        tabla.round(4).to_csv(carpeta / nombre, index=False, lineterminator="\n")
