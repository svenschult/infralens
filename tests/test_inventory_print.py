import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import QSize
from PySide6.QtPdf import QPdfDocument
from PySide6.QtWidgets import QApplication

from gui.inventory_preview import InventoryPreview
from reporting.assignment import ReportAssignment
from reporting.inventory_pdf import render_inventory_pdf


DEVICE = dict(hostname="A&B <b>Ö</b>", ip="192.0.2.1", os="BeispielOS",
              roles=["Webserver"], services=[dict(port="80/tcp", service="http", version="Privat")],
              notes=["Privat"], risk="Privat")
ORDER = ReportAssignment("a" * 32, "REF-7")


class InventoryPrintTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.dict(os.environ, {"QT_QPA_PLATFORM": "offscreen"}):
            cls.app = QApplication.instance() or QApplication([])

    def preview(self, data):
        window = InventoryPreview(data)
        self.addCleanup(window.close)
        window.show()
        self.app.processEvents()
        return window.document

    def test_empty_never_falls_back_to_all(self):
        for filtered, message in ((True, "Filtertreffer"), (False, "leer")):
            with self.assertRaisesRegex(ValueError, message):
                render_inventory_pdf([], filtered=filtered, without_customer=True)

    def test_assignment_required(self):
        for options in ({}, dict(assignment=ORDER), dict(confirmed=True),
                        dict(assignment=ORDER, confirmed=1),
                        dict(assignment=ORDER, confirmed=True, without_customer=True),
                        dict(assignment="test", confirmed=True)):
            with self.assertRaises(ValueError):
                render_inventory_pdf([DEVICE], **options)

    def test_filtered_preview_matches_pdf(self):
        inventory = [DEVICE, dict(hostname="NichtAusgewählt")]
        selection = inventory[:1]
        pdf = render_inventory_pdf(selection, filtered=True, without_customer=True)
        selection.clear()
        preview = self.preview(pdf)
        text = preview.getAllText(0).text()
        for value in ("Ohne Auftraggeber", "Gefilterte Auswahl", DEVICE["hostname"],
                      DEVICE["ip"], DEVICE["os"], "Webserver"):
            self.assertIn(value, text)
        for value in ("NichtAusgewählt", "Dienste", "80/tcp", "Privat", "Security Index"):
            self.assertNotIn(value, text)
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "synthetic.pdf"
            path.write_bytes(pdf)
            saved = QPdfDocument(None)
            saved.load(str(path))
            self.assertEqual(saved.getAllText(0).text(), text)
            saved.close()
            del saved

    def test_multiple_pages_with_services(self):
        rows = [DEVICE | dict(hostname=f"Test{i:03}") for i in range(90)]
        pdf = render_inventory_pdf(rows, assignment=ORDER, confirmed=True, include_services=True)
        preview = self.preview(pdf)
        self.assertGreater(preview.pageCount(), 1)
        pages = []
        for i in range(preview.pageCount()):
            page = preview.getAllText(i).text()
            pages.append(page)
            for value in (ORDER.customer_id, ORDER.reference, date.today().strftime("%d.%m.%Y"),
                          f"Seite {i+1}", "Dienste", "80/tcp http"):
                self.assertIn(value, page)
            self.assertNotIn("Privat", page)
            size = preview.pagePointSize(i)
            self.assertAlmostEqual(size.width(), 595, delta=1)
            self.assertAlmostEqual(size.height(), 842, delta=1)
            self.assertFalse(preview.render(i, QSize(595, 842)).isNull())
        for row in rows:
            self.assertEqual("".join(pages).count(row["hostname"]), 1)

    def test_inventory_from_analysis(self):
        from engines.analysis_engine import run_analysis
        from tests.test_stabilization import MULTI_HOST

        with tempfile.TemporaryDirectory() as root:
            source = Path(root) / "synthetic.txt"
            source.write_text(MULTI_HOST, encoding="utf-8")
            assets = run_analysis(source, {})["asset_inventory"]
        pdf = render_inventory_pdf(assets[1:2], filtered=True, without_customer=True,
                                   include_services=True)
        text = self.preview(pdf).getAllText(0).text()
        self.assertIn("192.0.2.11", text)
        self.assertIn("22/tcp ssh", text)
        self.assertNotIn("192.0.2.10", text)
        self.assertNotIn("192.0.2.12", text)
        self.assertNotIn("Synthetic SSH", text)

    def test_long_name(self):
        name = "X" * 2400 + "Ende"
        doc = self.preview(render_inventory_pdf([DEVICE | dict(hostname=name)], without_customer=True))
        pages = "".join(doc.getAllText(i).text() for i in range(doc.pageCount()))
        self.assertEqual(pages.count("X"), 2400)
        self.assertIn("Ende", pages)
