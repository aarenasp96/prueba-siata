"""Pruebas de src/carga.py. No necesitan los CSV reales."""

import pytest

from src.carga import sha256_archivo, verificar_integridad

# Vector de prueba oficial de SHA-256 (norma FIPS 180-2): el hash del texto "abc".
HASH_ABC = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_sha256_coincide_con_vector_conocido(tmp_path):
    ruta = tmp_path / "abc.txt"
    ruta.write_bytes(b"abc")
    assert sha256_archivo(ruta) == HASH_ABC


def test_integridad_acepta_hash_en_mayusculas(tmp_path):
    ruta = tmp_path / "abc.txt"
    ruta.write_bytes(b"abc")
    # Mayúsculas, como las muestra Get-FileHash
    assert verificar_integridad(ruta, "BA7816BF8F01") == HASH_ABC


def test_integridad_rechaza_archivo_alterado(tmp_path):
    ruta = tmp_path / "abc.txt"
    ruta.write_bytes(b"abd")  # un solo carácter distinto
    with pytest.raises(ValueError):
        verificar_integridad(ruta, HASH_ABC[:12])