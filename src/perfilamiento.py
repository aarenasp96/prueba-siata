"""Perfilamiento de los datos crudos (Tareas A1 a A3).

Cada función SOLO MIDE: no ordena, no borra y no corrige nada. Recibe el
DataFrame tal como lo entrega src.carga y devuelve una tabla.

Supuestos (se documentan también en el README):
- Rejilla esperada: un registro por minuto entre INICIO y FIN, en hora local
  de Colombia. Sale de "frecuencia nominal de un minuto" en el enunciado.
- Hueco: racha de minutos seguidos de la rejilla sin ningún registro.
- Duplicados: se distinguen filas idénticas (probable reenvío) de filas con la
  misma fecha y valores distintos (conflicto: no sabemos cuál es la verdadera).
"""

import pandas as pd

INICIO = pd.Timestamp("2025-12-01 00:00:00")
FIN = pd.Timestamp("2026-04-30 23:59:00")
FRECUENCIA = "1min"

# Valores que suelen usarse para disfrazar un dato faltante.
CENTINELAS = (-9999, -999, -99, 9999, 99999)

# Columnas que no son mediciones.
NO_VARIABLES = ("codigo", "fecha_hora", "calidad")


def variables(df: pd.DataFrame) -> list[str]:
    """Columnas de medición (todo menos codigo, fecha_hora y calidad)."""
    return [c for c in df.columns if c not in NO_VARIABLES]


def presencia(df: pd.DataFrame, inicio=INICIO, fin=FIN) -> pd.Series:
    """Para cada minuto de la rejilla esperada: True si tiene al menos un registro."""
    rejilla = pd.date_range(inicio, fin, freq=FRECUENCIA, name="minuto")
    return pd.Series(rejilla.isin(df["fecha_hora"]), index=rejilla, name="presente")


# ---------------------------------------------------------------- A1
def resumen_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """Tipo, nulos, rango y valores únicos de cada columna.

    n_en_minimo y n_en_maximo cuentan cuántas veces se repite el valor
    extremo: muchas repeticiones del mínimo pueden ser un centinela, y del
    máximo, un sensor saturado.
    """
    filas = []
    for col in df.columns:
        s = df[col]
        fila = {
            "columna": col,
            "tipo": str(s.dtype),
            "nulos": int(s.isna().sum()),
            "pct_nulos": round(100 * s.isna().mean(), 3),
            "valores_unicos": int(s.nunique()),
        }
        if pd.api.types.is_numeric_dtype(s) or pd.api.types.is_datetime64_any_dtype(s):
            fila["minimo"] = s.min()
            fila["maximo"] = s.max()
        if pd.api.types.is_numeric_dtype(s):
            fila["media"] = s.mean()
            fila["mediana"] = s.median()
            fila["n_en_minimo"] = int((s == s.min()).sum())
            fila["n_en_maximo"] = int((s == s.max()).sum())
        filas.append(fila)
    tabla = pd.DataFrame(filas).set_index("columna")
    # "Int64" (con mayúscula) es el entero de pandas que admite vacíos:
    # así los conteos se ven como enteros y no como 215227.0
    for col in ("n_en_minimo", "n_en_maximo"):
        tabla[col] = tabla[col].astype("Int64")
    return tabla


def contar_centinelas(df: pd.DataFrame, centinelas=CENTINELAS) -> pd.DataFrame:
    """Cuántas veces aparece cada valor centinela en cada variable."""
    datos = df[variables(df)].select_dtypes("number")
    tabla = pd.DataFrame({str(c): (datos == c).sum() for c in centinelas})
    tabla.index.name = "variable"
    return tabla


def revisar_tiempo(df: pd.DataFrame, inicio=INICIO, fin=FIN) -> pd.Series:
    """Orden, duplicados, alineación y completitud del índice temporal."""
    t = df["fecha_hora"]
    pasos = t.diff()  # tiempo entre filas consecutivas, en el orden del archivo
    presente = presencia(df, inicio, fin)
    return pd.Series(
        {
            "filas": len(df),
            "fechas_nulas": int(t.isna().sum()),
            "fechas_unicas": int(t.nunique()),
            # Filas iguales en todas las columnas a una fila anterior
            "filas_duplicadas_identicas": int(df.duplicated().sum()),
            # Filas cuya fecha ya apareció, con o sin los mismos valores
            "fechas_repetidas": int(t.duplicated().sum()),
            # Misma fecha, valores distintos: se quitan las idénticas y se
            # cuenta cuántas fechas siguen repetidas
            "filas_en_conflicto": int(df.drop_duplicates()["fecha_hora"].duplicated().sum()),
            "ordenado": bool(t.is_monotonic_increasing),
            "saltos_hacia_atras": int((pasos < pd.Timedelta(0)).sum()),
            "fuera_de_minuto_exacto": int((t != t.dt.floor("min")).sum()),
            "fuera_del_periodo": int(((t < inicio) | (t > fin)).sum()),
            "minutos_esperados": len(presente),
            "minutos_presentes": int(presente.sum()),
            "minutos_faltantes": int((~presente).sum()),
            "pct_completitud": round(100 * presente.mean(), 3),
        }
    )


def intervalos(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """Los intervalos más frecuentes entre registros (regularidad del muestreo)."""
    t = df["fecha_hora"].dropna().drop_duplicates().sort_values()
    conteo = t.diff().dropna().value_counts().head(top)
    return conteo.rename_axis("intervalo").rename("veces").to_frame()


# ---------------------------------------------------------------- A2
def listar_huecos(df: pd.DataFrame, inicio=INICIO, fin=FIN) -> pd.DataFrame:
    """Cada hueco (racha de minutos sin registro) con su inicio, fin y duración."""
    falta = ~presencia(df, inicio, fin)
    # Truco clásico para numerar rachas: cada vez que el valor cambia
    # (presente <-> faltante) el contador acumulado sube y empieza otra racha.
    racha = (falta != falta.shift()).cumsum()
    minutos = falta.index.to_series()
    huecos = (
        minutos[falta]
        .groupby(racha[falta])
        .agg(["min", "max", "size"])
        .set_axis(["inicio", "fin", "minutos"], axis=1)
        .reset_index(drop=True)
    )
    return huecos


def completitud(df: pd.DataFrame, por: str = "hora", inicio=INICIO, fin=FIN) -> pd.DataFrame:
    """Porcentaje de minutos con registro, agrupado por "hora", "dia" o "mes"."""
    presente = presencia(df, inicio, fin)
    claves = {
        "hora": presente.index.hour,
        "dia": presente.index.date,
        "mes": presente.index.to_period("M"),
    }
    if por not in claves:
        raise ValueError(f"por debe ser uno de {list(claves)}")
    pct = presente.groupby(claves[por]).mean() * 100
    return pct.round(3).rename("pct_completitud").rename_axis(por).to_frame()


# ---------------------------------------------------------------- A3
def frecuencia_calidad(df: pd.DataFrame) -> pd.DataFrame:
    """Cuántas filas tiene cada código de la columna calidad."""
    conteo = df["calidad"].value_counts(dropna=False).sort_index()
    return pd.DataFrame({"filas": conteo, "pct": (100 * conteo / len(df)).round(3)})


def valores_por_calidad(df: pd.DataFrame, variable: str) -> pd.DataFrame:
    """Cómo se ve una variable bajo cada código de calidad."""
    g = df.groupby("calidad", dropna=False)[variable]
    return pd.DataFrame(
        {
            "filas": g.size(),
            "nulos": g.size() - g.count(),  # count() no cuenta los nulos
            "minimo": g.min(),
            "mediana": g.median(),
            "maximo": g.max(),
        }
    )


if __name__ == "__main__":
    # Resumen rápido de las 4 estaciones: python -m src.perfilamiento
    from src.carga import cargar_todas

    datos = cargar_todas()
    pd.set_option("display.width", 200)
    print(pd.DataFrame({tipo: revisar_tiempo(df) for tipo, df in datos.items()}))