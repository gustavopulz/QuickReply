# Text Expander Local

Expansor de comandos de texto local para Windows e Linux.

Ele monitora apenas sequências iniciadas pelo prefixo configurado (por padrão `;`, veja `command_prefix` em `config.json`). O conteúdo normal digitado pelo usuário não é armazenado em arquivo.

Para a lista completa de comandos disponíveis e como usar cada um, veja **[COMANDOS.md](COMANDOS.md)**.

## Exemplos

Digite no Firefox, Chrome, Edge, VS Code, Teams, Discord ou outro programa:

```text
;tarde 
```

Ao pressionar **espaço** depois de `;tarde`, o texto é substituído por:

```text
Boa tarde! Tudo bem?
```

Outro exemplo:

```text
;cliente empresa teste 
```

Resultado:

```text
Cliente: Empresa Teste LTDA
Código: 002
CNPJ: 98.765.432/0001-10
```

O espaço final é o gatilho da expansão. A busca de cliente aceita nome/código parciais e ignora acentos — veja detalhes em [COMANDOS.md](COMANDOS.md).

---

## Estrutura

```text
script amanda/
├── app.py                 # motor do expansor (compartilhado, Windows e Linux)
├── config.json             # configuração e dados (arquivo único para os dois sistemas)
├── requirements.txt         # dependências Python (compartilhado)
├── diagnostico_teclado.py   # diagnóstico do hook de teclado (compartilhado)
├── README.md
├── COMANDOS.md              # lista completa de comandos e como usar cada um
├── windows/
│   ├── install_windows.bat
│   ├── atualizar_dependencias_windows.bat
│   ├── diagnostico_windows.bat
│   ├── start_windows.bat
│   ├── start_hidden_windows.vbs
│   └── install_autostart_windows.ps1
└── linux/
    ├── install_linux.sh
    ├── diagnostico_linux.sh
    ├── start_linux.sh
    └── install_autostart_linux.sh
```

`app.py`, `config.json`, `requirements.txt` e `diagnostico_teclado.py` são únicos e compartilhados pelos dois sistemas — apenas os instaladores/lançadores específicos de cada plataforma ficam separados em `windows/` e `linux/`.

---

# Windows

## 1. Instalar Python

Instale Python 3 e habilite a opção para adicionar o Python ao `PATH`.

## 2. Instalar dependências

```bat
windows\install_windows.bat
```

## 3. Testar o teclado

```bat
windows\diagnostico_windows.bat
```

Digite algumas letras. O terminal deve mostrar cada evento recebido. Pressione `ESC` para encerrar.

## 4. Executar

```bat
windows\start_windows.bat
```

Para executar escondido:

```text
windows\start_hidden_windows.vbs
```

## Inicialização automática

Abra PowerShell na pasta do projeto e execute:

```powershell
powershell -ExecutionPolicy Bypass -File .\windows\install_autostart_windows.ps1
```

## Atualizar dependências

```bat
windows\atualizar_dependencias_windows.bat
```

---

# Linux

## Instalação

```bash
chmod +x linux/*.sh
./linux/install_linux.sh
```

Em distribuições Debian/Ubuntu, é recomendado instalar `xclip` para a colagem via clipboard:

```bash
sudo apt install xclip
```

## Testar o teclado

```bash
./linux/diagnostico_linux.sh
```

Digite algumas letras. O terminal deve mostrar cada evento recebido. Pressione `ESC` para encerrar.

## Executar

```bash
./linux/start_linux.sh
```

## Inicialização automática

```bash
./linux/install_autostart_linux.sh
```

## X11 / Xorg

Esta versão é indicada para sessões Linux usando X11/Xorg.

Confira:

```bash
echo $XDG_SESSION_TYPE
```

Se retornar `x11`, é o cenário suportado diretamente por esta versão.

## Wayland

Se retornar `wayland`, há uma limitação importante: o Wayland bloqueia, por projeto, a captura global de teclado por aplicações comuns. O `pynput` normalmente não consegue implementar esse comportamento global nessa sessão.

Nesse caso há três alternativas:

1. entrar em uma sessão X11/Xorg;
2. usar uma implementação específica baseada em dispositivos de entrada/`uinput`, que exige permissões adicionais;
3. usar uma extensão específica do navegador.

O `start_linux.sh` e o `diagnostico_linux.sh` detectam Wayland e exibem um aviso.

## Firefox no Linux

O programa não depende do navegador. Ele atua no teclado do sistema operacional, portanto funciona no Firefox da mesma maneira que em outros aplicativos.

---

## Configuração

Todos os comandos e dados ficam em `config.json`, compartilhado entre Windows e Linux.

### `settings`

```json
{
  "trigger": "space",
  "command_prefix": ";",
  "case_sensitive": false,
  "max_command_length": 250,
  "paste_mode": "clipboard",
  "restore_clipboard": false,
  "reload_config_automatically": true,
  "debug": false
}
```

- **`command_prefix`**: caractere que inicia um comando (padrão `/`). Ajuste se o seu layout de teclado não digitar `/` corretamente (veja a seção sobre layout ABNT/ABNT2 abaixo).
- **`paste_mode`**: `clipboard` usa copiar/colar (recomendado, preserva acentos e quebras de linha); `type` simula digitação caractere por caractere.
- **`debug`**: quando `true`, imprime no terminal cada gatilho detectado (`Gatilho detectado. Buffer=... encontrado=...`), útil para diagnosticar por que um comando não expandiu.
- O programa recarrega o `config.json` automaticamente quando o arquivo é alterado (dados, não código — mudanças em `app.py` exigem reiniciar o programa).

### Tipos de comando

Este é um resumo da estrutura no `config.json`. Para instruções de uso passo a passo, veja **[COMANDOS.md](COMANDOS.md)**.

**Texto simples** (`type: "text"`) — expande para um texto fixo:

```json
{ "command": ";tarde", "type": "text", "text": "Boa tarde! Tudo bem?" }
```

**Consulta** (`type: "lookup"`) — busca um registro em `data` e preenche um modelo. Aceita busca parcial (por nome, chave ou código) e ignora acentos:

```json
{
  "command": ";cliente",
  "type": "lookup",
  "source": "clientes",
  "template": "Cliente: {{nome}}\nCódigo: {{codigo}}\nCNPJ: {{cnpj}}"
}
```

```text
;cliente empresa teste 
```

procura em `data.clientes` por nome, chave ou código e substitui pelo modelo preenchido. Usado tanto por `;cliente` quanto por `;editar-cliente` (mesmo tipo, dois nomes — o segundo é usado quando a intenção é abrir os dados para editar em seguida).

**Criar cliente** (`type: "create_client"`) — cria um registro novo em `data.<source>`:

```json
{ "command": ";novo-cliente", "type": "create_client", "source": "clientes" }
```

```text
;novo-cliente Código - Nome do Cliente - CNPJ: 00.000.000/0001-00  
```

Campos separados por `-`, com o CNPJ identificado pelo rótulo `CNPJ:`. Aceita colar (Ctrl+C/Ctrl+V) ou digitar — **finalizando com dois espaços seguidos** quando digitado, para não disparar antes de terminar.

**Salvar edição de cliente** (`type: "save_client"`) — lê a área de transferência e atualiza um cliente existente:

```json
{ "command": ";salvar-cliente", "type": "save_client", "source": "clientes" }
```

1. `;editar-cliente <nome> ` cola o modelo (`Cliente: ... / Código: ... / CNPJ: ...`) no campo onde você está digitando.
2. Edite o texto colado diretamente ali (corrija o CNPJ, renomeie o cliente, etc).
3. Selecione o bloco editado e copie (Ctrl+C).
4. Digite `;salvar-cliente ` — o programa lê o texto copiado, reconhece os campos `Cliente:`/`Código:`/`CNPJ:` e atualiza o registro original (mesmo se você tiver renomeado o cliente, ele troca a chave em vez de duplicar).

**Criar comando** (`type: "create_command"`) — cria um novo comando de texto:

```json
{ "command": ";novo-comando", "type": "create_command" }
```

```text
;novo-comando gatilho, texto do comando  
```

**Editar comando** (`type: "edit_command"`) — atualiza o texto de um comando de texto já existente:

```json
{ "command": ";editar-comando", "type": "edit_command" }
```

```text
;editar-comando gatilho, novo texto  
```

Ambos aceitam colar ou digitar, separados por vírgula, **finalizando com dois espaços seguidos** quando digitado.

### Ctrl+V dentro de um comando

Quando você usa Ctrl+V para colar dentro de um comando em andamento (ex.: `;novo-cliente ` + Ctrl+V), o programa detecta o atalho e busca o conteúdo real da área de transferência naquele instante — necessário porque o texto colado não gera eventos de tecla individuais para o hook global capturar. Veja detalhes em [COMANDOS.md](COMANDOS.md).

### Dados (`data`)

```json
{
  "data": {
    "clientes": {
      "empresa teste": {
        "nome": "Empresa Teste LTDA",
        "codigo": "002",
        "cnpj": "98.765.432/0001-10"
      }
    }
  }
}
```

---

# Diagnóstico de layout de teclado (ABNT/ABNT2)

Se um comando não dispara mesmo digitando corretamente, é possível que o Windows esteje usando um layout de teclado diferente do teclado físico (por exemplo, `Portuguese (Brazilian ABNT)` configurado em um teclado físico ABNT2). Isso faz teclas como `/` chegarem ao sistema como outro caractere (ex.: `;`).

Para verificar, rode o diagnóstico (`windows\diagnostico_windows.bat` ou `./linux/diagnostico_linux.sh`) e observe o `char=` exibido para a tecla que deveria ser `/`. Se vier diferente:

- corrija o layout do Windows para `Portuguese (Brazilian ABNT2)` (Configurações > Hora e Idioma > Idioma), **ou**
- ajuste `command_prefix` em `config.json` para o caractere que a tecla realmente envia.

---

# Segurança

O programa não grava teclas digitadas em arquivos.

Ele começa a montar um buffer temporário somente quando uma sequência começa com o `command_prefix`, descarta o buffer ao concluir/cancelar o comando e limita o tamanho através de `max_command_length`.

Como o programa instala um hook global de teclado (necessário para detectar os atalhos em qualquer aplicativo), softwares de antivírus/EDR corporativos podem tratá-lo como suspeito e reexecutar uma cópia monitorada do processo. O programa detecta essa duplicação através de uma trava de instância única (arquivo `.textexpander.lock` na raiz do projeto) e a segunda cópia se encerra sozinha, evitando que duas instâncias capturem as mesmas teclas ao mesmo tempo.

Use somente em computadores nos quais você confia no código e na configuração.
