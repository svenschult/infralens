import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import main as cli
from engines.analysis_engine import run_analysis
from engines.report_engine import generate_reports, prepare_report_paths
from tests.test_stabilization import MULTI_HOST


BOTH = {"create_normal_report": True, "create_nis2_report": True}


class ReportProtectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.history = self.root / "history"
        self.source = self.root / "synthetic.txt"
        self.context = {"scanner_ip": "Unbekannt"}
        self.output = self.enterContext(patch("builtins.print"))
        clock = self.enterContext(patch("engines.report_engine.datetime"))
        clock.now.return_value = datetime(2026, 1, 1, 12, 0)
        self.enterContext(patch("tempfile.tempdir", str(self.root)))
        self.analysis = self.analyze("alpha")

    def analyze(self, marker: str) -> dict:
        self.source.write_text(MULTI_HOST.replace("example.test", marker + ".test"), encoding="utf-8")
        return run_analysis(self.source, self.context)

    def paths(self) -> dict:
        return prepare_report_paths(self.root, "history")

    def test_parallel_exports_same_time(self) -> None:
        first, second = self.paths(), self.paths()
        self.assertEqual(first["timestamp"], second["timestamp"])
        self.assertNotEqual(first["markdown_output_path"], second["markdown_output_path"])
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(generate_reports, BOTH, paths, data, self.context)
                    for paths, data in ((first, self.analysis), (second, self.analyze("beta")))]
            for job in jobs:
                job.result()
        self.assertEqual(set(self.history.iterdir()), {Path(first["run_dir"]), Path(second["run_dir"])})
        for folder in self.history.iterdir():
            self.assertEqual(len(list(folder.iterdir())), 3)
        for paths, own, other in ((first, "alpha", "beta"), (second, "beta", "alpha")):
            text = Path(paths["markdown_output_path"]).read_text(encoding="utf-8")
            self.assertIn(own + ".test", text)
            self.assertNotIn(other + ".test", text)
            for key in ("security_pdf_path", "nis2_pdf_path"):
                self.assertTrue(Path(paths[key]).read_bytes().startswith(b"%PDF-"))
        self.assertFalse(list(self.root.rglob("*.png")))

    def test_existing_run_is_preserved(self) -> None:
        for empty in (True, False):
            with self.subTest(empty=empty):
                paths = self.paths()
                previous = Path(paths["run_dir"])
                previous.mkdir()
                if not empty:
                    (previous / "old.md").write_bytes(b"existing")
                with self.assertRaises(FileExistsError):
                    generate_reports(BOTH, paths, self.analysis, self.context)
                if empty:
                    self.assertEqual(list(previous.iterdir()), [])
                else:
                    self.assertEqual((previous / "old.md").read_bytes(), b"existing")
                self.output.assert_not_called()
                self.assertFalse(list(self.history.glob(".infralens-*")))

    def test_publish_once_with_all_files_and_keep_flat_history(self) -> None:
        paths = self.paths()
        previous = self.history / "report_old.md"
        previous.write_bytes(b"existing")
        expected = {Path(value).name for key, value in paths.items() if key.endswith("_path")}
        rename = os.rename

        def observe(source, target):
            self.assertEqual(Path(source).parent, self.history)
            self.assertEqual(Path(target), Path(paths["run_dir"]))
            self.assertFalse(Path(target).exists())
            self.assertEqual({item.name for item in Path(source).iterdir()}, expected)
            self.output.assert_not_called()
            rename(source, target)
            self.assertEqual({item.name for item in Path(target).iterdir()}, expected)

        with patch("engines.report_engine.os.rename", side_effect=observe) as publish:
            generate_reports(BOTH, paths, self.analysis, self.context)
        publish.assert_called_once()
        self.assertEqual(previous.read_bytes(), b"existing")
        self.assertEqual(set(self.history.iterdir()), {previous, Path(paths["run_dir"])})

    def test_reject_unexpected_files_and_empty_output(self) -> None:
        def extra_file(*args, **kwargs):
            output = Path(args[-1])
            output.write_bytes(b"synthetic")
            (output.parent / "rest.tmp").touch()

        for writer in (extra_file, lambda *args, **kwargs: Path(args[-1]).touch()):
            with self.subTest(writer=writer), patch(
                "engines.report_engine.create_nis2_pdf_report", side_effect=writer
            ):
                with self.assertRaises(OSError):
                    generate_reports(BOTH, self.paths(), self.analysis, self.context)
                self.assertEqual(list(self.history.iterdir()), [])
                self.output.assert_not_called()

    def test_failed_and_cancelled_export(self) -> None:
        previous = self.root / "earlier.md"
        previous.write_text("existing", encoding="utf-8")
        for error in (OSError, KeyboardInterrupt):
            with self.subTest(error=error), patch(
                "compliance.nis2_pdf_report.SimpleDocTemplate.build", side_effect=error
            ):
                with self.assertRaises(error):
                    generate_reports(BOTH, self.paths(), self.analysis, self.context)
                self.assertEqual(list(self.history.iterdir()), [])
                self.assertFalse(list(self.root.rglob("*.png")))
                self.assertEqual(previous.read_text(encoding="utf-8"), "existing")
                self.output.assert_not_called()

    def test_simultaneous_failure_keeps_complete_run(self) -> None:
        good, bad = self.paths(), self.paths()
        rename = os.rename

        def interrupt_before_publish(source, target):
            if target == Path(bad["run_dir"]):
                raise KeyboardInterrupt
            rename(source, target)

        with patch("engines.report_engine.os.rename", side_effect=interrupt_before_publish):
            with ThreadPoolExecutor(max_workers=2) as pool:
                jobs = [pool.submit(generate_reports, BOTH, paths, self.analysis, self.context)
                        for paths in (good, bad)]
                jobs[0].result()
                with self.assertRaises(KeyboardInterrupt):
                    jobs[1].result()
        self.assertEqual(list(self.history.iterdir()), [Path(good["run_dir"])])
        self.assertEqual(len(list(Path(good["run_dir"]).iterdir())), 3)
        self.assertNotIn(bad["run_id"], str(self.output.call_args_list))

    def test_only_nis2_and_missing_outputs(self) -> None:
        selection = {"create_normal_report": False, "create_nis2_report": True}
        paths = self.paths()
        with patch("engines.report_engine.create_nis2_pdf_report"):
            with self.assertRaises(OSError):
                generate_reports(selection, paths, self.analysis, self.context)
        self.output.assert_not_called()
        self.assertFalse(list(self.history.iterdir()))
        generate_reports(selection, paths, self.analysis, self.context)
        self.assertEqual(list(Path(paths["run_dir"]).iterdir()), [Path(paths["nis2_pdf_path"])])

    def test_rename_denied_keeps_history_unchanged(self) -> None:
        paths = self.paths()
        previous = self.history / "old.md"
        previous.write_bytes(b"existing")
        with (
            patch("engines.report_engine.os.rename", side_effect=PermissionError),
            self.assertRaises(PermissionError),
        ):
            generate_reports(BOTH, paths, self.analysis, self.context)
        self.assertEqual(list(self.history.iterdir()), [previous])
        self.assertEqual(previous.read_bytes(), b"existing")
        self.output.assert_not_called()

    def test_cli_failure_does_not_claim_success(self) -> None:
        config = dict(scan_directory=self.root, scan_file=self.source.name,
                      report_directory=self.root, history_directory="history")
        with (
            patch.object(cli, "load_config", return_value=config),
            patch("builtins.input", side_effect=["3", "1", "1"]),
            patch("engines.report_engine.create_security_pdf_report", side_effect=OSError("marker")),
        ):
            self.assertEqual(cli.main(), 1)
        messages = str(self.output.call_args_list)
        self.assertIn("Export fehlgeschlagen", messages)
        self.assertNotIn("marker", messages)
        self.assertNotIn("Vorgang abgeschlossen", messages)
        self.assertEqual(list(self.history.iterdir()), [])
