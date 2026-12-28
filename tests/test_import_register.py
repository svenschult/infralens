import unittest
from dataclasses import replace
from hashlib import sha256

from prototypes.import_register import Copy, Entry, Register, snapshot


def sample(owner, kind):
    data = (owner + kind).encode("ascii")
    entry = Entry(owner, "p" + owner, "same", "run" + owner, "v1",
                  owner + kind, kind, len(data), sha256(data).hexdigest())
    return Copy(entry, data)


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.items = tuple(sample(owner, kind) for owner in ("a", "b")
                           for kind in ("import", "markdown", "security", "nis2"))
        self.plan = Register(1, 7, tuple(item.entry for item in self.items))

    def check(self, items):
        candidate = Register(1, 7, tuple(item.entry for item in items))
        return snapshot(self.plan, candidate, items)

    def test_same_reference_different_customers(self):
        self.assertEqual(self.check(self.items[::-1]), self.items)

    def test_unknown_version_and_generation(self):
        for version, generation in ((True, 7), (1.0, 7), (2, 7), (1, 6), (1, 7.0)):
            with self.assertRaises(ValueError):
                snapshot(self.plan, Register(version, generation, self.plan.entries), self.items)

    def test_reassigned_register_and_copies(self):
        for change in (dict(customer="b"), dict(project="pb"), dict(order="other"),
                       dict(source_revision="v2"), dict(run="new")):
            altered = tuple(replace(x, entry=replace(x.entry, **change))
                            for x in self.items[:4])
            with self.assertRaises(ValueError):
                self.check(altered + self.items[4:])

    def test_incomplete_extra_or_duplicate(self):
        for items in ((), self.items[1:], self.items[:-1], self.items[4:],
                      self.items * 2, self.items + (sample("c", "import"),)):
            with self.assertRaises(ValueError):
                self.check(items)
            with self.assertRaises(ValueError):
                snapshot(self.plan, self.plan, items)

    def test_invalid_plan(self):
        first = self.plan.entries[0]
        for changes in (dict(object_id="../x"), dict(kind="unknown"), dict(run="runb"),
                        dict(size=True), dict(digest="0"), dict(order="")):
            entries = (replace(first, **changes),) + self.plan.entries[1:]
            plan = Register(1, 7, entries)
            with self.assertRaises(ValueError):
                snapshot(plan, plan, (replace(self.items[0], entry=entries[0]),) + self.items[1:])

    def test_changed_swapped_or_mutable_bytes(self):
        for data in (b"", self.items[4].data, bytearray(self.items[0].data)):
            with self.assertRaises(ValueError):
                self.check((replace(self.items[0], data=data),) + self.items[1:])

    def test_failed_read_returns_no_partial_snapshot(self):
        def interrupted():
            yield from self.items
            raise OSError("synthetic")

        previous = self.check(self.items)
        original = previous
        with self.assertRaises(OSError):
            previous = snapshot(self.plan, self.plan, interrupted())
        self.assertIs(previous, original)
        self.assertEqual(self.check(self.items), original)

    def test_inconsistent_baseline(self):
        duplicate = replace(self.items[0], entry=replace(self.items[0].entry, object_id="extra"))
        for items in (self.items[1:], self.items[:2], self.items * 2, self.items + (duplicate,)):
            plan = Register(1, 7, tuple(x.entry for x in items))
            with self.assertRaises(ValueError):
                snapshot(plan, plan, items)

    def test_relabelled_copy_with_unchanged_bytes(self):
        first = self.items[0]
        wrong = replace(first, entry=replace(first.entry, order="other"))
        with self.assertRaises(ValueError):
            snapshot(self.plan, self.plan, (wrong,) + self.items[1:])

    def test_recomputed_digest_does_not_replace_approval(self):
        first = self.items[0]
        changed = replace(first, data=b"changed", entry=replace(
            first.entry, digest=sha256(b"changed").hexdigest()))
        with self.assertRaises(ValueError):
            self.check((changed,) + self.items[1:])
