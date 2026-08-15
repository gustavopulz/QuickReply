# Como usar no Linux

O programa é o mesmo `app.py`/`config.json` do Windows — os comandos (`;tarde`, `;cliente`, `;novo-cliente`, etc.) funcionam de forma idêntica nos dois sistemas. Só a instalação/execução muda, e fica nos scripts da pasta `linux/`.

---

## 1. Pré-requisitos

- Python 3 instalado (`python3 --version`).
- Sessão gráfica **X11/Xorg** (veja a seção Wayland abaixo — é a limitação mais comum).
- Para colar via área de transferência (`paste_mode: "clipboard"`, o padrão), instale `xclip` ou `xsel`:

```bash
sudo apt install xclip
```

(Em distribuições que não usam `apt`, use o gerenciador de pacotes equivalente: `dnf install xclip`, `pacman -S xclip`, etc.)

---

## 2. Instalar

Na pasta do projeto:

```bash
chmod +x linux/*.sh
./linux/install_linux.sh
```

Isso cria um ambiente virtual (`.venv`) na raiz do projeto e instala `pynput` e `pyperclip`.

---

## 3. Testar o teclado antes de usar

```bash
./linux/diagnostico_linux.sh
```

Digite algumas letras — cada tecla recebida deve aparecer no terminal. Pressione `ESC` para encerrar.

Se nenhuma tecla aparecer, veja a seção **Wayland** abaixo antes de continuar.

---

## 4. Executar

```bash
./linux/start_linux.sh
```

Digite em qualquer aplicativo (Firefox, editor de texto, chat, etc.) um comando começando com `;` (ou o prefixo definido em `command_prefix` no `config.json`) e finalize com espaço — veja [COMANDOS.md](COMANDOS.md) para a lista completa.

Para encerrar, `Ctrl+C` no terminal onde o script está rodando.

---

## 5. Iniciar automaticamente com a sessão

```bash
./linux/install_autostart_linux.sh
```

Isso cria um arquivo `.desktop` em `~/.config/autostart/`, reconhecido pela maioria dos ambientes gráficos (GNOME, KDE, XFCE, Cinnamon) baseados na especificação freedesktop.org.

---

## Wayland x X11

Verifique sua sessão:

```bash
echo $XDG_SESSION_TYPE
```

- **`x11`** → suportado diretamente, siga os passos acima normalmente.
- **`wayland`** → limitação importante: por design, o Wayland bloqueia a captura global de teclado por aplicações comuns, e o `pynput` normalmente não consegue instalar o hook global nessa sessão. `start_linux.sh` e `diagnostico_linux.sh` avisam automaticamente quando detectam Wayland.

Alternativas se você estiver em Wayland:

1. Trocar para uma sessão X11/Xorg na tela de login (a maioria das distribuições oferece essa opção antes de logar).
2. Usar uma implementação baseada em `uinput`/`evdev`, que exige permissões adicionais (grupo `input`) — não é o que este projeto implementa hoje.
3. Usar uma extensão específica do navegador, se o uso for só dentro do navegador.

---

## Diferenças em relação ao Windows

- Não há duplicação de processo por antivírus/EDR como observado no Windows corporativo — mas a mesma trava de instância única do `app.py` continua ativa (agora via `fcntl`, o equivalente Linux do lock usado no Windows), então rodar `start_linux.sh` duas vezes não causa problema.
- O atalho de colagem usa `Ctrl+V` (no Windows/Linux) — no macOS seria `Cmd+V`, mas isso já é tratado automaticamente pelo `app.py`.
- Se algum caractere do seu teclado (ex.: `;`, `/`, `,`) não corresponder ao que você espera, rode `./linux/diagnostico_linux.sh` e veja o `char=` exibido para aquela tecla — pode ser um problema de layout de teclado (comparável ao caso ABNT×ABNT2 documentado no `README.md` para Windows). Ajuste `command_prefix` em `config.json` se necessário.

---

## Compartilhando configuração entre Windows e Linux

Como `config.json` é único, você pode copiar o mesmo arquivo entre uma máquina Windows e uma Linux (ou sincronizar via rede/nuvem) e todos os comandos, clientes cadastrados e textos personalizados continuam idênticos nos dois sistemas.
