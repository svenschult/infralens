"""Unveränderliche Zuordnung eines Berichtslaufs ohne Kundenfreitexte."""

from dataclasses import dataclass
import re


def valid_customer_id(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch("[a-f0-9]{32}", value) is not None


@dataclass(frozen=True)
class ReportAssignment:
    customer_id: str
    reference: str

    def __post_init__(self) -> None:
        if not valid_customer_id(self.customer_id):
            raise ValueError("Ungültige Kundenkennung.")
        if not isinstance(self.reference, str) or not re.fullmatch(
            "[A-Za-z0-9][A-Za-z0-9-]{0,31}", self.reference
        ):
            raise ValueError("Ungültige Auftragsreferenz.")


def run_name(timestamp: str, run_id: str, assignment: ReportAssignment | None) -> str:
    if assignment is not None and not isinstance(assignment, ReportAssignment):
        raise ValueError("Ungültige Zuordnung.")
    if not valid_customer_id(run_id):
        raise ValueError("Ungültige Laufkennung.")
    owner = assignment.customer_id if assignment else "ohne"
    return f"run_{timestamp}_{owner}_{run_id}"


def report_label(assignment: ReportAssignment | None, run_id: str) -> str:
    owner = (f"Kunden-ID: {assignment.customer_id} | Auftrag: {assignment.reference}"
             if assignment else "Ohne Auftraggeber")
    return f"{owner} | Lauf: {run_id}"
