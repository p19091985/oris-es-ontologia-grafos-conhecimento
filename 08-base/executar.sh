#!/usr/bin/env bash
set -euo pipefail
pasta_oris="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ambiente_oris="${ORIS_VENV:-$HOME/.cache/mestrado-venv}"
if [ ! -x "$ambiente_oris/bin/python" ]; then
    python3 -m venv "$ambiente_oris"
    "$ambiente_oris/bin/python" -m pip install -r "$pasta_oris/../04-implementacoes/prototipo/requirements.txt"
fi
if [ ! -f "$pasta_oris/oris-es.sqlite" ]; then "$ambiente_oris/bin/python" "$pasta_oris/gerar.py"; fi
"$ambiente_oris/bin/python" "$pasta_oris/importar.py"
