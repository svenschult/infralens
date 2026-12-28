"""Manueller Export einer bereits ausgewerteten Offline-Datei."""

import ctypes
import os
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog, QInputDialog, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget,
)

from engines.customer_engine import verify_customer
from parsing.import_limits import read_import
from reporting.assignment import ReportAssignment


NORMAL = "Sicherheitsbericht (Markdown und PDF)"
NIS2 = "NIS2-Orientierung (PDF)"
BOTH = "Sicherheitsbericht und NIS2-Orientierung"


def local_folder(folder):
    if (os.name != "nt" or not folder.is_absolute() or len(folder.drive) != 2
            or ".." in folder.parts or os.path.isreserved(folder)
            or ctypes.windll.kernel32.GetDriveTypeW(folder.anchor) not in (2, 3)):
        raise ValueError
    for path in (*reversed(folder.parents), folder):
        if path.is_symlink() or path.is_junction() or not path.is_dir():
            raise ValueError


def confirm(parent, text):
    box = QMessageBox(parent)
    box.setWindowTitle("Berichtsexport bestätigen")
    box.setTextFormat(Qt.PlainText)
    box.setText(text)
    box.setStandardButtons(QMessageBox.Yes | QMessageBox.Cancel)
    box.setDefaultButton(QMessageBox.Cancel)
    return box.exec() == QMessageBox.Yes


class ReportPage(QWidget):
    def __init__(self, window):
        super().__init__()
        self.host = window
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Berichte aus einem Dateiimport"))
        hint = QLabel(
            "Zuerst den Auftraggeber auswählen und die Datei importieren. "
            "Der Export umfasst die gesamte Analyse unabhängig vom Inventarfilter. "
            "Technische Hinweise belegen weder Schwachstellen noch NIS2-Konformität."
        )
        hint.setWordWrap(True)
        layout.addWidget(hint)
        self.button = QPushButton("Berichte lokal exportieren …")
        self.button.clicked.connect(self.export)
        layout.addWidget(self.button)
        self.exporting = False
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        layout.addStretch()

    def export(self):
        if self.exporting:
            return
        self.exporting = True
        self.button.setEnabled(False)
        self.status.setText("Auswahl und Zuordnung prüfen …")
        try:
            self._export()
        finally:
            self.exporting = False
            self.button.setEnabled(True)

    def _failure(self, reason):
        self.status.setText("Export fehlgeschlagen. Vor einem neuen Versuch Ziel prüfen "
                            "und Berichte erneut auswählen.")
        QMessageBox.warning(self, "Berichte", reason)

    def _export(self):
        window = self.host
        analysis = window.current_analysis
        source = window.current_scan_path
        customer = deepcopy(window.analysis_customer)
        digest = window.import_digest
        if not (analysis and source and customer and digest) or window.is_busy():
            self.status.setText("Export nicht gestartet. Kunde und abgeschlossener Dateiimport erforderlich.")
            QMessageBox.information(self, "Berichte", "Kunden auswählen und Datei importieren.")
            return

        def nis2_enabled():
            return (window.config.get("enable_nis2") is True
                    and analysis.get("nis2_mapping") is not None)

        def validate():
            if (window.is_busy() or window.current_analysis is not analysis
                    or window.current_scan_path != source or window.import_digest != digest
                    or window.active_customer != customer or window.analysis_customer != customer
                    or analysis["scan_context"].get("assignment") is not None):
                raise ValueError
            verify_customer(customer)

        try:
            validate()
            options = [NORMAL, NIS2, BOTH] if nis2_enabled() else [NORMAL]
            kind, ok = QInputDialog.getItem(self, "Berichte", "Ausgabe", options, 0, False)
            if not ok or kind not in options:
                self.status.setText("Export abgebrochen.")
                return
            reference, ok = QInputDialog.getText(
                self, "Auftrag", "Auftragsreferenz (1–32 Zeichen, A–Z, a–z, 0–9, Bindestrich)"
            )
            if not ok:
                self.status.setText("Export abgebrochen.")
                return
            assignment = ReportAssignment(customer["id"], reference.strip())
            target = QFileDialog.getExistingDirectory(
                self, "Lokalen Zielordner wählen", "", QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
            )
            if not target:
                self.status.setText("Export abgebrochen.")
                return
            folder = Path(target)
            local_folder(folder)
            validate()
            if not confirm(self, (
                f"{kind}\nFirma: {customer['company']}\nKunden-ID: {assignment.customer_id}\n"
                f"Projekt: {customer.get('project') or 'ohne Projekt'}\nAuftrag: {assignment.reference}\n"
                f"Quelle: {source}\n{analysis['scan_context']['note']}\n"
                f"Ziel: neuer Laufordner in {folder}\n\n"
                "Zuordnung und Ziel geprüft? Jetzt ohne Modellerklärungen exportieren?"
            )):
                self.status.setText("Export abgebrochen.")
                return

            from engines.report_engine import generate_reports, prepare_report_paths

            selection = {"create_normal_report": kind != NIS2, "create_nis2_report": kind != NORMAL}
            context = dict(analysis["scan_context"], assignment=assignment)
            validate()
            local_folder(folder)
            paths = prepare_report_paths(folder, ".", assignment=assignment)
            path = Path(source)
            local_folder(path.parent)
            if (path.is_symlink() or not path.is_file()
                    or sha256(read_import(path)).digest() != digest):
                raise ValueError
            local_folder(folder)
            validate()
            if selection["create_nis2_report"] and not nis2_enabled():
                raise ValueError
            self.status.setText("Berichte werden erstellt. Bitte warten …")
            self.status.repaint()
            generate_reports(selection, paths, dict(analysis, scan_context=context), context,
                             enable_ai=False, print_paths=False)
        except ImportError:
            self._failure("Exportkomponenten fehlen. Bitte requirements.txt prüfen.")
        except ValueError:
            self._failure("Quelle, Auftrag oder lokales Windows-Ziel ungültig oder geändert.")
        except Exception:
            self._failure("Speicherung nicht bestätigt. Ziel und freien Speicher prüfen.")
        else:
            self.status.setText("Berichte gespeichert.")
            QMessageBox.information(self, "Berichte", "Berichte gespeichert im Lauf " + paths["run_id"])
