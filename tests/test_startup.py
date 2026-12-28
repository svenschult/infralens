import io
import json
import os
import runpy
import sys
import tempfile
import unittest
from contextlib import chdir, redirect_stderr
from pathlib import Path
from unittest.mock import patch

from config import config
from engines.runtime_engine import initialize_runtime
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox


VALID = dict(scan_directory="input", scan_file="fixture.txt",
             report_directory="output", history_directory="history")
SRC = Path(__file__).resolve().parents[1] / "src"


class StartupTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, QT_QPA_PLATFORM="offscreen"))
        self.app = QApplication.instance() or QApplication([])
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.settings = self.root / "synthetic.json"
        self.assertEqual(config.CONFIG_PATH, SRC.parent / "config" / "settings.json")
        self.enterContext(patch.object(config, "PROJECT_ROOT", self.root))
        self.enterContext(patch.object(config, "CONFIG_PATH", self.settings))
        other = self.root / "other"
        other.mkdir()
        self.enterContext(chdir(other))
        self.enterContext(patch.object(sys, "argv", ["synthetic"]))
        self.runtime = self.enterContext(patch("engines.runtime_engine.initialize_runtime"))
        self.customers = self.enterContext(patch("engines.customer_engine.select_customer", return_value=None))
        self.gui_customers = self.enterContext(patch("gui.pages.customers.get_customers", return_value=[]))
        self.enterContext(patch("gui.pages.scanner.get_scan_information", return_value={}))

    def start(self, name, expected):
        with self.assertRaises(SystemExit) as stop:
            runpy.run_path(str(SRC / name), run_name="__main__")
        self.assertEqual(stop.exception.code, expected)

    def test_foreign_directory(self):
        self.settings.write_text(json.dumps(VALID), encoding="utf8")
        with patch("engines.scan_engine.select_scan_source", return_value=None) as select:
            self.start("main.py", None)
            select.assert_called_once_with(str(self.root / "input"), "fixture.txt")
        self.runtime.assert_called_once_with(False)
        windows = []
        with (patch("gui.main_window.MainWindow.show", lambda window: windows.append(window)),
              patch.object(QApplication, "exec", return_value=0)):
            self.start("gui_main.py", 0)
            window, = windows
            self.assertEqual(self.app.applicationVersion(), "1.0.0-dev.1")
            self.assertIn("v1.0.0-dev.1", [label.text() for label in window.findChildren(QLabel)])
            self.assertEqual(window.config["report_directory"], str(self.root / "output"))
            window.close()
        self.assertEqual(list(Path.cwd().iterdir()), [])

    def test_invalid_configuration_stops_both_entries(self):
        for payload in (None, b"SECRET", b"\xff", b"[]", b"{}",
                        (json.dumps(VALID)[:-1] + ', "scan_file":"other.txt"}').encode(),
                        *(json.dumps(VALID | {"extra": number}).encode()
                          for number in (float("nan"), float("inf"), float("-inf"))),
                        json.dumps(VALID | {"scan_file": " "}).encode(),
                        json.dumps(VALID | {"enable_ai": "SECRET"}).encode(),
                        json.dumps(VALID | {"report_directory": 42}).encode()):
            with self.subTest(payload=payload), redirect_stderr(io.StringIO()) as err, \
                    patch.object(QMessageBox, "critical") as dialog, \
                    patch.object(QApplication, "exec", side_effect=AssertionError):
                if payload is not None:
                    self.settings.write_bytes(payload)
                self.start("main.py", 2)
                self.start("gui_main.py", 2)
                dialog.assert_called_once()
                message = dialog.call_args.args[2]
                self.assertIn(message, err.getvalue())
                self.assertNotIn("SECRET", err.getvalue())
                self.assertNotIn(str(self.root), err.getvalue())
                self.assertEqual(self.settings.read_bytes() if self.settings.exists() else None, payload)
        self.runtime.assert_not_called()
        self.customers.assert_not_called()
        self.gui_customers.assert_not_called()

    def test_missing_required_packages(self):
        self.enterContext(patch.object(QMessageBox, "critical"))
        for script, package in (("main.py", "reportlab"), ("main.py", "matplotlib"),
                                ("gui_main.py", "PySide6"), ("gui_main.py", "reportlab")):
            with (self.subTest(script=script, package=package),
                  patch.dict(sys.modules, {package: None}),
                  redirect_stderr(io.StringIO()) as err):
                self.start(script, 3)
                self.assertIn(package, err.getvalue())
                self.assertNotIn("Traceback", err.getvalue())
        self.runtime.assert_not_called()
        self.gui_customers.assert_not_called()

    def test_broken_gui_import(self):
        with (patch.dict(sys.modules, {"PySide6.QtWidgets": None}),
              redirect_stderr(io.StringIO()) as err):
            self.start("gui_main.py", 3)
        self.assertIn("requirements.txt", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())

    def test_offline_without_optional_components(self):
        self.settings.write_text(json.dumps(VALID), encoding="utf8")
        self.runtime.side_effect = initialize_runtime
        with (patch.dict(sys.modules, {"requests": None, "PySide6": None}),
              patch("builtins.print") as output,
              patch("engines.scan_engine.select_scan_source", return_value=None),
              patch("automation.dependency_checker.check_nmap", return_value=False),
              patch("automation.dependency_checker.check_ollama", return_value=False)):
            self.start("main.py", None)
            self.customers.assert_called_once()
            self.assertIn("Dateiimport", str(output.call_args_list))

    def test_missing_requests_does_not_block_report_import(self):
        with patch.dict(sys.modules, {"requests": None}):
            assistant = runpy.run_path(str(SRC / "ai" / "ai_assistant.py"))
            result = assistant["generate_ai_explanation"](
                dict(service="Test", port="1", version="Test", risk="Test")
            )
        self.assertIn("nicht verfügbar", result)
