"""Caminhos independentes da pasta de onde o jogo foi iniciado."""
import sys
from pathlib import Path


def resource_path(name):
    # No PyInstaller, __file__ aponta para dentro do pacote extraído.
    return Path(__file__).resolve().parent / name


def config_path(name):
    # Configuração editável fica ao lado do .exe, fora do pacote.
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / name
    return resource_path(name)
