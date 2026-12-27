from html import unescape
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
from tests.test_stabilization import MULTI_HOST, ZERO_SCORE


HEADER = "Nmap scan report for 192.0.2.50\n"
PORTS = HEADER + "PORT STATE SERVICE VERSION\n"
MIXED = PORTS + "80/tcp open http OpenSSH 4.0\n21/tcp open ftp Synthetic\n" + HEADER + "OS details: Windows XP\n"


class EvidenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source = self.root / "synthetic.txt"

    def analyze(self, text: str) -> dict:
        self.source.write_text(text, encoding="utf-8")
        return run_analysis(self.source, {})

    def test_unknown_service_is_observation(self) -> None:
        result = self.analyze(PORTS + "1234/tcp open unknown Synthetic\n")
        self.assertEqual(result["findings"][0]["evidence_type"], "observation")
        self.assertEqual(result["analyzed_findings"][0]["risk"], "Nicht bewertet")
        self.assertIsNone(result["management_intelligence"]["score"])
        self.assertFalse(result["confirmed_findings"])

    def test_os_only_is_not_a_risk_finding(self) -> None:
        result = self.analyze(HEADER + "OS details: Windows XP\n")
        asset, = result["asset_inventory"]
        self.assertEqual(asset["os"], "Windows XP")
        self.assertEqual(asset["risk"], "Nicht bewertet")
        self.assertFalse(result["action_plan"])
        self.assertIsNone(result["management_intelligence"]["score"])

    def test_conflicting_banner_and_repeated_address(self) -> None:
        result = self.analyze(MIXED)
        self.assertFalse(result["confirmed_findings"])
        first, second = result["analyzed_findings"]
        self.assertEqual(first["version"], "OpenSSH 4.0")
        self.assertEqual(first["risk"], "Medium")
        self.assertIn("Widerspruch", first["evidence_limit"])
        self.assertEqual(second["evidence_type"], "hypothesis")
        self.assertEqual(second["host_id"], "192.0.2.50 [Block 1]")
        self.assertNotIn("pentest_hint", second)
        self.assertNotIn("attack_path", result["attack_paths"][0])
        self.assertIsNone(result["management_intelligence"]["score"])
        self.assertEqual({a["host_id"] for a in result["action_plan"]}, {second["host_id"]})

    def test_banner_does_not_establish_os_or_vulnerability(self) -> None:
        result = self.analyze(PORTS + "80/tcp open http Windows XP OpenSSH 4.0\n")
        self.assertEqual(result["management_intelligence"]["score"], 95)
        self.assertEqual(result["asset_inventory"][0]["risk"], "Medium")
        self.assertEqual(result["findings"][0]["version"], "Windows XP OpenSSH 4.0")
        self.assertFalse(result["confirmed_findings"])

    def test_index_boundaries_and_mixed_coverage(self) -> None:
        self.assertEqual(self.analyze(ZERO_SCORE)["management_intelligence"]["score"], 0)
        result = self.analyze(MULTI_HOST)
        summary = result["management_intelligence"]["summary"]
        self.assertEqual(result["management_intelligence"]["score"], 90)
        self.assertIn("2 von 3 Hostblöcken", summary)
        self.assertNotIn("stabil", summary)

    def test_gui_marks_limits(self) -> None:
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
        window.handle_analysis_completed(self.analyze(MIXED))
        window.asset_page.table.selectRow(0)
        details = window.asset_page.details.toPlainText()
        self.assertIn("Beobachtung", details)
        self.assertIn("Hypothese", details)
        self.assertIn("Hostblöcken", window.dashboard_page.summary.text())

    def test_no_active_links_or_images(self) -> None:
        from reportlab.lib.styles import getSampleStyleSheet
        from reporting.output_text import md, pdf_text

        value = '<img src="dummy.png"/> <a href="local">A</a> &amp;'
        with patch("reportlab.platypus.paraparser.ImageReader") as reader:
            paragraph = Paragraph(pdf_text(value), getSampleStyleSheet()["BodyText"])
            reader.assert_not_called()
        self.assertEqual(paragraph.getPlainText(), value)
        self.assertFalse(any(frag.link for frag in paragraph.frags))
        for text in (value, "https://example.invalid", "www.example.invalid", "![A](local)",
                     "1. Liste", "x@y.invalid", "A | B", "~~Text~~", "a_b"):
            with self.subTest(text=text):
                self.assertNotEqual(md(text), text)
                self.assertEqual(unescape(md(text)), text)

    def test_literal_report_text(self) -> None:
        from engines.report_engine import generate_reports, prepare_report_paths

        result = self.analyze(MULTI_HOST)
        name = "A&B <b>Text</b> &lt; " + "x" * 600 + " Ende"
        result["target_info"]["hostname"] = name
        result["nis2_mapping"] = {"<i>Test</i>": [name]}
        banner = "![Bild](lokal) **Text** " + chr(96) + "Code" + chr(96) + "\n## Extra"
        result["analyzed_findings"][0]["version"] = banner
        paths = prepare_report_paths(self.root, "history")
        paragraphs = []

        def capture(value, style):
            paragraph = Paragraph(value, style)
            paragraphs.append(paragraph.getPlainText())
            return paragraph

        with (
            patch("builtins.print"),
            patch("reporting.security_pdf_report.Paragraph", side_effect=capture),
            patch("compliance.nis2_pdf_report.Paragraph", side_effect=capture),
        ):
            generate_reports(dict(create_normal_report=True, create_nis2_report=True), paths, result, {})
        md = Path(paths["markdown_output_path"]).read_text(encoding="utf-8")
        with self.subTest(output="Markdown"):
            self.assertNotRegex(md, r"<b>|!\[Bild\]|\n## Extra|\*\*Text\*\*")
            self.assertIn(name, unescape(md))
            self.assertIn(banner, unescape(md))
            self.assertIn("## 1. Management Summary", md)
        with self.subTest(output="PDF"):
            self.assertGreaterEqual(paragraphs.count(name), 2)
            self.assertIn("- " + name, paragraphs)
            self.assertIn("<i>Test</i>", paragraphs)

    def test_cli_markdown_and_both_pdfs(self) -> None:
        self.analyze(MIXED)
        config = dict(scan_directory=self.root, scan_file=self.source.name,
                      report_directory=self.root, history_directory="history")
        with (
            patch.object(cli, "load_config", return_value=config),
            patch("builtins.input", side_effect=["3", "1", "3"]),
            patch("builtins.print") as output,
            patch("reporting.security_pdf_report.Paragraph", wraps=Paragraph) as security,
            patch("compliance.nis2_pdf_report.Paragraph", wraps=Paragraph) as nis2,
        ):
            self.assertIsNone(cli.main())
        path, = (self.root / "history").glob("run_*/*.md")
        markdown = path.read_text(encoding="utf-8")
        for text in (markdown, str(output.call_args_list), *(str(pdf.call_args_list) for pdf in (security, nis2))):
            self.assertIn("Beobachtung", text)
            self.assertIn("Hypothese", text)
            self.assertIn("keine Schwachstelle", text)
            self.assertNotRegex(text.lower(), r"exploit|brute force|angreiferpfad|attack path|cve-")
        for pdf in (security, nis2):
            self.assertIn("Widerspruch", str(pdf.call_args_list))
        self.assertIn("Widerspruch", markdown)
        self.assertIn("192.0.2.50 [Block 1]", unescape(markdown))
        self.assertNotIn("Verbesserungspotenzial", markdown)
