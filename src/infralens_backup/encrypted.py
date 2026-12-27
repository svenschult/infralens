"""Expliziter Testdienst mit vertrauenswürdigem, separat bereitgestelltem age-Adapter."""
import re
from collections.abc import Iterable
from typing import Protocol

from .import_register import Copy, Register, require
from .register_adapter import Binding, Run
from .service import verified_archive_v1
from .snapshot_archive import MAX_ARCHIVE, manifest, unpack


class AgeAdapter(Protocol):
    def encrypt(self, archive: bytes) -> bytes:
        """Binäres age-v1-Profil mit einem scrypt-Empfänger."""
        ...

    def decrypt(self, encrypted: bytes) -> bytes:
        """Nur vollständig authentifizierte Bytes liefern, sonst Ausnahme auslösen."""
        ...


# Ungepaddetes Base64 mit kanonischen Endzeichen für 16 bzw. 32 Bytes.
_HEADER = re.compile(
    rb"age-encryption\.org/v1\n-> scrypt [A-Za-z0-9+/]{21}[AQgw] 18\n"
    rb"[A-Za-z0-9+/]{42}[AEIMQUYcgkosw048]\n"
    rb"--- [A-Za-z0-9+/]{42}[AEIMQUYcgkosw048]\n"
)


def _open(age: AgeAdapter, encrypted: bytes) -> bytes:
    require(type(encrypted) is bytes and len(encrypted) <= MAX_ARCHIVE + 1024)
    header = _HEADER.match(encrypted)
    require(header is not None and len(encrypted) > header.end() + 32)
    plain = age.decrypt(encrypted)
    require(type(plain) is bytes and 0 < len(plain) <= MAX_ARCHIVE)
    return plain


def backup_v1(*, age: AgeAdapter, expected: Register, customers: tuple[dict, ...],
              bindings: tuple[Binding, ...], runs: Iterable[Run],
              backup_id: str, utc: str) -> bytes:
    """Nur das verschlüsselte Ergebnis nach vollständiger Gegenprobe zurückgeben."""
    archive = verified_archive_v1(expected=expected, customers=customers, bindings=bindings,
                                  runs=runs, backup_id=backup_id, utc=utc)
    encrypted = age.encrypt(archive)
    require(_open(age, encrypted) == archive)
    return encrypted


def restore_v1(*, age: AgeAdapter, encrypted: bytes, expected: Register,
               backup_id: str, utc: str) -> tuple[Copy, ...]:
    """Extern bestätigten Sollstand prüfen und neue Kopien im Speicher liefern."""
    require(type(expected) is Register)
    manifest(expected, backup_id, utc)
    plain = _open(age, encrypted)
    return unpack(plain, expected, backup_id, utc)
