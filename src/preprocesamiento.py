"""Preprocesamiento de las series para el modelado (Tarea B1).

A diferencia de src.perfilamiento, aquí sí se transforman los datos, pero en
memoria: los CSV crudos no se tocan. El resultado se guarda en outputs/tablas/
y se puede regenerar en cualquier momento con
    python -m src.preprocesamiento

Decisiones (se justifican en notebooks/02_modelado.ipynb):
- Una fila por minuto, en hora local, sobre la rejilla completa del periodo.
  El reloj del piranómetro va 5 horas adelantado (hallazgo 1 de la Tarea A).
- Los centinelas (-999) pasan a NaN: significan "no sé", no "cero".
- En el nivel solo se aceptan los valores con calidad 1.
- No se imputa nada: un minuto sin dato sigue siendo NaN, y una hora o un día
  solo se calcula si tiene suficientes minutos válidos.
"""

import numpy as np
import pandas as pd

from src.carga import RAIZ
from src.perfilamiento import CENTINELAS, FIN, FRECUENCIA, INICIO

RUTA_TABLAS = RAIZ / "outputs" / "tablas"

# Minutos válidos que necesita una hora (media o mediana) y un día (suma).
# Una media sale bien con la mitad de los minutos; una suma no, porque cada
# minuto que falta la baja. 1368 es el 95 % de los 1440 minutos del día.
MINIMO_HORA = 30
MINIMO_DIA_SUMA = 1368


def regularizar(df: pd.DataFrame, restar_horas: int = 0, inicio=INICIO, fin=FIN) -> pd.DataFrame:
    """Una fila por minuto de la rejilla, en hora local.

    - floor("min") lleva al minuto los registros con segundos (03:02:23 -> 03:02).
    - restar_horas corrige un reloj adelantado (el piranómetro va 5 h adelante).
    - Si dos registros caen en el mismo minuto, se queda el primero.
    - reindex deja NaN en los minutos sin registro: los huecos quedan a la vista.
    """
    minuto = df["fecha_hora"].dt.floor("min") - pd.Timedelta(hours=restar_horas)
    out = df.assign(fecha_hora=minuto).drop_duplicates("fecha_hora", keep="first")
    rejilla = pd.date_range(inicio, fin, freq=FRECUENCIA, name="fecha_hora")
    return out.set_index("fecha_hora").reindex(rejilla)


def limpiar(df: pd.DataFrame, columnas: list[str], calidades_validas=None) -> pd.DataFrame:
    """Pasa a NaN los centinelas y, si se pide, los valores con otra calidad.

    No borra filas: el minuto sigue en la rejilla, solo que sin valor.
    """
    out = df[columnas].mask(df[columnas].isin(CENTINELAS))
    if calidades_validas is not None:
        out.loc[~df["calidad"].isin(calidades_validas)] = np.nan
    return out


def agregar(serie: pd.Series, regla: str, como: str, minimo: int) -> pd.Series:
    """Agrega una serie por minuto a horas ("1h") o días ("1D").

    como: "mean", "median" o "sum".
    Si el periodo tiene menos de `minimo` minutos válidos, queda NaN.
    """
    grupos = serie.resample(regla)
    return grupos.agg(como).where(grupos.count() >= minimo)


def series_para_modelar(
    datos: dict[str, pd.DataFrame], minimo_hora: int = MINIMO_HORA
) -> tuple[pd.DataFrame, pd.Series]:
    """Las series de la Tarea B: tres por hora y la lluvia por día.

    datos: el diccionario que devuelve src.carga.cargar_todas().
    minimo_hora: minutos válidos que necesita una hora (se puede variar para
    ver cuántas horas se pierden con cada umbral).
    """
    t = limpiar(regularizar(datos["meteorologica"]), ["t"])["t"]
    rad = limpiar(regularizar(datos["piranometro"], restar_horas=5), ["radiacion"])["radiacion"]
    nivel = limpiar(regularizar(datos["nivel"]), ["nivel"], calidades_validas=[1])["nivel"]
    p1 = limpiar(regularizar(datos["pluviometrica"]), ["p1"])["p1"]

    horarias = pd.DataFrame(
        {
            # °C
            "temperatura": agregar(t, "1h", "mean", minimo_hora),
            # W/m²; la media de una hora equivale a los Wh/m² de esa hora
            "radiacion": agregar(rad, "1h", "mean", minimo_hora),
            # cm; la mediana aguanta los saltos que la media no
            "nivel": agregar(nivel, "1h", "median", minimo_hora),
        }
    )
    lluvia_diaria = agregar(p1, "1D", "sum", MINIMO_DIA_SUMA)  # mm por día
    return horarias, lluvia_diaria.rename("lluvia").rename_axis("fecha")


def guardar(horarias: pd.DataFrame, lluvia_diaria: pd.Series, carpeta=RUTA_TABLAS) -> None:
    """Escribe las series en CSV: son texto, así que se leen y se comparan en GitHub.

    lineterminator="\n": el archivo sale idéntico en Windows y en Linux.
    """
    carpeta.mkdir(parents=True, exist_ok=True)
    formato = {"float_format": "%.3f", "lineterminator": "\n"}
    horarias.to_csv(carpeta / "series_horarias.csv", **formato)
    lluvia_diaria.to_csv(carpeta / "lluvia_diaria.csv", **formato)


def leer_series(carpeta=RUTA_TABLAS) -> tuple[pd.DataFrame, pd.Series]:
    """Lee las series guardadas; el modelado y el dashboard no necesitan los CSV crudos."""
    horarias = pd.read_csv(
        carpeta / "series_horarias.csv", index_col="fecha_hora", parse_dates=True
    )
    lluvia = pd.read_csv(carpeta / "lluvia_diaria.csv", index_col="fecha", parse_dates=True)
    return horarias.asfreq("1h"), lluvia["lluvia"].asfreq("1D")


if __name__ == "__main__":
    # Regenera las series desde los CSV crudos: python -m src.preprocesamiento
    from src.carga import cargar_todas

    horarias, lluvia_diaria = series_para_modelar(cargar_todas())
    guardar(horarias, lluvia_diaria)
    print("horas sin dato:", horarias.isna().sum().to_dict())
    print("días sin dato de lluvia:", int(lluvia_diaria.isna().sum()))
    print("guardadas en", RUTA_TABLAS)