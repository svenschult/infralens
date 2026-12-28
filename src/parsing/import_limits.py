"""Gemeinsame Lesegrenzen für lokale Textimporte."""

from pathlib import Path


MAX_BYTES = 4 * 1024 * 1024
MAX_LINES = 20_000
MAX_LINE_BYTES = 8192


class ImportProblem(ValueError):
    """Fehlermeldung ohne Inhalte der Quelldatei."""


def read_import(path) -> bytes:
    source = Path(path)
    too_large = "Dateigröße überschreitet 4 MiB."
    if source.stat().st_size > MAX_BYTES:
        raise ImportProblem(too_large)

    data = bytearray()
    count = 0
    with source.open("rb") as stream:
        while True:
            line = stream.readline(min(MAX_LINE_BYTES, MAX_BYTES - len(data)) + 1)
            if not line:
                break
            if len(data) + len(line) > MAX_BYTES:
                raise ImportProblem(too_large)
            if len(line) > MAX_LINE_BYTES:
                raise ImportProblem("Zeile länger als 8192 Bytes einschließlich Zeilenende.")
            count += 1
            if count > MAX_LINES:
                raise ImportProblem("Mehr als 20000 Zeilen.")
            if b"\r" in line.removesuffix(b"\r\n"):
                raise ImportProblem("Als Zeilenende sind LF und CRLF zulässig.")
            data.extend(line)
    return bytes(data)


def decode_import(data: bytes) -> str:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ImportProblem("Ungültige UTF-8-Kodierung.") from None
    if "\x00" in text:
        raise ImportProblem("Die Datei enthält NUL-Zeichen.")
    return text
