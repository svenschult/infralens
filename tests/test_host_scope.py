import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main as cli
from engines.analysis_engine import run_analysis
from gui.workers.analysis_worker import AnalysisWorker
from infrastructure.scan_context import create_scan_context, filter_scanner_from_assets, import_scope
from tests.test_stabilization import MULTI_HOST


SCANNER = "192.0.2.10"
CONFIRMED = dict(scanner_ip=SCANNER, scanner_confirmed=True, exclude_from_inventory=True)
BLOCKS = [f"Nmap scan report for {name}.test (192.0.2.{number})\n"
          f"PORT STATE SERVICE VERSION\n80/tcp open http {name}\n"
          for name, number in (("first", 10), ("second", 11), ("third", 12))]


class ScopeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source = self.root / "synthetic.txt"
        self.source.write_text(MULTI_HOST, encoding="utf-8")

    def test_mapped_addresses_cannot_bypass_scope_checks(self):
        mapped = "::ffff:192.0.2.10"
        loopback = "::ffff:127.0.0.1"
        for addresses, selected in (
            ([SCANNER, mapped], SCANNER),
            ([mapped, SCANNER], "::ffff:c000:20a"),
            ([loopback], loopback),
        ):
            with self.subTest(selected=selected):
                text = "".join(f"Nmap scan report for {ip}\n" for ip in addresses)
                self.assertEqual(import_scope(text, selected, self.fail), {})
                hosts = [{"ip": ip} for ip in addresses]
                context = CONFIRMED | {"scanner_ip": selected}
                self.assertEqual(filter_scanner_from_assets(hosts, context), hosts)

    def test_no_implicit_exclusion(self) -> None:
        contexts = [
            {"scanner_ip": SCANNER, "scanner_confirmed": True},
            {"scanner_ip": SCANNER, "exclude_from_inventory": True},
            CONFIRMED | {"scanner_confirmed": 1},
            *(CONFIRMED | {"exclude_from_inventory": value}
              for value in (False, None, 1, "true", "false")),
        ]
        with patch("infrastructure.scan_context.get_scanner_ip", return_value=SCANNER) as ip:
            contexts.append(create_scan_context())
            ip.assert_not_called()
            contexts.append(create_scan_context(local_scan=True))
        for context in contexts:
            with self.subTest(context=context):
                result = run_analysis(self.source, context)
                self.assertEqual(len(result["asset_inventory"]), 3)
                self.assertEqual(result["management_intelligence"]["score"], 90)

    def test_unknown_and_nonunique_scanner(self) -> None:
        for address in ("Unbekannt", "", "invalid", "0.0.0.0", "255.255.255.255", None):
            hosts = [{"ip": address}]
            self.assertEqual(filter_scanner_from_assets(
                hosts, CONFIRMED | {"scanner_ip": address}), hosts)
        hosts = [{"ip": SCANNER}, {"ip": SCANNER}]
        self.assertEqual(filter_scanner_from_assets(hosts, CONFIRMED), hosts)

    def test_confirmed_exclusion_precedes_analysis(self) -> None:
        result = run_analysis(self.source, CONFIRMED)
        self.assertEqual(result["target_info"]["ip"], "192.0.2.11")
        self.assertEqual(result["management_intelligence"]["score"], 95)
        self.assertEqual({a["host_id"] for a in result["action_plan"]}, {"192.0.2.11"})
        for key, value in result.items():
            if key != "scan_context":
                self.assertNotIn(SCANNER, str(value), key)
        self.assertIn("ausgeschlossen", result["scan_context"]["note"])
        self.source.write_text(BLOCKS[0], encoding="utf-8")
        self.assertIsNone(run_analysis(self.source, CONFIRMED))

    def test_same_service_in_both_orders(self) -> None:
        for blocks in (BLOCKS, BLOCKS[::-1]):
            self.source.write_text("".join(blocks), encoding="utf-8")
            result = run_analysis(self.source, CONFIRMED)
            expected = {"192.0.2.11", "192.0.2.12"}
            for key in ("findings", "analyzed_findings", "attack_paths"):
                self.assertEqual({f["host_ip"] for f in result[key]}, expected)
            for key in ("assets", "asset_inventory", "action_plan", "executive_actions"):
                self.assertEqual({f["ip"] for f in result[key]}, expected)
            for entries in result["nis2_mapping"].values():
                if entries:
                    self.assertEqual({e.split()[1] for e in entries}, expected)
            self.assertEqual(result["management_intelligence"]["score"], 90)
            self.assertEqual(len(result["host_inventory"]["open_services"]), 1)

    def test_repeated_address_keeps_blocks_separate(self) -> None:
        repeated = BLOCKS[1].replace("192.0.2.11", SCANNER)
        self.source.write_text(BLOCKS[0] + repeated, encoding="utf-8")
        result = run_analysis(self.source, CONFIRMED)
        self.assertFalse(result["scan_context"]["exclude_from_inventory"])
        self.assertEqual(len(result["asset_inventory"]), 2)
        self.assertEqual(len(result["host_inventory"]["open_services"]), 1)
        ids = {item["host_id"] for item in result["findings"]}
        self.assertEqual(len(ids), 2)
        for key in ("asset_inventory", "action_plan", "executive_actions"):
            self.assertEqual({item["host_id"] for item in result[key]}, ids)

    def test_real_exports_use_filtered_scope(self) -> None:
        from reportlab.platypus import Paragraph
        from engines.report_engine import generate_reports, prepare_report_paths

        result = run_analysis(self.source, CONFIRMED)
        paths = prepare_report_paths(self.root, "history")
        selection = {"create_normal_report": True, "create_nis2_report": True}
        with (
            patch("reporting.security_pdf_report.Paragraph", wraps=Paragraph) as security,
            patch("compliance.nis2_pdf_report.Paragraph", wraps=Paragraph) as nis2,
            patch("builtins.print"),
        ):
            generate_reports(selection, paths, result, CONFIRMED)
        for spy in (security, nis2):
            content = "\n".join(call.args[0] for call in spy.call_args_list)
            self.assertIn("Einzelhostansicht", content)
            self.assertNotIn("example.test (192.0.2.10)", content)
            self.assertIn("192.0.2.11", content)
        self.assertNotIn(SCANNER, str(nis2.call_args_list))
        self.assertEqual(sum(call.args[0].count(SCANNER) for call in security.call_args_list), 1)

    def test_no_customer_services_no_score(self) -> None:
        self.source.write_text(BLOCKS[0] + "Nmap scan report for 192.0.2.11\n", encoding="utf-8")
        result = run_analysis(self.source, CONFIRMED, enable_nis2=False)
        self.assertIsNone(result["management_intelligence"]["score"])
        self.assertIsNone(result["nis2_mapping"])
        self.assertFalse(result["analyzed_findings"])
        self.assertFalse(result["action_plan"])

    def test_worker_and_cli_export_same_scope(self) -> None:
        self.source.write_text("".join(BLOCKS), encoding="utf-8")
        worker = AnalysisWorker(self.source, CONFIRMED)
        completed = []
        worker.analysis_completed.connect(completed.append)
        worker.run()
        self.assertEqual(len(completed[0]["asset_inventory"]), 2)
        config = dict(scan_directory=self.root, scan_file=self.source.name,
                      report_directory=self.root, history_directory="history")
        with (
            patch.object(cli, "load_config", return_value=config),
            patch("infrastructure.scan_context.get_scanner_ip", side_effect=AssertionError),
            patch("builtins.input", side_effect=["3", "1", "3", SCANNER, "ja"]),
            patch("builtins.print") as output,
            patch("engines.report_engine.create_security_pdf_report",
                  side_effect=lambda path, *_: Path(path).write_bytes(b"synthetic")) as pdf,
            patch("engines.report_engine.create_nis2_pdf_report",
                  side_effect=lambda *args, **kwargs: Path(args[-1]).write_bytes(b"synthetic")) as nis2,
        ):
            cli.main(choose_scope=True)
        self.assertIn("90/100", str(output.call_args_list))
        self.assertEqual(pdf.call_args.args[2], completed[0]["asset_inventory"])
        self.assertEqual(nis2.call_args.args[0], completed[0]["nis2_mapping"])
        report, = (self.root / "history").glob("run_*/*.md")
        text = report.read_text(encoding="utf-8")
        self.assertEqual(text.count(SCANNER), 1)
        self.assertIn("ausgeschlossen", text)
        self.assertIn("Einzelhost", text)
        self.assertNotIn("first.test", text)
