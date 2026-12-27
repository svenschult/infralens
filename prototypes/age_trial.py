"""Separater Linux-Testprozess, ausschließlich synthetische Daten."""
import fcntl
import os
import pty
import re
import secrets
import select
import subprocess
import sys
import termios
import time
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from prototypes.import_register import Copy, Register
from prototypes.snapshot_archive import MAX_ARCHIVE, pack, unpack
from tests.test_import_register import sample

AGE_SHA256 = "73341d900bdb0bc113411164b913d6b5344c91046a0c37ad8ba382518d167202"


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


def seal(binary, plain, phrase):
    if type(plain) is not bytes or not 0 < len(plain) <= MAX_ARCHIVE:
        raise ValueError("Archivgröße ungültig.")
    return invoke(binary, plain, phrase)


def restore(binary, encrypted, phrase, plan, meta):
    # Nur das konkret geprüfte binäre age-Profil mit exakt einem scrypt-Empfänger.
    if (type(encrypted) is not bytes or len(encrypted) > MAX_ARCHIVE + 1024
            or not re.match(rb"age-encryption\.org/v1\n-> scrypt [A-Za-z0-9+/]{22} 18\n"
                            rb"[A-Za-z0-9+/]{43}\n--- [A-Za-z0-9+/]{43}\n", encrypted)):
        raise ValueError("Ungültiges age-Testprofil.")
    plain = invoke(binary, encrypted, phrase, decrypt=True)
    return unpack(plain, plan, *meta)


def trial(binary):
    if sha256(binary.read_bytes()).hexdigest() != AGE_SHA256:
        raise RuntimeError("Ungeprüfte age-Binärdatei.")
    phrase = secrets.token_hex(32).encode()
    source = sample("a", "import")
    data = b"synthetic" * 9000
    large = Copy(replace(source.entry, size=len(data), digest=sha256(data).hexdigest()), data)
    items = (large, sample("a", "nis2"), sample("b", "import"))
    plan = Register(1, 7, tuple(x.entry for x in items))
    meta = (secrets.token_hex(16), "2026-01-01T00:00:00Z")
    plain = pack(plan, items, *meta)
    encrypted = seal(binary, plain, phrase)
    target = restore(binary, encrypted, phrase, plan, meta)
    if target != items or target[0] is items[0]:
        raise AssertionError("Rundlauf fehlgeschlagen.")
    print("Rundlauf bestanden")
    changed = plain.replace(b'"schema":1', b'"schema":2', 1)
    for name, blob, key in (
        ("Falsche Phrase", encrypted, secrets.token_hex(32).encode()),
        ("Letztes Byte verändert", encrypted[:-1] + bytes([encrypted[-1] ^ 1]), phrase),
        ("Abgeschnitten", encrypted[:-12], phrase),
        ("Abweichendes Manifest", seal(binary, changed, phrase), phrase),
        ("Größenlimit", bytes(MAX_ARCHIVE + 1025), phrase),
        ("Arbeitsfaktor", encrypted.replace(b" 18\n", b" 19\n", 1), phrase),
    ):
        try:
            restore(binary, blob, key, plan, meta)
        except ValueError as error:
            if isinstance(error, DecryptionError) != (name in (
                "Falsche Phrase", "Letztes Byte verändert", "Abgeschnitten"
            )):
                raise AssertionError("Unerwartete Prüfstufe.") from None
            print(name, "abgelehnt")
        else:
            raise AssertionError(name)


if __name__ == "__main__":
    trial(Path(sys.argv[1]))
