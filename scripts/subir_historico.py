"""Sube a MotherDuck la base de datos DuckDB local con todo el histórico (se ejecuta UNA sola vez).

Uso (desde la raíz del proyecto, con el entorno virtual activado):
    export MOTHERDUCK_TOKEN="..."   # token de https://app.motherduck.com -> Settings -> Access Tokens
    python scripts/subir_historico.py data/andorra_housing.duckdb

Crea la base de datos `andorra_housing` en MotherDuck como copia exacta del fichero local
y comprueba que cada tabla tiene el mismo número de filas en los dos sitios.
No toca ni borra el fichero local.
"""
import sys
from pathlib import Path

import duckdb

NOMBRE_BD_NUBE = "andorra_housing"


def main() -> None:
    fichero_local = Path(sys.argv[1]).resolve()
    if not fichero_local.exists():
        sys.exit(f"No existe {fichero_local}")

    nube = duckdb.connect("md:")
    existentes = [fila[0] for fila in nube.execute("SHOW DATABASES").fetchall()]
    if NOMBRE_BD_NUBE in existentes:
        sys.exit(
            f"Ya existe '{NOMBRE_BD_NUBE}' en MotherDuck. No se sobrescribe: "
            "bórrala antes a mano si de verdad quieres volver a subirla."
        )

    print(f"Subiendo {fichero_local} a md:{NOMBRE_BD_NUBE} ...")
    nube.execute(f"CREATE DATABASE {NOMBRE_BD_NUBE} FROM '{fichero_local}'")

    local = duckdb.connect(str(fichero_local), read_only=True)
    tablas = [fila[0] for fila in local.execute("SHOW TABLES").fetchall()]
    todo_ok = True
    for tabla in tablas:
        n_local = local.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0]
        n_nube = nube.execute(f"SELECT count(*) FROM {NOMBRE_BD_NUBE}.main.{tabla}").fetchone()[0]
        estado = "OK" if n_local == n_nube else "DISTINTO"
        todo_ok &= n_local == n_nube
        print(f"  {tabla}: local={n_local} nube={n_nube} {estado}")

    print("\nTodo subido correctamente." if todo_ok else "\nATENCIÓN: hay tablas con recuentos distintos.")


if __name__ == "__main__":
    main()
