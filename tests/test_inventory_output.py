import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from PySide6.QtCore import QRect
from PySide6.QtGui import QPageRanges
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import QApplication, QDialog, QPushButton

from gui.inventory_preview import InventoryPreview
from reporting.inventory_pdf import render_inventory_pdf
from reporting.inventory_save import save_inventory


class OutputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.dict(os.environ, {"QT_QPA_PLATFORM": "offscreen"}):
            cls.app = QApplication.instance() or QApplication([])
        cls.pdf = render_inventory_pdf([dict(hostname=f"Test{i}") for i in range(90)],
                                       without_customer=True)

    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.path = self.root / "synthetic.pdf"
        self.check = Mock()
        self.message = self.enterContext(patch("gui.inventory_preview.QMessageBox"))
        self.file = self.enterContext(patch("gui.inventory_preview.QFileDialog.getSaveFileName",
                                            return_value=(str(self.path), "")))
        self.printer = self.enterContext(patch("gui.inventory_preview.QPrinter")).return_value
        self.printer.outputFileName.return_value = ""
        self.printer.outputFormat.return_value = QPrinter.OutputFormat.NativeFormat
        self.printer.pageOrder.return_value = QPrinter.PageOrder.FirstPageFirst
        self.dialog = self.enterContext(patch("gui.inventory_preview.QPrintDialog"))
        self.dialog.return_value.exec.return_value = QDialog.DialogCode.Accepted
        self.painter = self.enterContext(patch("gui.inventory_print.QPainter")).return_value
        self.painter.viewport.return_value = QRect(0, 0, 595, 842)
        self.window = InventoryPreview(self.pdf, validate=self.check)
        self.window.show()
        self.addCleanup(self.window.close)
        self.dialog.assert_not_called()
        self.file.assert_not_called()

    def click(self, label):
        button, = [b for b in self.window.findChildren(QPushButton) if b.text().startswith(label)]
        button.click()

    def test_save_exact_bytes_and_no_overwrite(self):
        self.click("PDF")
        self.assertEqual(self.path.read_bytes(), self.pdf)
        self.path.write_bytes(b"existing")
        self.click("PDF")
        self.assertEqual(self.path.read_bytes(), b"existing")
        self.message.information.assert_called_once()
        self.message.warning.assert_called_once()

    def test_cancel_and_stale_save(self):
        self.file.return_value = ("", "")
        self.click("PDF")
        self.file.return_value = (str(self.path), "")
        self.check.side_effect = [None, ValueError()]
        self.click("PDF")
        self.assertFalse(self.window.isVisible())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_full_disk_and_late_collision(self):
        with patch("reporting.inventory_save.os.fsync", side_effect=OSError(28, "Test")):
            self.click("PDF")
        self.assertEqual(list(self.root.iterdir()), [])
        with self.assertRaises(FileExistsError):
            save_inventory(str(self.path), self.pdf, lambda: self.path.write_bytes(b"other"))
        self.assertEqual(self.path.read_bytes(), b"other")
        self.assertEqual(list(self.root.iterdir()), [self.path])

    def test_stale_during_write(self):
        self.check.side_effect = [None, None, ValueError()]
        self.click("PDF")
        self.assertFalse(self.window.isVisible())
        self.assertEqual(list(self.root.iterdir()), [])
        self.message.information.assert_not_called()

    def test_invalid_targets(self):
        for path in ("relative.pdf", str(self.root / "test.txt"), str(self.root / "file:other.pdf")):
            with self.assertRaises(ValueError):
                save_inventory(path, self.pdf, self.check)
        with patch.object(Path, "is_junction", return_value=True):
            with self.assertRaises(ValueError):
                save_inventory(str(self.path), self.pdf, self.check)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_print_cancel_and_changed_context(self):
        self.dialog.return_value.exec.return_value = QDialog.DialogCode.Rejected
        self.click("Drucken")
        self.dialog.return_value.exec.return_value = QDialog.DialogCode.Accepted
        self.check.side_effect = [None, ValueError()]
        self.click("Drucken")
        self.painter.begin.assert_not_called()
        self.assertFalse(self.window.isVisible())

    def test_print_selected_preview_pages(self):
        ranges = QPageRanges()
        ranges.addRange(2, 3)
        self.printer.printRange.return_value = QPrinter.PrintRange.PageRange
        self.printer.pageRanges.return_value = ranges
        self.click("Drucken")
        self.painter.begin.assert_called_once_with(self.printer)
        self.printer.newPage.assert_called_once()
        self.assertEqual(self.painter.drawImage.call_count, 2)
        for page, call in enumerate(self.painter.drawImage.call_args_list, start=1):
            rect, image = call.args
            self.assertEqual(image, self.window.document.render(page, rect.size()))
        self.painter.end.assert_called_once()

    def test_invalid_range_and_print_to_file(self):
        self.printer.printRange.return_value = QPrinter.PrintRange.PageRange
        self.printer.pageRanges.return_value = QPageRanges()
        self.click("Drucken")
        self.printer.printRange.return_value = QPrinter.PrintRange.AllPages
        self.printer.outputFileName.return_value = str(self.path)
        self.click("Drucken")
        self.painter.begin.assert_not_called()
        self.assertFalse(self.path.exists())

    def test_print_failure_aborts(self):
        self.printer.printRange.return_value = QPrinter.PrintRange.AllPages
        self.printer.newPage.return_value = False
        self.click("Drucken")
        self.printer.abort.assert_called_once()
        self.message.warning.assert_called_once()
