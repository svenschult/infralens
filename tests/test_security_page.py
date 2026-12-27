import os
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QAbstractItemView, QMessageBox

from gui.main_window import MainWindow
from gui.workers.analysis_worker import AnalysisWorker
from tests.test_host_scope import BLOCKS, SCANNER


CUSTOMER = dict(company="Test", id="a" * 32, project="A")
BANNER = 'OpenSSH <a href="https://example.invalid">Text</a> & <img src="test">'
MIXED = BLOCKS[0].replace("http first", "http " + BANNER) + BLOCKS[1].replace("http", "<b>Test</b>")


class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, QT_QPA_PLATFORM="offscreen"))
        self.app = QApplication.instance() or QApplication([])
        self.source = Path(self.enterContext(tempfile.TemporaryDirectory())) / "synthetic.txt"
        self.enterContext(patch("gui.main_window.load_config", return_value={}))
        self.enterContext(patch("gui.pages.customers.get_customers", return_value=[]))
        self.enterContext(patch("gui.pages.scanner.get_scan_information", return_value={}))
        self.enterContext(patch("gui.pages.scanner.QFileDialog.getOpenFileName",
                                return_value=(str(self.source), "")))
        self.error = self.enterContext(patch.object(QMessageBox, "critical"))

        def start(worker):
            worker.run()
            worker.finished.emit()

        self.enterContext(patch.object(AnalysisWorker, "start", start))
        self.window = MainWindow()
        self.addCleanup(self.window.close)
        self.window.set_active_customer(CUSTOMER)
        self.page = self.window.security_page

    def load(self, text=MIXED):
        self.source.write_text(text, encoding="utf8")
        self.window.scanner_page.import_button.click()
        self.window.navigation.button(4).click()
        self.assertIs(self.window.pages.currentWidget(), self.page)

    def assert_empty(self):
        self.assertEqual(self.page.table.rowCount(), 0)
        self.assertFalse(self.page.details.toPlainText())
        self.assertNotIn(self.source.name, self.page.source.text())

    def test_import_text_and_rule_values(self):
        self.load()
        table = self.page.table
        self.assertEqual(table.rowCount(), 2)
        self.assertEqual(table.editTriggers(), QAbstractItemView.NoEditTriggers)
        self.assertTrue(self.page.details.isReadOnly())
        self.assertEqual(self.page.source.textFormat(), Qt.PlainText)
        self.assertIn(self.source.name, self.page.source.text())
        self.assertIn(BANNER, self.page.details.toPlainText())
        self.assertIn("Widerspruch", self.page.details.toPlainText())
        self.assertEqual(table.item(1, 2).text(), "<b>Test</b>")
        self.assertEqual(table.item(1, 3).text(), "Nicht bewertet")
        before = deepcopy(self.window.current_analysis)
        for row, finding in enumerate(before["analyzed_findings"]):
            table.setCurrentCell(row, 1)
            for col, key in enumerate(("host_id", "port", "service", "risk", "priority")):
                self.assertEqual(table.item(row, col).text(), finding[key])
            for key in ("version", "evidence_limit", "recommendation"):
                self.assertIn(finding[key], self.page.details.toPlainText())
        self.assertEqual(self.window.current_analysis, before)

    def test_scope_and_empty_analysis(self):
        self.window.scanner_page.choose_scope.setChecked(True)
        with (patch("gui.pages.scanner.QInputDialog.getText", return_value=(SCANNER, True)),
              patch.object(QMessageBox, "question", return_value=QMessageBox.Yes)):
            self.load()
        self.assertEqual(self.page.table.rowCount(), 1)
        self.assertIn("Bestätigtes Prüfgerät aus dem Prüfumfang ausgeschlossen.", self.page.source.text())
        self.assertNotIn(SCANNER, self.page.details.toPlainText())
        self.assertNotIn(BANNER, self.page.details.toPlainText())
        self.load("Nmap scan report for 192.0.2.19\n")
        self.assertEqual(self.page.table.rowCount(), 0)
        self.assertIn("ungeklärt", self.page.details.toPlainText())
        self.assertIn("Kein Host aus dem Prüfumfang ausgeschlossen.", self.page.source.text())

    def test_clear_after_change_or_failed_import(self):
        self.assert_empty()
        self.load()
        self.window.set_active_customer(CUSTOMER | {"project": "B"})
        self.assert_empty()
        self.load()
        self.window.set_active_customer(None)
        self.assert_empty()
        self.load()
        self.load("")
        self.error.assert_called_once()
        self.assert_empty()
        self.load()
        self.window.scanner_page.scan_completed.emit(str(self.source))
        self.assert_empty()

    def test_nis2_distribution_and_plain_text(self):
        self.window.config["enable_nis2"] = True
        self.load()
        self.window.navigation.button(5).click()
        page = self.window.compliance_page
        self.assertIs(self.window.pages.currentWidget(), page)
        before = deepcopy(self.window.current_analysis)
        mapping = before["nis2_mapping"]
        self.assertGreater(sum(BANNER in text for items in mapping.values() for text in items), 1)
        self.assertEqual(page.table.rowCount(), len(mapping))
        self.assertEqual(page.table.editTriggers(), QAbstractItemView.NoEditTriggers)
        self.assertTrue(page.details.isReadOnly())
        for row, (name, items) in enumerate(mapping.items()):
            page.table.setCurrentCell(row, 0)
            values = before["nis2_statistics"][name]
            self.assertEqual(page.table.item(row, 0).text(), name)
            self.assertEqual(page.table.item(row, 1).text(), str(values["count"]))
            self.assertEqual(page.table.item(row, 2).text(), f"{values['percentage']} %")
            self.assertEqual(page.details.toPlainText(),
                             "\n\n".join(items) or "Keine Zuordnungen in dieser Kategorie.")
        self.assertEqual(self.window.current_analysis, before)

    def test_nis2_requires_explicit_enablement(self):
        page = self.window.compliance_page
        for enabled in (None, False, "true", 1):
            if enabled is not None:
                self.window.config["enable_nis2"] = enabled
            self.load()
            self.assertEqual(page.table.rowCount(), 0)
            self.assertIn("deaktiviert", page.details.toPlainText())

    def test_nis2_empty_and_stale(self):
        self.window.config["enable_nis2"] = True
        page = self.window.compliance_page
        self.load()
        self.assertGreater(page.table.rowCount(), 0)
        self.window.set_active_customer(CUSTOMER | {"project": "B"})
        self.assertEqual(page.table.rowCount(), 0)
        self.assertNotIn(BANNER, page.details.toPlainText())
        page.set_analysis({"nis2_mapping": {"Test": []}, "nis2_statistics": None}, True)
        self.assertEqual(page.table.rowCount(), 0)
        self.load("Nmap scan report for 192.0.2.19\n")
        self.assertIn("Keine Zuordnungen", page.details.toPlainText())
        self.assertNotIn("%", page.details.toPlainText())
        self.load()
        self.load("")
        self.error.assert_called_once()
        self.assertEqual(page.table.rowCount(), 0)
        self.assertFalse(page.groups)

    def test_nis2_single_category_is_not_a_compliance_score(self):
        page = self.window.compliance_page
        values = {"count": 1, "percentage": 100.0}
        data = {"nis2_mapping": {"Test": [BANNER]}, "nis2_statistics": {"Test": values}}
        page.set_analysis(data, True)
        self.assertEqual(page.table.horizontalHeaderItem(2).text(), "Anteil an allen Zuordnungen")
        self.assertEqual(page.table.item(0, 2).text(), "100.0 %")
        self.assertEqual(page.details.toPlainText(), BANNER)
        page.set_analysis(dict(data, nis2_statistics={"Test": {}}), True)
        self.assertEqual(page.table.rowCount(), 0)
        self.assertNotIn(BANNER, page.details.toPlainText())
