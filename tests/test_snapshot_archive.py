import io
import tarfile
import unittest
from dataclasses import replace

from prototypes.import_register import Register
from prototypes.snapshot_archive import MAX_ARCHIVE, MAX_OBJECT, pack, unpack
from tests.test_import_register import sample


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.items = tuple(sample(c, k) for c in ("a", "b") for k in ("import", "nis2"))
        self.plan = Register(1, 7, tuple(x.entry for x in self.items))
        self.meta = ("a" * 32, "2026-01-01T00:00:00Z")
        self.plain = pack(self.plan, self.items, *self.meta)
        with tarfile.open(fileobj=io.BytesIO(self.plain), mode="r:") as archive:
            self.entries = archive.getmembers()

    def test_independent_tar_reader_and_new_target(self):
        self.assertEqual([e.name for e in self.entries],
                         ["manifest.json"] + [x.entry.object_id for x in self.items])
        restored = unpack(self.plain, self.plan, *self.meta)
        self.assertEqual(restored, self.items)
        self.assertIsNot(restored[0], self.items[0])

    def test_manifest_and_assignment(self):
        for old, new in ((b'"schema":1', b'"schema":2'), (b'"order":"same"', b'"order":"swap"'),
                         (b'"customer":"a"', b'"customer":"b"')):
            changed = self.plain.replace(old, new, 1)
            with self.assertRaises(ValueError):
                unpack(changed, self.plan, *self.meta)
        other = replace(self.plan, generation=8)
        with self.assertRaises(ValueError):
            unpack(self.plain, other, *self.meta)

    def test_missing_duplicate_unexpected_and_reordered(self):
        a, b, c = [e.offset for e in self.entries[1:4]]
        first, second = self.plain[a:b], self.plain[b:c]
        for blocks in (second, first * 2, second + first, first + second + first):
            with self.assertRaises(ValueError):
                unpack(self.plain[:a] + blocks + self.plain[c:], self.plan, *self.meta)

    def test_content_padding_and_end(self):
        start = self.entries[1].offset_data
        for pos in (start, start + self.entries[1].size, len(self.plain) - 1):
            with self.assertRaises(ValueError):
                unpack(self.plain[:pos] + b"!" + self.plain[pos + 1:], self.plan, *self.meta)
        for data in (self.plain[:-1], self.plain + b"x", bytes(MAX_ARCHIVE + 1)):
            with self.assertRaises(ValueError):
                unpack(data, self.plan, *self.meta)

    def test_limits(self):
        for entries in (self.plan.entries * 9, (replace(self.plan.entries[0], size=MAX_OBJECT + 1),)):
            with self.assertRaises(ValueError):
                pack(replace(self.plan, entries=entries), self.items, *self.meta)
