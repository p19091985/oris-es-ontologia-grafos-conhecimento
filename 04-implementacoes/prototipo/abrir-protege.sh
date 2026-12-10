#!/usr/bin/env bash
set -euo pipefail
project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
protege_dir="${PROTEGE_HOME:-$HOME/.local/share/mestrado/Protege-5.6.9}"
cd "$protege_dir"
exec ./run.sh "$project_dir/01-ontologia/demonstracao.owl"
