"""Schreibgeschützte Diensthinweise aus dem aktuellen Dateiimport."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QHeaderView, QLabel, QPlainTextEdit, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from security.analyzer import EVIDENCE_NOTE


class SecurityPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Prüfhinweise zu offenen Diensten"))
        note = QLabel(EVIDENCE_NOTE + " Die Hinweise belegen keine Konformität.")
        note.setWordWrap(True)
        layout.addWidget(note)
        self.source = QLabel()
        self.source.setTextFormat(Qt.PlainText)
        self.source.setWordWrap(True)
        layout.addWidget(self.source)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Hostblock", "Port", "Dienst", "Risikohypothese", "Priorität"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.currentCellChanged.connect(self.show_details)
        layout.addWidget(self.table, 2)

        self.details = QPlainTextEdit()
        self.details.setReadOnly(True)
        layout.addWidget(self.details, 1)
        self.set_analysis(None)

    def set_analysis(self, analysis, source=None):
        self.table.setRowCount(0)
        self.details.clear()
        self.source.setText("Keine aktuelle Dateianalyse. Bitte eine Datei importieren.")
        if not analysis or not source:
            return

        context = analysis["scan_context"]
        self.source.setText("Dateiimport: " + Path(source).name + "\n" + " ".join(
            filter(None, (context.get("note"), context.get("import_limit")))
        ))
        rows = analysis["analyzed_findings"]
        if not rows:
            self.details.setPlainText(
                "Keine auswertbaren offenen Dienste im Prüfumfang. Die Sicherheit bleibt ungeklärt."
            )
            return

        self.table.setRowCount(len(rows))
        for row, finding in enumerate(rows):
            for column, key in enumerate(("host_id", "port", "service", "risk", "priority")):
                self.table.setItem(row, column, QTableWidgetItem(finding[key]))
            self.table.item(row, 0).setData(Qt.UserRole, (
                f"Beobachtung: {finding['host_id']} · {finding['port']} offen · {finding['service']}\n"
                f"Banner / Version laut Import: {finding['version']}\n"
                f"Nachweisgrenze: {finding['evidence_limit']}\n"
                f"Empfehlung: {finding['recommendation']}"
            ))
        self.table.setCurrentCell(0, 0)

    def show_details(self, row, *_):
        item = self.table.item(row, 0) if row >= 0 else None
        self.details.setPlainText(item.data(Qt.UserRole) if item else "")
