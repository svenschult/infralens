
import json
import os

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from reporting.assignment import valid_customer_id


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CUSTOMER_FILE = PROJECT_ROOT / "data" / "customers.json"


def ensure_customer_file():

    CUSTOMER_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not CUSTOMER_FILE.exists():

        with CUSTOMER_FILE.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                [],
                file,
                indent=4,
                ensure_ascii=False
            )


def load_customers():

    ensure_customer_file()

    with CUSTOMER_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        customers = json.load(file)

    if not isinstance(customers, list):
        raise ValueError("Ungültiges Kundendatenformat.")

    return customers


def save_customers(customers):

    ensure_customer_file()

    temp_file = CUSTOMER_FILE.with_suffix(".json.tmp")

    with temp_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            customers,
            file,
            indent=4,
            ensure_ascii=False
        )

    os.replace(temp_file, CUSTOMER_FILE)


def create_customer_id(company):

    return uuid4().hex


def add_note_to_customer(customer, note_type, text):

    text = text.strip()

    if not text:
        raise ValueError("Die Notiz darf nicht leer sein.")

    note = {
        "created_at": datetime.now().strftime(
            "%Y-%m-%d %H:%M"
        ),
        "type": note_type,
        "text": text
    }

    customer.setdefault("notes", []).append(note)

    return customer


# ==========================================
# CUSTOMER SERVICE
# ==========================================

def create_customer(
    company,
    contact="",
    location="",
    email="",
    phone="",
    project="",
    first_note=""
):

    company = company.strip()

    if not company:
        raise ValueError(
            "Ein Firmenname muss angegeben werden."
        )

    customer = {
        "id": create_customer_id(company),
        "company": company,
        "contact": contact.strip(),
        "location": location.strip(),
        "email": email.strip(),
        "phone": phone.strip(),
        "project": project.strip(),
        "created_at": datetime.now().strftime(
            "%Y-%m-%d %H:%M"
        ),
        "notes": []
    }

    if first_note.strip():

        add_note_to_customer(
            customer,
            "Erstnotiz",
            first_note
        )

    customers = load_customers()

    customers.append(customer)

    save_customers(customers)

    return customer


def get_customer_by_id(customer_id):

    customers = load_customers()

    for customer in customers:

        if customer["id"] == customer_id:
            return customer

    return None


def update_customer(customer_id, **fields):

    customers = load_customers()

    allowed_fields = {
        "company",
        "contact",
        "location",
        "email",
        "phone",
        "project"
    }

    for customer in customers:

        if customer["id"] != customer_id:
            continue

        for key, value in fields.items():

            if key not in allowed_fields:
                continue

            value = str(value).strip()

            if key == "company" and not value:
                raise ValueError(
                    "Der Firmenname darf nicht leer sein."
                )

            customer[key] = value

        customer["updated_at"] = datetime.now().strftime(
            "%Y-%m-%d %H:%M"
        )

        save_customers(customers)

        return customer

    raise ValueError("Auftraggeber nicht gefunden.")


def add_customer_note(
    customer_id,
    note_type,
    text
):

    customers = load_customers()

    for customer in customers:

        if customer["id"] == customer_id:

            add_note_to_customer(
                customer,
                note_type,
                text
            )

            save_customers(customers)

            return customer

    raise ValueError("Auftraggeber nicht gefunden.")


# ==========================================
# CLI INTERFACE
# ==========================================

def create_new_customer():

    print("\n[+] Neuen Auftraggeber anlegen\n")

    company = input("Firma / Auftraggeber: ")
    contact = input("Ansprechpartner: ")
    location = input("Standort: ")
    email = input("E-Mail: ")
    phone = input("Telefon: ")
    project = input("Projektbezeichnung: ")

    first_note = ""

    add_first_note = input(
        "\nNotiz / besondere Wünsche hinzufügen? (y/n): "
    ).lower()

    if add_first_note == "y":

        first_note = input("Notiz: ")

    try:

        customer = create_customer(
            company=company,
            contact=contact,
            location=location,
            email=email,
            phone=phone,
            project=project,
            first_note=first_note
        )

    except ValueError as error:

        print(f"[!] {error}")

        return None

    print(
        f"\n[+] Auftraggeber gespeichert: "
        f"{customer['company']}"
    )

    return customer


def verify_customer(customer: dict, customers: list[dict] | None = None) -> None:
    """Nur eindeutige, unveränderte Kunden- und Projektdaten akzeptieren."""
    if customers is None:
        customers = load_customers()
    if not isinstance(customer, dict) or not valid_customer_id(customer.get("id")):
        raise ValueError("Ungültige Kundenkennung.")
    matches = [row for row in customers if isinstance(row, dict) and row.get("id") == customer["id"]]
    if len(matches) != 1:
        raise ValueError("Kundenkennung fehlt oder ist mehrfach vorhanden.")
    for key in ("company", "project"):
        value = customer.get(key, "")
        if not isinstance(value, str) or not value.isprintable() or matches[0].get(key, "") != value:
            raise ValueError("Kundenzuordnung ungültig oder geändert.")
    if not customer.get("company", "").strip():
        raise ValueError("Firmenname fehlt.")


def select_existing_customer():

    customers = load_customers()

    if not customers:

        print("[!] Keine Auftraggeber vorhanden.")

        return None

    print("\n[+] Vorhandene Auftraggeber\n")

    for index, customer in enumerate(
        customers,
        start=1
    ):

        if not isinstance(customer, dict):
            raise ValueError("Ungültiger Kundeneintrag.")
        print(
            f"{index} - {customer.get('company', '')!r} "
            f"({customer.get('project', '')!r}) ID: {customer.get('id', '')!r}"
        )

    choice = input(
        "\n[?] Auftraggeber auswählen: "
    )

    try:

        selected_index = int(choice) - 1

        if 0 <= selected_index < len(customers):

            selected = customers[selected_index]
            verify_customer(selected, customers)
            return selected

    except ValueError:

        pass

    print("[!] Ungültige Auswahl.")

    return None


def customer_menu():

    print("\n[+] Auftraggeber\n")

    print("1 - Vorhandenen Auftraggeber auswählen")
    print("2 - Neuen Auftraggeber anlegen")
    print("3 - Ohne Auftraggeber fortfahren")
    print("4 - Beenden")

    choice = input("\n[?] Auswahl: ")

    if choice in ("1", "2"):
        selected = select_existing_customer() if choice == "1" else create_new_customer()
        if selected is None:
            raise ValueError("Keine gültige Kundenauswahl.")
        return selected

    if choice == "3":

        print(
            "[i] Es wird ohne Auftraggeber fortgefahren."
        )

        return None

    if choice == "4":

        print("[+] Programm beendet.")

        raise SystemExit(0)

    raise ValueError("Ungültige Auswahl.")
