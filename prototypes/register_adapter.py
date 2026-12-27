"""Teststand für explizit übergebene Kunden, Auftragsbindungen und Laufkopien."""
from dataclasses import dataclass, field

from customers.customer_manager import verify_customer
from reporting.assignment import ReportAssignment, report_label
from prototypes.import_register import Copy, Entry, Register, index, require, snapshot


@dataclass(frozen=True)
class Binding:
    assignment: ReportAssignment
    company: str
    project: str
    project_id: str
    order_id: str


@dataclass(frozen=True)
class Run:
    generation: int
    run_id: str
    assignment: ReportAssignment
    project_id: str
    revision: str
    label: str
    copies: tuple[Copy, ...] = field(repr=False)


def collect_v1(*, expected: Register, customers, bindings, runs) -> tuple[Copy, ...]:
    """Ein kompletter synthetischer Prüfumfang. Keine automatische Datenquelle."""
    approved = index(expected)
    require(type(customers) is tuple and type(bindings) is tuple)
    require(all(type(row) is dict for row in customers))
    owners = {e.customer for e in approved.values()}
    require(len(customers) == len(owners))
    # Nur die benötigten Felder übernehmen. None darf nie den Dateizugriff auslösen.
    records = [{key: row.get(key) for key in ("id", "company", "project")} for row in customers]
    require(all(type(value) is str for row in records for value in row.values()))

    orders = {(e.customer, e.project, e.order) for e in approved.values()}
    mapped = {}
    projects = {}
    for binding in bindings:
        require(type(binding) is Binding and type(binding.assignment) is ReportAssignment)
        assignment = binding.assignment
        owner = assignment.customer_id
        require(type(binding.project) is str and binding.project.strip())
        verify_customer(dict(id=owner, company=binding.company, project=binding.project), records)
        key = (owner, binding.project_id, binding.order_id)
        require(key in orders and key not in mapped and assignment not in mapped.values())
        require(projects.setdefault(owner, binding.project_id) == binding.project_id)
        mapped[key] = assignment
    require(mapped.keys() == orders)

    pending = {e.run: e for e in approved.values()}
    copies = []
    for run in runs:
        require(type(run) is Run and type(run.run_id) is str and run.run_id in pending)
        require(type(run.generation) is int and run.generation == expected.generation)
        e = pending.pop(run.run_id)
        assignment = mapped[e.customer, e.project, e.order]
        require(type(run.assignment) is ReportAssignment and run.assignment == assignment)
        require(run.project_id == e.project and run.revision == e.source_revision)
        require(run.label == report_label(assignment, e.run))
        require(type(run.copies) is tuple and run.copies)
        for item in run.copies:
            require(type(item) is Copy and type(item.entry) is Entry and item.entry.run == e.run)
            require(len(copies) < len(approved))
            copies.append(item)
    require(not pending)
    candidate = Register(1, expected.generation, tuple(item.entry for item in copies))
    return snapshot(expected, candidate, copies)
