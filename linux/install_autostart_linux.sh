#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

PROJECT_DIR="$(pwd)"
AUTOSTART_DIR="$HOME/.config/autostart"
DESKTOP_FILE="$AUTOSTART_DIR/text-expander-local.desktop"

mkdir -p "$AUTOSTART_DIR"

cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Text Expander Local
Comment=Expansor local de comandos de texto
Exec=$PROJECT_DIR/linux/start_linux.sh
Path=$PROJECT_DIR
Terminal=false
X-GNOME-Autostart-enabled=true
EOF

chmod +x "$DESKTOP_FILE"

echo "Inicialização automática criada em:"
echo "$DESKTOP_FILE"
