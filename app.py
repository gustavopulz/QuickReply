#!/usr/bin/env python3
import json
import os
import importlib.metadata
import platform
import re
import sys
import threading
import time
import unicodedata
from pathlib import Path

from pynput import keyboard

try:
    import pyperclip
except Exception:
    pyperclip = None


APP_DIR = Path(__file__).resolve().parent
CONFIG_PATH = APP_DIR / "config.json"

controller = keyboard.Controller()
buffer = ""
capturing = False
injecting = False
config = {}
config_mtime = 0.0
lock = threading.RLock()
last_client_key = None
_lock_file_handle = None


def acquire_single_instance_lock() -> bool:
    """Evita que duas instâncias (ex.: processo duplicado por antivírus/EDR)
    instalem hooks de teclado simultâneos e processem as mesmas teclas em dobro.
    Usa um arquivo de lock (msvcrt no Windows, fcntl no Linux/macOS)."""
    global _lock_file_handle

    lock_path = APP_DIR / ".textexpander.lock"
    try:
        _lock_file_handle = open(lock_path, "w")
    except OSError:
        return True

    try:
        if platform.system() == "Windows":
            import msvcrt
            msvcrt.locking(_lock_file_handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(_lock_file_handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def log(message: str):
    print(f"[TextExpander] {message}", flush=True)


def load_config(force=False):
    global config, config_mtime
    try:
        mtime = CONFIG_PATH.stat().st_mtime
        if not force and mtime == config_mtime:
            return
        with CONFIG_PATH.open("r", encoding="utf-8") as f:
            new_config = json.load(f)
        config = new_config
        config_mtime = mtime
        log("Configuração carregada.")
    except Exception as exc:
        log(f"Erro ao carregar config.json: {exc}")


def settings():
    return config.get("settings", {})


def command_prefix() -> str:
    return str(settings().get("command_prefix", "/"))


def normalize(text: str) -> str:
    if settings().get("case_sensitive", False):
        return text.strip()
    return text.strip().casefold()


STRAY_ACCENT_MARKS = ("´", "`", "^", "~", "¨")


def fuzzy_normalize(text: str) -> str:
    """Normaliza para comparação de busca: sem acento, sem caixa, tolerante a
    marcas de dead-key soltas (ex.: '´' isolado quando o teclado não compôs
    o acento com a letra seguinte)."""
    text = str(text).strip().casefold()
    for mark in STRAY_ACCENT_MARKS:
        text = text.replace(mark, "")
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def render_template(template: str, values: dict) -> str:
    pattern = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")

    def replace(match):
        key = match.group(1)
        value = values.get(key, "")
        return "" if value is None else str(value)

    return pattern.sub(replace, template)


def save_config():
    global config_mtime
    try:
        with CONFIG_PATH.open("w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
            f.write("\n")
        config_mtime = CONFIG_PATH.stat().st_mtime
    except Exception as exc:
        log(f"Erro ao salvar config.json: {exc}")


def match_prefix(candidate: str, prefix: str) -> bool:
    if settings().get("case_sensitive", False):
        return candidate.startswith(prefix)
    return candidate.casefold().startswith(prefix.casefold())


def read_clipboard(attempts: int = 3, delay: float = 0.05):
    """Lê a área de transferência com algumas tentativas: logo após um Ctrl+V
    real, o aplicativo em foco pode estar com o clipboard aberto no mesmo
    instante, fazendo a leitura falhar por uma disputa de acesso passageira."""
    if pyperclip is None:
        return None
    for attempt in range(attempts):
        try:
            return pyperclip.paste()
        except Exception:
            if attempt < attempts - 1:
                time.sleep(delay)
    return None


def unescape_text(texto: str) -> str:
    """Permite expressar quebras de linha como '\\n' literal, já que não dá
    para pressionar Enter de verdade no meio de um comando em andamento
    (Enter cancela a captura)."""
    return texto.replace("\\n", "\n")


def clipboard_parts(expected_count: int):
    """Lê a área de transferência e tenta separar em N campos por vírgula.
    Usado para colar dados (Ctrl+C/Ctrl+V) que o hook de teclado nunca vê,
    já que o conteúdo colado não passa por eventos de tecla individuais."""
    text = read_clipboard()
    if not text:
        return None
    parts = [p.strip() for p in text.split(",", expected_count - 1)]
    if len(parts) != expected_count or not all(parts):
        return None
    return parts


CLIENT_INPUT_PATTERN = re.compile(
    r"^\s*(?P<codigo>\S+)\s*-\s*(?P<nome>.+?)(?:\s*-\s*CNPJ:\s*(?P<cnpj>.+?))?\s*$",
    re.IGNORECASE,
)


def parse_client_input(text: str):
    """Formato de cadastro: '<codigo> - <nome> - CNPJ: <cnpj>'.
    Ex.: '1191-03550 - Drogarias Guarulhos - Loja 05 - CNPJ: 28.024.984/0002-40'.
    O CNPJ é opcional: clientes sem CNPJ (ex.: escritórios) usam
    '<codigo> - <nome>' e ficam com cnpj vazio."""
    match = CLIENT_INPUT_PATTERN.match(text or "")
    if not match:
        return None
    codigo = match.group("codigo").strip()
    nome = match.group("nome").strip()
    cnpj = (match.group("cnpj") or "").strip()
    if not (codigo and nome):
        return None
    return {"nome": nome, "codigo": codigo, "cnpj": cnpj}


def format_client_line(parsed: dict) -> str:
    cnpj = parsed.get("cnpj")
    sufixo = f" - CNPJ: {cnpj}" if cnpj else ""
    return f"{parsed['codigo']} - {parsed['nome']}{sufixo}"


def find_client_by_query(source: dict, query: str):
    """Busca um cliente por chave, nome ou código, tolerando acentos e
    aceitando uma correspondência parcial (substring), desde que seja única
    — evita disparar cedo demais quando a busca parcial bate em mais de um
    cliente."""
    norm_query = fuzzy_normalize(query)
    if not norm_query:
        return None, None

    partial = []
    for key, record in source.items():
        fields = [str(key), str(record.get("nome", "")), str(record.get("codigo", ""))]
        norm_fields = [fuzzy_normalize(f) for f in fields]
        if norm_query in norm_fields:
            return key, record
        if any(nf and norm_query in nf for nf in norm_fields):
            partial.append((key, record))

    if len(partial) == 1:
        return partial[0]
    return None, None


def find_command_item(gatilho: str):
    alvo = command_prefix() + gatilho
    alvo_norm = normalize(alvo)
    for outro in config.get("commands", []):
        if normalize(str(outro.get("command", "")).strip()) == alvo_norm:
            return alvo, outro
    return alvo, None


def parse_client_template(text: str):
    patterns = {
        "nome": r"Cliente:\s*(.+)",
        "codigo": r"C[oó]digo:\s*(.+)",
    }
    values = {}
    for field, pat in patterns.items():
        match = re.search(pat, text, re.IGNORECASE)
        if not match:
            return None
        values[field] = match.group(1).strip()
    cnpj_match = re.search(r"CNPJ:\s*(.*)", text, re.IGNORECASE)
    values["cnpj"] = cnpj_match.group(1).strip() if cnpj_match else ""
    return values


def resolve_command(raw: str, double_space: bool = False):
    global last_client_key
    candidate = raw.strip()
    if not candidate.startswith(command_prefix()):
        return None

    candidate_norm = normalize(candidate)

    for item in config.get("commands", []):
        command = str(item.get("command", "")).strip()
        command_norm = normalize(command)
        item_type = item.get("type", "text")

        if item_type == "text":
            if candidate_norm == command_norm:
                return str(item.get("text", ""))

        elif item_type == "lookup":
            if candidate_norm == command_norm:
                return None

            prefix = command + " "
            if settings().get("case_sensitive", False):
                matches_prefix = candidate.startswith(prefix)
            else:
                matches_prefix = candidate.casefold().startswith(prefix.casefold())

            if not matches_prefix:
                continue

            parameter = candidate[len(prefix):].strip()
            if not parameter:
                return None

            source_name = item.get("source")
            source = config.get("data", {}).get(source_name, {})
            if not isinstance(source, dict):
                continue

            matched_key, matched_record = find_client_by_query(source, parameter)

            if matched_record is None:
                return None

            last_client_key = (source_name, matched_key)

            template = str(item.get("template", ""))
            return render_template(template, matched_record)

        elif item_type == "create_client":
            if candidate_norm == command_norm:
                clipboard_text = read_clipboard()
                parsed = parse_client_input(clipboard_text or "")
                if parsed is None:
                    return None
                source_name = item.get("source", "clientes")
                source = config.setdefault("data", {}).setdefault(source_name, {})
                source[normalize(parsed["nome"])] = parsed
                save_config()
                return f"Cliente adicionado: {format_client_line(parsed)}"

            prefix = command + " "
            if not match_prefix(candidate, prefix):
                continue

            parameter = candidate[len(prefix):].strip()
            if not parameter:
                return None

            parsed = parse_client_input(parameter)
            if parsed is None:
                return None

            if not double_space:
                return None

            source_name = item.get("source", "clientes")
            source = config.setdefault("data", {}).setdefault(source_name, {})
            source[normalize(parsed["nome"])] = parsed
            save_config()
            return f"Cliente adicionado: {format_client_line(parsed)}"

        elif item_type == "create_command":
            if candidate_norm == command_norm:
                pasted = clipboard_parts(2)
                if pasted is None:
                    return None
                gatilho, texto = pasted
                texto = unescape_text(texto)
                novo_comando = command_prefix() + gatilho
                config.setdefault("commands", []).append(
                    {"command": novo_comando, "type": "text", "text": texto}
                )
                save_config()
                return f"Comando '{novo_comando}' criado."

            prefix = command + " "
            if not match_prefix(candidate, prefix):
                continue

            parameter = candidate[len(prefix):].strip()
            if not parameter or "," not in parameter:
                return None

            gatilho, texto = parameter.split(",", 1)
            gatilho = gatilho.strip()
            texto = unescape_text(texto.strip())
            if not gatilho or not texto:
                return None

            if not double_space:
                return None

            novo_comando = command_prefix() + gatilho
            config.setdefault("commands", []).append(
                {"command": novo_comando, "type": "text", "text": texto}
            )
            save_config()
            return f"Comando '{novo_comando}' criado."

        elif item_type == "edit_command":
            if candidate_norm == command_norm:
                pasted = clipboard_parts(2)
                if pasted is None:
                    return None
                gatilho, texto = pasted
                texto = unescape_text(texto)
                alvo, alvo_item = find_command_item(gatilho)
                if alvo_item is None:
                    return f"Comando '{alvo}' não encontrado."
                if alvo_item.get("type", "text") != "text":
                    return f"Comando '{alvo}' não pode ser editado por aqui (tipo '{alvo_item.get('type')}')."
                alvo_item["text"] = texto
                save_config()
                return f"Comando '{alvo}' atualizado."

            prefix = command + " "
            if not match_prefix(candidate, prefix):
                continue

            parameter = candidate[len(prefix):].strip()
            if not parameter or "," not in parameter:
                return None

            gatilho, texto = parameter.split(",", 1)
            gatilho = gatilho.strip()
            texto = unescape_text(texto.strip())
            if not gatilho or not texto:
                return None

            if not double_space:
                return None

            alvo, alvo_item = find_command_item(gatilho)

            if alvo_item is None:
                return f"Comando '{alvo}' não encontrado."

            if alvo_item.get("type", "text") != "text":
                return f"Comando '{alvo}' não pode ser editado por aqui (tipo '{alvo_item.get('type')}')."

            alvo_item["text"] = texto
            save_config()
            return f"Comando '{alvo}' atualizado."

        elif item_type == "save_client":
            if candidate_norm != command_norm:
                continue

            if pyperclip is None:
                return "Área de transferência indisponível (pyperclip não instalado)."

            clipboard_text = read_clipboard()
            parsed = parse_client_template(clipboard_text or "")
            if parsed is None:
                return "Não reconheci os campos Cliente/Código/CNPJ no texto copiado."

            source_name = item.get("source", "clientes")
            source = config.setdefault("data", {}).setdefault(source_name, {})

            old_key = None
            if last_client_key and last_client_key[0] == source_name:
                old_key = last_client_key[1]

            new_key = normalize(parsed["nome"])
            if old_key and old_key in source and old_key != new_key:
                del source[old_key]

            source[new_key] = parsed
            last_client_key = (source_name, new_key)
            save_config()
            return f"Cliente atualizado: {format_client_line(parsed)}"

    return None


def clipboard_paste(text: str):
    if pyperclip is None:
        raise RuntimeError("pyperclip não está disponível.")

    previous = None
    restore = bool(settings().get("restore_clipboard", False))

    if restore:
        try:
            previous = pyperclip.paste()
        except Exception:
            restore = False

    pyperclip.copy(text)

    system = platform.system().lower()
    modifier = keyboard.Key.cmd if system == "darwin" else keyboard.Key.ctrl

    with controller.pressed(modifier):
        controller.press("v")
        controller.release("v")

    if restore:
        time.sleep(0.20)
        pyperclip.copy(previous)


def type_text(text: str):
    controller.type(text)


def inject_expansion(chars_to_remove: int, text: str):
    global injecting, buffer, capturing

    with lock:
        injecting = True

    try:
        # Dá tempo para a tecla de gatilho chegar ao campo ativo.
        time.sleep(0.035)

        for _ in range(chars_to_remove):
            controller.press(keyboard.Key.backspace)
            controller.release(keyboard.Key.backspace)

        mode = settings().get("paste_mode", "clipboard")

        if mode == "type":
            type_text(text)
        else:
            try:
                clipboard_paste(text)
            except Exception as exc:
                log(f"Clipboard indisponível ({exc}); usando digitação direta.")
                type_text(text)

        log("Comando expandido.")
    finally:
        with lock:
            buffer = ""
            capturing = False
            injecting = False


def maybe_reload_config():
    if settings().get("reload_config_automatically", True):
        load_config(force=False)


def handle_character(char: str):
    global buffer, capturing

    if char == command_prefix():
        capturing = True
        buffer = char
        return

    if not capturing:
        return

    if char == "\x16":
        # Ctrl+V: o conteúdo colado não gera eventos de tecla individuais,
        # só esse caractere de controle. Lemos a área de transferência agora
        # e usamos o texto real, como se tivesse sido digitado.
        pasted = read_clipboard()
        if not pasted:
            return
        char = pasted
    elif len(char) == 1 and ord(char) < 32:
        # Outros atalhos com Ctrl (Ctrl+C, Ctrl+A, Ctrl+X, etc.) geram
        # caracteres de controle que não fazem sentido como texto digitado.
        return

    max_len = int(settings().get("max_command_length", 250))
    buffer += char

    if len(buffer) > max_len:
        buffer = ""
        capturing = False


def on_press(key):
    global buffer, capturing

    with lock:
        if injecting:
            return

    maybe_reload_config()

    try:
        char = key.char
    except AttributeError:
        char = None

    # No Windows, o pynput pode entregar ESPAÇO como KeyCode com char=" "
    # em vez de keyboard.Key.space. Precisamos tratar o gatilho antes dos
    # caracteres normais, caso contrário o espaço apenas entra no buffer.
    if char == " ":
        if not capturing:
            return

        trigger = settings().get("trigger", "space")
        raw_before_space = buffer
        expansion = resolve_command(raw_before_space, double_space=raw_before_space.endswith(" "))

        if settings().get("debug", False):
            log(f"Gatilho detectado. Buffer={raw_before_space!r}, encontrado={expansion is not None}")

        if trigger == "space" and expansion is not None:
            chars_to_remove = len(raw_before_space) + 1
            threading.Thread(
                target=inject_expansion,
                args=(chars_to_remove, expansion),
                daemon=True,
            ).start()
        else:
            buffer += " "
        return

    if char is not None:
        handle_character(char)
        return

    if not capturing:
        return

    if key == keyboard.Key.backspace:
        buffer = buffer[:-1]
        if not buffer:
            capturing = False
        return

    if key in (keyboard.Key.enter, keyboard.Key.esc):
        buffer = ""
        capturing = False
        return

    trigger = settings().get("trigger", "space")

    if key == keyboard.Key.space:
        # O espaço é parte válida do parâmetro de lookup.
        # Primeiro verificamos se o texto atual já é um comando completo.
        raw_before_space = buffer
        expansion = resolve_command(raw_before_space, double_space=raw_before_space.endswith(" "))

        if settings().get("debug", False):
            log(f"Gatilho detectado. Buffer={raw_before_space!r}, encontrado={expansion is not None}")

        if trigger == "space" and expansion is not None:
            chars_to_remove = len(raw_before_space) + 1
            threading.Thread(
                target=inject_expansion,
                args=(chars_to_remove, expansion),
                daemon=True,
            ).start()
        else:
            buffer += " "

        return

    # Teclas de navegação cancelam a captura para evitar apagar texto errado.
    if key in (
        keyboard.Key.tab,
        keyboard.Key.left,
        keyboard.Key.right,
        keyboard.Key.up,
        keyboard.Key.down,
        keyboard.Key.home,
        keyboard.Key.end,
        keyboard.Key.page_up,
        keyboard.Key.page_down,
    ):
        buffer = ""
        capturing = False


def environment_check():
    system = platform.system()

    if system == "Linux":
        session_type = os.environ.get("XDG_SESSION_TYPE", "").lower()
        if session_type == "wayland":
            log(
                "AVISO: sessão Wayland detectada. O backend pynput normalmente "
                "não consegue monitorar teclado global no Wayland. "
                "Use uma sessão X11/Xorg ou consulte o README."
            )
        elif session_type:
            log(f"Sessão Linux detectada: {session_type}.")

    log(f"Sistema: {system}.")
    try:
        log(f"pynput: {importlib.metadata.version('pynput')}.")
    except Exception:
        pass


def main():
    if not acquire_single_instance_lock():
        log("Já existe uma instância do TextExpander em execução. Encerrando esta cópia.")
        return 0

    if not CONFIG_PATH.exists():
        print(f"Arquivo não encontrado: {CONFIG_PATH}", file=sys.stderr)
        return 1

    load_config(force=True)
    environment_check()

    prefix = command_prefix()
    log(f"Executando. Digite um comando iniciado por '{prefix}' e finalize com ESPAÇO.")
    log(f"Exemplos: {prefix}tarde<espaço> | {prefix}cliente empresa teste<espaço>")
    log("Pressione Ctrl+C neste terminal para encerrar.")

    try:
        with keyboard.Listener(on_press=on_press) as listener:
            log("Listener global de teclado iniciado.")
            listener.join()
    except KeyboardInterrupt:
        log("Encerrado.")
    except Exception as exc:
        log(f"Falha ao iniciar listener global: {exc}")
        if platform.system() == "Linux":
            log("No Linux, confirme se a sessão é X11/Xorg e se DISPLAY está disponível.")
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
