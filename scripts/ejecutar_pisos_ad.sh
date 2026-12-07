#!/bin/bash
# Lanza el pipeline de pisos.ad (scraping + extracción LLM). Pensado para launchd.
set -u
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ" || exit 1
mkdir -p logs
LOG="logs/pisos_ad_$(date +%Y-%m-%d).log"
exec >>"$LOG" 2>&1
echo "=== Inicio $(date '+%F %T') ==="

# Ollama debe estar sirviendo; si no, se arranca y se espera hasta 60 s.
if ! curl -s -o /dev/null http://localhost:11434/api/tags; then
    echo "Ollama no responde, arrancándolo..."
    nohup /usr/local/bin/ollama serve >/dev/null 2>&1 &
    for _ in $(seq 1 30); do
        curl -s -o /dev/null http://localhost:11434/api/tags && break
        sleep 2
    done
fi

# caffeinate evita que el Mac se duerma mientras dura el proceso.
caffeinate -i .venv/bin/python -m andorra_housing.scraping.parsers.pisos_ad --accion ejecutar
echo "--- Reintentando fallos LLM ---"
caffeinate -i .venv/bin/python -m andorra_housing.scraping.parsers.pisos_ad --accion reintentar_fallos
echo "=== Fin $(date '+%F %T') ==="
