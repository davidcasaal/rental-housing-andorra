"""Mide cuánto tarda el modelo de Ollama (variable MODELO) en extraer una muestra de anuncios.

Solo LEE de la base de datos: no guarda nada. Sirve para comparar modelos y para estimar
cuánto tardaría reprocesar con el LLM todos los anuncios que ya tenemos.

Uso: python scripts/medir_velocidad_llm.py [n_anuncios]   (por defecto 15)
"""
import statistics
import sys
import time

from andorra_housing.features.llm_extraction import MODELO, extraer_de_descripcion
from andorra_housing.scraping import almacenamiento


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    conexion = almacenamiento.conectar()
    total = conexion.execute(
        "SELECT count(*) FROM anuncios WHERE descripcion_raw IS NOT NULL AND descripcion_raw <> ''"
    ).fetchone()[0]
    # Muestra fija (mismo orden siempre) para que distintos modelos vean los mismos anuncios.
    filas = conexion.execute(
        "SELECT portal_id, descripcion_raw FROM anuncios"
        " WHERE descripcion_raw IS NOT NULL AND descripcion_raw <> ''"
        " ORDER BY hash(portal_id) LIMIT ?",
        (n,),
    ).fetchall()
    conexion.close()

    # Primera llamada solo para cargar el modelo en memoria (no cuenta en el tiempo).
    extraer_de_descripcion(filas[0][1])

    tiempos, validos = [], 0
    for portal_id, descripcion in filas:
        inicio = time.perf_counter()
        extraccion, _ = extraer_de_descripcion(descripcion)
        segundos = time.perf_counter() - inicio
        tiempos.append(segundos)
        validos += extraccion is not None
        print(f"{portal_id}: {segundos:.1f} s, {'ok' if extraccion else 'FALLO'}")

    media = statistics.mean(tiempos)
    print()
    print(f"=== {MODELO} ===")
    print(f"Anuncios medidos: {len(tiempos)} (JSON válido: {validos}/{len(tiempos)})")
    print(f"Segundos por anuncio: media {media:.1f}, mediana {statistics.median(tiempos):.1f}")
    print(f"Anuncios con descripción en la BD: {total}")
    print(f"Estimación para reprocesarlos todos: {total * media / 60:.0f} min")


if __name__ == "__main__":
    main()
