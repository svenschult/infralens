"""Isolierter Speichertest. Keine Pfade, Persistenz oder produktiven Aufrufer."""

import re
from dataclasses import dataclass, field
from hashlib import sha256


@dataclass(frozen=True)
class Entry:
    customer: str
    project: str
    order: str
    run: str
    source_revision: str
    object_id: str
    kind: str
    size: int
    digest: str


@dataclass(frozen=True)
class Register:
    version: int
    generation: int
    entries: tuple[Entry, ...]


@dataclass(frozen=True)
class Copy:
    entry: Entry
    data: bytes = field(repr=False)


def require(condition):
    if not condition:
        raise ValueError("Register oder Kopien unvollständig oder widersprüchlich.")


def index(register):
    require(type(register) is Register)
    require(type(register.version) is int and register.version == 1)
    require(type(register.generation) is int and register.generation > 0)
    require(type(register.entries) is tuple and register.entries)
    objects, runs, kinds, projects = {}, {}, {}, {}
    for e in register.entries:
        require(type(e) is Entry)
        for key in (e.customer, e.project, e.order, e.run, e.source_revision, e.object_id):
            require(type(key) is str and re.fullmatch(r"[a-z0-9]{1,32}", key))
        require(type(e.size) is int and e.size > 0)
        require(type(e.digest) is str and re.fullmatch(r"[0-9a-f]{64}", e.digest))
        require(type(e.kind) is str and e.kind in ("import", "markdown", "security", "nis2"))
        require(e.object_id not in objects)
        objects[e.object_id] = e
        require(projects.setdefault((e.customer, e.order), e.project) == e.project)
        owner = (e.customer, e.project, e.order, e.source_revision)
        require(runs.setdefault(e.run, owner) == owner)
        outputs = kinds.setdefault(e.run, set())
        require(e.kind not in outputs)
        outputs.add(e.kind)
    for outputs in kinds.values():
        require("import" in outputs)
        require(("markdown" in outputs) == ("security" in outputs))
    return objects


def snapshot(expected: Register, candidate: Register, copies) -> tuple[Copy, ...]:
    """Nur vollständige Sätze gegen einen unabhängig bestätigten Sollstand annehmen."""
    approved = index(expected)
    require(index(candidate) == approved and candidate.generation == expected.generation)
    result = {}
    for item in copies:
        require(type(item) is Copy and type(item.entry) is Entry)
        entry = item.entry
        require(type(entry.object_id) is str and entry.object_id not in result)
        require(type(item.data) is bytes)
        require(len(item.data) == entry.size and sha256(item.data).hexdigest() == entry.digest)
        result[entry.object_id] = item
    actual = Register(1, candidate.generation, tuple(item.entry for item in result.values()))
    require(index(actual) == approved)
    return tuple(result[key] for key in approved)
