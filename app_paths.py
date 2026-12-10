"""Caminhos independentes da pasta de onde o jogo foi iniciado."""

import sys
from pathlib import Path


def resource_path(name):
    """Recurso distribuído com o jogo, relativo à raiz mesmo após empacotamento."""
    # No PyInstaller, __file__ aponta para dentro do pacote extraído.
    return Path(__file__).resolve().parent / name


def config_path(name):
    """Configuração externa fica junto ao EXE ou ao aplicativo .app do Mac."""
    if getattr(sys, "frozen", False):
        executable = Path(sys.executable).resolve()
        if sys.platform == "darwin":
            for parent in executable.parents:
                if parent.suffix == ".app":
                    return parent.parent / name
        return executable.parent / name
    return resource_path(name)
