
import os

from pathlib import Path
from parsing.import_limits import ImportProblem

from automation.nmap_runner import (
    run_nmap_scan,
    find_nmap_executable,
    validate_scan_target,
    build_nmap_command
)


# ==========================================
# APPLICATION INTERFACE
# ==========================================

def get_scan_information():

    # Beim Öffnen der GUI keine Netzwerkverbindung aufbauen.
    return {"nmap_path": find_nmap_executable()}


def validate_target(target):

    return validate_scan_target(target)


def prepare_scan(
    target,
    output_path,
    profile="standard"
):

    return build_nmap_command(
        target=target,
        output_path=output_path,
        profile=profile
    )


def import_scan_file(file_path):

    path = Path(file_path).resolve()

    if not path.is_file():

        raise FileNotFoundError(
            "Die Scan-Datei wurde nicht gefunden."
        )

    if path.suffix.lower() not in {".txt", ".nmap"}:

        raise ValueError(
            "Bitte eine Nmap-Textdatei auswählen."
        )

    if path.stat().st_size == 0:

        raise ValueError(
            "Die Scan-Datei ist leer."
        )

    return str(path)


# ==========================================
# CLI INTERFACE
# ==========================================

def select_scan_source(scan_dir, input_file) -> tuple[str, bool] | None:
    """Liefert Dateipfad und Kennzeichen für einen lokalen Scan."""

    print("\n[+] Scan-Auswahl")

    print("1 - Vorhandene scan.txt verwenden")
    print("2 - Netzwerk scannen")
    print("3 - Beenden")

    scan_choice = input(
        "\n[?] Auswahl: "
    )

    if scan_choice == "1":

        input_path = os.path.join(
            scan_dir,
            input_file
        )

        try:

            return import_scan_file(input_path), False

        except FileNotFoundError:
            raise ImportProblem("Importdatei nicht gefunden.") from None
        except OSError:
            raise ImportProblem("Importdatei nicht lesbar.") from None
        except ValueError as error:
            raise ImportProblem(str(error)) from None

    if scan_choice == "2":

        scan_output_path = os.path.join(
            scan_dir,
            input_file
        )

        success = run_nmap_scan(
            scan_output_path
        )

        if not success:

            print(
                "[!] Scan konnte nicht durchgeführt werden."
            )

            return None

        return scan_output_path, True

    if scan_choice == "3":

        print("[+] Programm beendet.")

        return None

    print("[!] Ungültige Eingabe.")

    return None
