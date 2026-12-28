import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main as cli


CASES = (
    (dict(id="a" * 32, company="FirmaA", project="ProjektA"), "REF-A", "AlphaTest", "http", 95),
    (dict(id="b" * 32, company="FirmaB", project="ProjektB"), "REF-B", "BetaTest", "smb", 90),
)


def write_source(path, case):
    _, _, marker, service, _ = case
    path.write_text(f"Nmap scan report for {marker} (192.0.2.10)\nHost is up.\n"
                    f"PORT STATE SERVICE VERSION\n80/tcp open {service} {marker}\n", encoding="utf8")


def check_run(test, root, seen, case, other, kind):
    run, = set(root.glob("run_*")) - seen.keys()
    customer, ref, marker, _, score = case
    test.assertIn(customer["id"], run.name)
    files = {"report.md", "security_report.pdf"} if kind != "2" else set()
    if kind != "1":
        files.add("nis2_report.pdf")
    test.assertEqual({p.name for p in run.iterdir()}, files)
    if "report.md" in files:
        text = (run / "report.md").read_text("utf8")
        for value in (customer["id"], ref, marker, "192.0.2.10", f"{score} / 100",
                      "Erfasste Hostblöcke: 1", run.name.split("_")[-1]):
            test.assertIn(value, text)
        for value in (other[0]["id"], other[1], other[2]):
            test.assertNotIn(value, text)
    seen[run] = {p.name: p.read_bytes() for p in run.iterdir()}
    for folder, contents in seen.items():
        test.assertEqual(contents, {p.name: p.read_bytes() for p in folder.iterdir()})


class CustomerRunTests(unittest.TestCase):
    def test_same_address_alternating_cli(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        source = root / "input.txt"
        config = dict(scan_directory=root, scan_file=source.name, report_directory=root,
                      history_directory="history", enable_ai=False, enable_nis2=True)
        self.enterContext(patch.object(cli, "load_config", return_value=config))
        self.enterContext(patch("customers.customer_manager.load_customers",
                                return_value=[case[0] for case in CASES]))
        export = self.enterContext(patch.object(cli, "generate_reports", wraps=cli.generate_reports))
        seen = {}
        for kind in ("1", "2", "3"):
            for i, case in enumerate(CASES):
                write_source(source, case)
                answers = ["1", str(i + 1), "1", kind, case[1], "ja"]
                with patch("builtins.input", side_effect=answers), patch("builtins.print") as output:
                    self.assertIsNone(cli.main())
                for value in (case[0]["project"], case[0]["id"], case[1], str(source)):
                    self.assertIn(value, str(output.call_args_list))
                result = export.call_args.args[2]
                asset, = result["asset_inventory"]
                self.assertEqual((asset["ip"], asset["hostname"]), ("192.0.2.10", case[2]))
                self.assertEqual(result["management_intelligence"]["score"], case[4])
                check_run(self, root / "history", seen, case, CASES[1-i], kind)
        self.assertEqual(export.call_count, 6)
        self.assertEqual(len(seen), 6)
