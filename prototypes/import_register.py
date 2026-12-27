"""Kompatibilität für die bisherigen Testaufrufe."""
from importlib.util import find_spec

if find_spec("infralens_backup") is None:
    from src.infralens_backup.import_register import Copy, Entry, Register, index, require, snapshot
else:
    from infralens_backup.import_register import Copy, Entry, Register, index, require, snapshot
