"""Indicadores de salud de la red (Pregunta 1.3 de la Parte 1 y Tarea F2).

Tres indicadores, cada uno de una dimensión distinta, por estación, variable
y día:

- Completitud: ¿llegaron los datos?
      registros con valor / registros esperados
- Validez: ¿son buenos los datos que llegaron?
      minutos que pasan todas las reglas (bandera 1) / minutos con valor
- Conformidad temporal: ¿llegaron con la fecha bien puesta?
      registros en su posición de la rejilla, sin repetir y en orden / registros

Se guardan los conteos (numerador y denominador) y no solo el porcentaje: así
el indicador de un periodo se calcula sumando los conteos de sus días, sin
promediar porcentajes de días con distinto número de datos.
"""

import numpy as np
import pandas as pd

from src.perfilamiento import CENTINELAS, FIN, INICIO

# Semáforo: (aceptable desde, crítico por debajo de); en medio, alerta.
# La justificación está en notebooks/05_tablero.ipynb.
UMBRALES = {
    "completitud": (0.95, 0.80),
    "validez": (0.98, 0.90),
    "conformidad": (0.999, 0.99),
}
# Numerador y denominador de cada indicador
CONTEOS = {
    "completitud": ("recibidos", "esperados"),
    "validez": ("validos", "con_valor"),
    "conformidad": ("conformes", "registros"),
}


def _por_dia(serie: pd.Series, inicio, fin) -> pd.Series:
    """Cuenta los True de una Serie con índice de fechas, por día del periodo."""
    dias = pd.date_range(inicio.floor("D"), fin.floor("D"), freq="D", name="fecha")
    return serie.groupby(serie.index.floor("D")).sum().reindex(dias, fill_value=0).astype(int)


def completitud(
    tabla: pd.DataFrame, intervalo: str = "1min", inicio=INICIO, fin=FIN
) -> pd.DataFrame:
    """Registros esperados y recibidos por día, para una variable de una estación.

    tabla: una fila por registro, con las columnas fecha_hora y valor (la tabla
    codigo, fecha_hora, valor, calidad del enunciado, filtrada a una estación).
    intervalo: el intervalo de muestreo de la estación.

    Esperados: las posiciones de la rejilla del intervalo entre inicio y fin.
    Con 1 min son 1440 al día; con 5 min, 288; con 10 min, 144. Así se
    comparan estaciones con intervalos distintos: cada una se mide contra el
    suyo. Un día que la ventana corta a la mitad solo espera su parte.
    Recibidos: las posiciones con al menos un registro con valor (no nulo ni
    centinela). Un registro con segundos (03:02:23) cuenta en su minuto
    (03:02) y un minuto repetido cuenta una sola vez.
    """
    rejilla = pd.date_range(inicio, fin, freq=intervalo)
    con_valor = tabla["valor"].notna() & ~tabla["valor"].isin(CENTINELAS)
    posiciones = tabla.loc[con_valor, "fecha_hora"].dt.floor(intervalo)
    recibido = pd.Series(rejilla.isin(posiciones), index=rejilla)
    return pd.DataFrame(
        {
            "esperados": _por_dia(pd.Series(True, index=rejilla), inicio, fin),
            "recibidos": _por_dia(recibido, inicio, fin),
        }
    )


def conformidad(
    fechas: pd.Series, intervalo: str = "1min", inicio=INICIO, fin=FIN
) -> pd.DataFrame:
    """Registros y registros conformes por día, para una estación.

    fechas: la columna fecha_hora, en el orden del archivo.
    Un registro no es conforme si su fecha:
    - no cae en la rejilla del intervalo (tiene segundos, como 03:02:23),
    - repite una posición que ya tenía un registro anterior, o
    - es anterior a la de algún registro previo (llegó desordenado).
    """
    t = fechas.dropna().reset_index(drop=True)
    posicion = t.dt.floor(intervalo)
    no_conforme = (t != posicion) | posicion.duplicated() | (t < t.cummax().shift())
    marcas = pd.DataFrame(
        {"registros": True, "conformes": ~no_conforme.to_numpy()}, index=pd.DatetimeIndex(t)
    )
    marcas = marcas[(marcas.index >= inicio) & (marcas.index <= fin)]
    return pd.DataFrame({columna: _por_dia(marcas[columna], inicio, fin) for columna in marcas})


def validez(banderas_diarias: pd.DataFrame) -> pd.DataFrame:
    """Minutos con valor y minutos válidos por día, desde las banderas de la Tarea C.

    banderas_diarias: la tabla de outputs/tablas/banderas_diarias.csv, con los
    minutos de cada bandera (pasa, sospechoso, falla, faltante) por día.
    Un minuto sospechoso no cuenta como válido: el indicador mide qué parte
    de los datos se puede usar sin revisarla.
    """
    b = banderas_diarias
    return b[["fecha", "estación", "variable"]].assign(
        con_valor=b[["pasa", "sospechoso", "falla"]].sum(axis=1), validos=b["pasa"]
    )


def semaforo(valor, indicador: str):
    """aceptable, alerta o crítico, según los umbrales; sin dato si no hay valor."""
    aceptable, critico = UMBRALES[indicador]
    valor = np.asarray(valor, dtype=float)
    color = np.select([valor >= aceptable, valor >= critico], ["aceptable", "alerta"], "crítico")
    return np.where(np.isnan(valor), "sin dato", color)


def resumir(diarios: pd.DataFrame, por=("estación", "variable")) -> pd.DataFrame:
    """Los tres indicadores de un periodo: suma los conteos de sus días.

    diarios: una fila por día (como outputs/tablas/indicadores_diarios.csv),
    ya filtrada al periodo que se quiere resumir.
    """
    conteos = diarios.groupby(list(por))[[c for par in CONTEOS.values() for c in par]].sum()
    salida = pd.DataFrame(index=conteos.index)
    for indicador, (numerador, denominador) in CONTEOS.items():
        total = conteos[denominador].where(conteos[denominador] > 0)
        salida[indicador] = conteos[numerador] / total
        salida[f"semáforo {indicador}"] = semaforo(salida[indicador], indicador)
    return salida
