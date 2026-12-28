
from reporting.assignment import ReportAssignment

from customers.customer_manager import (
    CustomerDataError,
    SavedButLocked,
    customer_menu,
    verify_customer,
    load_customers,
    create_customer,
    get_customer_by_id,
    update_customer,
    add_customer_note
)


# ==========================================
# CLI INTERFACE
# ==========================================

def confirm_assignment(customer: dict, source: str) -> ReportAssignment:
    reference = input("Auftragsreferenz (1–32 Buchstaben A–Z, Ziffern oder Bindestrich): ").strip()
    assignment = ReportAssignment(customer["id"], reference)
    print(f"Firma: {customer['company']!r} | Projekt: {customer.get('project', '')!r}")
    print(f"Kunden-ID: {assignment.customer_id} | Auftrag: {reference} | Quelle: {str(source)!r}")
    if input("Gehört diese Quelle zum Auftrag? Mit ja bestätigen: ").strip().lower() != "ja":
        raise ValueError("Zuordnung nicht bestätigt.")
    return assignment


def select_customer():

    customer = customer_menu()

    if customer:

        print(
            f"\n[+] Aktiver Auftraggeber: "
            f"{customer['company']}"
        )

    else:

        print(
            "\n[i] Kein Auftraggeber ausgewählt."
        )

    return customer


# ==========================================
# APPLICATION INTERFACE
# ==========================================

def get_customers():

    return load_customers()


def register_customer(
    company,
    contact="",
    location="",
    email="",
    phone="",
    project="",
    first_note=""
):

    return create_customer(
        company=company,
        contact=contact,
        location=location,
        email=email,
        phone=phone,
        project=project,
        first_note=first_note
    )


def get_customer(customer_id):

    return get_customer_by_id(customer_id)


def edit_customer(customer_id, **fields):

    return update_customer(
        customer_id,
        **fields
    )


def save_customer_note(
    customer_id,
    note_type,
    text,
    *,
    original=None
):

    return add_customer_note(
        customer_id,
        note_type,
        text,
        original=original,
    )
