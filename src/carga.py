"""Carga de los datos crudos de la prueba SIATA.

Este módulo es la única puerta de entrada a los CSV originales:
- verifica su integridad (SHA-256) contra los valores declarados del enunciado,
- los lee con pandas sin limpiar nada.

Decisión de diseño, y además, requisito: no se limpia junto con la carga. No ordena, no quita duplicados,
no rellena gaps ni toca valores extremos. Así el perfilamiento podrá mostrar
los problemas tal como vienen.
"""

import hashlib
from pathlib import Path

import pandas as pd

# Raíz del proyecto: este archivo vive en <raíz>/src/carga.py, así que
# subimos dos niveles. Así las rutas funcionan igual desde un notebook,
# un test, el pipeline o el dashboard, sin importar desde dónde se ejecute.
RAIZ = Path(__file__).resolve().parents[1]
RUTA_RAW = RAIZ / "data" / "raw"

# Catálogo de archivos. Filas: tabla 3.1 del enunciado.
# SHA-256 (primeros 12 caracteres): tabla 3.2 del enunciado.
ARCHIVOS = {
    "meteorologica": {
        "archivo": "Estacion_meteorologica_367_2025-12-01_2026-04-30.csv",
        "codigo": 367,
        "filas": 217_397, # Esperadas, de acuerdo con el enunciado
        "sha256_inicio": "be842695ed19",
    },
    "nivel": {
        "archivo": "Estacion_nivel_803_2025-12-01_2026-04-30.csv",
        "codigo": 803,
        "filas": 217_318,
        "sha256_inicio": "2599ff306a22",
    },
    "piranometro": {
        "archivo": "Estacion_piranometro_6004_2025-12-01_2026-04-30.csv",
        "codigo": 6004,
        "filas": 214_824,
        "sha256_inicio": "f5ca2bdc6485",
    },
    "pluviometrica": {
        "archivo": "Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv",
        "codigo": 35,
        "filas": 217_440,
        "sha256_inicio": "423eddaa1be6",
    },
}

FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"


def sha256_archivo(ruta: Path) -> str:
    """Devuelve el SHA-256 de un archivo en hexadecimal (64 caracteres)."""
    with open(ruta, "rb") as f:  # "rb": se leen bytes, no texto; es decir, abre el archivo en modo binario
        return hashlib.file_digest(f, "sha256").hexdigest()


def verificar_integridad(ruta: Path, sha256_inicio: str) -> str:
    """Compara el SHA-256 del archivo con el inicio esperado.

    Lanza ValueError si no coincide. Si coincide, devuelve el hash completo.
    """
    calculado = sha256_archivo(ruta)
    # .lower(): Get-FileHash muestra mayúsculas y hashlib minúsculas;
    # es el mismo valor.
    if not calculado.startswith(sha256_inicio.lower()):
        raise ValueError(
            f"El SHA-256 de {ruta.name} no coincide con el enunciado: "
            f"esperado {sha256_inicio}..., calculado {calculado[:12]}..."
        )
    return calculado


def cargar_estacion(nombre: str, verificar: bool = True) -> pd.DataFrame:
    """Lee el CSV crudo de una estación, sin limpiarlo.

    nombre: una clave de ARCHIVOS ("meteorologica", "nivel",
            "piranometro" o "pluviometrica"), es decir, el nombre de la estación.
    verificar: si es True, comprueba el SHA-256 antes de leer.
    """
    if nombre not in ARCHIVOS:
        raise KeyError(f"Estación desconocida: {nombre!r}. Opciones: {list(ARCHIVOS)}")
    info = ARCHIVOS[nombre]
    ruta = RUTA_RAW / info["archivo"]

    if not ruta.exists():
        raise FileNotFoundError(
            f"No encontré {ruta}. Copia los CSV originales en data/raw/ (ver README)."
        )
    if verificar: # declarada como True por defecto, como guardia
        verificar_integridad(ruta, info["sha256_inicio"])

    # low_memory=False: pandas decide el tipo de cada columna mirando el
    # archivo completo, no por pedazos, y así evita columnas con tipos mezclados.
    df = pd.read_csv(ruta, low_memory=False)

    # Formato explícito: si alguna fecha no lo cumple, la carga falla aquí y
    # nos enteramos, en vez de convertirla en silencio a un valor vacío.
    df["fecha_hora"] = pd.to_datetime(df["fecha_hora"], format=FORMATO_FECHA)

    # Control de lectura: ¿pandas leyó todas las filas que dice el enunciado?
    if len(df) != info["filas"]:
        raise ValueError(
            f"{nombre}: se leyeron {len(df)} filas y el enunciado dice {info['filas']}."
        )
    return df


def cargar_todas(verificar: bool = True) -> dict[str, pd.DataFrame]:
    """Carga las cuatro estaciones en un diccionario {nombre: DataFrame}."""
    return {nombre: cargar_estacion(nombre, verificar) for nombre in ARCHIVOS}


if __name__ == "__main__":
    # Prueba rápida, desde la raíz del proyecto: python -m src.carga
    for nombre, info in ARCHIVOS.items():
        df = cargar_estacion(nombre)
        hash_completo = sha256_archivo(RUTA_RAW / info["archivo"])
        print(f"{nombre}: {len(df):,} filas, columnas {list(df.columns)}")
        print(f"  desde {df['fecha_hora'].min()} hasta {df['fecha_hora'].max()}")
        print(f"  SHA-256 {hash_completo}")