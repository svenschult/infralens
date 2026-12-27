import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from PySide6.QtWidgets import QApplication

from engines.analysis_engine import run_analysis
from gui.inventory_options import InventoryOptions
from gui.inventory_preview import InventoryPreview
from gui.main_window import MainWindow
from tests.test_stabilization import MULTI_HOST


CUSTOMER = dict(company="Beispiel <b>Text</b>", id="a" * 32, project="Test")


class InventoryGuiTests(unittest.TestCase):
    def setUp(self):
        with patch.dict(os.environ, {"QT_QPA_PLATFORM": "offscreen"}):
            self.app = QApplication.instance() or QApplication([])
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source = root / "synthetic.txt"
        self.source.write_text(MULTI_HOST, encoding="utf-8")
        self.result = run_analysis(self.source, {})
        self.store = self.enterContext(patch("customers.customer_manager.load_customers",
                                             return_value=[CUSTOMER]))
        with (
            patch("gui.main_window.load_config", return_value={}),
            patch("gui.pages.customers.get_customers", return_value=[]),
            patch("gui.pages.scanner.get_scan_information", return_value={}),
        ):
            self.window = MainWindow()
        self.addCleanup(self.app.processEvents)
        self.addCleanup(self.window.close)
        self.page = self.window.asset_page
        self.info = self.enterContext(patch("gui.main_window.QMessageBox.information"))
        self.warning = self.enterContext(patch("gui.main_window.QMessageBox.warning"))
        self.preview = Mock()
        self.enterContext(patch.object(InventoryPreview, "exec", lambda dialog: self.preview(dialog)))

    def load(self, customer=None):
        self.window.set_active_customer(customer)
        self.window.analysis_customer = customer
        self.window.current_scan_path = str(self.source)
        self.window.handle_analysis_completed(self.result)

    def open_options(self, callback):
        with patch.object(InventoryOptions, "exec", callback):
            self.window.show_inventory()

    def test_filtered_and_all(self):
        self.load()
        self.page.search.setText("192.0.2.11")
        for filtered in (True, False):
            def select(dialog):
                self.assertFalse(dialog.confirm.isEnabled())
                self.assertIn("Ohne Auftraggeber", dialog.confirm.text())
                (dialog.filtered if filtered else dialog.all_rows).click()
                dialog.confirm.click()
                return 1

            self.open_options(select)
            text = self.preview.call_args.args[0].document.getAllText(0).text()
            self.assertIn("192.0.2.11", text)
            self.assertEqual("192.0.2.10" in text, not filtered)
            self.assertNotIn("Dienste", text)
        self.store.assert_not_called()

    def test_empty_and_no_matches(self):
        self.window.show_inventory()
        self.info.assert_called_once()
        self.load()
        self.page.search.setText("no-match")

        def select(dialog):
            dialog.filtered.click()
            dialog.confirm.click()
            return 1

        self.open_options(select)
        self.assertIn("Filtertreffer", self.info.call_args.args[2])
        self.preview.assert_not_called()

    def test_confirmed_assignment(self):
        self.load(CUSTOMER)

        def select(dialog):
            dialog.all_rows.click()
            dialog.reference.setText("../")
            self.assertFalse(dialog.confirm.isEnabled())
            dialog.reference.setText("REF-7")
            dialog.confirm.click()
            dialog.services.click()
            self.assertFalse(dialog.confirm.isChecked())
            dialog.confirm.click()
            return 1

        self.open_options(select)
        text = self.preview.call_args.args[0].document.getAllText(0).text()
        for field in (CUSTOMER["id"], "REF-7", "Dienste"):
            self.assertIn(field, text)
        self.assertNotIn("Ohne Auftraggeber", text)

    def test_cancel_or_context_change(self):
        self.load(CUSTOMER)
        with patch("gui.main_window.render_inventory_pdf") as render:
            self.open_options(lambda dialog: 0)
            self.open_options(lambda dialog: 1)

            def changed(dialog):
                dialog.all_rows.click()
                dialog.reference.setText("REF-8")
                dialog.confirm.click()
                self.store.return_value = [CUSTOMER | {"project": "Andere"}]
                return 1

            self.open_options(changed)
            self.warning.assert_called_once()
            render.assert_not_called()
        self.preview.assert_not_called()

    def test_changed_filter_invalidates_confirmation(self):
        self.load()
        self.page.search.setText("192.0.2.10")

        def change(dialog):
            dialog.filtered.click()
            dialog.confirm.click()
            self.page.search.setText("192.0.2.11")
            return 1

        with patch("gui.main_window.render_inventory_pdf") as render:
            self.open_options(change)
            render.assert_not_called()
        self.preview.assert_not_called()

    def test_order_changed_before_display(self):
        self.load(CUSTOMER)
        self.store.side_effect = [[CUSTOMER], [CUSTOMER], []]

        def select(dialog):
            dialog.all_rows.click()
            dialog.reference.setText("REF-8")
            dialog.confirm.click()
            return 1

        self.open_options(select)
        self.warning.assert_called_once()
        self.preview.assert_not_called()

    def test_output_rechecks_selection_and_customer(self):
        def select(dialog):
            dialog.all_rows.click()
            dialog.reference.setText("REF-9")
            dialog.confirm.click()
            return 1

        for change in ("customer", "row"):
            with self.subTest(change=change):
                self.store.return_value = [CUSTOMER]
                self.load(CUSTOMER)

                def choose(*args, **kwargs):
                    if change == "customer":
                        self.store.return_value = [CUSTOMER | {"project": "Neu"}]
                    else:
                        self.page.assets[0]["hostname"] = "Neu"
                    return str(self.source.with_suffix(".pdf")), ""

                def inspect(preview):
                    preview.show()
                    preview.save_pdf()

                self.preview.side_effect = inspect
                with (
                    patch("gui.inventory_preview.QFileDialog.getSaveFileName", side_effect=choose) as dialog,
                    patch("gui.inventory_preview.save_inventory") as save,
                ):
                    self.open_options(select)
                    dialog.assert_called_once()
                    save.assert_not_called()
                    self.warning.assert_called_once()
                    self.warning.reset_mock()

    def test_preview_closes_when_context_changes(self):
        def select(dialog):
            dialog.all_rows.click()
            dialog.reference.setText("REF-9")
            dialog.confirm.click()
            return 1

        for change in (lambda: self.window.set_active_customer(CUSTOMER | {"project": "Neu"}),
                       lambda: self.window.handle_analysis_completed(self.result.copy()),
                       self.window.clear_analysis):
            self.load(CUSTOMER)

            def inspect(preview):
                with patch.object(preview, "reject") as reject:
                    change()
                    reject.assert_called_once()

            self.preview.side_effect = inspect
            self.open_options(select)
            self.assertIsNone(self.window.inventory_dialog)
        self.assertEqual(self.preview.call_count, 3)

    def test_offline_scope_matches_cli_export(self):
        import main as cli
        from PySide6.QtWidgets import QMessageBox
        from gui.workers.analysis_worker import AnalysisWorker
        from tests.test_host_scope import BLOCKS, SCANNER

        page = self.window.scanner_page
        config = dict(scan_directory=self.source.parent, scan_file=self.source.name,
                      report_directory=self.source.parent, history_directory="history")

        def start(worker):
            worker.run()
            worker.finished.emit()

        def confirm(*args):
            self.source.write_text(BLOCKS[2], encoding="utf-8")
            return answer

        for ok, answer, duplicate, expected in (
            (True, QMessageBox.Yes, False, 2),
            (True, QMessageBox.No, False, 3),
            (False, QMessageBox.Yes, False, 3),
            (True, QMessageBox.Yes, True, 4),
        ):
            text = "".join(BLOCKS) + (BLOCKS[0] if duplicate else "")
            self.source.write_text(text, encoding="utf-8")
            with (
                self.subTest(ok=ok, answer=answer, duplicate=duplicate),
                patch("infrastructure.scan_context.get_scanner_ip", side_effect=AssertionError),
                patch("gui.pages.scanner.QFileDialog.getOpenFileName", return_value=(str(self.source), "")),
                patch("gui.pages.scanner.QInputDialog.getText", return_value=(SCANNER, ok)),
                patch.object(QMessageBox, "question", side_effect=confirm) as question,
                patch.object(AnalysisWorker, "start", start),
                patch.object(cli, "load_config", return_value=config),
                patch("builtins.input", side_effect=["3", "1", "3", SCANNER if ok else "",
                                                    "ja" if answer == QMessageBox.Yes else "nein"]),
                patch("builtins.print"),
                patch.object(cli, "generate_reports") as export,
            ):
                page.choose_scope.setChecked(True)
                page.import_button.click()
                self.assertFalse(page.choose_scope.isChecked())
                self.assertEqual(question.called, ok and not duplicate)
                self.assertEqual(len(self.page.assets), expected)
                self.source.write_text(text, encoding="utf-8")
                cli.main(choose_scope=True)
                report = export.call_args.args[2]
                self.assertEqual(self.page.assets, report["asset_inventory"])
                self.assertEqual(report["scan_context"]["exclude_from_inventory"], expected == 2)
                for key in ("nis2_mapping", "action_plan", "management_intelligence"):
                    self.assertEqual(self.window.current_analysis[key], report[key])
