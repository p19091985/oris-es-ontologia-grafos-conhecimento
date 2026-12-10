#!/usr/bin/env bash
set -euo pipefail
prototipo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
raiz="$(cd "$prototipo/../.." && pwd)"
ambiente="${ORIS_VENV:-$HOME/.cache/mestrado-venv}"
if [[ ! -x "$ambiente/bin/python" ]]; then
  python3 -m venv "$ambiente"
  "$ambiente/bin/python" -m pip install -r "$prototipo/requirements.txt"
fi
python_oris="$ambiente/bin/python"
testes="$raiz/05-validacao/testes"
"$python_oris" "$testes/verificar_representacoes.py"
com_fuseki=false
if [[ "${1:-}" == "--fuseki" ]]; then
  com_fuseki=true
  shift
fi
for perfil in direto gufo; do
  echo "Verificando o perfil $perfil"
  "$python_oris" "$testes/testar_consultas.py" --perfil "$perfil" "$@"
  "$python_oris" "$testes/raciocinar.py" --perfil "$perfil"
done
if [[ "$com_fuseki" == true ]]; then
  "$python_oris" "$raiz/04-implementacoes/mapeamentos/csv_dominio.py"
  "$python_oris" "$testes/testar_fuseki.py"
fi
