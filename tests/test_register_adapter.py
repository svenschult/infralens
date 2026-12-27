import unittest
from dataclasses import replace
from hashlib import sha256
from unittest.mock import patch

from prototypes.import_register import Copy, Entry, Register
from prototypes.register_adapter import Binding, Run, collect_v1
from prototypes.snapshot_archive import pack, unpack
from reporting.assignment import ReportAssignment, report_label


class AdapterTests(unittest.TestCase):
    def setUp(self):
        load = self.enterContext(patch("customers.customer_manager.load_customers",
                                       side_effect=AssertionError("Keine lokale Ablage")))
        self.addCleanup(load.assert_not_called)
        customers, bindings, runs = [], [], []
        for letter in ("a", "b"):
            owner = letter * 32
            customer = dict(id=owner, company="Testfirma", project="Testprojekt")
            customers.append(customer)
            assignment = ReportAssignment(owner, "REF-7")
            project = "p" + letter
            bindings.append(Binding(assignment, "Testfirma", "Testprojekt", project, "order7"))
            copies = []
            for kind in ("import", "markdown", "security", "nis2"):
                data = (letter + kind).encode("ascii")
                entry = Entry(owner, project, "order7", owner, "v1", letter + kind,
                              kind, len(data), sha256(data).hexdigest())
                copies.append(Copy(entry, data))
            runs.append(Run(7, owner, assignment, project, "v1",
                            report_label(assignment, owner), tuple(copies)))
        self.a, self.b = runs
        self.plan = Register(1, 7, tuple(x.entry for run in runs for x in run.copies))
        self.inputs = dict(expected=self.plan, customers=tuple(customers),
                           bindings=tuple(bindings), runs=tuple(runs))

    def reject(self, **changes):
        with self.assertRaises(ValueError):
            collect_v1(**(self.inputs | changes))

    def test_same_names_and_reference_through_archive(self):
        items = collect_v1(**(self.inputs | {"runs": (self.b, self.a)}))
        self.assertEqual(items, self.a.copies + self.b.copies)
        meta = ("f" * 32, "2026-01-01T00:00:00Z")
        self.assertEqual(unpack(pack(self.plan, items, *meta), self.plan, *meta), items)

    def test_missing_duplicate_or_changed_customer(self):
        a, b = self.inputs["customers"]
        for records in (None, (), (a,), (a, a), (a, b, b), (a, b | {"project": "Neu"}),
                        (a, b | {"company": "Neu"})):
            self.reject(customers=records)

    def test_missing_duplicate_or_swapped_binding(self):
        a, b = self.inputs["bindings"]
        for bindings in (None, (a,), (a, a), (a, b, a), (replace(a, project_id=b.project_id), b),
                         (replace(a, assignment=b.assignment), b), (replace(a, project=""), b)):
            self.reject(bindings=bindings)

    def test_wrong_run_context(self):
        a, b = self.a, self.b
        for change in (dict(assignment=b.assignment), dict(project_id=b.project_id),
                       dict(assignment=ReportAssignment(a.assignment.customer_id, "OTHER")),
                       dict(label=b.label), dict(revision="v2"), dict(generation=8),
                       dict(generation=7.0), dict(copies=b.copies)):
            self.reject(runs=(replace(a, **change), b))

    def test_incomplete_or_duplicate(self):
        a, b = self.a, self.b
        for runs in ((a,), (a, a), (a, b, b), (a, replace(b, copies=b.copies[1:])),
                     (a, replace(b, copies=b.copies[:1] * 4))):
            self.reject(runs=runs)

    def test_changed_source_bytes(self):
        bad = replace(self.a.copies[0], data=self.b.copies[0].data)
        self.reject(runs=(replace(self.a, copies=(bad,) + self.a.copies[1:]), self.b))

    def test_late_failure_after_last_run(self):
        def interrupted():
            yield self.a
            yield self.b
            raise OSError("synthetic")

        with self.assertRaises(OSError):
            collect_v1(**(self.inputs | {"runs": interrupted()}))
        self.assertEqual(collect_v1(**self.inputs), self.a.copies + self.b.copies)

    def test_two_orders_for_one_customer(self):
        first = self.inputs["bindings"][0]
        owner = first.assignment.customer_id
        second = replace(first, order_id="order8", assignment=ReportAssignment(owner, "REF-8"))
        copies = tuple(replace(x, entry=replace(x.entry, customer=owner,
                       project=first.project_id, order=second.order_id)) for x in self.b.copies)
        run = replace(self.b, assignment=second.assignment, project_id=first.project_id,
                      label=report_label(second.assignment, self.b.run_id), copies=copies)
        expected = replace(self.plan, entries=tuple(x.entry for x in self.a.copies + copies))
        args = dict(expected=expected, customers=self.inputs["customers"][:1],
                    bindings=(first, second), runs=(self.a, run))
        self.assertEqual(collect_v1(**args), self.a.copies + copies)
        wrong = replace(run, assignment=first.assignment,
                        label=report_label(first.assignment, run.run_id))
        self.reject(**(args | {"runs": (self.a, wrong)}))
        duplicate = replace(second, assignment=first.assignment)
        self.reject(**(args | {"bindings": (first, duplicate), "runs": (self.a, wrong)}))
