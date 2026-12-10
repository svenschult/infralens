import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main as cli
from PySide6.QtWidgets import QApplication
from reportlab.platypus import Paragraph

from engines.analysis_engine import run_analysis
from engines.report_engine import generate_reports, prepare_report_paths
from gui.main_window import MainWindow
from gui.workers.analysis_worker import AnalysisWorker
from parsing.nmap_parser import parse_target_info


DISCOVERY = """Nmap scan report for 192.0.2.10
Host is up.
Nmap scan report for 192.0.2.11
Host is up.
"""

MULTI_HOST = """Nmap scan report for example.test (192.0.2.10)
Host is up.
PORT   STATE SERVICE VERSION
80/tcp open  http    Synthetic HTTP
MAC Address: 02:00:00:00:00:10
OS details: Synthetic Linux
Nmap scan report for second.example.test (192.0.2.11)
Host is up.
PORT   STATE SERVICE VERSION
22/tcp open  ssh     Synthetic SSH
MAC Address: 02:00:00:00:00:11
OS details: Synthetic Unix
Nmap scan report for 192.0.2.12
Host is up.
"""

NO_OPEN_PORTS = """Nmap scan report for 192.0.2.10
Host is up.
PORT    STATE    SERVICE
21/tcp  closed   ftp
23/tcp  filtered telnet
80/tcp  open|filtered http
"""

ZERO_SCORE = "".join(
    f"Nmap scan report for 192.0.2.{host}\n"
    "PORT   STATE SERVICE\n"
    "80/tcp open  http\n"
    "OS details: Windows XP\n"
    for host in range(20, 25)
)


class StabilizationTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.scan_path = self.root / "synthetic.txt"
        self.context = {"scanner_ip": "192.0.2.254"}

    def analyze(self, content: str) -> dict | None:
        self.scan_path.write_text(content, encoding="utf-8")
        return run_analysis(self.scan_path, self.context)

    def test_discovery_produces_inventory_without_score(self) -> None:
        analysis = self.analyze(DISCOVERY)

        self.assertEqual(analysis["findings"], [])
        self.assertEqual(
            {asset["ip"] for asset in analysis["asset_inventory"]},
            {"192.0.2.10", "192.0.2.11"},
        )
        self.assertTrue(all(
            asset["risk"] == "Nicht bewertet"
            for asset in analysis["asset_inventory"]
        ))
        intelligence = analysis["management_intelligence"]
        for field in ("score", "potential_score", "improvement_potential"):
            self.assertIsNone(intelligence[field])
        self.assertEqual(intelligence["level"], "Nicht bewertbar")

    def test_non_open_ports_are_observations_without_risk_findings(self) -> None:
        analysis = self.analyze(NO_OPEN_PORTS)

        self.assertEqual(
            [finding["state"] for finding in analysis["findings"]],
            ["closed", "filtered", "open|filtered"],
        )
        self.assertEqual(analysis["analyzed_findings"], [])
        self.assertEqual(analysis["action_plan"], [])
        self.assertEqual(analysis["asset_inventory"][0]["risk"], "Nicht bewertet")
        self.assertIsNone(analysis["management_intelligence"]["score"])

    def test_empty_scan_has_no_analysis(self) -> None:
        self.assertIsNone(self.analyze(""))

    def test_discovery_can_be_exported_without_score(self) -> None:
        analysis = self.analyze(DISCOVERY)
        paths = prepare_report_paths(self.root, "history")
        selection = {"create_normal_report": True, "create_nis2_report": True}

        with (
            patch("reporting.report_charts.create_temp_chart_path", side_effect=lambda name: str(self.root / name)),
            patch("reporting.security_pdf_report.Paragraph", wraps=Paragraph) as pdf_paragraph,
            patch("builtins.print"),
        ):
            generate_reports(selection, paths, analysis, self.context, enable_ai=False)

        markdown = Path(paths["markdown_output_path"]).read_text(encoding="utf-8")
        self.assertIn("Nicht bewertbar", markdown)
        self.assertNotIn("100 / 100", markdown)
        self.assertNotIn("Verbesserungspotenzial", markdown)
        pdf_text = [call.args[0] for call in pdf_paragraph.call_args_list]
        self.assertIn("Nicht bewertbar", pdf_text)
        self.assertNotIn("Verbesserungspotenzial", pdf_text)
        self.assertTrue(Path(paths["security_pdf_path"]).read_bytes().startswith(b"%PDF-"))
        self.assertTrue(Path(paths["nis2_pdf_path"]).read_bytes().startswith(b"%PDF-"))

    def test_multiple_hosts_keep_metadata_and_findings_separate(self) -> None:
        analysis = self.analyze(MULTI_HOST)

        self.assertEqual(analysis["target_info"], {
            "ip": "192.0.2.10",
            "hostname": "example.test",
            "os": "Synthetic Linux",
            "mac": "02:00:00:00:00:10",
        })
        self.assertEqual(parse_target_info(self.scan_path), analysis["target_info"])
        self.assertEqual(
            [(finding["host_ip"], finding["port"]) for finding in analysis["analyzed_findings"]],
            [("192.0.2.10", "80/tcp"), ("192.0.2.11", "22/tcp")],
        )
        self.assertEqual(
            [service["port"] for service in analysis["host_inventory"]["open_services"]],
            ["80/tcp"],
        )
        assets = {asset["ip"]: asset for asset in analysis["asset_inventory"]}
        self.assertEqual(assets["192.0.2.11"]["hostname"], "second.example.test")
        self.assertEqual(assets["192.0.2.11"]["mac"], "02:00:00:00:00:11")
        self.assertEqual(assets["192.0.2.11"]["os"], "Synthetic Unix")
        self.assertEqual(assets["192.0.2.12"]["hostname"], "Unbekannt")
        self.assertEqual(assets["192.0.2.12"]["mac"], "Unbekannt")
        self.assertEqual(assets["192.0.2.12"]["os"], "Unbekannt")
        self.assertTrue(any(
            "192.0.2.11" in item and "22/tcp" in item
            for item in analysis["nis2_mapping"]["Access Control"]
        ))

    def test_markdown_export_honors_ai_switch(self) -> None:
        analysis = self.analyze(MULTI_HOST)
        paths = prepare_report_paths(self.root, "history")
        selection = {"create_normal_report": True, "create_nis2_report": False}

        with (
            patch("reporting.markdown_report.generate_ai_explanation", return_value="Testantwort") as explain,
            patch("engines.report_engine.create_security_pdf_report"),
            patch("builtins.print"),
        ):
            generate_reports(selection, paths, analysis, self.context, enable_ai=False)
            explain.assert_not_called()
            markdown = Path(paths["markdown_output_path"]).read_text(encoding="utf-8")
            self.assertNotIn("KI-Erklärung", markdown)
            self.assertIn("Host: 192.0.2.11", markdown)

            generate_reports(selection, paths, analysis, self.context, enable_ai=True)
            self.assertEqual(explain.call_count, 2)

    def test_cli_exports_with_ai_disabled(self) -> None:
        config = {
            "scan_directory": self.root,
            "scan_file": self.scan_path.name,
            "report_directory": self.root,
            "history_directory": "history",
            "enable_ai": False,
        }
        for name, scan_text, cli_score, report_score in (
            ("discovery", DISCOVERY, "Nicht bewertbar", "Nicht bewertbar"),
            ("mehrhost", MULTI_HOST, "95/100", "95 / 100"),
            ("null-punkte", ZERO_SCORE, "0/100", "0 / 100"),
        ):
            with self.subTest(scan=name):
                config["history_directory"] = name
                self.scan_path.write_text(scan_text, encoding="utf-8")
                with (
                    patch.object(cli, "load_config", return_value=config),
                    patch.object(cli, "create_scan_context", return_value=self.context),
                    patch.object(cli, "select_customer"),
                    patch.object(cli, "select_scan_source", return_value=self.scan_path),
                    patch.object(cli, "select_report_types", return_value={
                        "create_normal_report": True, "create_nis2_report": True,
                    }),
                    patch("engines.runtime_engine.run_dependency_check"),
                    patch("engines.runtime_engine.setup_ai") as setup_ai,
                    patch("reporting.markdown_report.generate_ai_explanation") as explain,
                    patch("requests.sessions.Session.request") as request,
                    patch("reporting.report_charts.create_temp_chart_path",
                          side_effect=lambda filename: str(self.root / filename)),
                    patch("reporting.security_pdf_report.Paragraph", wraps=Paragraph) as pdf_paragraph,
                    patch("builtins.print") as output,
                ):
                    cli.main()

                setup_ai.assert_not_called()
                explain.assert_not_called()
                request.assert_not_called()
                self.assertTrue(any(
                    f"InfraLens Security Index: {cli_score}" in call.args[0]
                    for call in output.call_args_list
                ))
                markdown_path, = (self.root / name).glob("*.md")
                markdown = markdown_path.read_text(encoding="utf-8")
                self.assertIn(f"**{report_score}**", markdown)
                self.assertNotIn("KI-Erklärung", markdown)
                self.assertIn(report_score, [call.args[0] for call in pdf_paragraph.call_args_list])

    def test_gui_displays_worker_results_with_and_without_score(self) -> None:
        with patch.dict(os.environ, {"QT_QPA_PLATFORM": "offscreen"}):
            app = QApplication.instance() or QApplication([])
        with (
            patch("gui.main_window.load_config", return_value={}),
            patch("gui.pages.customers.get_customers", return_value=[]),
            patch("gui.pages.scanner.get_scan_information", return_value={}),
        ):
            window = MainWindow()
        self.addCleanup(window.close)
        self.addCleanup(app.processEvents)

        for scan_text, score_label, count in (
            (MULTI_HOST, "95/100", 3),
            (ZERO_SCORE, "0/100", 5),
            (DISCOVERY, "Nicht bewertbar", 2),
        ):
            with self.subTest(score=score_label):
                self.scan_path.write_text(scan_text, encoding="utf-8")
                worker = AnalysisWorker(self.scan_path, self.context)
                errors = []
                worker.analysis_failed.connect(errors.append)
                worker.analysis_completed.connect(window.handle_analysis_completed)
                worker.run()

                self.assertEqual(errors, [])
                self.assertEqual(window.dashboard_page.metrics["score"].text(), score_label)
                self.assertEqual(window.asset_page.table.rowCount(), count)
                self.assertIn(
                    f"Security Index: {score_label.split('/')[0]}",
                    window.scanner_page.log.toPlainText().splitlines()[-1],
                )
