"""Kompatibilität für die bisherigen Testaufrufe."""
from importlib.util import find_spec

if find_spec("infralens_backup") is None:
    from src.infralens_backup.snapshot_archive import MAX_ARCHIVE, MAX_MANIFEST, MAX_OBJECT, header, manifest, pack, unpack
else:
    from infralens_backup.snapshot_archive import MAX_ARCHIVE, MAX_MANIFEST, MAX_OBJECT, header, manifest, pack, unpack
