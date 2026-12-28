
from copy import deepcopy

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
    QMessageBox,
)

from PySide6.QtCore import Qt
from reportlab.platypus.doctemplate import LayoutError

from config.config import load_config
from infrastructure.scan_context import create_scan_context

from gui.pages.dashboard import DashboardPage
from gui.pages.customers import CustomerPage
from gui.pages.scanner import ScannerPage
from gui.pages.assets import AssetPage
from gui.pages.reports import ReportPage
from gui.pages.security import SecurityPage
from gui.pages.compliance import CompliancePage
from gui.inventory_options import InventoryOptions
from gui.inventory_preview import InventoryPreview
from engines.customer_engine import verify_customer
from reporting.assignment import ReportAssignment
from reporting.inventory_pdf import render_inventory_pdf

from gui.workers.analysis_worker import AnalysisWorker


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            "InfraLens - Infrastructure & Security Intelligence"
        )

        self.resize(1440, 900)
        self.setMinimumSize(1000, 650)

        # ==========================================
        # APPLICATION CONTEXT
        # ==========================================

        self.config = load_config()

        self.active_customer = None
        self.import_digest = None
        self.current_scan_path = None
        self.current_analysis = None
        self.analysis_customer = None
        self.analysis_worker = None

        # ==========================================
        # NAVIGATION
        # ==========================================

        self.pages = QStackedWidget()

        self.navigation = QButtonGroup(self)
        self.navigation.setExclusive(True)

        # ==========================================
        # GUI MODULES
        # ==========================================

        self.dashboard_page = DashboardPage()
        self.customer_page = CustomerPage()
        self.security_page = SecurityPage()
        self.compliance_page = CompliancePage(self.config.get("enable_nis2"))
        self.report_page = ReportPage(self)
        self.scanner_page = ScannerPage()
        self.asset_page = AssetPage()
        self.inventory_dialog = None
        self.asset_page.preview_button.clicked.connect(self.show_inventory)

        # Signale verbinden

        self.customer_page.customer_selected.connect(
            self.set_active_customer
        )

        self.scanner_page.import_selected.connect(self.clear_analysis)
        self.scanner_page.scoped_import.connect(self.handle_scan_completed)
        self.scanner_page.scan_completed.connect(
            self.handle_scan_completed
        )

        self.scanner_page.process.stateChanged.connect(
            self.update_busy_state
        )

        self.setup_ui()

        self.statusBar().showMessage(
            "InfraLens | Kein Auftraggeber ausgewählt"
        )

    # ==========================================
    # MAIN WINDOW
    # ==========================================

    def setup_ui(self):

        central_widget = QWidget()

        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = self.create_sidebar()

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages, 1)

    # ==========================================
    # SIDEBAR
    # ==========================================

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
            ("Dashboard", self.dashboard_page),
            ("Kunden", self.customer_page),
            ("Netzwerkscan", self.scanner_page),
            ("Asset Inventory", self.asset_page),
            (
                "Security",
                self.security_page
            ),
            (
                "Compliance",
                self.compliance_page
            ),
            (
                "Berichte",
                self.report_page
            ),
            (
                "Historie",
                self.create_placeholder("Historie")
            ),
            (
                "Einstellungen",
                self.create_placeholder("Einstellungen")
            ),
        ]

        for index, (name, page) in enumerate(sections):

            self.pages.addWidget(page)

            button = QPushButton(name)

            button.setObjectName("navButton")
            button.setCheckable(True)

            self.navigation.addButton(
                button,
                index
            )

            button.clicked.connect(
                lambda checked=False, i=index:
                self.pages.setCurrentIndex(i)
            )

            layout.addWidget(button)

            if index == 0:
                button.setChecked(True)

        layout.addStretch()

        self.customer_label = QLabel(
            "Kein aktiver Auftraggeber"
        )

        self.customer_label.setObjectName("subtitle")
        self.customer_label.setWordWrap(True)
        self.customer_label.setTextFormat(
            Qt.TextFormat.PlainText
        )

        layout.addWidget(self.customer_label)

        version = QLabel("v1.0.0-dev.1")
        version.setObjectName("subtitle")

        layout.addWidget(version)

        return sidebar

    # ==========================================
    # APPLICATION STATE
    # ==========================================

    def is_analysis_running(self):

        return self.analysis_worker is not None

    def is_busy(self):

        return (
            self.scanner_page.is_running()
            or self.is_analysis_running()
        )

    def update_busy_state(self, *_):

        busy = self.is_busy()

        self.asset_page.preview_button.setEnabled(not busy)
        if busy:
            self.close_inventory_dialog()
        self.customer_page.setEnabled(not busy)

        customer_button = self.navigation.button(1)

        if customer_button:
            customer_button.setEnabled(not busy)

        analysis_running = self.is_analysis_running()

        self.scanner_page.start_button.setEnabled(
            not busy
        )

        self.scanner_page.import_button.setEnabled(
            not busy
        )

        self.scanner_page.cancel_button.setEnabled(
            self.scanner_page.is_running()
            and not analysis_running
            and not self.scanner_page.cancelled
        )

    # ==========================================
    # CUSTOMER CONTEXT
    # ==========================================

    def set_active_customer(self, customer):

        if self.is_busy():

            QMessageBox.warning(
                self,
                "Vorgang läuft",
                "Während eines Scans oder einer Analyse "
                "kann der Auftraggeber nicht gewechselt werden."
            )

            return

        previous = self.active_customer or {}
        current = customer or {}
        self.active_customer = deepcopy(customer)

        if any(previous.get(key) != current.get(key) for key in ("id", "company", "project")):
            self.clear_analysis()

        self.scanner_page.set_customer(
            self.active_customer
        )

        self.dashboard_page.set_customer(
            self.active_customer
        )

        company = (
            customer.get("company", "Unbekannt")
            if customer
            else "Nicht ausgewählt"
        )

        self.customer_label.setText(
            f"Aktiver Auftraggeber:\n{company}"
        )

        self.statusBar().showMessage(
            f"InfraLens | Aktiver Auftraggeber: {company}"
        )

    # ==========================================
    # ANALYSIS CONTEXT
    # ==========================================

    def close_inventory_dialog(self):
        if self.inventory_dialog is not None:
            self.inventory_dialog.reject()

    def show_inventory(self):
        page = self.asset_page
        analysis = self.current_analysis
        if self.is_busy() or self.inventory_dialog is not None:
            return
        if not analysis or not page.assets or not self.current_scan_path:
            QMessageBox.information(self, "Inventarliste", "Keine aktuelle Inventarliste verfügbar.")
            return

        source = self.current_scan_path
        customer = deepcopy(self.analysis_customer)
        search = page.search.text()
        visible = page.visible_assets

        def validate_context():
            if (self.is_busy() or self.current_analysis is not analysis
                    or page.assets is not analysis.get("asset_inventory")
                    or self.current_scan_path != source or self.analysis_customer != customer
                    or self.active_customer != customer or page.search.text() != search
                    or page.visible_assets is not visible):
                raise ValueError
            if customer is not None:
                verify_customer(customer)

        try:
            validate_context()
            options = InventoryOptions(self, customer, source, len(page.assets),
                                       len(visible), bool(search.strip()))
            self.inventory_dialog = options
            if not options.exec() or not options.confirm.isChecked():
                return
            validate_context()
            filtered = options.filtered.isChecked()
            if not filtered and not options.all_rows.isChecked():
                return
            selected = visible if filtered else page.assets
            if not selected:
                QMessageBox.information(self, "Inventarliste", "Keine Filtertreffer.")
                return
            assignment = (ReportAssignment(customer["id"], options.reference.text().strip())
                          if customer is not None else None)
            snapshot = deepcopy(selected)
            pdf = render_inventory_pdf(
                snapshot, assignment=assignment, confirmed=assignment is not None,
                without_customer=customer is None, filtered=filtered,
                include_services=options.services.isChecked(),
            )
            validate_context()
            def validate_output():
                validate_context()
                if self.inventory_dialog is not preview or selected != snapshot:
                    raise ValueError

            preview = InventoryPreview(pdf, self, validate=validate_output)
            options.deleteLater()
            self.inventory_dialog = preview
            self.inventory_dialog.exec()
        except LayoutError:
            QMessageBox.warning(self, "Keine Vorschau", "Die Auswahl passt nicht ins Seitenlayout.")
        except (ValueError, OSError):
            QMessageBox.warning(self, "Keine Vorschau",
                                "Analyse, Kundenzuordnung oder Auftrag prüfen und neu auswählen.")
        finally:
            if self.inventory_dialog is not None:
                self.inventory_dialog.deleteLater()
            self.inventory_dialog = None

    def clear_analysis(self):
        self.close_inventory_dialog()

        self.import_digest = None
        self.current_scan_path = None
        self.current_analysis = None
        self.analysis_customer = None

        self.report_page.status.clear()
        self.dashboard_page.clear_analysis()
        self.asset_page.set_analysis(None)
        self.security_page.set_analysis(None)
        self.compliance_page.set_analysis(None, self.config.get("enable_nis2"))

    # ==========================================
    # SCAN MANAGEMENT
    # ==========================================

    def handle_scan_completed(self, file_path, snapshot=None, choice=None, digest=None):

        if self.is_analysis_running():
            return

        self.clear_analysis()

        self.current_scan_path = str(file_path)
        self.import_digest = digest

        self.analysis_customer = deepcopy(
            self.active_customer
        )

        self.start_analysis(snapshot, choice)

    # ==========================================
    # ANALYSIS MANAGEMENT
    # ==========================================

    def start_analysis(self, snapshot=None, choice=None):

        if not self.current_scan_path:
            return

        if self.is_analysis_running():
            return

        try:

            scan_context = create_scan_context()
            scan_context.update(choice or {})

            self.analysis_worker = AnalysisWorker(
                input_path=self.current_scan_path,
                scan_context=scan_context,
                snapshot=snapshot,
                enable_nis2=self.config.get(
                    "enable_nis2", True
                ),
                parent=self
            )

            self.analysis_worker.analysis_completed.connect(
                self.handle_analysis_completed
            )

            self.analysis_worker.analysis_failed.connect(
                self.handle_analysis_failed
            )

            self.analysis_worker.finished.connect(
                self.handle_analysis_finished
            )

            self.update_busy_state()

            self.statusBar().showMessage(
                "InfraLens | Infrastruktur wird analysiert ..."
            )

            self.scanner_page.write_log(
                "[INFO] Analysis Engine gestartet."
            )

            self.analysis_worker.start()

        except Exception as error:

            self.analysis_worker = None

            self.update_busy_state()

            self.handle_analysis_failed(str(error))

    def handle_analysis_completed(self, analysis):
        self.close_inventory_dialog()

        self.current_analysis = analysis
        offline = self.import_digest is not None and self.analysis_customer == self.active_customer
        self.security_page.set_analysis(analysis, self.current_scan_path if offline else None)
        self.compliance_page.set_analysis(
            analysis if offline and self.current_scan_path else None, self.config.get("enable_nis2")
        )

        self.dashboard_page.set_customer(
            self.analysis_customer
        )

        self.dashboard_page.set_analysis(
            analysis
        )

        self.asset_page.set_analysis(
            analysis
        )

        assets = analysis.get(
            "asset_inventory", []
        )

        intelligence = analysis.get(
            "management_intelligence", {}
        )

        scope = analysis.get("scan_context", {})
        if scope.get("exclude_from_inventory"):
            self.scanner_page.write_log(f"Prüfgerät {scope['scanner_ip']} ausgeschlossen.")
        score = intelligence.get("score") if assets else None

        self.scanner_page.write_log(
            "[OK] Infrastruktur-Analyse abgeschlossen."
        )

        self.scanner_page.write_log(
            f"[INFO] Erfasste Hostblöcke: {len(assets)}"
        )

        self.scanner_page.write_log(
            f"[INFO] Security Index: {score if score is not None else 'Nicht bewertbar'} "
            f"– {intelligence['summary']}"
        )

        self.statusBar().showMessage(
            "InfraLens | Analyse abgeschlossen"
        )

        # Dashboard automatisch öffnen

        self.pages.setCurrentIndex(0)

        dashboard_button = self.navigation.button(0)

        if dashboard_button:
            dashboard_button.setChecked(True)

    def handle_analysis_failed(self, error):

        self.clear_analysis()
        self.scanner_page.status.setText("Analyse fehlgeschlagen")
        self.scanner_page.progress.setValue(0)

        self.scanner_page.write_log(
            f"[FEHLER] Analyse fehlgeschlagen: {error}"
        )

        self.statusBar().showMessage(
            "InfraLens | Analyse fehlgeschlagen"
        )

        QMessageBox.critical(
            self,
            "Analyse fehlgeschlagen",
            error
        )

    def handle_analysis_finished(self):

        worker = self.analysis_worker

        self.analysis_worker = None

        if worker:
            worker.deleteLater()

        self.update_busy_state()

    # ==========================================
    # PLACEHOLDER PAGES
    # ==========================================

    def create_placeholder(self, title):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(
            32, 32, 32, 32
        )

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

    # ==========================================
    # APPLICATION SHUTDOWN
    # ==========================================

    def closeEvent(self, event):
        if self.report_page.exporting:
            event.ignore()
            return

        if self.is_busy():

            QMessageBox.warning(
                self,
                "Vorgang läuft",
                "Bitte warten Sie, bis der laufende "
                "Scan oder die Analyse abgeschlossen ist."
            )

            event.ignore()

            return

        self.close_inventory_dialog()
        super().closeEvent(event)
