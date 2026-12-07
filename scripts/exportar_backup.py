"""Exporta todas las tablas de la base de datos (local o MotherDuck) a ficheros Parquet.

Uso: python scripts/exportar_backup.py <carpeta_destino>
Lo usa el workflow semanal para guardar una copia de seguridad como artefacto de GitHub.
"""
import sys
from pathlib import Path

from andorra_housing.scraping import almacenamiento


def main() -> None:
    destino = Path(sys.argv[1])
    destino.mkdir(parents=True, exist_ok=True)
    conexion = almacenamiento.conectar()
    tablas = [fila[0] for fila in conexion.execute("SHOW TABLES").fetchall()]
    for tabla in tablas:
        ruta = destino / f"{tabla}.parquet"
        conexion.execute(f"COPY (SELECT * FROM {tabla}) TO '{ruta}' (FORMAT parquet)")
        filas = conexion.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0]
        print(f"{tabla}: {filas} filas -> {ruta}")
    conexion.close()


if __name__ == "__main__":
    main()
