#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

echo "== Text Expander - instalação Linux =="

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 não encontrado."
  echo "Instale com o gerenciador de pacotes da sua distribuição."
  exit 1
fi

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

if command -v apt-get >/dev/null 2>&1; then
  echo
  echo "Para colagem via clipboard, recomenda-se instalar xclip:"
  echo "  sudo apt-get install xclip"
fi

chmod +x linux/start_linux.sh linux/install_linux.sh linux/install_autostart_linux.sh linux/diagnostico_linux.sh

echo
echo "Instalação concluída."
echo
echo "Primeiro execute:"
echo "  ./linux/diagnostico_linux.sh"
echo
echo "Se o diagnóstico mostrar as teclas, execute:"
echo "  ./linux/start_linux.sh"
