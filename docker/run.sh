#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
export USER_UID="$(id -u)"
export USER_GID="$(id -g)"

COMPOSE_FILES=(-f compose.yml)
if [[ "${1:-}" == "--gpu" ]]; then
  COMPOSE_FILES+=(-f compose.gpu.yml)
fi

# Optional: override workspace and dataset host paths before running:
#   export GARLILEO_WS=~/garlileo_ws
#   export DATASET_DIR=~/datasets/GaRLILEO
xhost +local:docker >/dev/null 2>&1 || true

docker compose "${COMPOSE_FILES[@]}" up -d
docker compose "${COMPOSE_FILES[@]}" exec garlileo bash
