"""Lokale Druckvorschau ohne Druckauftrag oder temporäre PDF-Datei."""

from PySide6.QtCore import QBuffer, QIODevice
from PySide6.QtPdf import QPdfDocument
from PySide6.QtPdfWidgets import QPdfView
from PySide6.QtWidgets import QDialog, QVBoxLayout


class InventoryPreview(QDialog):
    def __init__(self, pdf: bytes, parent=None):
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
        QVBoxLayout(self).addWidget(view)
