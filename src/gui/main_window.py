
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QButtonGroup,
)

from gui.pages.dashboard import DashboardPage


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "InfraLens - Infrastructure & Security Intelligence"
        )

        self.resize(1440, 900)
        self.setMinimumSize(1000, 650)

        self.pages = QStackedWidget()
        self.navigation = QButtonGroup(self)
        self.navigation.setExclusive(True)

        self.setup_ui()

        self.statusBar().showMessage(
            "InfraLens | Lokale Desktop-Anwendung"
        )

    def setup_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = self.create_sidebar()

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages, 1)

    def create_sidebar(self):

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 24, 16, 20)
        layout.setSpacing(6)

        brand = QLabel("InfraLens")
        brand.setObjectName("brand")

        subtitle = QLabel("Security Intelligence")
        subtitle.setObjectName("subtitle")

        layout.addWidget(brand)
        layout.addWidget(subtitle)
        layout.addSpacing(25)

        sections = [
            ("Dashboard", DashboardPage()),
            ("Kunden", self.create_placeholder("Kundenverwaltung")),
            ("Netzwerkscan", self.create_placeholder("Netzwerkscan")),
            ("Asset Inventory", self.create_placeholder("Asset Inventory")),
            ("Security", self.create_placeholder("Security Assessment")),
            ("Compliance", self.create_placeholder("Compliance")),
            ("Berichte", self.create_placeholder("Berichte")),
            ("Historie", self.create_placeholder("Historie")),
            ("Einstellungen", self.create_placeholder("Einstellungen")),
        ]

        for index, (name, page) in enumerate(sections):

            self.pages.addWidget(page)

            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)

            self.navigation.addButton(button, index)

            button.clicked.connect(
                lambda checked=False, i=index:
                self.pages.setCurrentIndex(i)
            )

            layout.addWidget(button)

            if index == 0:
                button.setChecked(True)

        layout.addStretch()

        version = QLabel("v1.0.0-dev")
        version.setObjectName("subtitle")

        layout.addWidget(version)

        return sidebar

    def create_placeholder(self, title):

        page = QWidget()

        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 32, 32, 32)

        heading = QLabel(title)
        heading.setObjectName("pageTitle")

        description = QLabel(
            "Dieses Modul befindet sich in Entwicklung."
        )
        description.setObjectName("pageDescription")

        layout.addWidget(heading)
        layout.addWidget(description)
        layout.addStretch()

        return page
