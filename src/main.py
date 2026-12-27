import sys
from contextlib import nullcontext

from automation.dependency_checker import startup_imports


with startup_imports("reportlab", "matplotlib") if __name__ == "__main__" else nullcontext():
    from parsing.import_limits import ImportProblem, decode_import, read_import
    from config.config import ConfigError, load_config
    from security.analyzer import EVIDENCE_NOTE

    from infrastructure.scan_context import create_scan_context, import_scope

    from engines.runtime_engine import initialize_runtime
    from engines.customer_engine import (
        CustomerDataError, SavedButLocked, confirm_assignment, select_customer, verify_customer,
    )
    from engines.scan_engine import select_scan_source
    from engines.report_engine import (
        select_report_types,
        prepare_report_paths,
        generate_reports
    )
    from engines.analysis_engine import run_analysis


def main(*, choose_scope=False):
    # Konfiguration laden
    try:
        config = load_config()
    except ConfigError as error:
        print(f"Start abgebrochen. {error}", file=sys.stderr)
        return 2

    scan_dir = config["scan_directory"]
    input_file = config["scan_file"]
    report_dir = config["report_directory"]
    history_folder = config["history_directory"]

    enable_ai = config.get("enable_ai") is True
    enable_nis2 = config.get("enable_nis2", True)

    # Laufzeitumgebung vorbereiten
    initialize_runtime(enable_ai)

    print("\n[+] InfraLens startet...")

    # Auftraggeber auswählen
    try:
        customer = select_customer()
    except SavedButLocked as warning:
        print(f"[!] {warning} Kein Export.")
        return 1
    except CustomerDataError as error:
        print(f"[!] {error} Vorgang abgebrochen.")
        return 1
    except (ValueError, OSError, EOFError):
        print("[!] Keine eindeutige Kundenauswahl. Vorgang abgebrochen.")
        return 1

    # Scan-Quelle auswählen
    try:
        source = select_scan_source(scan_dir, input_file)
    except ImportProblem as error:
        print(f"[!] {error} Kein Export.")
        return 1

    if source is None:
        return

    input_path, local_scan = source
    snapshot = None
    if customer is not None and not local_scan:
        try:
            snapshot = read_import(input_path)
            if not snapshot:
                raise ValueError
        except ImportProblem as error:
            print(f"[!] {error} Kein Export.")
            return 1
        except (OSError, ValueError):
            print("[!] Importdatei leer oder nicht lesbar. Kein Export.")
            return 1

    scan_context = create_scan_context(local_scan=local_scan)

    # Report-Typen auswählen
    report_selection = select_report_types(enable_nis2)

    if report_selection is None:
        return

    try:
        assignment = confirm_assignment(customer, input_path) if customer is not None else None
    except (ValueError, EOFError):
        print("[!] Auftrag fehlt, ist ungültig oder wurde nicht bestätigt. Kein Export.")
        return 1
    scan_context["assignment"] = assignment

    snapshot_text = None
    if snapshot is not None:
        try:
            if read_import(input_path) != snapshot:
                print("[!] Importdatei geändert. Bitte erneut auswählen und bestätigen.")
                return 1
            snapshot_text = decode_import(snapshot)
            del snapshot
        except ImportProblem as error:
            print(f"[!] {error} Kein Export.")
            return 1
        except OSError:
            print("[!] Importdatei nicht als UTF-8 lesbar. Kein Export.")
            return 1

    print(f"\n[+] Analysiere: {input_file}")

    # Analyse durchführen
    try:
        if choose_scope and not local_scan:
            if snapshot_text is None:
                snapshot_text = decode_import(read_import(input_path))
            try:
                address = input("IP des eigenen Prüfgeräts (leer = alle behalten): ")
                scan_context.update(import_scope(
                    snapshot_text, address,
                    lambda question: input(question + " [ja/Nein] ").strip().lower() == "ja",
                ))
            except EOFError:
                pass
            if not scan_context["exclude_from_inventory"]:
                print("Keine eindeutige Bestätigung. Alle Hostblöcke bleiben enthalten.")
        analysis = run_analysis(
            input_path=input_path,
            scan_context=scan_context,
            enable_nis2=enable_nis2,
            snapshot=snapshot_text,
        )
    except ImportProblem as error:
        print(f"[!] {error} Kein Export.")
        return 1
    except OSError:
        print("[!] Datei nicht lesbar. Kein Export.")
        return 1

    if analysis is None:
        print("[!] Keine verwertbaren Daten gefunden.")
        return 1

    intelligence = analysis["management_intelligence"]
    score = intelligence["score"]
    index_label = f"{score}/100 ({intelligence['level']})" if score is not None else intelligence["level"]
    print(EVIDENCE_NOTE)
    print(intelligence["summary"])
    print(f"\n[+] InfraLens Security Index: {index_label}")

    if assignment is not None:
        try:
            verify_customer(customer)
        except (ValueError, OSError):
            print("[!] Kundenzuordnung nicht mehr eindeutig. Kein Export.")
            return 1

    try:
        report_paths = prepare_report_paths(report_dir, history_folder, assignment=assignment)
        generate_reports(report_selection, report_paths, analysis, scan_context, enable_ai=enable_ai)
    except FileExistsError:
        print("[!] Export fehlgeschlagen. Ein Ziel ist bereits belegt.")
        return 1
    except KeyboardInterrupt:
        print("[!] Export abgebrochen.")
        return 130
    except Exception:
        print("[!] Export fehlgeschlagen. Ausgabeordner, Speicherplatz und Dateisystem prüfen.")
        return 1

    print("\n[+] InfraLens Vorgang abgeschlossen.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--pruefgeraet", action="store_true",
                        help="Beim Dateiimport das eigene Prüfgerät manuell bestätigen")
    raise SystemExit(main(choose_scope=parser.parse_args().pruefgeraet))
