import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main as cli
from engines.analysis_engine import run_analysis
from engines.report_engine import generate_reports, prepare_report_paths
from engines.runtime_engine import initialize_runtime
from engines.scan_engine import get_scan_information
from infrastructure.scan_context import create_scan_context
from reporting.markdown_report import create_markdown_report
from tests.test_stabilization import MULTI_HOST


OFF = ({}, *({"enable_ai": value} for value in (False, None, 1, "false", "true", [True])))


class OfflineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source = self.root / "input.txt"
        self.source.write_text(MULTI_HOST, encoding="utf-8")
        self.http = self.enterContext(patch("requests.sessions.Session.request"))
        self.http.return_value.json.return_value = {"response": "Testantwort"}
        self.process = self.enterContext(patch("subprocess.Popen"))
        self.run = self.enterContext(patch("subprocess.run"))
        self.socket = self.enterContext(patch("socket.socket.connect", side_effect=OSError))
        self.enterContext(patch("builtins.print"))
        self.enterContext(patch(
            "engines.report_engine.create_security_pdf_report",
            side_effect=lambda path, *_: Path(path).write_bytes(b"synthetic"),
        ))

    def reset_calls(self) -> None:
        for monitor in (self.http, self.process, self.run, self.socket):
            monitor.reset_mock()

    def assert_offline(self) -> None:
        self.http.assert_not_called()
        self.process.assert_not_called()
        self.run.assert_not_called()
        self.socket.assert_not_called()

    def test_default_config(self) -> None:
        config = dict(scan_directory=self.root, scan_file=self.source.name,
                      report_directory=self.root, history_directory="history")
        with (
            patch.object(cli, "load_config", return_value=config),
            patch.object(cli, "initialize_runtime") as runtime,
            patch.object(cli, "select_customer", return_value=None),
            patch.object(cli, "select_scan_source", return_value=None),
        ):
            cli.main()
            runtime.assert_called_once_with(False)
            self.assert_offline()

    def test_runtime_never_provisions_models(self) -> None:
        for options in (*OFF, {"enable_ai": True}):
            with self.subTest(options=options):
                self.reset_calls()
                initialize_runtime(**options)
                self.assert_offline()

    def test_cli_import(self) -> None:
        for index, options in enumerate(OFF):
            output = self.root / f"case-{index}"
            config = dict(scan_directory=self.root, scan_file=self.source.name,
                          report_directory=output, history_directory="history")
            with (
                self.subTest(options=options),
                patch.object(cli, "load_config", return_value=config | options),
                patch("builtins.input", side_effect=["3", "1", "1"]),
                patch("automation.dependency_checker.check_nmap", return_value=False) as nmap,
                patch("automation.dependency_checker.check_ollama", return_value=False) as ollama,
                patch("customers.customer_manager.CUSTOMER_FILE") as customer_file,
            ):
                self.reset_calls()
                cli.main()
                nmap.assert_called_once_with()
                ollama.assert_called_once_with()
                self.assertEqual(customer_file.mock_calls, [])
                report, = (output / "history").glob("run_*/*.md")
                self.assertGreater(report.stat().st_size, 0)
                self.assert_offline()

    def test_gui_start_and_import_context(self) -> None:
        get_scan_information()
        create_scan_context()
        self.assert_offline()

    def test_direct_exports(self) -> None:
        context = {"scanner_ip": "Unbekannt"}
        analysis = run_analysis(self.source, context)
        selection = {"create_normal_report": True, "create_nis2_report": False}
        for options in OFF:
            with self.subTest(options=options):
                self.reset_calls()
                paths = prepare_report_paths(self.root, "history")
                generate_reports(selection, paths, analysis, context, **options)
                create_markdown_report(
                    analysis["analyzed_findings"], self.root / "direct.md",
                    analysis["target_info"], analysis["attack_paths"],
                    analysis["network_analysis"], analysis["host_inventory"],
                    analysis["topology_notes"], analysis["assets"],
                    analysis["asset_inventory"], analysis["action_plan"],
                    context, analysis["management_intelligence"], **options,
                )
                self.assert_offline()
        self.reset_calls()
        paths = prepare_report_paths(self.root, "history")
        generate_reports(selection, paths, analysis, context, enable_ai=True)
        self.assertEqual(self.http.call_count, 2)

    def test_cli_defensive_report_preserves_network_and_service_context(self):
        self.source.write_text(MULTI_HOST.replace("192.0.2.10", "172.31.1.10"), encoding="utf8")
        config = dict(scan_directory=self.root, scan_file=self.source.name,
                      report_directory=self.root, history_directory="history")
        with (
            patch.object(cli, "load_config", return_value=config),
            patch("builtins.input", side_effect=["3", "1", "1"]),
            patch("automation.dependency_checker.check_nmap", return_value=False),
            patch("automation.dependency_checker.check_ollama", return_value=False),
            patch("customers.customer_manager.load_customers", side_effect=AssertionError),
        ):
            self.assertIsNone(cli.main())
        report, = (self.root / "history").glob("run_*/report.md")
        text = report.read_text(encoding="utf8")
        self.assertIn("Privater IPv4-Adressbereich", text)
        self.assertIn("keine Erreichbarkeit von außen", text)
        self.assertIn("Erfasste Hostblöcke: 3", text)
        guidance = text.split("Defensive Sollmaßnahmen nach Dienst", 1)[1]
        self.assertIn("172.31.1.10 – HTTP", guidance)
        self.assertIn("Webserver regelmäßig aktualisieren", guidance)
        self.assertIn("192.0.2.11 – SSH", guidance)
        self.assertIn("Root-Login deaktivieren", guidance)
        self.assertNotIn("Attack Path Simulation", text)
        self.assertFalse((self.root / "report.md").exists())
        self.assert_offline()
