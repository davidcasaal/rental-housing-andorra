# Rental Housing Andorra

Modelo hedónico de precios de alquiler en Andorra, replicado en ciudades europeas comparables, para estimar cuánto cuesta una vivienda equivalente en cada mercado y cuánta renta residual le queda a un trabajador tras pagarla.

Proyecto en construcción. Ver `plan_proyecto_andorra_housing.md` para el plan completo y `DECISIONS.md` para el log de decisiones metodológicas.

## Ejecución semanal en la nube

El scraping de pisos.ad corre cada jueves en GitHub Actions (`.github/workflows/scraping_semanal.yml`), con Ollama (`gemma4:e4b`) dentro del propio runner, y guarda los datos en [MotherDuck](https://motherduck.com) (DuckDB en la nube, plan gratuito). Cada ejecución deja además una copia de seguridad en Parquet y el HTML crudo de los anuncios nuevos como artefactos (90 días).

**Puesta en marcha (una sola vez):**

1. Crear cuenta en MotherDuck y un token (Settings → Access Tokens).
2. Guardarlo en GitHub como secret `MOTHERDUCK_TOKEN` (Settings → Secrets and variables → Actions).
3. Subir el histórico local:
   ```bash
   export MOTHERDUCK_TOKEN="..."
   python scripts/subir_historico.py data/andorra_housing.duckdb
   ```
4. Lanzar el workflow a mano (Actions → "Scraping semanal pisos.ad" → Run workflow) y revisar el resumen.
5. Desactivar la programación local del Mac.

**Reprocesar todo con el LLM** (por ejemplo, tras cambiar de modelo): Actions → "Reprocesar todos los anuncios con el LLM" → Run workflow. Se puede poner un límite para probar con pocos anuncios. Con `gemma4:e4b` tarda unos 19 s por anuncio en el runner. Guarda una copia de seguridad antes y otra después. En local: `python -m andorra_housing.scraping.parsers.pisos_ad --accion reprocesar_todo`.

**Consultar los datos** desde el notebook o la terminal: poner `DB_PATH=md:andorra_housing` y `MOTHERDUCK_TOKEN` en `.env`; `almacenamiento.conectar()` funciona igual. También se puede consultar desde la web de MotherDuck.

Nota: GitHub desactiva los workflows programados si el repositorio pasa 60 días sin actividad; si ocurre, se reactiva desde la pestaña Actions.
