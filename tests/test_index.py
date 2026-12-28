import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtWidgets import QApplication
from reportlab.platypus import Paragraph

import main as cli
from engines.analysis_engine import run_analysis
from gui.main_window import MainWindow
from tests.test_stabilization import DISCOVERY, MULTI_HOST, ZERO_SCORE


def block(ip: str, service: str) -> str:
    return f"Nmap scan report for {ip}\nPORT STATE SERVICE\n22/tcp open {service}\n"


SSH = block("192.0.2.1", "ssh")
DUPLICATE = SSH + block("192.0.2.1", "http")


class IndexTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source = self.root / "synthetic.txt"

    def analyze(self, text: str) -> dict:
        self.source.write_text(text, encoding="utf-8")
        return run_analysis(self.source, {})

    def test_service_floor_and_stronger_host_rule(self) -> None:
        for name, risk, score in (
            ("SSH", "Medium", 95), ("http", "Medium", 95), ("smb", "High", 90),
            ("rlogin", "High", 90), ("rexec", "High", 90), ("telnet", "Critical", 80),
        ):
            with self.subTest(service=name):
                data = self.analyze(block("192.0.2.1", name))
                host, = data["asset_inventory"]
                self.assertEqual(host["risk"], risk)
                self.assertEqual(data["management_intelligence"]["score"], score)
                self.assertTrue(host["risk_reasons"])
                self.assertFalse(data["confirmed_findings"])

    def test_highest_only_once_per_host(self) -> None:
        for text in (SSH + "23/tcp open ftp\n24/tcp open ftp\n",
                     block("192.0.2.1", "ftp") + "22/tcp open ssh\n"):
            result = self.analyze(text)
            index = result["management_intelligence"]
            self.assertEqual(index["score"], 90)
            self.assertEqual(len(index["deductions"]), 1)
            self.assertIsNone(index.get("potential_score"))
            self.assertIsNone(index.get("improvement_potential"))
            self.assertTrue(all(a.get("security_gain") is None for a in result["executive_actions"]))

    def test_no_aggregate_for_ambiguous_addresses(self) -> None:
        for text in (DUPLICATE, block("2001:db8::1", "ssh") + block("2001:0db8::1", "ssh")):
            result = self.analyze(text)
            index = result["management_intelligence"]
            self.assertIsNone(index["score"])
            self.assertIn("mehrfach", index["summary"])
            self.assertEqual(index["deductions"], [])
            self.assertEqual(len(result["findings"]), 2)
            self.assertEqual(len(result["asset_inventory"]), 2)
            self.assertEqual(len(result["action_plan"]), 2)

    def test_missing_identity_prevents_aggregation(self) -> None:
        result = self.analyze(block("Unbekannt", "ssh"))
        index = result["management_intelligence"]
        self.assertIsNone(index["score"])
        self.assertIn("Hostadresse", index["summary"])
        self.assertEqual(len(result["analyzed_findings"]), 1)

    def test_coverage_and_floor(self) -> None:
        for text, score, assessed, missing in (
            (DISCOVERY, None, 0, 2), (block("192.0.2.1", "unknown"), None, 0, 1),
            (MULTI_HOST, 90, 2, 1), (ZERO_SCORE, 0, 5, 0),
            (ZERO_SCORE + SSH, 0, 6, 0),
        ):
            with self.subTest(score=score, total=assessed + missing):
                index = self.analyze(text)["management_intelligence"]
                self.assertEqual(index["score"], score)
                self.assertEqual(index["assessed"], assessed)
                self.assertEqual(index["unassessed"], missing)
                self.assertIn(f"{missing} nicht bewertbar", index["summary"])

    def test_same_index_across_views(self) -> None:
        with patch.dict(os.environ, {"QT_QPA_PLATFORM": "offscreen"}):
            app = QApplication.instance() or QApplication([])
        with (
            patch("gui.main_window.load_config", return_value={}),
            patch("gui.pages.customers.get_customers", return_value=[]),
            patch("gui.pages.scanner.get_scan_information", return_value={}),
        ):
            window = MainWindow()
        self.addCleanup(app.processEvents)
        self.addCleanup(window.close)
        for folder, text, label in (("mixed", MULTI_HOST, "90/100"), ("duplicate", DUPLICATE, "Nicht bewertbar")):
            data = self.analyze(text)
            index = data["management_intelligence"]
            window.handle_analysis_completed(data)
            self.assertEqual(window.dashboard_page.metrics["score"].text(), label)
            config = dict(scan_directory=self.root, scan_file=self.source.name,
                          report_directory=self.root, history_directory=folder)
            with (
                patch.object(cli, "load_config", return_value=config),
                patch("builtins.input", side_effect=["3", "1", "1"]),
                patch("builtins.print") as output,
                patch("reporting.security_pdf_report.Paragraph", wraps=Paragraph) as pdf,
            ):
                self.assertIsNone(cli.main())
            path, = (self.root / folder).glob("run_*/report.md")
            markdown = path.read_text(encoding="utf-8")
            paragraphs = [call.args[0] for call in pdf.call_args_list]
            self.assertIn(label, str(output.call_args_list))
            self.assertIn(label.replace("/", " / "), markdown)
            self.assertIn(label.replace("/", " / "), paragraphs)
            summary = index["summary"]
            self.assertIn("Regelversion 1.1", summary)
            self.assertEqual(window.dashboard_page.summary.text(), summary)
            self.assertIn(summary, str(output.call_args_list))
            self.assertIn(summary, markdown)
            self.assertIn(summary, paragraphs)
