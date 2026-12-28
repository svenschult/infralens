import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtWidgets import QApplication
from reportlab.platypus import Paragraph

import main as cli
from gui.main_window import MainWindow
from tests.test_stabilization import MULTI_HOST


A = dict(id="a" * 32, company="Beispiel", project="Projekt", notes=["Privatmarker"])
B = dict(id="b" * 32, company="Beispiel", project="Projekt")


class AssignmentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source = self.root / "synthetic.txt"
        self.source.write_text(MULTI_HOST, encoding="utf-8")
        self.history = self.root / "history"
        config = dict(scan_directory=self.root, scan_file=self.source.name,
                      report_directory=self.root, history_directory="history")
        self.enterContext(patch.object(cli, "load_config", return_value=config))
        self.enterContext(patch("builtins.print"))
        self.customers = self.enterContext(patch("customers.customer_manager.load_customers",
                                                  return_value=[A, B]))

    def execute(self, *answers):
        with patch("builtins.input", side_effect=answers):
            return cli.main()

    def test_invalid_choice_never_falls_back_to_unassigned(self) -> None:
        for answers in (("x", "1", "1"), ("1", "9", "1", "1")):
            with self.subTest(answers=answers):
                self.assertEqual(self.execute(*answers), 1)
                self.assertFalse(self.history.exists())

    def test_invalid_or_ambiguous_id(self) -> None:
        for records in ([A, A.copy()], [A | {"id": "../wrong"}], [A | {"id": ""}]):
            with self.subTest(records=records):
                self.customers.return_value = records
                self.assertEqual(self.execute("1", "1", "1", "1"), 1)
                self.assertFalse(self.history.exists())

    def test_two_customers_same_names_separate_runs(self) -> None:
        for choice, selected, other in (("1", A, B), ("2", B, A)):
            self.source.write_text(MULTI_HOST.replace("Synthetic HTTP", "Input-" + choice),
                                   encoding="utf-8")
            with (
                patch("reporting.security_pdf_report.Paragraph", wraps=Paragraph) as security,
                patch("compliance.nis2_pdf_report.Paragraph", wraps=Paragraph) as nis2,
            ):
                self.assertIsNone(self.execute("1", choice, "1", "3", "REF-7", "ja"))
            folder, = self.history.glob(f"run_*{selected['id']}*")
            text = (folder / "report.md").read_text(encoding="utf-8")
            self.assertIn("Input-" + choice, text)
            for content in (text, str(security.call_args_list), str(nis2.call_args_list)):
                self.assertIn(selected["id"], content)
                self.assertIn("REF-7", content)
                self.assertIn(folder.name.split("_")[-1], content)
                self.assertNotIn(other["id"], content)
                self.assertNotIn("Privatmarker", content)
        self.assertEqual(len(list(self.history.iterdir())), 2)

    def test_unassigned_is_explicit(self) -> None:
        self.assertIsNone(self.execute("3", "1", "1"))
        self.customers.assert_not_called()
        path, = self.history.glob("run_*/report.md")
        self.assertIn("Ohne Auftraggeber", path.read_text(encoding="utf-8"))

    def test_missing_reference_or_declined_confirmation(self) -> None:
        for reference, reply in (("", "ja"), ("../fremd", "ja"), ("REF-7", "nein")):
            with self.subTest(reference=reference):
                self.assertEqual(self.execute("1", "1", "1", "1", reference, reply), 1)
                self.assertFalse(self.history.exists())

    def test_project_changed_before_export(self) -> None:
        self.customers.side_effect = [[A], [A | {"project": "Geändert"}]]
        self.assertEqual(self.execute("1", "1", "1", "3", "REF-7", "ja"), 1)
        self.assertFalse(self.history.exists())

    def test_mismatched_export_target(self) -> None:
        from engines.report_engine import generate_reports, prepare_report_paths
        from reporting.assignment import ReportAssignment

        context = {"assignment": ReportAssignment(A["id"], "REF-7")}
        selection = dict(create_normal_report=True, create_nis2_report=False)
        for target in (None, ReportAssignment(B["id"], "REF-7"), ReportAssignment(A["id"], "REF-8")):
            with self.subTest(target=target):
                paths = prepare_report_paths(self.root, "history", assignment=target)
                with self.assertRaisesRegex(ValueError, "Zuordnung"):
                    generate_reports(selection, paths, {"scan_context": context}, context)
                self.assertFalse(list(self.history.iterdir()))

    def test_source_changed_during_report_selection(self) -> None:
        select = cli.select_report_types

        def change(*args):
            self.source.write_text(MULTI_HOST.replace("Synthetic HTTP", "Different HTTP"), encoding="utf-8")
            return select(*args)

        with patch.object(cli, "select_report_types", side_effect=change):
            self.assertEqual(self.execute("1", "1", "1", "1", "REF-7", "ja"), 1)
        self.assertFalse(self.history.exists())

    def test_source_replaced_after_confirmation(self) -> None:
        confirm = cli.confirm_assignment

        def replace(*args):
            assignment = confirm(*args)
            other = self.root / "other.txt"
            other.write_text(MULTI_HOST.replace("Synthetic HTTP", "Different HTTP"), encoding="utf-8")
            other.replace(self.source)
            return assignment

        with patch.object(cli, "confirm_assignment", side_effect=replace):
            self.assertEqual(self.execute("1", "1", "1", "1", "REF-7", "ja"), 1)
        self.assertFalse(self.history.exists())

    def test_missing_or_invalid_source_stops_export(self) -> None:
        confirm = cli.confirm_assignment

        def remove(*args):
            assignment = confirm(*args)
            self.source.unlink()
            return assignment

        with patch.object(cli, "confirm_assignment", side_effect=remove):
            self.assertEqual(self.execute("1", "1", "1", "1", "REF-7", "ja"), 1)
        self.source.write_bytes(bytes([255]))
        self.assertEqual(self.execute("1", "1", "1", "1", "REF-7", "ja"), 1)
        self.assertFalse(self.history.exists())

    def test_late_write_cannot_change_parsed_content(self) -> None:
        analyze = cli.run_analysis

        def change(**kwargs):
            self.source.write_text(MULTI_HOST.replace("Synthetic HTTP", "Different HTTP"), encoding="utf-8")
            return analyze(**kwargs)

        with patch.object(cli, "run_analysis", side_effect=change):
            self.assertIsNone(self.execute("1", "1", "1", "1", "REF-7", "ja"))
        path, = self.history.glob("run_*/report.md")
        text = path.read_text(encoding="utf-8")
        self.assertTrue("Synthetic HTTP" in text and "Different HTTP" not in text)
        self.assertIn("Different HTTP", self.source.read_text(encoding="utf-8"))

    def test_gui_clears_analysis_on_project_change(self) -> None:
        with patch.dict(os.environ, {"QT_QPA_PLATFORM": "offscreen"}):
            app = QApplication.instance() or QApplication([])
        with (
            patch("gui.main_window.load_config", return_value={}),
            patch("gui.pages.customers.get_customers", return_value=[A, B]),
            patch("gui.pages.scanner.get_scan_information", return_value={}),
        ):
            window = MainWindow()
        self.addCleanup(app.processEvents)
        self.addCleanup(window.close)
        window.set_active_customer(A)
        window.current_analysis = {"test": True}
        window.set_active_customer(A | {"project": "Anderes Projekt"})
        self.assertIsNone(window.current_analysis)
