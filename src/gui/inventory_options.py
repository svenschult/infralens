"""Bewusste Auswahl für die lokale Inventarvorschau."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QLabel, QLineEdit, QRadioButton, QVBoxLayout,
)

from reporting.assignment import ReportAssignment


class InventoryOptions(QDialog):
    def __init__(self, parent, customer, source, total, visible, has_filter):
        super().__init__(parent)
        self.setWindowTitle("Inventarliste vorbereiten")
        self.setMinimumWidth(460)
        layout = QVBoxLayout(self)
        self.all_rows = QRadioButton(f"Alle Hostblöcke ({total})")
        self.filtered = QRadioButton(f"Nur Filtertreffer ({visible})")
        self.filtered.setEnabled(has_filter)
        self.services = QCheckBox("Port und Dienst aufnehmen")
        for widget in (self.all_rows, self.filtered, self.services):
            layout.addWidget(widget)

        details = QLabel()
        details.setTextFormat(Qt.TextFormat.PlainText)
        details.setWordWrap(True)
        details.setText(f"Analysequelle: {source}")
        layout.addWidget(details)
        self.reference = QLineEdit(self)
        self.reference.setVisible(customer is not None)
        if customer is not None:
            details.setText(
                details.text() + f"\nFirma: {customer['company']}"
                f"\nProjekt: {customer.get('project') or 'Keine Angabe'}"
                f"\nKunden-ID: {customer['id']}"
            )
            layout.addWidget(QLabel("Auftragsreferenz (1–32 Zeichen, A–Z, a–z, 0–9 und Bindestrich)"))
            self.reference.setPlaceholderText("Mit Buchstabe oder Ziffer beginnen, z. B. REF-7")
            layout.addWidget(self.reference)
            message = "Ich bestätige Kunden-ID und Auftrag für diese Auswahl."
        else:
            message = "Ich bestätige die Ausgabe „Ohne Auftraggeber“."
        self.confirm = QCheckBox(message)
        layout.addWidget(self.confirm)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Abbrechen")
        self.show_pdf = buttons.addButton("Vorschau öffnen", QDialogButtonBox.ButtonRole.AcceptRole)
        self.show_pdf.setEnabled(False)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        def update():
            ready = self.all_rows.isChecked() or self.filtered.isChecked()
            if customer is not None:
                try:
                    ReportAssignment(customer["id"], self.reference.text().strip())
                except ValueError:
                    ready = False
            self.confirm.setChecked(False)
            self.confirm.setEnabled(ready)

        self.confirm.toggled.connect(self.show_pdf.setEnabled)
        for widget in (self.all_rows, self.filtered, self.services):
            widget.toggled.connect(update)
        self.reference.textChanged.connect(update)
        update()
