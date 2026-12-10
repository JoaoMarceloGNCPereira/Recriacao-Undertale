"""Gera e testa um ZIP para o sistema atual, sem incluir a chave pessoal da IA."""

import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_NAME = "AncientTales"


def platform_label():
    """Distingue Windows e as duas arquiteturas de Mac no nome do download."""
    if sys.platform == "win32":
        if platform.machine().lower() not in ("amd64", "x86_64"):
            raise RuntimeError("O pacote Windows de entrega usa Python de 64 bits x64.")
        return "Windows"
    if sys.platform == "darwin":
        return "macOS-AppleSilicon" if platform.machine() == "arm64" else "macOS-Intel"
    raise RuntimeError("Este script prepara somente as entregas Windows e macOS.")


def verify_package(executable, work_folder):
    """Executa o diagnóstico offline sem usar o Python instalado na máquina."""
    report = work_folder / "self_test.json"
    report.unlink(missing_ok=True)
    environment = os.environ.copy()
    environment.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    # O teste parte de outra pasta para detectar caminhos relativos incorretos.
    process = subprocess.run(
        [str(executable), "--self-test", "--report", str(report)],
        cwd=work_folder,
        env=environment,
        check=False,
        timeout=120,
    )
    if not report.exists():
        raise RuntimeError(
            f"Aplicativo encerrou sem relatório (código {process.returncode})."
        )
    result = json.loads(report.read_text(encoding="utf-8"))
    if process.returncode != 0 or not result.get("passed"):
        raise RuntimeError(f"Falha na verificação do pacote: {result}")
    print(f"Pacote verificado: {result}", flush=True)


def main():
    """Empacota recursos, acrescenta instruções e compacta apenas a entrega."""
    label = platform_label()
    work_folder = ROOT / "build" / label
    work_folder.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    environment["PYINSTALLER_CONFIG_DIR"] = str(ROOT / "build/pyinstaller-cache")
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--onedir",
        "--windowed",
        "--name",
        APP_NAME,
        "--distpath",
        str(work_folder / "output"),
        "--workpath",
        str(work_folder / "pyinstaller"),
        "--specpath",
        str(work_folder),
        "--collect-all",
        "google.genai",
        "--exclude-module",
        "google.genai.tests",
    ]
    for resource in ("assets", "soundtrack", "determination.ttf"):
        destination = "." if resource.endswith(".ttf") else resource
        command.extend(["--add-data", f"{ROOT / resource}:{destination}"])
    command.append(str(ROOT / "Main.py"))
    subprocess.run(command, cwd=ROOT, env=environment, check=True)

    package_folder = work_folder / "package" / APP_NAME
    package_folder.mkdir(parents=True, exist_ok=True)
    if sys.platform == "darwin":
        app_folder = package_folder / f"{APP_NAME}.app"
        shutil.copytree(
            work_folder / "output" / f"{APP_NAME}.app",
            app_folder,
            dirs_exist_ok=True,
            symlinks=True,
        )
        executable = app_folder / "Contents/MacOS" / APP_NAME
    else:
        shutil.copytree(
            work_folder / "output" / APP_NAME,
            package_folder,
            dirs_exist_ok=True,
        )
        executable = package_folder / f"{APP_NAME}.exe"

    shutil.copy2(ROOT / ".env.example", package_folder / ".env.example")
    shutil.copy2(
        ROOT / "docs/download_instructions.txt", package_folder / "LEIA-ME.txt"
    )
    # Nunca compactar uma configuração que alguém tenha colocado em um build antigo.
    if any(path.name == ".env" for path in package_folder.rglob("*")):
        raise RuntimeError("Existe um .env no pacote. Remova-o antes de distribuir.")
    verify_package(executable, work_folder)

    output_folder = ROOT / "dist"
    output_folder.mkdir(exist_ok=True)
    archive = output_folder / f"{APP_NAME}-{label}.zip"
    if sys.platform == "darwin":
        # ditto preserva permissões e links internos do aplicativo do macOS.
        subprocess.run(
            [
                "ditto",
                "-c",
                "-k",
                "--sequesterRsrc",
                "--keepParent",
                str(package_folder),
                str(archive),
            ],
            check=True,
        )
    else:
        shutil.make_archive(
            str(archive.with_suffix("")),
            "zip",
            root_dir=package_folder.parent,
            base_dir=APP_NAME,
        )
    print(f"Download pronto: {archive}", flush=True)
    print(f"Aplicativo local: {executable}", flush=True)


if __name__ == "__main__":
    main()
