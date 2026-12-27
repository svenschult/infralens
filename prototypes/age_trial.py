"""Separater Linux-Testprozess, ausschließlich synthetische Daten."""
import fcntl
import os
import pty
import secrets
import select
import subprocess
import sys
import termios
import time
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

from infralens_backup.encrypted import backup_v1, restore_v1
from infralens_backup.import_register import Copy, Entry, Register
from infralens_backup.register_adapter import Binding, Run
from infralens_backup.snapshot_archive import MAX_ARCHIVE, pack
from reporting.assignment import ReportAssignment, report_label

AGE_SHA256 = "a8142bbc30d4fcd45d5eaa9f1f6fe9750979fa8677f2034a7ef32b463b142181"


class DecryptionError(ValueError):
    """age hat keine vollständige Entschlüsselung bestätigt."""


def answer(master, slave, phrase):
    deadline = time.monotonic() + 8
    prompt = b""
    while time.monotonic() < deadline:
        if select.select([master], [], [], 0.02)[0]:
            prompt += os.read(master, 512)
        if len(prompt) > 2048:
            break
        if (b"passphrase" in prompt.lower() and b": " in prompt
                and not termios.tcgetattr(slave)[3] & termios.ECHO):
            if os.write(master, phrase + b"\n") == len(phrase) + 1:
                return
            break
    raise RuntimeError("Kein geschützter Eingabedialog.")


def invoke(binary, data, phrase, decrypt=False):
    master, slave = pty.openpty()

    def terminal():
        os.setsid()
        fcntl.ioctl(slave, termios.TIOCSCTTY, 0)

    try:
        os.fchmod(slave, 0o600)
        if os.fstat(slave).st_mode & 0o077:
            raise RuntimeError("Terminal nicht privat.")
        with subprocess.Popen(
            [binary, "-d" if decrypt else "-p"], env={}, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=slave, pass_fds=(slave,), preexec_fn=terminal,
        ) as child:
            try:
                if decrypt:
                    child.stdin.write(data[:4096])
                    child.stdin.flush()
                    data = data[4096:]
                    if not data:
                        child.stdin.close()
                        child.stdin = None
                answer(master, slave, phrase)
                if not decrypt:
                    answer(master, slave, phrase)
                output, _ = child.communicate(data or None, timeout=45)
            finally:
                if child.poll() is None:
                    child.kill()
            if child.returncode:
                raise DecryptionError("age hat die Verarbeitung abgelehnt.")
            return output
    finally:
        os.close(master)
        os.close(slave)


class TrialAge:
    def __init__(self, binary):
        self.binary = binary
        self._phrase = secrets.token_hex(32).encode()

    def _call(self, data, decrypt):
        if sha256(self.binary.read_bytes()).hexdigest() != AGE_SHA256:
            raise RuntimeError("Ungeprüfte age-Binärdatei.")
        return invoke(self.binary, data, self._phrase, decrypt=decrypt)

    def encrypt(self, archive):
        return self._call(archive, False)

    def decrypt(self, encrypted):
        return self._call(encrypted, True)


def trial(binary):
    age = TrialAge(binary)
    owner, run_id = "a" * 32, "b" * 32
    assignment = ReportAssignment(owner, "REF-7")
    items = []
    for kind, data in (("import", b"synthetic" * 9000), ("nis2", b"synthetic report")):
        entry = Entry(owner, "p1", "o7", run_id, "v1", kind, kind,
                      len(data), sha256(data).hexdigest())
        items.append(Copy(entry, data))
    plan = Register(1, 7, tuple(x.entry for x in items))
    run = Run(7, run_id, assignment, "p1", "v1", report_label(assignment, run_id), tuple(items))
    meta = dict(backup_id=secrets.token_hex(16), utc="2026-01-01T00:00:00Z")
    encrypted = backup_v1(
        age=age, expected=plan, runs=(run,), **meta,
        customers=(dict(id=owner, company="Test", project="Testprojekt"),),
        bindings=(Binding(assignment, "Test", "Testprojekt", "p1", "o7"),),
    )
    target = restore_v1(age=age, encrypted=encrypted, expected=plan, **meta)
    if target != tuple(items) or any(a is b for a, b in zip(target, items)):
        raise AssertionError("Rundlauf fehlgeschlagen.")
    print("Rundlauf bestanden")
    changed = pack(plan, tuple(items), meta["backup_id"], meta["utc"]).replace(
        b'"schema":1', b'"schema":2', 1)
    other = replace(plan, entries=tuple(replace(e, order="o8") for e in plan.entries))
    for name, blob, adapter, expected, error_type in (
        ("Falsche Phrase", encrypted, TrialAge(binary), plan, DecryptionError),
        ("Letztes Byte verändert", encrypted[:-1] + bytes([encrypted[-1] ^ 1]),
         age, plan, DecryptionError),
        ("Abgeschnitten", encrypted[:-12], age, plan, DecryptionError),
        ("Abweichendes Manifest", age.encrypt(changed), age, plan, ValueError),
        ("Anderer Auftrag", encrypted, age, other, ValueError),
        ("Größenlimit", bytes(MAX_ARCHIVE + 1025), age, plan, ValueError),
        ("Arbeitsfaktor", encrypted.replace(b" 18\n", b" 19\n", 1), age, plan, ValueError),
    ):
        try:
            restore_v1(age=adapter, encrypted=blob, expected=expected, **meta)
        except ValueError as error:
            if type(error) is not error_type:
                raise AssertionError("Unerwartete Prüfstufe.") from None
            print(name, "abgelehnt")
        else:
            raise AssertionError(name)


if __name__ == "__main__":
    trial(Path(sys.argv[1]))
