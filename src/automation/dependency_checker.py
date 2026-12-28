import os
import shutil
import platform
import sys
from contextlib import contextmanager
from importlib.util import find_spec


def check_nmap():
    if shutil.which("nmap") is not None:
        return True

    system = platform.system()

    possible_paths = []

    if system == "Windows":
        possible_paths = [
            r"C:\Program Files (x86)\Nmap\nmap.exe",
            r"C:\Program Files\Nmap\nmap.exe"
        ]

    elif system == "Linux":
        possible_paths = [
            "/usr/bin/nmap",
            "/usr/local/bin/nmap"
        ]

    elif system == "Darwin":
        possible_paths = [
            "/opt/homebrew/bin/nmap",
            "/usr/local/bin/nmap"
        ]

    for path in possible_paths:
        if os.path.exists(path):
            return True

    return False


def check_ollama():
    if shutil.which("ollama") is not None:
        return True

    system = platform.system()

    possible_paths = []

    if system == "Windows":
        possible_paths = [
            r"C:\Program Files\Ollama\ollama.exe"
        ]

    elif system == "Linux":
        possible_paths = [
            "/usr/bin/ollama",
            "/usr/local/bin/ollama"
        ]

    elif system == "Darwin":
        possible_paths = [
            "/opt/homebrew/bin/ollama",
            "/usr/local/bin/ollama"
        ]

    for path in possible_paths:
        if os.path.exists(path):
            return True

    return False


def check_python_package(package_name):
    try:
        return find_spec(package_name) is not None
    except (ImportError, ValueError, OSError):
        return False


@contextmanager
def startup_imports(*packages):
    """Nur die für diesen Einstieg benötigten Pakete vorab suchen."""
    missing = [name for name in packages if not check_python_package(name)]
    hint = "Bitte die Python-Umgebung und requirements.txt prüfen."
    if missing:
        print("Start abgebrochen. Nicht gefunden:", ", ".join(missing), hint, file=sys.stderr)
        raise SystemExit(3)
    try:
        yield
    except (ImportError, OSError):
        print("Start abgebrochen. Eine Programmkomponente konnte nicht geladen werden.",
              hint, file=sys.stderr)
        raise SystemExit(3) from None


def run_dependency_check():
    dependencies = {
        "Nmap": check_nmap(),
        "Ollama": check_ollama(),
        "Requests": check_python_package("requests"),
        "Matplotlib": check_python_package("matplotlib"),
        "ReportLab": check_python_package("reportlab"),
    }
    if not dependencies["Nmap"]:
        print("[i] Nmap nicht gefunden. Der Dateiimport bleibt verfügbar.")
    if not dependencies["Ollama"]:
        print("[i] Ollama lokal nicht gefunden. Die regelbasierte Analyse bleibt verfügbar.")
    if not dependencies["Requests"]:
        print("[i] Ohne requests sind keine Modellerklärungen verfügbar.")
    return dependencies
