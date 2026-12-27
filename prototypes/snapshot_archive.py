"""Striktes USTAR-Testprofil ohne Dateizugriffe oder allgemeine Extraktion."""
import json
import re
from collections import Counter
from dataclasses import asdict
from datetime import datetime
from tarfile import TarInfo, USTAR_FORMAT

from prototypes.import_register import Copy, index, require, snapshot

MAX_ARCHIVE = 512 * 1024
MAX_OBJECT = 128 * 1024
MAX_MANIFEST = 16 * 1024


def manifest(plan, backup_id, utc):
    require(1 <= len(plan.entries) <= 32)
    index(plan)
    require(type(backup_id) is str and re.fullmatch("[0-9a-f]{32}", backup_id))
    require(type(utc) is str and len(utc) == 20)
    require(datetime.fromisoformat(utc).isoformat().replace("+00:00", "Z") == utc)
    require(utc.endswith("Z") and plan.generation < 2**63)
    require(all(e.size <= MAX_OBJECT for e in plan.entries))
    require(sum(e.size for e in plan.entries) <= MAX_ARCHIVE)
    document = dict(schema=1, backup_id=backup_id, utc=utc, register=asdict(plan),
                    counts=Counter(e.kind for e in plan.entries))
    data = json.dumps(document, sort_keys=True, separators=(",", ":")).encode("utf8")
    require(len(data) <= MAX_MANIFEST)
    return data


def header(name, size):
    member = TarInfo(name)
    member.size = size
    member.mode = 0o600
    return member.tobuf(format=USTAR_FORMAT)


def pack(plan, copies, backup_id, utc):
    first = manifest(plan, backup_id, utc)
    require(type(copies) is tuple and len(copies) == len(plan.entries))
    require(all(type(c) is Copy and type(c.data) is bytes and len(c.data) <= MAX_OBJECT
                for c in copies))
    checked = snapshot(plan, plan, copies)
    stream = bytearray()
    for name, data in [("manifest.json", first)] + [(c.entry.object_id, c.data) for c in checked]:
        require(len(stream) + 512 + len(data) + (-len(data) % 512) + 1024 <= MAX_ARCHIVE)
        stream.extend(header(name, len(data)))
        stream.extend(data)
        stream.extend(bytes(-len(data) % 512))
    return bytes(stream) + bytes(1024)


def unpack(plain, plan, backup_id, utc):
    require(type(plain) is bytes and len(plain) <= MAX_ARCHIVE)
    expected = manifest(plan, backup_id, utc)
    offset = 0

    def read(name, size):
        nonlocal offset
        require(plain[offset:offset + 512] == header(name, size))
        start = offset + 512
        end = start + size
        offset = end + (-size % 512)
        require(offset <= len(plain) and plain[end:offset] == bytes(offset - end))
        return plain[start:end]

    # Nur die unabhängig erwartete kanonische Darstellung akzeptieren.
    require(read("manifest.json", len(expected)) == expected)
    copies = tuple(Copy(e, read(e.object_id, e.size)) for e in plan.entries)
    require(plain[offset:] == bytes(1024))
    return snapshot(plan, plan, copies)
