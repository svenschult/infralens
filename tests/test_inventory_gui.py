import ntpath
import os
import tempfile
import unittest
from pathlib import Path, PureWindowsPath
from types import SimpleNamespace
from unittest.mock import Mock, patch

from PySide6.QtWidgets import QApplication

from engines.analysis_engine import run_analysis
from gui.inventory_options import InventoryOptions
from gui.inventory_preview import InventoryPreview
from gui.main_window import MainWindow
from tests.test_stabilization import MULTI_HOST


CUSTOMER = dict(company="Beispiel <b>Text</b>", id="a" * 32, project="Test")


def windows_drive(case):
    drive = Mock(return_value=3)
    case.enterContext(patch("gui.pages.reports.os", SimpleNamespace(name="nt", path=ntpath)))
    kernel = SimpleNamespace(GetDriveTypeW=drive)
    case.enterContext(patch("gui.pages.reports.ctypes", SimpleNamespace(windll=SimpleNamespace(kernel32=kernel))))
    return drive


class LocalTestPath:
    """Windows-Laufwerkskennung mit echten temporären Dateizugriffen."""

    drive = "T:"
    anchor = "T:/"

    def __init__(self, path):
        self.path = Path(path)

    def __getattr__(self, name):
        return getattr(self.path, name)

    def __fspath__(self):
        return str(self.path)

    __str__ = __fspath__

    @property
    def parent(self):
        return LocalTestPath(self.path.parent)


class ReportFolderTests(unittest.TestCase):
    def setUp(self):
        self.drive = windows_drive(self)
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.folder = LocalTestPath(root / "Ziel")
        Path(str(self.folder)).mkdir()

    def test_invalid_paths_rejected_before_drive_lookup(self):
        from gui.pages.reports import local_folder

        for name in ("relativ", "//example.invalid/share/ordner", "T:/CON", "T:/ordner/../ziel"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                local_folder(PureWindowsPath(name))
        self.drive.assert_not_called()

    def test_existing_local_folder_and_drive_types(self):
        from gui.pages.reports import local_folder

        for code in (2, 3, 4, 0):
            self.drive.reset_mock()
            self.drive.return_value = code
            with self.subTest(code=code):
                if code in (2, 3):
                    local_folder(self.folder)
                else:
                    with self.assertRaises(ValueError):
                        local_folder(self.folder)
                self.drive.assert_called_once_with("T:/")

    def test_missing_folder_and_linked_parents(self):
        from gui.pages.reports import local_folder

        local_folder(self.folder)
        with self.assertRaises(ValueError):
            local_folder(LocalTestPath(self.folder.path / "fehlt"))
        for method in ("is_symlink", "is_junction"):
            with self.subTest(method=method), patch.object(
                Path, method, autospec=True, side_effect=lambda path: path == self.folder.parents[0]
            ) as check:
                with self.assertRaises(ValueError):
                    local_folder(self.folder)
                check.assert_any_call(self.folder.parents[0])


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

    def report_import(self):
        from gui.workers.analysis_worker import AnalysisWorker

        def start(worker):
            worker.run()
            worker.finished.emit()

        self.window.set_active_customer(CUSTOMER)
        self.window.config.update(enable_nis2=True, enable_ai=True)
        self.window.pages.setCurrentWidget(self.window.report_page)
        self.enterContext(patch("gui.pages.scanner.QFileDialog.getOpenFileName",
                                return_value=(str(self.source), "")))
        self.enterContext(patch.object(AnalysisWorker, "start", start))
        self.drive = windows_drive(self)
        self.enterContext(patch("gui.pages.reports.Path", LocalTestPath))
        self.target = self.enterContext(patch("gui.pages.reports.QFileDialog.getExistingDirectory",
                                              return_value=str(self.source.parent)))
        self.kind = self.enterContext(patch("gui.pages.reports.QInputDialog.getItem"))
        self.reference = self.enterContext(patch("gui.pages.reports.QInputDialog.getText",
                                                 return_value=("TEST-7", True)))
        self.confirm = self.enterContext(patch("gui.pages.reports.confirm", return_value=True))
        self.window.scanner_page.import_button.click()
        self.assertTrue(self.window.current_analysis)
        self.assertFalse(self.confirm.called)
        return self.window.report_page.button.click

    def test_offline_report_files(self):
        from gui.pages.reports import NORMAL, NIS2, BOTH

        click = self.report_import()
        expected = {"report.md", "security_report.pdf"}
        seen = set()
        with patch("reporting.markdown_report.generate_ai_explanation") as ai:
            for kind, files in ((NORMAL, expected), (NIS2, {"nis2_report.pdf"}),
                                (BOTH, expected | {"nis2_report.pdf"})):
                self.kind.return_value = (kind, True)
                click()
                prompt = self.confirm.call_args.args[1]
                for value in (kind, CUSTOMER["id"], CUSTOMER["company"], "TEST-7",
                              str(self.source), str(self.source.parent)):
                    self.assertIn(value, prompt)
                run, = set(self.source.parent.glob("run_*")) - seen
                seen.add(run)
                self.assertIn(CUSTOMER["id"], run.name)
                self.assertEqual({p.name for p in run.iterdir()}, files)
                if "report.md" in files:
                    self.assertIn("TEST-7", (run / "report.md").read_text("utf8"))
            ai.assert_not_called()
        self.assertEqual(self.info.call_count, 3)
        self.warning.assert_not_called()
        self.assertNotIn("assignment", self.window.current_analysis["scan_context"])
        self.assertEqual(len(list(self.source.parent.glob("run_*"))), 3)

    def test_report_cancellation_and_limits(self):
        from gui.pages.reports import NORMAL, NIS2

        click = self.report_import()
        with patch("engines.report_engine.generate_reports") as export:
            self.window.config["enable_nis2"] = False
            self.kind.return_value = (NIS2, True)
            click()
            self.assertEqual(self.kind.call_args.args[3], [NORMAL])
            self.kind.return_value = (NORMAL, True)
            self.reference.return_value = ("../bad", True)
            click()
            self.reference.return_value = ("TEST-7", True)
            self.target.return_value = ""
            click()
            self.confirm.assert_not_called()
            self.target.return_value = str(self.source.parent)
            self.confirm.return_value = False
            click()
            self.confirm.assert_called_once()
            self.window.scanner_page.scan_completed.emit(str(self.source))
            click()
            self.confirm.assert_called_once()
            export.assert_not_called()
        self.assertEqual(list(self.source.parent.iterdir()), [self.source])

    def test_report_changes_during_confirmation(self):
        from gui.pages.reports import BOTH

        click = self.report_import()
        self.kind.return_value = (BOTH, True)
        with patch("engines.report_engine.generate_reports") as export:
            for change in (
                lambda: self.window.config.update(enable_nis2=False),
                lambda: setattr(self.store, "return_value", [CUSTOMER | {"project": "Neu"}]),
                lambda: self.source.write_text("Anderer Inhalt", "utf8"),
                lambda: self.source.write_text(MULTI_HOST, "utf-8-sig"),
                lambda: self.window.set_active_customer(None),
            ):
                self.window.config["enable_nis2"] = True
                self.store.return_value = [CUSTOMER]
                self.source.write_text(MULTI_HOST, "utf8")
                self.confirm.side_effect = lambda *_: (change(), True)[1]
                click()
            self.assertEqual(self.confirm.call_count, 5)
            export.assert_not_called()
        self.assertEqual(list(self.source.parent.iterdir()), [self.source])

    def test_report_target_no_longer_local(self):
        from gui.pages.reports import NORMAL

        click = self.report_import()
        self.kind.return_value = (NORMAL, True)

        def disconnect(*args):
            self.drive.return_value = 4
            return True

        self.confirm.side_effect = disconnect
        with patch("engines.report_engine.generate_reports") as export:
            click()
            self.app.processEvents()
            self.confirm.assert_called_once()
            self.assertEqual(self.drive.call_count, 2)
            export.assert_not_called()
        self.warning.assert_called_once()
        self.info.assert_not_called()

    def test_report_engine_failure_is_not_retried(self):
        from gui.pages.reports import NORMAL

        click = self.report_import()
        self.kind.return_value = (NORMAL, True)
        with patch("engines.report_engine.generate_reports", side_effect=OSError("SYNTHETIC")) as export:
            click()
            self.app.processEvents()
            export.assert_called_once()
            self.confirm.assert_called_once()
        self.warning.assert_called_once()
        self.assertNotIn("SYNTHETIC", self.warning.call_args.args[2])
        self.info.assert_not_called()
        self.assertEqual(list(self.source.parent.iterdir()), [self.source])

    def test_report_nested_start(self):
        from gui.pages.reports import NORMAL

        click = self.report_import()
        self.kind.return_value = (NORMAL, True)
        page = self.window.report_page

        def nested(*args):
            event = Mock()
            self.window.closeEvent(event)
            event.ignore.assert_called_once()
            self.assertFalse(page.button.isEnabled())
            self.confirm.side_effect = None
            page.export()
            return True

        self.confirm.side_effect = nested
        with patch("engines.report_engine.generate_reports") as export:
            click()
            self.assertEqual(export.call_count, 1)
            self.confirm.assert_called_once()
            self.assertIn("gespeichert", page.status.text())
        self.window.clear_analysis()
        self.assertFalse(page.status.text())

    def test_report_retry_requires_fresh_confirmation(self):
        from gui.pages.reports import NORMAL

        click = self.report_import()
        self.kind.return_value = (NORMAL, True)
        page = self.window.report_page
        with patch("engines.report_engine.generate_reports", side_effect=[OSError(), None]) as export:
            click()
            self.assertIn("fehlgeschlagen", page.status.text())
            self.assertTrue(page.button.isEnabled())
            self.confirm.return_value = False
            click()
            self.assertIn("abgebrochen", page.status.text())
            export.assert_called_once()
            self.confirm.return_value = True
            self.reference.return_value = ("TEST-8", True)
            click()
            self.assertIn("TEST-8", self.confirm.call_args.args[1])
            self.assertEqual(export.call_count, 2)
            self.assertIn("gespeichert", page.status.text())
            for dialog in (self.kind, self.reference, self.target, self.confirm):
                self.assertEqual(dialog.call_count, 3)
            self.source.write_bytes(b"changed")
            click()
            self.assertEqual(self.confirm.call_count, 4)
            self.assertEqual(export.call_count, 2)
            self.assertIn("fehlgeschlagen", page.status.text())

    def test_same_address_alternating_gui(self):
        from gui.pages.reports import NORMAL, NIS2, BOTH
        from tests.test_customer_runs import CASES, check_run, write_source

        click = self.report_import()
        self.store.return_value = [case[0] for case in CASES]
        self.window.config["enable_ai"] = False
        seen = {}
        for kind, option in (("1", NORMAL), ("2", NIS2), ("3", BOTH)):
            for i, case in enumerate(CASES):
                customer, ref, marker, _, score = case
                self.window.set_active_customer(customer)
                self.assertFalse(self.page.assets)
                write_source(self.source, case)
                self.window.scanner_page.import_button.click()
                asset, = self.page.assets
                self.assertEqual((asset["ip"], asset["hostname"]), ("192.0.2.10", marker))
                result = self.window.current_analysis
                self.assertEqual(result["management_intelligence"]["score"], score)
                self.assertEqual(self.window.analysis_customer, customer)
                self.kind.return_value = (option, True)
                self.reference.return_value = (ref, True)
                click()
                prompt = self.confirm.call_args.args[1]
                for value in (customer["id"], customer["project"], ref, str(self.source)):
                    self.assertIn(value, prompt)
                check_run(self, self.source.parent, seen, case, CASES[1-i], kind)
        self.assertEqual(len(seen), 6)
        self.warning.assert_not_called()
