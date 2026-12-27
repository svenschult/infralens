import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from customers import customer_manager as store


class CustomerStorageTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.path = root / "synthetic.json"
        self.enterContext(patch.object(store, "CUSTOMER_FILE", self.path))
        self.row = {"id": "a" * 32, "company": "Beispiel", "notes": []}

    def test_invalid_records_block_read_and_write(self):
        for data in (b"{", b"\xff", b"{}", b"[null]", b'[{"id":"x","id":"y"}]',
                     *[json.dumps(rows).encode() for rows in (
                         [self.row, self.row], [self.row | {"id": "bad"}],
                         [self.row | {"company": " "}], [self.row | {"notes": ["bad"]}],
                         [self.row | {"contact": 123}], [self.row | {"notes": [{"text": ""}]}],
                     )]):
            with self.subTest(data=data):
                self.path.write_bytes(data)
                with self.assertRaises(ValueError):
                    store.create_customer("Neu")
                self.assertEqual(self.path.read_bytes(), data)
                with self.assertRaises(ValueError):
                    store.load_customers()

    def test_interleaved_writes_preserve_winner(self):
        row = store.create_customer("Test")
        save = store.save_customers

        def interleave(*args, **kwargs):
            with patch.object(store, "save_customers", save):
                store.add_customer_note(row["id"], "Test", "Erste Änderung")
            save(*args, **kwargs)

        with patch.object(store, "save_customers", side_effect=interleave):
            with self.assertRaisesRegex(ValueError, "erneut laden"):
                store.update_customer(row["id"], company="Zweite Änderung")
        current, = store.load_customers()
        self.assertEqual(current["company"], "Test")
        self.assertEqual(current["notes"][0]["text"], "Erste Änderung")

    def test_concurrent_writers(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier

        row = store.create_customer("Beispiel")
        gate = Barrier(2, timeout=10)
        save = store.save_customers

        def simultaneous(*args, **kwargs):
            gate.wait()
            save(*args, **kwargs)

        def add(text):
            try:
                store.add_customer_note(row["id"], "Test", text)
            except store.CustomerDataError as error:
                self.assertIn("erneut laden", str(error))
                return None
            return text

        with patch.object(store, "save_customers", simultaneous), ThreadPoolExecutor(2) as pool:
            saved = list(pool.map(add, ("A", "B")))
        winner, = [text for text in saved if text]
        self.assertEqual(store.load_customers()[0]["notes"][0]["text"], winner)

    def test_failed_replace(self):
        store.create_customer("Alt")
        original = self.path.read_bytes()
        with patch.object(store.os, "replace", side_effect=PermissionError):
            with self.assertRaises((OSError, ValueError)):
                store.create_customer("Neu")
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_missing_file_is_not_created_on_read(self):
        self.assertEqual(store.load_customers(), [])
        self.assertFalse(self.path.exists())

    def test_stale_form_and_invalid_update(self):
        row = store.create_customer("Beispiel", first_note="Start")
        store.update_customer(row["id"], project="Neues Projekt")
        before = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "erneut laden"):
            store.update_customer(row["id"], original=row, project="Alt")
        with self.assertRaisesRegex(ValueError, "erneut laden"):
            store.add_customer_note(row["id"], "Test", "Text", original=row)
        with self.assertRaises(ValueError):
            store.update_customer(row["id"], company=None)
        self.assertEqual(self.path.read_bytes(), before)

    def test_foreign_lock_and_interruption(self):
        store.create_customer("Bestand")
        original = self.path.read_bytes()
        lock = self.path.with_suffix(".json.lock")
        lock.touch()
        with self.assertRaisesRegex(ValueError, "gesperrt"):
            store.create_customer("Konflikt")
        self.assertTrue(lock.exists())
        lock.unlink()
        with patch.object(store.os, "fsync", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                store.create_customer("Abbruch")
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_cli_and_gui_report_corruption(self):
        import main as cli
        from PySide6.QtWidgets import QApplication
        from gui.pages.customers import CustomerPage

        self.path.write_bytes(b"{")
        config = dict(scan_directory="", scan_file="", report_directory="", history_directory="")
        with (
            patch.object(cli, "load_config", return_value=config),
            patch("builtins.input", return_value="1"),
            patch("builtins.print") as output,
            patch.object(cli, "select_scan_source") as select,
        ):
            self.assertEqual(cli.main(), 1)
            select.assert_not_called()
            self.assertIn("Kundendatei", str(output.call_args_list))
        with patch.dict("os.environ", {"QT_QPA_PLATFORM": "offscreen"}):
            app = QApplication.instance() or QApplication([])
        self.addCleanup(app.processEvents)
        with patch("gui.pages.customers.QMessageBox.critical") as dialog:
            page = CustomerPage()
            self.addCleanup(page.close)
            dialog.assert_called_once()
            self.assertIn("Kundendatei", dialog.call_args.args[2])
            self.assertIn("nicht verfügbar", page.customer_count.text())
        self.assertEqual(self.path.read_bytes(), b"{")

    def test_saved_but_locked(self):
        row = store.create_customer("Test")
        with patch.object(Path, "unlink", side_effect=PermissionError("Privatmarker")):
            with self.assertRaisesRegex(store.CustomerDataError, "gespeichert.*Sperre.*nicht erneut"):
                store.add_customer_note(row["id"], "Test", "Einmal")
        self.assertTrue(self.path.with_suffix(".json.lock").exists())
        self.assertEqual([n["text"] for n in store.load_customers()[0]["notes"]], ["Einmal"])
        with self.assertRaisesRegex(store.CustomerDataError, "gesperrt"):
            store.create_customer("Zweite Änderung")

    def test_invalid_extra_fields_never_reach_disk(self):
        store.create_customer("Test")
        before = self.path.read_bytes()
        for value in ({"Privatmarker"}, "Privatmarker\ud800", float("nan"), {1: "Privatmarker"}):
            with self.subTest(kind=type(value).__name__):
                with patch.object(store, "NamedTemporaryFile") as temp:
                    with self.assertRaises(store.CustomerDataError) as caught:
                        store.save_customers([self.row | {"extra": value}], expected=before)
                    temp.assert_not_called()
                self.assertNotIn("Privatmarker", str(caught.exception))
                self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_unicode_on_read_is_neutral(self):
        raw = json.dumps([self.row | {"extra": "Privatmarker\ud800"}]).encode()
        self.path.write_bytes(raw)
        with self.assertRaises(store.CustomerDataError) as caught:
            store.create_customer("Test")
        self.assertNotIn("Privatmarker", str(caught.exception))
        self.assertEqual(self.path.read_bytes(), raw)

    def test_linked_paths_refused_before_read_or_write(self):
        for method in ("is_symlink", "is_junction"):
            with self.subTest(method=method), patch.object(Path, method, return_value=True):
                with self.assertRaisesRegex(store.CustomerDataError, "Verknüpfte"):
                    store.load_customers()
                with self.assertRaisesRegex(store.CustomerDataError, "Verknüpfte"):
                    store.save_customers([self.row], expected=None)
        self.assertFalse(self.path.exists())

    def test_cli_saved_warning_stops_before_export(self):
        import main as cli

        config = dict(scan_directory="", scan_file="", report_directory="", history_directory="")
        with (
            patch.object(cli, "load_config", return_value=config),
            patch("builtins.input", side_effect=["2", "Test", "", "", "", "", "", "n"]),
            patch("builtins.print") as output,
            patch.object(cli, "select_scan_source") as select,
            patch.object(Path, "unlink", side_effect=PermissionError),
        ):
            self.assertEqual(cli.main(), 1)
            select.assert_not_called()
        self.assertIn("Änderung gespeichert", str(output.call_args_list))
        self.assertIn("nicht erneut", str(output.call_args_list))
        self.assertEqual(len(store.load_customers()), 1)

    def test_gui_saved_warning_refreshes_list(self):
        from PySide6.QtWidgets import QApplication, QDialog
        from gui.pages.customers import CustomerPage

        with patch.dict("os.environ", {"QT_QPA_PLATFORM": "offscreen"}):
            app = QApplication.instance() or QApplication([])
        self.addCleanup(app.processEvents)
        page = CustomerPage()
        self.addCleanup(page.close)
        with (
            patch("gui.pages.customers.CustomerDialog") as dialog,
            patch("gui.pages.customers.QMessageBox.warning") as warning,
            patch("gui.pages.customers.QMessageBox.critical") as error,
            patch.object(Path, "unlink", side_effect=PermissionError),
        ):
            dialog.return_value.exec.return_value = QDialog.DialogCode.Accepted
            dialog.return_value.get_data.return_value = {"company": "Test"}
            page.create_customer()
            error.assert_not_called()
            warning.assert_called_once()
            self.assertIn("nicht erneut", warning.call_args.args[2])
            self.assertEqual(page.table.rowCount(), 1)
