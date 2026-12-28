import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from reportlab.platypus import Paragraph

import main as cli
from engines.analysis_engine import run_analysis
from gui.workers.analysis_worker import AnalysisWorker


HEADER = b"Nmap scan report for 192.0.2.1\nPORT STATE SERVICE\n"


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.path = self.root / "synthetic.txt"
        config = dict(scan_directory=self.root, scan_file=self.path.name,
                      report_directory=self.root, history_directory="history")
        self.enterContext(patch.object(cli, "load_config", return_value=config))
        self.output = self.enterContext(patch("builtins.print"))

    def execute(self):
        with patch("builtins.input", side_effect=["3", "1", "3"]):
            return cli.main()

    def test_cli_rejects_invalid_input(self):
        for data, message in (
            (b"", "leer"),
            (HEADER + b"\xff", "UTF-8"),
            (HEADER + b"x" * 8193, "Zeile"),
            (HEADER + b"\n" * 20000, "Zeilen"),
            (HEADER + b"x" * (4 * 1024 * 1024), "Dateigröße"),
            (HEADER + b"wrong/tcp open http", "Port"),
            (HEADER + b"0/tcp open ssh", "Port"),
            (HEADER + b"65536/tcp open ftp", "Port"),
        ):
            with self.subTest(message=message, size=len(data)):
                self.path.write_bytes(data)
                self.output.reset_mock()
                with patch.object(cli, "generate_reports") as export:
                    self.assertEqual(self.execute(), 1)
                    export.assert_not_called()
                self.assertIn(message, str(self.output.call_args_list))
                self.assertFalse((self.root / "history").exists())

    def test_gui_worker_reports_line_error(self):
        self.path.write_bytes(HEADER + b"1/tcp open http\n-1/tcp open ssh")
        worker = AnalysisWorker(str(self.path), {})
        errors, results = [], []
        worker.analysis_failed.connect(errors.append)
        worker.analysis_completed.connect(results.append)
        worker.run()
        self.assertFalse(results)
        self.assertIn("Zeile 4", errors[0])

    def test_unsupported_rows_are_visible(self):
        self.path.write_bytes(HEADER + b"53/udp open domain\n22/tcp open|filtered ssh\n80/tcp open\n")
        result = run_analysis(self.path, {})
        self.assertIsNone(result["management_intelligence"]["score"])
        self.assertFalse(result["analyzed_findings"])
        with (
            patch("reporting.security_pdf_report.Paragraph", wraps=Paragraph) as pdf,
            patch("compliance.nis2_pdf_report.Paragraph", wraps=Paragraph) as nis2,
        ):
            self.assertIsNone(self.execute())
        path, = self.root.glob("history/run_*/report.md")
        for text in (path.read_text("utf-8"), str(self.output.call_args_list),
                     str(pdf.call_args_list), str(nis2.call_args_list)):
            self.assertIn("Importgrenze", text)

    def test_exact_limits_and_growth(self):
        from parsing.import_limits import MAX_BYTES, MAX_LINE_BYTES, MAX_LINES, read_import

        line = b"x" * (MAX_LINE_BYTES - 1) + b"\n"
        self.path.write_bytes(line * (MAX_BYTES // MAX_LINE_BYTES))
        self.assertEqual(len(read_import(self.path)), MAX_BYTES)
        previous = self.path.stat()
        with self.path.open("ab") as stream:
            stream.write(b"x")
        with patch.object(Path, "stat", return_value=previous):
            with self.assertRaisesRegex(ValueError, "Dateigröße"):
                read_import(self.path)
        self.path.write_bytes(b"\n" * MAX_LINES)
        self.assertEqual(len(read_import(self.path)), MAX_LINES)

    def test_mixed_input_only_scores_supported_rows(self):
        self.path.write_bytes(HEADER + b"80/tcp open http\n21/udp open ftp\n")
        result = run_analysis(self.path, {})
        self.assertEqual([row["service"] for row in result["analyzed_findings"]], ["http"])
        self.assertIn("Importgrenze", result["management_intelligence"]["summary"])

    def test_port_boundaries(self):
        self.path.write_bytes(HEADER + b"1/tcp open ssh\n65535/tcp open http")
        self.assertEqual(len(run_analysis(self.path, {})["analyzed_findings"]), 2)
