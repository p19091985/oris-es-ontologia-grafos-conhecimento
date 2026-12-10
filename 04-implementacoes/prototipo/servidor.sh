#!/usr/bin/env bash
set -euo pipefail
fuseki_dir="${FUSEKI_HOME:-$HOME/.local/share/mestrado/apache-jena-fuseki-6.3.0}"
base_dir="${ORIS_BASE:-$HOME/.local/share/mestrado/base-oris-es}"
runtime_dir="${ORIS_RUNTIME:-$HOME/.local/share/mestrado/fuseki-runtime}"
mkdir -p "$base_dir" "$runtime_dir"
cd "$runtime_dir"
exec "$fuseki_dir/fuseki-server" --localhost --tdb2 --loc="$base_dir" --update --port="${ORIS_PORT:-3340}" /oris
