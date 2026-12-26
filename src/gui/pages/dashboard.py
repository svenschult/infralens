
from collections import Counter

from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QProgressBar,
    QScrollArea,
)


class DashboardPage(QWidget):

    def __init__(self):

        super().__init__()

        self.metrics = {}
        self.risk_bars = {}
        self.risk_labels = {}

        self.setup_ui()

    def setup_ui(self):

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        title = QLabel("Security Dashboard")
        title.setObjectName("pageTitle")

        description = QLabel(
            "Zentrale Übersicht Ihrer Infrastruktur "
            "und Sicherheitslage."
        )

        description.setObjectName("pageDescription")

        self.customer_label = QLabel(
            "Aktiver Auftraggeber: Nicht ausgewählt"
        )

        self.customer_label.setObjectName("metricTitle")

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addWidget(self.customer_label)

        # ==========================================
        # SECURITY METRICS
        # ==========================================

        metrics = QGridLayout()
        metrics.setSpacing(16)

        definitions = [
            ("score", "Security Index"),
            ("assets", "Erkannte Kunden-Assets"),
            ("critical", "Kritische Geräte"),
            ("actions", "Offene Maßnahmen"),
        ]

        for index, (key, name) in enumerate(definitions):

            metrics.addWidget(
                self.create_metric_card(key, name),
                index // 2,
                index % 2
            )

        layout.addLayout(metrics)

        # ==========================================
        # RISK DISTRIBUTION
        # ==========================================

        risk_card = QFrame()
        risk_card.setObjectName("metricCard")

        risk_layout = QVBoxLayout(risk_card)
        risk_layout.setContentsMargins(20, 20, 20, 20)
        risk_layout.setSpacing(14)

        risk_title = QLabel("Risikoverteilung")
        risk_title.setObjectName("metricTitle")

        risk_layout.addWidget(risk_title)

        risk_definitions = [
            ("Critical", "Kritisch", "#ef4444"),
            ("High", "Hoch", "#f97316"),
            ("Medium", "Mittel", "#eab308"),
            ("Low", "Niedrig", "#22c55e"),
        ]

        for key, name, color in risk_definitions:

            row = QHBoxLayout()

            label = QLabel(name)
            label.setFixedWidth(90)

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(0)
            bar.setTextVisible(False)

            bar.setStyleSheet(
                f"QProgressBar::chunk {{"
                f"background-color: {color};"
                f"border-radius: 5px;"
                f"}}"
            )

            count = QLabel("--")
            count.setFixedWidth(40)
            count.setStyleSheet(f"color: {color};")

            self.risk_bars[key] = bar
            self.risk_labels[key] = count

            row.addWidget(label)
            row.addWidget(bar, 1)
            row.addWidget(count)

            risk_layout.addLayout(row)

        layout.addWidget(risk_card)

        # ==========================================
        # MANAGEMENT SUMMARY
        # ==========================================

        summary_card = QFrame()
        summary_card.setObjectName("metricCard")

        summary_layout = QVBoxLayout(summary_card)
        summary_layout.setContentsMargins(20, 20, 20, 20)

        summary_title = QLabel(
            "Management-Zusammenfassung"
        )

        summary_title.setObjectName("metricTitle")

        self.summary = QLabel(
            "Es wurde noch keine Infrastruktur-Analyse geladen."
        )

        self.summary.setWordWrap(True)
        self.summary.setObjectName("pageDescription")

        self.summary.setTextFormat(
            self.summary.textFormat().PlainText
        )

        summary_layout.addWidget(summary_title)
        summary_layout.addWidget(self.summary)

        layout.addWidget(summary_card)

        # ==========================================
        # EXECUTIVE ACTION CENTER
        # ==========================================

        action_card = QFrame()
        action_card.setObjectName("metricCard")

        action_layout = QVBoxLayout(action_card)
        action_layout.setContentsMargins(20, 20, 20, 20)

        action_title = QLabel(
            "Executive Action Center"
        )

        action_title.setObjectName("metricTitle")

        self.executive_summary = QLabel(
            "Noch keine Maßnahmen vorhanden."
        )

        self.executive_summary.setWordWrap(True)

        self.executive_summary.setTextFormat(
            self.executive_summary.textFormat().PlainText
        )

        action_layout.addWidget(action_title)
        action_layout.addWidget(self.executive_summary)

        layout.addWidget(action_card)

        disclaimer = QLabel(
            "Hinweis: Der InfraLens Security Index basiert "
            "auf einer heuristischen Bewertung der "
            "verfügbaren Scan-Daten."
        )

        disclaimer.setObjectName("subtitle")
        disclaimer.setWordWrap(True)

        layout.addWidget(disclaimer)
        layout.addStretch()

        scroll.setWidget(content)
        root_layout.addWidget(scroll)

    def create_metric_card(self, key, title):

        card = QFrame()
        card.setObjectName("metricCard")
        card.setMinimumHeight(140)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)

        title_label = QLabel(title)
        title_label.setObjectName("metricTitle")

        value_label = QLabel("--")
        value_label.setObjectName("metricValue")

        self.metrics[key] = value_label

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addStretch()

        return card

    def set_customer(self, customer):

        company = (
            customer.get("company", "Unbekannt")
            if customer
            else "Nicht ausgewählt"
        )

        self.customer_label.setText(
            f"Aktiver Auftraggeber: {company}"
        )

    def clear_analysis(self):

        for metric in self.metrics.values():

            metric.setText("--")
            metric.setStyleSheet("")

        for key in self.risk_bars:

            self.risk_bars[key].setValue(0)
            self.risk_labels[key].setText("--")

        self.summary.setText(
            "Es wurde noch keine Infrastruktur-Analyse geladen."
        )

        self.executive_summary.setText(
            "Noch keine Maßnahmen vorhanden."
        )

    def set_analysis(self, analysis):

        if not analysis:

            self.clear_analysis()
            return

        assets = analysis.get("asset_inventory", [])
        actions = analysis.get("action_plan", [])

        intelligence = analysis.get(
            "management_intelligence", {}
        )

        executive_actions = analysis.get(
            "executive_actions", []
        )

        risks = Counter(
            asset.get("risk", "Unbekannt")
            for asset in assets
        )

        score = intelligence.get("score")

        if score is not None and assets:

            self.metrics["score"].setText(
                f"{score}/100"
            )

            if score >= 80:
                color = "#22c55e"

            elif score >= 60:
                color = "#eab308"

            elif score >= 40:
                color = "#f97316"

            else:
                color = "#ef4444"

            self.metrics["score"].setStyleSheet(
                f"color: {color};"
            )

        else:

            self.metrics["score"].setText(
                "Nicht bewertbar"
            )

            self.metrics["score"].setStyleSheet("")

        self.metrics["assets"].setText(
            str(len(assets))
        )

        self.metrics["critical"].setText(
            str(risks.get("Critical", 0))
        )

        open_actions = sum(
            action.get("status", "Offen") == "Offen"
            for action in actions
        )

        self.metrics["actions"].setText(
            str(open_actions)
        )

        self.metrics["critical"].setStyleSheet(
            "color: #ef4444;"
            if risks.get("Critical", 0)
            else "color: #22c55e;"
        )

        for risk, bar in self.risk_bars.items():

            count = risks.get(risk, 0)

            percentage = (
                round(count / len(assets) * 100)
                if assets
                else 0
            )

            bar.setValue(percentage)

            self.risk_labels[risk].setText(
                str(count)
            )

        if assets:

            self.summary.setText(
                intelligence.get(
                    "summary",
                    "Keine Zusammenfassung verfügbar."
                )
            )

        else:

            self.summary.setText(
                "Keine bewertbaren Kunden-Assets vorhanden. "
                "Eine Sicherheitsbewertung ist nicht möglich."
            )

        priority_names = {
            "Critical": "Kritisch",
            "High": "Hoch",
            "Medium": "Mittel",
            "Low": "Niedrig",
        }

        entries = []

        for index, action in enumerate(
            executive_actions,
            start=1
        ):

            priority = priority_names.get(
                action.get("priority"),
                "Unbekannt"
            )

            entries.append(
                f"{index}. [{priority}] "
                f"{action.get('title', '')}\n"
                f"    Gerät: {action.get('device', '')} "
                f"({action.get('host_id', action.get('ip', ''))})"
            )

        self.executive_summary.setText(
            "\n\n".join(entries)
            if entries
            else "Keine priorisierten Maßnahmen vorhanden."
        )
