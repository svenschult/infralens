"""Lokale Vorschau mit ausdrücklich ausgelöster Ausgabe."""

from PySide6.QtCore import QBuffer, QIODevice
from PySide6.QtPdf import QPdfDocument
from PySide6.QtPdfWidgets import QPdfView
from PySide6.QtGui import QPageSize
from PySide6.QtPrintSupport import QPrintDialog, QPrinter
from PySide6.QtWidgets import QFileDialog, QDialog, QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout

from gui.inventory_print import print_inventory
from reporting.inventory_save import save_inventory


class ContextChanged(Exception):
    """Die Bestätigung gilt nicht mehr."""


class InventoryPreview(QDialog):
    def __init__(self, pdf: bytes, parent=None, *, validate=None):
        super().__init__(parent)
        self.setWindowTitle("InfraLens – Druckvorschau Geräteinventar")
        self.resize(800, 900)
        self._buffer = QBuffer(self)
        self._buffer.setData(pdf)
        self._buffer.open(QIODevice.OpenModeFlag.ReadOnly)
        self.document = QPdfDocument(self)
        self.document.load(self._buffer)
        if self.document.status() != QPdfDocument.Status.Ready:
            raise ValueError("Die Inventarvorschau konnte nicht geladen werden.")
        view = QPdfView(self)
        view.setDocument(self.document)
        view.setPageMode(QPdfView.PageMode.MultiPage)
        view.setZoomMode(QPdfView.ZoomMode.FitToWidth)
        layout = QVBoxLayout(self)
        layout.addWidget(view)
        actions = QHBoxLayout()
        layout.addLayout(actions)
        actions.addStretch()
        self._pdf = pdf
        self._validate = validate
        for label, callback in (("PDF speichern …", self.save_pdf), ("Drucken …", self.print_pdf)):
            button = QPushButton(label)
            button.setAutoDefault(False)
            button.setEnabled(validate is not None)
            button.clicked.connect(callback)
            actions.addWidget(button)

    def check_context(self):
        try:
            if not self.isVisible() or self._validate is None:
                raise ValueError
            self._validate()
        except (ValueError, OSError):
            self.reject()
            raise ContextChanged from None

    def save_pdf(self):
        try:
            self.check_context()
            path, _ = QFileDialog.getSaveFileName(
                self, "Neue lokale PDF speichern", "Inventar.pdf", "PDF (*.pdf)",
                options=QFileDialog.Option.DontConfirmOverwrite,
            )
            if not path:
                return
            self.check_context()
            save_inventory(path, self._pdf, self.check_context)
        except ContextChanged:
            self.context_warning()
        except FileExistsError:
            QMessageBox.warning(self, "Datei vorhanden", "Bitte einen neuen Dateinamen wählen.")
        except ValueError:
            QMessageBox.warning(self, "Ungültiges Ziel", "Lokalen PDF-Pfad ohne Verknüpfungen wählen.")
        except OSError:
            QMessageBox.warning(self, "Speichern fehlgeschlagen", "Ordner, Rechte und Speicherplatz prüfen.")
        else:
            QMessageBox.information(self, "Inventarliste", "PDF gespeichert.")

    def print_pdf(self):
        try:
            self.check_context()
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            dialog = QPrintDialog(printer, self)
            dialog.setMinMax(1, self.document.pageCount())
            dialog.setOption(QPrintDialog.PrintDialogOption.PrintPageRange, True)
            dialog.setOption(QPrintDialog.PrintDialogOption.PrintToFile, False)
            try:
                if dialog.exec() != QDialog.DialogCode.Accepted:
                    return
                self.check_context()
                print_inventory(self.document, printer, self.check_context)
            finally:
                dialog.deleteLater()
        except ContextChanged:
            self.context_warning()
        except ValueError:
            QMessageBox.warning(self, "Drucken", "Druckgerät und Seitenbereich prüfen.")
        except (OSError, RuntimeError):
            QMessageBox.warning(self, "Druckfehler", "Vor erneutem Drucken die Warteschlange prüfen.")

    def context_warning(self):
        QMessageBox.warning(self.parentWidget(), "Ausgabe abgebrochen",
                            "Zuordnung oder Auswahl nicht mehr gültig. Vorschau erneut öffnen.")
