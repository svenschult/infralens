"""Auch direkt mit ausschließlich src im Python-Suchpfad ausführbar."""
import unittest
from dataclasses import replace
from hashlib import sha256
from unittest.mock import Mock, patch

from infralens_backup.encrypted import AgeAdapter, backup_v1, restore_v1

from infralens_backup.import_register import Copy, Entry, Register
from infralens_backup.register_adapter import Binding, Run
from infralens_backup.service import verified_archive_v1
from infralens_backup.snapshot_archive import MAX_ARCHIVE, unpack
from reporting.assignment import ReportAssignment, report_label


class BackupServiceTests(unittest.TestCase):
    def setUp(self):
        load = self.enterContext(patch("customers.customer_manager.load_customers",
                                       side_effect=AssertionError("Unzulässige Datenquelle")))
        self.addCleanup(load.assert_not_called)
        owner = "a" * 32
        assignment = ReportAssignment(owner, "REF-5")
        run_id = "b" * 32
        copies = []
        for kind in ("import", "markdown", "security"):
            data = ("synthetic-" + kind).encode()
            entry = Entry(owner, "p1", "o5", run_id, "v1", kind, kind,
                          len(data), sha256(data).hexdigest())
            copies.append(Copy(entry, data))
        self.run_data = Run(3, run_id, assignment, "p1", "v1",
                            report_label(assignment, run_id), tuple(copies))
        self.plan = Register(1, 3, tuple(c.entry for c in copies))
        self.meta = ("c" * 32, "2026-01-01T00:00:00Z")
        self.age = Mock(spec=AgeAdapter)
        # Strukturattrappe, keine Verschlüsselung. Echter Prozess separat in age_trial.
        self.blob = (b"age-encryption.org/v1\n-> scrypt " + b"A" * 22 + b" 18\n"
                     + b"A" * 43 + b"\n--- " + b"A" * 43 + b"\n" + bytes(512))
        self.age.encrypt.return_value = self.blob
        self.args = dict(expected=self.plan, backup_id=self.meta[0], utc=self.meta[1],
                         customers=(dict(id=owner, company="Test", project="Projekt"),),
                         bindings=(Binding(assignment, "Test", "Projekt", "p1", "o5"),),
                         runs=(self.run_data,))

    def test_verified_round_trip(self):
        archive = verified_archive_v1(**self.args)
        self.assertEqual(unpack(archive, self.plan, *self.meta), self.run_data.copies)

    def test_invalid_metadata_before_source_access(self):
        def forbidden():
            self.fail("Laufquelle vor Prüfung gelesen")
            yield

        with self.assertRaises(ValueError):
            verified_archive_v1(**(self.args | dict(backup_id="", runs=forbidden())))

    def test_invalid_inputs_stop_before_pack(self):
        with patch("infralens_backup.service.pack") as pack:
            for change in (dict(customers=None), dict(bindings=()),
                           dict(runs=(replace(self.run_data, label="fremd"),))):
                with self.assertRaises(ValueError):
                    verified_archive_v1(**(self.args | change))
            pack.assert_not_called()

    def test_truncated_archive_never_returned(self):
        valid = verified_archive_v1(**self.args)
        with patch("infralens_backup.service.pack", return_value=valid[:-1]):
            with self.assertRaises(ValueError):
                verified_archive_v1(**self.args)

    def test_partial_result_rejected(self):
        with patch("infralens_backup.service.unpack", return_value=self.run_data.copies[:-1]):
            with self.assertRaises(ValueError):
                verified_archive_v1(**self.args)

    def restore(self, blob):
        return restore_v1(age=self.age, encrypted=blob, expected=self.plan,
                          backup_id=self.meta[0], utc=self.meta[1])

    def test_encrypted_service_contract(self):
        archive = verified_archive_v1(**self.args)
        self.age.decrypt.return_value = archive
        encrypted = backup_v1(age=self.age, **self.args)
        self.age.encrypt.assert_called_once_with(archive)
        self.age.decrypt.assert_called_once_with(self.blob)
        self.assertEqual(encrypted, self.blob)
        copies = self.restore(encrypted)
        self.assertEqual(copies, self.run_data.copies)
        self.assertIsNot(copies[0], self.run_data.copies[0])

    def test_profile_before_decryption(self):
        for invalid in (self.blob[:150], bytes(MAX_ARCHIVE + 1025),
                        self.blob.replace(b" 18", b" 19"),
                        self.blob.replace(b"->", b"-> extra\n->"),
                        self.blob.replace(b"scrypt", b"other"), bytearray(self.blob)):
            with self.assertRaises(ValueError):
                self.restore(invalid)
        self.age.decrypt.assert_not_called()

    def test_no_processing_after_authentication_failure(self):
        self.age.decrypt.side_effect = ValueError("synthetic")
        with patch("infralens_backup.encrypted.unpack") as parse:
            with self.assertRaises(ValueError):
                self.restore(self.blob)
            parse.assert_not_called()
        self.age.decrypt.assert_called_once()

    def test_no_partial_or_foreign_output(self):
        archive = verified_archive_v1(**self.args)
        for data in (archive[:-1], archive.replace(b'"order":"o5"', b'"order":"o6"'),
                     bytes(MAX_ARCHIVE + 1), iter([archive])):
            self.age.decrypt.return_value = data
            with self.assertRaises(ValueError):
                backup_v1(age=self.age, **self.args)
            with self.assertRaises(ValueError):
                self.restore(self.blob)

    def test_reject_plaintext_from_adapter(self):
        self.age.encrypt.return_value = verified_archive_v1(**self.args)
        with self.assertRaises(ValueError):
            backup_v1(age=self.age, **self.args)
        self.age.decrypt.assert_not_called()


if __name__ == "__main__":
    unittest.main()
