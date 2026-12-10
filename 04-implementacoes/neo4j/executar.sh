#!/usr/bin/env bash
set -euo pipefail
pasta="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ambiente="${ORIS_VENV:-$HOME/.cache/mestrado-venv}"
if [[ ! -x "$ambiente/bin/python" ]]; then
  python3 -m venv "$ambiente"
  "$ambiente/bin/python" -m pip install -r "$pasta/../prototipo/requirements.txt"
fi
"$ambiente/bin/python" "$pasta/servidor.py" iniciar
"$ambiente/bin/python" "$pasta/cliente.py" importar
"$ambiente/bin/python" "$pasta/cliente.py" CQ04
printf '%s\n' 'Neo4j Browser: http://localhost:17474/browser/ (conexão bolt://localhost:17687, sem autenticação, somente nesta máquina).'
