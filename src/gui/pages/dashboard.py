
from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QVBoxLayout,
    QGridLayout,
)


class DashboardPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        title = QLabel("Security Dashboard")
        title.setObjectName("pageTitle")

        description = QLabel(
            "Zentrale Übersicht Ihrer Infrastruktur "
            "und Sicherheitslage."
        )
        description.setObjectName("pageDescription")

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addSpacing(10)

        metrics = QGridLayout()
        metrics.setSpacing(16)

        metrics.addWidget(
            self.create_metric_card("Security Index", "--"),
            0, 0
        )

        metrics.addWidget(
            self.create_metric_card("Erkannte Geräte", "--"),
            0, 1
        )

        metrics.addWidget(
            self.create_metric_card("Kritische Risiken", "--"),
            1, 0
        )

        metrics.addWidget(
            self.create_metric_card("Offene Maßnahmen", "--"),
            1, 1
        )

        layout.addLayout(metrics)

        information = QLabel(
            "Willkommen bei InfraLens.\n\n"
            "Es wurde noch keine Infrastruktur-Analyse geladen.\n"
            "Die Analysefunktionen werden schrittweise integriert."
        )

        information.setObjectName("pageDescription")
        information.setWordWrap(True)

        layout.addSpacing(20)
        layout.addWidget(information)
        layout.addStretch()

    def create_metric_card(self, title, value):

        card = QFrame()
        card.setObjectName("metricCard")
        card.setMinimumHeight(140)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)

        title_label = QLabel(title)
        title_label.setObjectName("metricTitle")

        value_label = QLabel(value)
        value_label.setObjectName("metricValue")

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addStretch()

        return card
