import os
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from reporting.assignment import ReportAssignment, report_label, run_name

from reporting.markdown_report import create_markdown_report
from reporting.security_pdf_report import create_security_pdf_report

from compliance.nis2_pdf_report import create_nis2_pdf_report


def select_report_types(enable_nis2=True):
    # Report-Auswahl
    print("\n[+] Report-Auswahl")
    print("1 - Normalen Security Report erstellen")

    if enable_nis2:
        print("2 - NIS2 Report erstellen")
        print("3 - Beide Reports erstellen")
    else:
        print("2 - NIS2 Report ist deaktiviert")
        print("3 - Nicht verfügbar")

    print("4 - Beenden")

    choice = input("\n[?] Auswahl: ")

    create_normal_report = False
    create_nis2_report = False

    if choice == "1":
        create_normal_report = True

    elif choice == "2" and enable_nis2:
        create_nis2_report = True

    elif choice == "3" and enable_nis2:
        create_normal_report = True
        create_nis2_report = True

    elif choice == "4":
        print("[+] Programm beendet.")
        return None

    else:
        print("[!] Ungültige Eingabe oder Funktion deaktiviert.")
        return None

    return {
        "create_normal_report": create_normal_report,
        "create_nis2_report": create_nis2_report
    }


def prepare_report_paths(report_dir, history_folder, *, assignment: ReportAssignment | None = None):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    run_id = uuid4().hex
    history = Path(report_dir, history_folder).absolute()
    history.mkdir(parents=True, exist_ok=True)
    run = history / run_name(timestamp, run_id, assignment)
    return {
        "assignment": assignment,
        "timestamp": timestamp,
        "run_id": run_id,
        "history_dir": str(history),
        "run_dir": str(run),
        "markdown_output_path": str(run / "report.md"),
        "security_pdf_path": str(run / "security_report.pdf"),
        "nis2_pdf_path": str(run / "nis2_report.pdf"),
    }


def _render_reports(report_selection, report_paths, analysis, scan_context, *, enable_ai: bool = False) -> None:
    # Reports erzeugen
    scan_context = {**analysis.get("scan_context", scan_context), "report_label": report_paths["label"]}
    if report_selection["create_normal_report"]:
        create_markdown_report(
            analysis["analyzed_findings"],
            report_paths["markdown_output_path"],
            analysis["target_info"],
            analysis["attack_paths"],
            analysis["network_analysis"],
            analysis["host_inventory"],
            analysis["topology_notes"],
            analysis["assets"],
            analysis["asset_inventory"],
            analysis["action_plan"],
            scan_context,
            analysis["management_intelligence"],
            enable_ai=enable_ai is True
        )

        create_security_pdf_report(
            report_paths["security_pdf_path"],
            analysis["target_info"],
            analysis["asset_inventory"],
            analysis["action_plan"],
            scan_context,
            analysis["management_intelligence"],
            analysis["executive_actions"]
        )

    if report_selection["create_nis2_report"]:
        create_nis2_pdf_report(
            analysis["nis2_mapping"],
            analysis["nis2_statistics"],
            analysis["target_info"],
            report_paths["nis2_pdf_path"],
            report_label=report_paths["label"],
            import_limit=scan_context.get("import_limit"),
        )


def generate_reports(report_selection, report_paths, analysis, scan_context, *,
                     enable_ai: bool = False, print_paths: bool = True) -> None:
    """Erst nach erfolgreicher Erstellung alle gewählten Berichte veröffentlichen."""
    keys = []
    if report_selection["create_normal_report"]:
        keys.extend(("markdown_output_path", "security_pdf_path"))
    if report_selection["create_nis2_report"]:
        keys.append("nis2_pdf_path")
    if not keys:
        raise ValueError("Keine Berichtsart ausgewählt.")

    # Windows verweigert das Umbenennen auch bei einem bereits vorhandenen leeren Ziel.
    if os.name != "nt":
        raise OSError("Die sichere Veröffentlichung ist nur für Windows freigegeben.")

    assignment = report_paths["assignment"]
    if (assignment != scan_context.get("assignment")
            or assignment != analysis["scan_context"].get("assignment")):
        raise ValueError("Zuordnung von Analyse und Export stimmt nicht überein.")
    expected_name = run_name(report_paths["timestamp"], report_paths["run_id"], assignment)
    history = Path(report_paths["history_dir"])
    run = Path(report_paths["run_dir"])
    targets = {key: Path(report_paths[key]) for key in keys}
    if run.parent != history or run.name != expected_name or any(
        target.parent != run for target in targets.values()
    ):
        raise ValueError("Ungültige Laufpfade.")

    with TemporaryDirectory(dir=history, prefix=".infralens-") as folder:
        work = Path(folder)
        staged = {key: str(work / target.name) for key, target in targets.items()}
        label = report_label(assignment, report_paths["run_id"])
        _render_reports(report_selection, {**staged, "label": label}, analysis, scan_context, enable_ai=enable_ai)

        expected = {Path(path) for path in staged.values()}
        if len(expected) != len(keys) or set(work.iterdir()) != expected:
            raise OSError("Fehlende oder unerwartete Dateien im Export.")
        if any(path.is_symlink() or not path.is_file() or not path.stat().st_size for path in expected):
            raise OSError("Ungültige oder leere Berichtsausgabe.")

        # Beide Ordner liegen im selben Verzeichnis. Kein Kopieren oder Ersetzen.
        os.rename(work, run)

    if print_paths:
        print(f"[+] Export {report_paths['run_id']} vollständig erstellt.")
        for target in targets.values():
            print(f"[+] {target}")
