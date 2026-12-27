
from PySide6.QtGui import QColor

from PySide6.QtWidgets import (
    QWidget,
    QPushButton,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QLineEdit,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QTextEdit,
)


class AssetPage(QWidget):

    def __init__(self):

        super().__init__()

        self.assets = []
        self.visible_assets = []

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(16)

        title = QLabel("Asset Inventory")
        title.setObjectName("pageTitle")

        description = QLabel(
            "Hostblöcke mit Dienstbeobachtungen und unbestätigten Hinweisen."
        )

        description.setObjectName("pageDescription")

        layout.addWidget(title)
        layout.addWidget(description)

        self.search = QLineEdit()

        self.search.setPlaceholderText(
            "IP-Adresse, Hostname, Betriebssystem oder Risiko suchen ..."
        )

        self.search.textChanged.connect(
            self.filter_assets
        )

        controls = QHBoxLayout()
        controls.addWidget(self.search, 1)
        self.preview_button = QPushButton("Inventarliste – Vorschau")
        controls.addWidget(self.preview_button)
        layout.addLayout(controls)

        self.table = QTableWidget()

        self.table.setColumnCount(6)

        self.table.setHorizontalHeaderLabels([
            "IP-Adresse",
            "Hostname",
            "Betriebssystem",
            "Vermutete Rollen",
            "Dienste",
            "Einstufung",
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

        self.table.itemSelectionChanged.connect(
            self.show_details
        )

        layout.addWidget(self.table, 1)

        self.asset_count = QLabel(
            "Noch keine Hostblöcke geladen"
        )

        self.asset_count.setObjectName("subtitle")

        layout.addWidget(self.asset_count)

        detail_title = QLabel("Details zum Hostblock")
        detail_title.setObjectName("metricTitle")

        layout.addWidget(detail_title)

        self.details = QTextEdit()
        self.details.setReadOnly(True)

        self.details.setPlaceholderText(
            "Wählen Sie einen Hostblock aus der Liste aus."
        )

        layout.addWidget(self.details, 1)

    def set_analysis(self, analysis):

        self.assets = (
            analysis.get("asset_inventory", [])
            if analysis
            else []
        )

        self.filter_assets()

    def filter_assets(self, *_):

        search = self.search.text().lower().strip()

        self.visible_assets = [
            asset
            for asset in self.assets
            if search in str(asset).lower()
        ]

        self.populate_table()

    def populate_table(self):

        self.table.blockSignals(True)

        self.table.clearSelection()
        self.table.clearContents()

        self.details.clear()

        self.table.setRowCount(
            len(self.visible_assets)
        )

        risk_colors = {
            "Critical": "#ef4444",
            "High": "#f97316",
            "Medium": "#eab308",
            "Low": "#22c55e",
        }

        risk_names = {
            "Critical": "Kritisch",
            "High": "Hoch",
            "Medium": "Mittel",
            "Low": "Niedrig",
            "Nicht bewertet": "Nicht bewertet",
        }

        for row, asset in enumerate(self.visible_assets):

            risk = asset.get("risk", "Unbekannt")

            values = [
                asset.get("host_id", asset.get("ip", "Unbekannt")),
                asset.get("hostname", "Unbekannt"),
                asset.get("os", "Unbekannt"),
                ", ".join(asset.get("roles", [])),
                str(len(asset.get("services", []))),
                risk_names.get(risk, risk),
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))

                if column == 5:

                    item.setForeground(
                        QColor(
                            risk_colors.get(
                                risk,
                                "#94a3b8"
                            )
                        )
                    )

                self.table.setItem(
                    row,
                    column,
                    item
                )

        self.table.blockSignals(False)

        self.asset_count.setText(
            f"{len(self.visible_assets)} von "
            f"{len(self.assets)} Hostblöcken"
        )

    def show_details(self):

        selected = self.table.selectedItems()

        if not selected:

            self.details.clear()
            return

        row = selected[0].row()

        if not 0 <= row < len(self.visible_assets):
            return

        asset = self.visible_assets[row]

        lines = [
            f"Hostname: {asset.get('hostname', 'Unbekannt')}",
            f"IP-Adresse: {asset.get('host_id', asset.get('ip', 'Unbekannt'))}",
            f"MAC-Adresse: {asset.get('mac', 'Unbekannt')}",
            f"OS-Hinweis: {asset.get('os', 'Unbekannt')}",
            "",
            "Beobachtungen aus der Nmap-Datei",
            "================",
        ]

        for service in asset.get("services", []):

            lines.append(
                f"{service.get('port', '')} | "
                f"{service.get('service', '')} | "
                f"{service.get('version', '')}"
            )

            lines.append(service.get("evidence_limit", "Dienstangabe ungeprüft."))

        lines.extend([
            "",
            "Hypothesen und Nachweisgrenzen",
            "===============",
        ])

        for reason in asset.get("risk_reasons", []):

            lines.append(f"- {reason}")

        lines.extend([
            "",
            "EMPFEHLUNGEN",
            "============",
        ])

        for recommendation in asset.get(
            "recommendations", []
        ):

            lines.append(f"- {recommendation}")

        self.details.setPlainText(
            "\n".join(lines)
        )
