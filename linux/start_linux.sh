#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

if [ -d ".venv" ]; then
  source .venv/bin/activate
fi

if [ "${XDG_SESSION_TYPE:-}" = "wayland" ]; then
  echo "[TextExpander] AVISO: Wayland detectado."
  echo "[TextExpander] Esta versão usa pynput e é indicada para X11/Xorg."
  echo "[TextExpander] Veja a seção Wayland no README.md."
fi

exec python3 app.py
