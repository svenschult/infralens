"""Expliziter Einstieg für den synthetischen Teststand. Kein Dateiexport."""
from collections.abc import Iterable

from .import_register import Register, require
from .register_adapter import Binding, Run, collect_v1
from .snapshot_archive import manifest, pack, unpack


def verified_archive_v1(*, expected: Register, customers: tuple[dict, ...],
                        bindings: tuple[Binding, ...], runs: Iterable[Run],
                        backup_id: str, utc: str) -> bytes:
    """Erst nach vollständigem Rückvergleich unverschlüsselte Archivbytes liefern."""
    require(type(expected) is Register)
    # Profilgrenzen und Metadaten vor dem Abruf der Laufkopien prüfen.
    manifest(expected, backup_id, utc)
    copies = collect_v1(expected=expected, customers=customers, bindings=bindings, runs=runs)
    archive = pack(expected, copies, backup_id, utc)
    restored = unpack(archive, expected, backup_id, utc)
    require(restored == copies)
    return archive
