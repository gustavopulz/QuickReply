#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

if [ ! -f ".venv/bin/python3" ]; then
  echo "Ambiente virtual não encontrado."
  echo "Execute linux/install_linux.sh primeiro."
  exit 1
fi

source .venv/bin/activate

if [ "${XDG_SESSION_TYPE:-}" = "wayland" ]; then
  echo "[TextExpander] AVISO: Wayland detectado. O pynput normalmente não"
  echo "[TextExpander] consegue monitorar teclado global nessa sessão."
fi

python3 diagnostico_teclado.py
