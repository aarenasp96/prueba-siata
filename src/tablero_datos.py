"""Tablas que lee el tablero (Tarea F).

El tablero no abre los CSV crudos (más de 200.000 filas cada uno): lee tablas
pequeñas de outputs/tablas/. Este módulo arma las que salen de los crudos:
las series por hora con sus banderas y los indicadores de cada día. El
notebook 05 las guarda junto con los pronósticos; las de anomalías y
correlaciones salen de los notebooks 03 y 04.
"""

import numpy as np
import pandas as pd

from src import calidad as cal
from src import indicadores as ind
from src import perfilamiento as pf
from src import preprocesamiento as pre

HORAS_ADELANTO = {"piranometro": 5}  # el reloj del piranómetro va 5 h adelante (hallazgo 1)

# Cómo se resume cada variable en una hora y cuántos minutos válidos necesita.
# La lluvia se suma y pide 57 de 60 minutos: cada minuto que falta baja la suma.
# La dirección del viento es circular: el promedio de 350° y 10° es 0°, no 180°.
AGREGACION = {
    "t": ("mean", 30),
    "h": ("mean", 30),
    "pr": ("mean", 30),
    "vv": ("mean", 30),
    "vv_max": ("max", 30),
    "dv": ("circular", 30),
    "dv_max": ("circular", 30),
    "p": ("sum", 57),
    "p1": ("sum", 57),
    "p2": ("sum", 57),
    "radiacion": ("mean", 30),
    "nivel": ("median", 30),
}
BANDERAS = {
    cal.PASA: "pasa",
    cal.SOSPECHOSO: "sospechoso",
    cal.FALLA: "falla",
    cal.FALTANTE: "faltante",
}


def minutos(datos: dict[str, pd.DataFrame]) -> dict[str, tuple[pd.DataFrame, pd.DataFrame]]:
    """Valores y banderas de cada minuto, por estación, con las reglas de la Tarea C.

    Repite los pasos de notebooks/03_calidad.ipynb (Celdas 2, 5 y 13): rejilla
    de minutos, reglas deterministas, atípicos del nivel con la MAD y bandera
    por minuto. Devuelve {estación: (valores, banderas)}.
    """
    crudos = {
        est: pre.regularizar(df, restar_horas=HORAS_ADELANTO.get(est, 0))
        for est, df in datos.items()
    }
    marcas = {
        "meteorologica": cal.reglas_meteorologica(crudos["meteorologica"]),
        "pluviometrica": cal.reglas_pluviometrica(crudos["pluviometrica"], crudos["meteorologica"]),
        "piranometro": cal.reglas_piranometro(crudos["piranometro"]),
        "nivel": cal.reglas_nivel(crudos["nivel"]),
    }
    nivel = pre.limpiar(crudos["nivel"], ["nivel"])["nivel"]
    marcas["nivel"]["nivel atípico (MAD)"] = cal.atipicos_mad(nivel)[0]
    salida = {}
    for est, m in marcas.items():
        valores = pre.limpiar(crudos[est], pf.variables(datos[est]))  # centinelas a NaN
        salida[est] = (valores, cal.banderas(m, valores))
    return salida


def agregar_hora(serie: pd.Series, como: str, minimo: int) -> pd.Series:
    """Resume una serie por minuto en horas; "circular" promedia ángulos con seno y coseno."""
    if como != "circular":
        return pre.agregar(serie, "1h", como, minimo)
    angulo = np.deg2rad(serie)
    seno = pre.agregar(np.sin(angulo), "1h", "mean", minimo)
    coseno = pre.agregar(np.cos(angulo), "1h", "mean", minimo)
    return np.rad2deg(np.arctan2(seno, coseno)) % 360


def series_por_hora(por_estacion: dict) -> pd.DataFrame:
    """Una fila por hora, estación y variable.

    valor: con todos los minutos que tienen dato.
    valor_validado: solo con los minutos que pasan todas las reglas (bandera 1).
    pasa, sospechoso, falla, faltante: minutos de cada bandera en la hora.
    """
    tablas = []
    for est, (valores, banderas) in por_estacion.items():
        for variable in valores:
            como, minimo = AGREGACION[variable]
            bandera = banderas[variable]
            conteo = {
                nombre: (bandera == codigo).resample("1h").sum()
                for codigo, nombre in BANDERAS.items()
            }
            tabla = pd.DataFrame(
                {
                    "valor": agregar_hora(valores[variable], como, minimo),
                    "valor_validado": agregar_hora(
                        valores[variable].where(bandera == cal.PASA), como, minimo
                    ),
                    **conteo,
                }
            )
            tablas.append(tabla.assign(estación=est, variable=variable))
    salida = pd.concat(tablas).rename_axis("fecha_hora").reset_index()
    columnas = ["fecha_hora", "estación", "variable", "valor", "valor_validado"]
    return salida[columnas + list(BANDERAS.values())]


def indicadores_diarios(
    datos: dict[str, pd.DataFrame], banderas_diarias: pd.DataFrame
) -> pd.DataFrame:
    """Los conteos de los tres indicadores, por día, estación y variable.

    La completitud y la conformidad salen de los registros del archivo; la
    validez, de las banderas de la Tarea C (cal.resumen_diario).
    """
    tablas = []
    for est, df in datos.items():
        adelanto = pd.Timedelta(hours=HORAS_ADELANTO.get(est, 0))
        fechas = df["fecha_hora"] - adelanto
        # En hora local, el archivo del piranómetro termina el 30 de abril a las 18:59:
        # de ese día solo se esperan las horas que el archivo podía traer.
        ventana = {"inicio": pf.INICIO, "fin": pf.FIN - adelanto}
        # la fecha es del registro: la conformidad es la misma para todas sus variables
        conformidad = ind.conformidad(fechas, **ventana)
        for variable in pf.variables(df):
            tabla = pd.DataFrame({"fecha_hora": fechas, "valor": df[variable]})
            completitud = ind.completitud(tabla, **ventana)
            tablas.append(completitud.join(conformidad).assign(estación=est, variable=variable))
    diarios = pd.concat(tablas).reset_index()
    diarios = diarios.merge(ind.validez(banderas_diarias), on=["fecha", "estación", "variable"])
    columnas = ["fecha", "estación", "variable", *[c for par in ind.CONTEOS.values() for c in par]]
    return diarios[columnas]


def guardar(tablas: dict[str, pd.DataFrame], carpeta=pre.RUTA_TABLAS) -> None:
    """Escribe cada tabla como outputs/tablas/<nombre>.csv, igual en Windows y en Linux."""
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre, tabla in tablas.items():
        tabla.to_csv(
            carpeta / f"{nombre}.csv", index=False, float_format="%.3f", lineterminator="\n"
        )
