"""NIS2-Orientierung aus den unveränderten Zuordnungen des Dateiimports."""

from PySide6.QtWidgets import (
    QAbstractItemView, QHeaderView, QLabel, QPlainTextEdit, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)


class CompliancePage(QWidget):
    def __init__(self, enabled):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("NIS2-Orientierung · Verteilung der Zuordnungen"))
        note = QLabel(
            "Ein Hinweis kann mehreren Kategorien zugeordnet sein. Die Anteile beziehen "
            "sich auf alle Zuordnungen und zeigen keinen Erfüllungsgrad. "
            "Diese technische Einschätzung ist keine Rechtsberatung und keine vollständige "
            "Compliance-Prüfung."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Kategorie", "Zuordnungen", "Anteil an allen Zuordnungen"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.currentCellChanged.connect(self.show_category)
        layout.addWidget(self.table)
        self.details = QPlainTextEdit()
        self.details.setReadOnly(True)
        layout.addWidget(self.details)
        self.set_analysis(None, enabled)

    def set_analysis(self, analysis, enabled):
        self.table.setRowCount(0)
        self.groups = []
        if enabled is not True:
            self.details.setPlainText("Die NIS2-Ansicht ist deaktiviert.")
            return
        mapping = (analysis or {}).get("nis2_mapping")
        stats = (analysis or {}).get("nis2_statistics")
        if (not isinstance(mapping, dict) or not isinstance(stats, dict)
                or mapping.keys() != stats.keys()
                or any(not isinstance(items, list) or not all(isinstance(item, str) for item in items)
                       for items in mapping.values())
                or any(not isinstance(values, dict) or type(values.get("count")) is not int
                       or type(values.get("percentage")) not in (int, float)
                       for values in stats.values())):
            self.details.setPlainText("Keine aktuelle Dateianalyse mit vollständigen Zuordnungsdaten.")
            return
        if not any(mapping.values()):
            self.details.setPlainText("Keine Zuordnungen im Prüfumfang. Daraus folgt keine Konformität.")
            return

        self.groups = list(mapping.values())
        self.table.setRowCount(len(mapping))
        for row, name in enumerate(mapping):
            values = stats[name]
            for col, text in enumerate((name, str(values["count"]), f"{values['percentage']} %")):
                self.table.setItem(row, col, QTableWidgetItem(text))
        self.table.setCurrentCell(next(i for i, items in enumerate(self.groups) if items), 0)

    def show_category(self, row, *_):
        items = self.groups[row] if 0 <= row < len(self.groups) else []
        self.details.setPlainText("\n\n".join(items) or "Keine Zuordnungen in dieser Kategorie.")
