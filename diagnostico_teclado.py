#!/usr/bin/env python3
from pynput import keyboard
import platform
import sys

print("== Text Expander - diagnóstico de teclado ==")
print(f"Python: {sys.version}")
print(f"Sistema: {platform.platform()}")
print()
print("Pressione algumas teclas.")
print("Cada tecla recebida deve aparecer abaixo.")
print("Pressione ESC para encerrar.")
print()

count = 0

def on_press(key):
    global count
    count += 1
    try:
        char = key.char
        print(f"[{count}] char={char!r} key={key!r}", flush=True)
    except AttributeError:
        print(f"[{count}] special={key!r}", flush=True)

    if key == keyboard.Key.esc:
        print("ESC recebido. Diagnóstico concluído.", flush=True)
        return False

try:
    with keyboard.Listener(on_press=on_press) as listener:
        print("Listener iniciado com sucesso.", flush=True)
        listener.join()
except Exception as exc:
    print()
    print("ERRO ao iniciar/usar o listener:")
    print(repr(exc))
    raise
