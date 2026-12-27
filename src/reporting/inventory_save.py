"""Lokale Veröffentlichung einer fertigen Inventar-PDF auf Windows."""

import ctypes
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def save_inventory(path: str, pdf: bytes, validate) -> None:
    target = Path(path)
    if (os.name != "nt" or not target.is_absolute() or len(target.drive) != 2
            or target.suffix.lower() != ".pdf" or os.path.isreserved(path)
            or ".." in target.parts):
        raise ValueError("Lokalen PDF-Pfad wählen.")
    # DRIVE_REMOVABLE oder DRIVE_FIXED. Keine UNC- oder Netzlaufwerke.
    if ctypes.windll.kernel32.GetDriveTypeW(target.anchor) not in (2, 3):
        raise ValueError("Lokales Laufwerk wählen.")
    for folder in reversed(target.parents):
        if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
            raise ValueError("Lokalen Ordner ohne Verknüpfungen wählen.")
    if os.path.lexists(target):
        raise FileExistsError

    temporary = None
    try:
        with NamedTemporaryFile(dir=target.parent, suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            if stream.write(pdf) != len(pdf):
                raise OSError("Unvollständige Datei.")
            stream.flush()
            os.fsync(stream.fileno())
        validate()
        # Anders als replace verweigert rename unter Windows auch späte Kollisionen.
        os.rename(temporary, target)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
