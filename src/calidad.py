"""Control de calidad de los datos (Tarea C).

Nada aquí borra ni cambia los datos: cada regla devuelve una Serie booleana
sobre la rejilla de minutos (True = la regla se dispara) y las banderas se
guardan aparte. Los extremos reales se marcan, no se borran.

Banderas del esquema QARTOD (IOOS), usado por redes de monitoreo ambiental:
    1 = pasa, 3 = sospechoso o de alto interés, 4 = falla, 9 = faltante.

Los umbrales de la meteorológica y del piranómetro son los de la guía de la
OMM para estaciones automáticas (Zahumenský, 2004): límites plausibles, salto
máximo entre minutos seguidos y variación mínima en 60 minutos.
"""

import numpy as np
import pandas as pd

from src import preprocesamiento as pre

PASA, SOSPECHOSO, FALLA, FALTANTE = 1, 3, 4, 9
CONSTANTE_SOLAR = 1361  # W/m²: radiación en el tope de la atmósfera
VUELCO = 0.254  # mm: un vuelco del pluviómetro de balancín (0,01 pulgadas)

# Qué variable marca cada regla, con qué bandera y qué tipo de anomalía es el
# más probable en estos datos (C4; la evidencia está en notebooks/03_calidad).
CATALOGO = pd.DataFrame(
    [
        # regla, variable, bandera, tipo
        ("temperatura fuera de rango", "t", FALLA, "falla de sensor"),
        ("temperatura con salto", "t", SOSPECHOSO, "falla de sensor"),
        ("temperatura sin variación", "t", SOSPECHOSO, "evento físico real"),  # noches estables
        ("humedad fuera de rango", "h", FALLA, "falla de sensor"),
        ("humedad con salto", "h", SOSPECHOSO, "falla de sensor"),
        ("humedad sin variación", "h", SOSPECHOSO, "evento físico real"),  # noches estables
        ("presión fuera de rango", "pr", FALLA, "falla de sensor"),
        ("presión con salto", "pr", SOSPECHOSO, "falla de sensor"),
        ("presión sin variación", "pr", SOSPECHOSO, "evento físico real"),  # marea de presión
        ("viento fuera de rango", "vv", FALLA, "falla de sensor"),
        ("ráfaga menor que la media", "vv_max", FALLA, "falla de sensor"),
        ("lluvia fuera de rango", "p1", FALLA, "falla de sensor"),
        ("pluviómetros en desacuerdo", "p1", SOSPECHOSO, "falla de sensor"),
        ("lluvia sin respaldo", "p1", SOSPECHOSO, "problema de configuración"),
        ("radiación fuera de rango", "radiacion", FALLA, "falla de sensor"),
        ("radiación con salto", "radiacion", SOSPECHOSO, "evento físico real"),  # bordes de nube
        ("radiación de noche", "radiacion", FALLA, "problema de configuración"),  # reloj
        ("radiación sobre la constante solar", "radiacion", SOSPECHOSO, "evento físico real"),
        ("nivel negativo", "nivel", SOSPECHOSO, "problema de configuración"),  # cero del sensor
        ("nivel alto", "nivel", SOSPECHOSO, "falla de sensor"),
        ("nivel con salto", "nivel", SOSPECHOSO, "falla de sensor"),
        ("nivel sin variación", "nivel", SOSPECHOSO, "falla de sensor"),
        ("nivel atípico (MAD)", "nivel", SOSPECHOSO, "falla de sensor"),
        ("sin registro", "todas", FALTANTE, "falla de comunicación"),
    ],
    columns=["regla", "variable", "bandera", "tipo"],
).set_index("regla")


# ---------------------------------------------------------------- C1: reglas deterministas
def fuera_de_rango(serie: pd.Series, minimo: float, maximo: float) -> pd.Series:
    """Valores fuera de [minimo, maximo]. Un NaN no se marca: es un faltante."""
    return (serie < minimo) | (serie > maximo)


def salto(serie: pd.Series, maximo: float) -> pd.Series:
    """Cambio frente al minuto anterior mayor que `maximo`, en valor absoluto."""
    return serie.diff().abs() > maximo


def sin_variacion(serie: pd.Series, minima: float, minutos: int = 60) -> pd.Series:
    """Sensor pegado: en los últimos `minutos` el valor varió menos que `minima`.

    Solo mira hacia atrás, así que también serviría en tiempo real: marca desde
    el minuto 60 de la racha. Una hora con algún minuto vacío no se evalúa.
    """
    ventana = serie.rolling(minutos, min_periods=minutos)
    return (ventana.max() - ventana.min()) < minima


def radiacion_de_noche(radiacion: pd.Series, umbral=10, desde=19, hasta=5) -> pd.Series:
    """Radiación con el sol bajo el horizonte, en hora local.

    En Medellín (6° N) el sol sale cerca de las 6:00 y se pone cerca de las
    18:00 todo el año: de 19:00 a 4:59 la radiación debe ser 0. Si la regla
    se dispara en masa, el reloj del sensor está corrido.
    """
    hora = radiacion.index.hour
    return ((hora >= desde) | (hora < hasta)) & (radiacion > umbral)


def pluviometros_en_desacuerdo(p1: pd.Series, p2: pd.Series, minutos=10, maximo=2) -> pd.Series:
    """Los dos pluviómetros miden la misma lluvia: en `minutos` seguidos no
    deberían diferir en más de `maximo` vuelcos.

    Se cuentan vuelcos y no milímetros: sumar 0,254 muchas veces deja restos
    de redondeo (hallazgo 14) que harían fallar una comparación exacta.
    """
    vuelcos1 = (p1 / VUELCO).round().rolling(minutos, min_periods=1).sum()
    vuelcos2 = (p2 / VUELCO).round().rolling(minutos, min_periods=1).sum()
    return (vuelcos1 - vuelcos2).abs() > maximo


def lluvia_sin_respaldo(lluvia, humedad, lluvia_vecina, humedad_max=70, minutos=61) -> pd.Series:
    """Vuelcos con el aire seco y sin lluvia en la estación vecina (±30 min).

    Así se ven los vuelcos del 16-ene y del 18-feb (hallazgo 6): lluvia que
    probablemente no fue lluvia, sino una intervención en el equipo.
    """
    vecina = lluvia_vecina.rolling(minutos, center=True, min_periods=1).max()
    return (lluvia > 0) & (humedad < humedad_max) & (vecina == 0)


def sin_registro(df: pd.DataFrame) -> pd.Series:
    """Minutos de la rejilla sin ninguna fila en el archivo."""
    return df["codigo"].isna().rename("sin registro")


def reglas_meteorologica(met: pd.DataFrame) -> pd.DataFrame:
    """met: la meteorológica en la rejilla de minutos (pre.regularizar)."""
    m = pre.limpiar(met, ["t", "h", "pr", "vv", "vv_max"])
    h_bajo_95 = m["h"].where(m["h"] < 95)  # con niebla la humedad se queda en 100: es real
    return pd.DataFrame(
        {
            "temperatura fuera de rango": fuera_de_rango(m["t"], -80, 60),
            "temperatura con salto": salto(m["t"], 3),
            "temperatura sin variación": sin_variacion(m["t"], 0.1),
            "humedad fuera de rango": fuera_de_rango(m["h"], 0, 100),
            "humedad con salto": salto(m["h"], 10),
            "humedad sin variación": sin_variacion(h_bajo_95, 1),
            "presión fuera de rango": fuera_de_rango(m["pr"], 500, 1100),
            "presión con salto": salto(m["pr"], 0.5),
            "presión sin variación": sin_variacion(m["pr"], 0.1),
            "viento fuera de rango": fuera_de_rango(m["vv"], 0, 75),
            "ráfaga menor que la media": m["vv_max"] < m["vv"],
        }
    )


def reglas_pluviometrica(plu: pd.DataFrame, met: pd.DataFrame) -> pd.DataFrame:
    """plu y met en la misma rejilla: la 35 y la 367 están en el mismo sitio."""
    p = pre.limpiar(plu, ["p1", "p2"])
    m = pre.limpiar(met, ["h", "p"])
    return pd.DataFrame(
        {
            "lluvia fuera de rango": fuera_de_rango(p["p1"], 0, 40),
            "pluviómetros en desacuerdo": pluviometros_en_desacuerdo(p["p1"], p["p2"]),
            "lluvia sin respaldo": lluvia_sin_respaldo(p["p1"], m["h"], m["p"]),
        }
    )


def reglas_piranometro(pir: pd.DataFrame) -> pd.DataFrame:
    """pir en la rejilla de minutos y ya en hora local (restar_horas=5)."""
    r = pre.limpiar(pir, ["radiacion"])["radiacion"]
    return pd.DataFrame(
        {
            "radiación fuera de rango": fuera_de_rango(r, 0, 1600),
            "radiación con salto": salto(r, 800),
            "radiación de noche": radiacion_de_noche(r),
            "radiación sobre la constante solar": r > CONSTANTE_SOLAR,
        }
    )


def reglas_nivel(niv: pd.DataFrame) -> pd.DataFrame:
    """El nivel no tiene norma de la OMM: los umbrales salen de la Tarea A."""
    n = pre.limpiar(niv, ["nivel"])["nivel"]
    return pd.DataFrame(
        {
            "nivel negativo": n < 0,  # el agua quedó por debajo del cero del sensor
            "nivel alto": n > 100,  # la mediana con calidad 1 es de unos 3 cm
            "nivel con salto": salto(n, 20),
            "nivel sin variación": sin_variacion(n, 0.1),
        }
    )


# ---------------------------------------------------------------- C2: métodos estadísticos
def atipicos_mad(serie: pd.Series, minutos=61, umbral=8.0) -> tuple[pd.Series, pd.Series]:
    """Residuos de una descomposición sencilla, puntuados con la MAD.

    La parte suave es la mediana móvil centrada de `minutos`; el residuo es lo
    que queda. z = (residuo - mediana) / (1,4826 · MAD). La MAD no se infla con
    los mismos atípicos que busca, como sí pasa con la desviación estándar.
    La ventana centrada usa los minutos siguientes: sirve para revisar el
    histórico; en tiempo real habría que usar solo los minutos anteriores.
    """
    suave = serie.rolling(minutos, center=True, min_periods=minutos // 2).median()
    residuo = serie - suave
    centro = residuo.median()
    mad = (residuo - centro).abs().median()
    z = (residuo - centro) / (1.4826 * mad)
    return z.abs() > umbral, z


def cambio_de_regimen(serie: pd.Series, minimo=7) -> tuple[pd.Timestamp, float]:
    """El día que mejor parte la serie en dos tramos con medias distintas.

    Prueba cada corte (con al menos `minimo` días a cada lado) y se queda con el
    que más reduce la suma de cuadrados dentro de los tramos. Devuelve la fecha
    en que empieza el segundo tramo y esa reducción, de 0 a 1.
    """
    x = serie.dropna()
    v = x.to_numpy()
    total = ((v - v.mean()) ** 2).sum()
    costos = [
        ((v[:k] - v[:k].mean()) ** 2).sum() + ((v[k:] - v[k:].mean()) ** 2).sum()
        for k in range(minimo, len(v) - minimo)
    ]
    k = int(np.argmin(costos))
    return x.index[k + minimo], 1 - costos[k] / total


def permutaciones(serie: pd.Series, veces=200, semilla=0) -> float:
    """¿Saldría por azar? Fracción de órdenes al azar de los mismos días que
    logran una reducción igual o mayor: un valor p."""
    observada = cambio_de_regimen(serie)[1]
    rng = np.random.default_rng(semilla)
    x = serie.dropna()
    azar = [
        cambio_de_regimen(pd.Series(rng.permutation(x.to_numpy()), index=x.index))[1]
        for _ in range(veces)
    ]
    return float(np.mean(np.array(azar) >= observada))


# ---------------------------------------------------------------- C3: comparación
def comparar(marca: pd.Series, etiqueta: pd.Series) -> dict:
    """Precisión y exhaustividad de `marca` frente a una etiqueta débil.

    precisión: de lo que marcamos, qué fracción marcó también la etiqueta.
    exhaustividad: de lo que marcó la etiqueta, qué fracción marcamos.
    """
    ambos = int((marca & etiqueta).sum())
    return {
        "marcados": int(marca.sum()),
        "etiqueta": int(etiqueta.sum()),
        "ambos": ambos,
        "solo nosotros": int((marca & ~etiqueta).sum()),
        "solo la etiqueta": int((~marca & etiqueta).sum()),
        "precisión": ambos / marca.sum() if marca.any() else np.nan,
        "exhaustividad": ambos / etiqueta.sum() if etiqueta.any() else np.nan,
    }


# ---------------------------------------------------------------- C4 y C5: eventos y banderas
def eventos(marcas: pd.DataFrame, estacion: str, tolerancia=30) -> pd.DataFrame:
    """Una fila por evento: minutos marcados por la misma regla, unidos si los
    separan `tolerancia` minutos o menos.

    Severidad: baja si es un evento físico real (el dato es bueno y se marca
    por interés), alta si es una falla o dura una hora o más, media si no.
    """
    filas = []
    for regla in marcas:
        bandera, tipo = CATALOGO.loc[regla, ["bandera", "tipo"]]
        minutos = marcas.index[marcas[regla]].to_series()
        nuevo = minutos.diff() > pd.Timedelta(minutes=tolerancia)
        for _, grupo in minutos.groupby(nuevo.cumsum()):
            if tipo == "evento físico real":
                severidad = "baja"
            elif bandera == FALLA or len(grupo) >= 60:
                severidad = "alta"
            else:
                severidad = "media"
            filas.append(
                {
                    "estación": estacion,
                    "variable": CATALOGO.loc[regla, "variable"],
                    "regla": regla,
                    "inicio": grupo.iloc[0],
                    "fin": grupo.iloc[-1],
                    "minutos marcados": len(grupo),
                    "bandera": bandera,
                    "tipo": tipo,
                    "severidad": severidad,
                }
            )
    return pd.DataFrame(filas)


def banderas(marcas: pd.DataFrame, valores: pd.DataFrame) -> pd.DataFrame:
    """Bandera por minuto y variable: la más grave de las reglas que se
    dispararon sobre esa variable, o 9 si el minuto no tiene valor."""
    out = pd.DataFrame(PASA, index=valores.index, columns=valores.columns)
    for regla in marcas:
        variable, bandera = CATALOGO.loc[regla, ["variable", "bandera"]]
        if variable in out:
            marcado = marcas[regla]
            out.loc[marcado, variable] = out.loc[marcado, variable].clip(lower=bandera)
    return out.mask(valores.isna(), FALTANTE)


def resumen_diario(banderas: pd.DataFrame) -> pd.DataFrame:
    """Minutos de cada bandera por día y variable: la base de los indicadores (F2)."""
    nombres = {PASA: "pasa", SOSPECHOSO: "sospechoso", FALLA: "falla", FALTANTE: "faltante"}
    tablas = []
    for variable, serie in banderas.items():
        conteo = pd.crosstab(serie.index.floor("D"), serie)
        conteo = conteo.reindex(columns=list(nombres), fill_value=0).rename(columns=nombres)
        tablas.append(conteo.assign(variable=variable))
    return pd.concat(tablas).rename_axis("fecha").reset_index()


def guardar(anomalias: pd.DataFrame, resumen: pd.DataFrame, carpeta=pre.RUTA_TABLAS) -> None:
    """Escribe las salidas de la Tarea C, idénticas en Windows y en Linux."""
    carpeta.mkdir(parents=True, exist_ok=True)
    anomalias.to_csv(carpeta / "anomalias.csv", index=False, lineterminator="\n")
    resumen.to_csv(carpeta / "banderas_diarias.csv", index=False, lineterminator="\n")
