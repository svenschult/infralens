
from pathlib import Path
from hashlib import sha256

from infrastructure.scan_context import import_scope
from parsing.import_limits import ImportProblem, decode_import, read_import
from datetime import datetime
from uuid import uuid4

from PySide6.QtCore import QProcess, Signal

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QProgressBar,
    QPlainTextEdit,
    QFileDialog,
    QInputDialog,
    QMessageBox,
    QCheckBox,
    QFrame,
)

from engines.scan_engine import (
    get_scan_information,
    validate_target,
    prepare_scan,
    import_scan_file,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class ScannerPage(QWidget):

    scan_completed = Signal(str)
    import_selected = Signal()
    scoped_import = Signal(str, object, object, object)

    def __init__(self):

        super().__init__()

        self.active_customer = None
        self.output_path = None
        self.cancelled = False

        self.environment = get_scan_information()

        self.process = QProcess(self)

        self.process.setProcessChannelMode(
            QProcess.ProcessChannelMode.MergedChannels
        )

        self.process.readyReadStandardOutput.connect(
            self.read_output
        )

        self.process.finished.connect(
            self.scan_finished
        )

        self.process.errorOccurred.connect(
            self.process_error
        )

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(16)

        title = QLabel("Netzwerkscan")
        title.setObjectName("pageTitle")

        description = QLabel(
            "Autorisierte Netzwerke erfassen und analysieren."
        )

        description.setObjectName("pageDescription")

        layout.addWidget(title)
        layout.addWidget(description)

        self.customer_label = QLabel(
            "Aktiver Auftraggeber: Nicht ausgewählt"
        )

        self.customer_label.setObjectName("metricTitle")

        layout.addWidget(self.customer_label)

        configuration = QFrame()

        configuration.setObjectName("metricCard")

        form = QFormLayout(configuration)

        form.setContentsMargins(20, 20, 20, 20)
        form.setSpacing(14)

        self.scanner_ip = QLabel(
            self.environment.get("local_ip")
            or "Unbekannt"
        )

        form.addRow(
            "Prüfgerät:",
            self.scanner_ip
        )

        self.nmap_status = QLabel(
            "Verfügbar"
            if self.environment.get("nmap_path")
            else "Nicht installiert"
        )

        form.addRow(
            "Nmap:",
            self.nmap_status
        )

        self.target = QLineEdit()

        self.target.setText(
            self.environment.get("suggested_network")
            or ""
        )

        self.target.setPlaceholderText(
            "IPv4-Adresse oder CIDR-Netzwerk"
        )

        form.addRow(
            "Zielnetzwerk:",
            self.target
        )

        self.profile = QComboBox()

        self.profile.addItem(
            "Discovery - Geräteerkennung",
            "discovery"
        )

        self.profile.addItem(
            "Standard - Dienstanalyse",
            "standard"
        )

        self.profile.addItem(
            "Inventory - Infrastruktur-Analyse",
            "inventory"
        )

        self.profile.setCurrentIndex(1)

        form.addRow(
            "Scan-Profil:",
            self.profile
        )

        layout.addWidget(configuration)

        self.authorization = QCheckBox(
            "Ich bin zur Prüfung dieses Zielnetzwerks autorisiert."
        )

        self.target.textChanged.connect(
            lambda: self.authorization.setChecked(False)
        )

        self.profile.currentIndexChanged.connect(
            lambda: self.authorization.setChecked(False)
        )

        layout.addWidget(self.authorization)

        actions = QHBoxLayout()

        self.start_button = QPushButton(
            "Scan starten"
        )

        self.start_button.clicked.connect(
            self.start_scan
        )

        self.import_button = QPushButton(
            "Scan importieren"
        )

        self.import_button.clicked.connect(
            self.import_scan
        )

        self.cancel_button = QPushButton(
            "Scan abbrechen"
        )

        self.cancel_button.setEnabled(False)

        self.cancel_button.clicked.connect(
            self.cancel_scan
        )

        actions.addWidget(self.start_button)
        actions.addWidget(self.import_button)
        actions.addWidget(self.cancel_button)
        actions.addStretch()

        layout.addLayout(actions)
        self.choose_scope = QCheckBox("Beim nächsten Dateiimport eigenes Prüfgerät auswählen")
        layout.addWidget(self.choose_scope)

        self.status = QLabel(
            "Bereit für einen neuen Scan"
        )

        layout.addWidget(self.status)

        self.progress = QProgressBar()

        self.progress.setRange(0, 100)
        self.progress.setValue(0)

        layout.addWidget(self.progress)

        log_title = QLabel("Live-Protokoll")

        log_title.setObjectName("metricTitle")

        layout.addWidget(log_title)

        self.log = QPlainTextEdit()

        self.log.setReadOnly(True)

        self.log.document().setMaximumBlockCount(3000)

        layout.addWidget(self.log, 1)

        self.write_log(
            "[INFO] InfraLens Scan Engine bereit."
        )

        self.write_log(
            "[INFO] Der vorgeschlagene Netzwerkbereich "
            "muss vor dem Scan überprüft werden."
        )

    def set_customer(self, customer):

        self.active_customer = customer

        company = (
            customer.get("company", "Unbekannt")
            if customer
            else "Nicht ausgewählt"
        )

        self.customer_label.setText(
            f"Aktiver Auftraggeber: {company}"
        )

    def write_log(self, message):

        timestamp = datetime.now().strftime(
            "%H:%M:%S"
        )

        self.log.appendPlainText(
            f"[{timestamp}] {message}"
        )

    def set_running(self, running):

        self.start_button.setEnabled(not running)
        self.import_button.setEnabled(not running)
        self.cancel_button.setEnabled(running)

        self.target.setEnabled(not running)
        self.profile.setEnabled(not running)
        self.authorization.setEnabled(not running)

        if running:

            self.progress.setRange(0, 0)

        else:

            self.progress.setRange(0, 100)
            self.progress.setValue(0)

    def is_running(self):

        return (
            self.process.state()
            != QProcess.ProcessState.NotRunning
        )

    def start_scan(self):

        if self.is_running():
            return

        if not self.authorization.isChecked():

            QMessageBox.warning(
                self,
                "Autorisierung erforderlich",
                "Bitte bestätigen Sie Ihre Berechtigung "
                "zur Prüfung des Zielnetzwerks."
            )

            return

        try:

            target = validate_target(
                self.target.text()
            )

            profile = self.profile.currentData()

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            unique_id = uuid4().hex[:8]

            self.output_path = (
                PROJECT_ROOT
                / "scans"
                / f"scan_{timestamp}_{unique_id}.txt"
            )

            command = prepare_scan(
                target=target,
                output_path=self.output_path,
                profile=profile
            )

        except (OSError, ValueError) as error:

            QMessageBox.critical(
                self,
                "Scan-Konfiguration",
                str(error)
            )

            return

        self.cancelled = False

        self.log.clear()

        self.write_log(
            f"[INFO] Zielnetzwerk: {target}"
        )

        self.write_log(
            f"[INFO] Scan-Profil: {profile}"
        )

        self.write_log(
            "[INFO] Nmap wird gestartet ..."
        )

        self.status.setText(
            "Netzwerkscan läuft ..."
        )

        self.set_running(True)

        self.process.setProgram(command[0])
        self.process.setArguments(command[1:])

        self.process.start()

    def read_output(self):

        data = bytes(
            self.process.readAllStandardOutput()
        ).decode(
            "utf-8",
            errors="replace"
        )

        if data:

            self.log.moveCursor(
                self.log.textCursor().MoveOperation.End
            )

            self.log.insertPlainText(data)

            self.log.ensureCursorVisible()

    def scan_finished(self, exit_code, exit_status):

        self.read_output()

        self.set_running(False)

        self.authorization.setChecked(False)

        if self.cancelled:

            self.status.setText(
                "Scan abgebrochen"
            )

            self.write_log(
                "[INFO] Scan wurde abgebrochen."
            )

            return

        if (
            exit_code == 0
            and exit_status
            == QProcess.ExitStatus.NormalExit
            and self.output_path
            and self.output_path.is_file()
            and self.output_path.stat().st_size > 0
        ):

            self.progress.setValue(100)

            self.status.setText(
                "Scan erfolgreich abgeschlossen"
            )

            self.write_log(
                "[OK] Scan erfolgreich abgeschlossen."
            )

            self.write_log(
                f"[OK] Gespeichert: {self.output_path}"
            )

            self.scan_completed.emit(
                str(self.output_path)
            )

        else:

            self.status.setText(
                "Scan fehlgeschlagen"
            )

            self.write_log(
                f"[FEHLER] Nmap Exit-Code: {exit_code}"
            )

    def process_error(self, error):

        if self.cancelled:
            return

        self.write_log(
            f"[FEHLER] {self.process.errorString()}"
        )

        if error == QProcess.ProcessError.FailedToStart:

            self.set_running(False)

            self.status.setText(
                "Nmap konnte nicht gestartet werden"
            )

    def cancel_scan(self):

        if not self.is_running():
            return

        self.cancelled = True

        self.cancel_button.setEnabled(False)

        self.status.setText(
            "Scan wird abgebrochen ..."
        )

        self.write_log(
            "[INFO] Scan-Abbruch angefordert."
        )

        self.process.kill()

    def import_scan(self):

        if self.is_running():
            return

        choose_scope = self.choose_scope.isChecked()
        self.choose_scope.setChecked(False)
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Nmap-Scan importieren",
            str(PROJECT_ROOT / "scans"),
            "Nmap-Dateien (*.txt *.nmap)"
        )

        if not file_path:
            return

        self.import_selected.emit()
        try:

            imported_path = import_scan_file(
                file_path
            )

        except (OSError, ValueError) as error:

            QMessageBox.critical(
                self,
                "Import fehlgeschlagen",
                str(error)
            )

            return

        try:
            data = read_import(imported_path)
            snapshot = decode_import(data)
            choice = {}
            if choose_scope:
                address, ok = QInputDialog.getText(self, "Prüfumfang", "IP des eigenen Prüfgeräts:")
                choice = import_scope(
                    snapshot, address if ok else "",
                    lambda question: QMessageBox.question(
                        self, "Prüfumfang", question,
                        QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
                    ) == QMessageBox.Yes,
                )
        except (OSError, ValueError) as error:
            message = str(error) if isinstance(error, ImportProblem) else "Datei nicht lesbar."
            QMessageBox.critical(self, "Import", message)
            return
        if choose_scope and not choice:
            self.write_log("Keine eindeutige Bestätigung. Alle Hostblöcke bleiben enthalten.")

        self.output_path = Path(imported_path)

        self.progress.setRange(0, 100)
        self.progress.setValue(100)

        self.status.setText(
            "Scan-Datei importiert"
        )

        self.write_log(
            f"[OK] Datei importiert: {imported_path}"
        )

        self.scoped_import.emit(str(imported_path), snapshot, choice, sha256(data).digest())
