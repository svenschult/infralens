
from PySide6.QtCore import Qt, Signal

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QMessageBox,
)

from engines.customer_engine import (
    SavedButLocked,
    get_customers,
    verify_customer,
    register_customer,
    get_customer,
    edit_customer,
    save_customer_note,
)


class CustomerDialog(QDialog):

    def __init__(self, customer=None, parent=None):

        super().__init__(parent)

        self.customer = customer or {}

        self.setWindowTitle(
            "Auftraggeber bearbeiten"
            if customer
            else "Neuen Auftraggeber anlegen"
        )

        self.setMinimumWidth(500)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.fields = {}

        field_definitions = [
            ("company", "Firma / Auftraggeber *"),
            ("contact", "Ansprechpartner"),
            ("location", "Standort"),
            ("email", "E-Mail"),
            ("phone", "Telefon"),
            ("project", "Projektbezeichnung"),
        ]

        for key, label in field_definitions:

            field = QLineEdit()

            field.setText(
                self.customer.get(key, "")
            )

            self.fields[key] = field

            form.addRow(label, field)

        self.first_note = QTextEdit()
        self.first_note.setMaximumHeight(120)

        if not customer:

            form.addRow(
                "Erstnotiz",
                self.first_note
            )

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.button(
            QDialogButtonBox.StandardButton.Save
        ).setText("Speichern")

        buttons.button(
            QDialogButtonBox.StandardButton.Cancel
        ).setText("Abbrechen")

        buttons.accepted.connect(self.validate)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def validate(self):

        if not self.fields["company"].text().strip():

            QMessageBox.warning(
                self,
                "Fehlende Angaben",
                "Bitte geben Sie einen Firmennamen ein."
            )

            return

        self.accept()

    def get_data(self):

        data = {
            key: field.text().strip()
            for key, field in self.fields.items()
        }

        if not self.customer:

            data["first_note"] = (
                self.first_note.toPlainText().strip()
            )

        return data


class CustomerPage(QWidget):

    customer_selected = Signal(object)

    def __init__(self):

        super().__init__()

        self.customers = []
        self.active_customer_id = None

        self.setup_ui()
        self.refresh_customers()

    def setup_ui(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(16)

        title = QLabel("Kundenverwaltung")
        title.setObjectName("pageTitle")

        description = QLabel(
            "Auftraggeber, Projekte und Kundennotizen verwalten."
        )

        description.setObjectName("pageDescription")

        layout.addWidget(title)
        layout.addWidget(description)

        toolbar = QHBoxLayout()

        self.search = QLineEdit()

        self.search.setPlaceholderText(
            "Kunden suchen ..."
        )

        self.search.textChanged.connect(
            self.filter_customers
        )

        new_button = QPushButton(
            "+ Neuer Auftraggeber"
        )

        new_button.clicked.connect(
            self.create_customer
        )

        refresh_button = QPushButton(
            "Aktualisieren"
        )

        refresh_button.clicked.connect(
            self.refresh_customers
        )

        toolbar.addWidget(self.search, 1)
        toolbar.addWidget(refresh_button)
        toolbar.addWidget(new_button)

        layout.addLayout(toolbar)

        self.table = QTableWidget()

        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "Firma",
            "Ansprechpartner",
            "Standort",
            "Projekt",
            "Erstellt am",
        ])

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setAlternatingRowColors(True)

        self.table.verticalHeader().setVisible(False)

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.cellDoubleClicked.connect(
            self.select_customer
        )

        self.table.itemSelectionChanged.connect(
            self.show_customer_notes
        )

        layout.addWidget(self.table, 1)

        self.customer_count = QLabel()
        self.customer_count.setObjectName("subtitle")

        layout.addWidget(self.customer_count)

        actions = QHBoxLayout()

        select_button = QPushButton(
            "Kunde auswählen"
        )

        select_button.clicked.connect(
            self.select_customer
        )

        edit_button = QPushButton(
            "Kunde bearbeiten"
        )

        edit_button.clicked.connect(
            self.edit_customer
        )

        note_button = QPushButton(
            "+ Notiz hinzufügen"
        )

        note_button.clicked.connect(
            self.add_note
        )

        actions.addWidget(select_button)
        actions.addWidget(edit_button)
        actions.addWidget(note_button)
        actions.addStretch()

        layout.addLayout(actions)

        notes_title = QLabel("Kundennotizen")

        notes_title.setObjectName("metricTitle")

        layout.addWidget(notes_title)

        self.notes = QTextEdit()
        self.notes.setReadOnly(True)
        self.notes.setMaximumHeight(180)

        self.notes.setPlaceholderText(
            "Wählen Sie einen Auftraggeber aus."
        )

        layout.addWidget(self.notes)

    def show_saved_warning(self, warning):
        QMessageBox.warning(self, "Änderung gespeichert", str(warning))
        self.refresh_customers()
        if self.active_customer_id is not None:
            self.active_customer_id = None
            self.customer_selected.emit(None)

    def refresh_customers(self):

        try:

            self.customers = get_customers()

            self.filter_customers()

        except Exception as error:
            self.customers = []
            self.filter_customers()
            self.customer_count.setText("Kundendaten nicht verfügbar")
            if self.active_customer_id is not None:
                self.active_customer_id = None
                self.customer_selected.emit(None)
            QMessageBox.critical(
                self,
                "Fehler beim Laden",
                str(error)
            )

    def filter_customers(self, *_):

        search = self.search.text().lower().strip()

        filtered = []

        for customer in self.customers:

            searchable = " ".join(
                str(customer.get(key, ""))
                for key in [
                    "company",
                    "contact",
                    "location",
                    "project",
                    "email",
                ]
            ).lower()

            if search in searchable:

                filtered.append(customer)

        self.populate_table(filtered)

    def populate_table(self, customers):

        self.table.clearSelection()
        self.notes.clear()

        self.table.setRowCount(len(customers))

        for row, customer in enumerate(customers):

            values = [
                customer.get("company", ""),
                customer.get("contact", ""),
                customer.get("location", ""),
                customer.get("project", ""),
                customer.get("created_at", ""),
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))

                item.setData(
                    Qt.ItemDataRole.UserRole,
                    customer["id"]
                )

                self.table.setItem(
                    row,
                    column,
                    item
                )

        self.customer_count.setText(
            f"{len(customers)} von "
            f"{len(self.customers)} Auftraggebern"
        )

    def get_selected_customer(self):

        selected = self.table.selectedItems()

        if not selected:

            return None

        customer_id = selected[0].data(
            Qt.ItemDataRole.UserRole
        )

        for customer in self.customers:
            if customer.get("id") == customer_id:
                try:
                    verify_customer(customer, self.customers)
                except ValueError:
                    return None
                return customer
        return None

    def require_customer(self):

        customer = self.get_selected_customer()

        if not customer:

            QMessageBox.warning(
                self,
                "Kein Auftraggeber ausgewählt",
                "Bitte wählen Sie zuerst einen Auftraggeber aus."
            )

        return customer

    def create_customer(self):

        dialog = CustomerDialog(parent=self)

        if dialog.exec() == QDialog.DialogCode.Accepted:

            try:

                register_customer(
                    **dialog.get_data()
                )

                self.refresh_customers()

            except SavedButLocked as warning:
                self.show_saved_warning(warning)
            except Exception as error:

                QMessageBox.critical(
                    self,
                    "Fehler beim Speichern",
                    str(error)
                )

    def edit_customer(self):

        customer = self.require_customer()

        if not customer:

            return

        dialog = CustomerDialog(
            customer=customer,
            parent=self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            try:

                updated = edit_customer(
                    customer["id"],
                    original=customer,
                    **dialog.get_data()
                )

                self.refresh_customers()

                if self.active_customer_id == updated["id"]:

                    self.customer_selected.emit(updated)

            except SavedButLocked as warning:
                self.show_saved_warning(warning)
            except Exception as error:

                QMessageBox.critical(
                    self,
                    "Fehler beim Bearbeiten",
                    str(error)
                )

    def select_customer(self, *_):

        customer = self.require_customer()

        if not customer:

            return

        self.active_customer_id = customer["id"]

        self.customer_selected.emit(customer)

    def show_customer_notes(self):

        customer = self.get_selected_customer()

        self.notes.clear()

        if not customer:

            return

        notes = customer.get("notes", [])

        if not notes:

            self.notes.setPlainText(
                "Keine Kundennotizen vorhanden."
            )

            return

        entries = []

        for note in reversed(notes):

            entries.append(
                f"{note.get('created_at', '')} | "
                f"{note.get('type', 'Notiz')}\n"
                f"{note.get('text', '')}"
            )

        self.notes.setPlainText(
            "\n\n".join(entries)
        )

    def add_note(self):

        customer = self.require_customer()

        if not customer:

            return

        dialog = QDialog(self)

        dialog.setWindowTitle(
            "Kundennotiz hinzufügen"
        )

        dialog.setMinimumWidth(450)

        layout = QVBoxLayout(dialog)

        note_type = QLineEdit("Allgemeine Notiz")

        note_text = QTextEdit()

        layout.addWidget(QLabel("Notiztyp"))
        layout.addWidget(note_type)

        layout.addWidget(QLabel("Notiz"))
        layout.addWidget(note_text)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

        if dialog.exec() == QDialog.DialogCode.Accepted:

            try:

                updated = save_customer_note(
                    customer["id"],
                    note_type.text().strip() or "Notiz",
                    note_text.toPlainText(),
                    original=customer,
                )

                self.refresh_customers()

                if self.active_customer_id == updated["id"]:

                    self.customer_selected.emit(updated)

            except SavedButLocked as warning:
                self.show_saved_warning(warning)
            except Exception as error:

                QMessageBox.critical(
                    self,
                    "Fehler beim Speichern",
                    str(error)
                )
