
import json
import os

from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from reporting.assignment import valid_customer_id


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CUSTOMER_FILE = PROJECT_ROOT / "data" / "customers.json"


class CustomerDataError(ValueError):
    """Verständliche Meldung ohne Kundendaten oder lokale Pfade."""


class SavedButLocked(CustomerDataError):
    """Die Änderung ist bereits gespeichert."""


CONFLICT = "Kundendaten wurden geändert oder sind gesperrt. Bitte erneut laden."


def _unique_fields(pairs):
    values = dict(pairs)
    if len(values) != len(pairs):
        raise CustomerDataError("Doppelte Felder in der Kundendatei.")
    return values


def _validate(customers):
    if not isinstance(customers, list):
        raise CustomerDataError("Die Kundendatei muss eine Liste enthalten.")
    seen = set()
    for index, row in enumerate(customers, 1):
        error = CustomerDataError(f"Ungültiger Kundendatensatz an Position {index}.")
        if not isinstance(row, dict) or not valid_customer_id(row.get("id")):
            raise error
        if row["id"] in seen:
            raise CustomerDataError("Kunden-ID mehrfach vorhanden. Bitte Kundendatei prüfen.")
        seen.add(row["id"])
        for key in ("company", "contact", "location", "email", "phone", "project",
                    "created_at", "updated_at"):
            value = row.get(key, "")
            if not isinstance(value, str) or not value.isprintable():
                raise error
        if not row.get("company", "").strip():
            raise error
        notes = row.get("notes", [])
        if not isinstance(notes, list):
            raise error
        for note in notes:
            if not isinstance(note, dict) or not all(
                isinstance(note.get(key, ""), str) for key in ("text", "type", "created_at")
            ) or not note.get("text", "").strip():
                raise error


def _check_path():
    for path in (CUSTOMER_FILE.parent, CUSTOMER_FILE):
        if path.is_symlink() or path.is_junction():
            raise CustomerDataError("Verknüpfte Kundendateien oder Datenordner sind nicht zulässig.")


def _read_store():
    try:
        _check_path()
        raw = CUSTOMER_FILE.read_bytes()
    except FileNotFoundError:
        return [], None
    except OSError:
        raise CustomerDataError("Kundendatei nicht lesbar. Zugriff prüfen.") from None

    try:
        rows = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_fields)
        _validate(rows)
        # Auch ungültige Unicode-Escapes und nicht endliche Zahlen ablehnen.
        json.dumps(rows, ensure_ascii=False, allow_nan=False).encode("utf-8")
    except CustomerDataError:
        raise
    except (ValueError, RecursionError):
        raise CustomerDataError("Kundendatei beschädigt. Bitte UTF-8 und JSON prüfen.") from None
    return rows, raw


def load_customers():
    return _read_store()[0]


def save_customers(customers, *, expected):
    """Nur den zuvor gelesenen Stand ersetzen. Die Sperre gilt für InfraLens."""
    _validate(customers)
    try:
        payload = json.dumps(customers, indent=4, ensure_ascii=False, allow_nan=False).encode("utf-8")
        # JSON darf auch in Zusatzfeldern keine Schlüssel oder Typen still ändern.
        if json.loads(payload, object_pairs_hook=_unique_fields) != customers:
            raise ValueError
    except (TypeError, ValueError, OverflowError, RecursionError):
        raise CustomerDataError("Ungültige Kundendaten. Eingaben und Zusatzfelder prüfen.") from None

    saved = False
    lock = CUSTOMER_FILE.with_name(CUSTOMER_FILE.name + ".lock")
    temporary = None
    try:
        _check_path()
        CUSTOMER_FILE.parent.mkdir(parents=True, exist_ok=True)
        try:
            lock.touch(exist_ok=False)
        except FileExistsError:
            raise CustomerDataError(CONFLICT) from None
        try:
            with NamedTemporaryFile(
                mode="wb", dir=CUSTOMER_FILE.parent,
                prefix=CUSTOMER_FILE.name + ".", suffix=".tmp", delete=False
            ) as stream:
                temporary = Path(stream.name)
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            if _read_store()[1] != expected:
                raise CustomerDataError(CONFLICT)
            os.replace(temporary, CUSTOMER_FILE)
            saved = True
            temporary = None
        finally:
            try:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)
            finally:
                try:
                    lock.unlink(missing_ok=True)
                except OSError:
                    if saved:
                        raise SavedButLocked(
                            "Änderung gespeichert. Die Sperre konnte nicht entfernt werden. "
                            "Bitte nicht erneut speichern. Bestand und Sperre prüfen."
                        ) from None
                    raise
    except OSError:
        raise CustomerDataError("Speicherfehler. Kundendatei und Schreibrechte prüfen.") from None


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

    customers, expected = _read_store()

    customers.append(customer)

    save_customers(customers, expected=expected)

    return customer


def get_customer_by_id(customer_id):

    customers = load_customers()

    for customer in customers:

        if customer["id"] == customer_id:
            return customer

    return None


def update_customer(customer_id, *, original=None, **fields):

    customers, expected = _read_store()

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

        if original is not None and original != customer:
            raise CustomerDataError(CONFLICT)

        for key, value in fields.items():

            if key not in allowed_fields:
                continue

            if not isinstance(value, str):
                raise CustomerDataError("Ungültiger Feldtyp.")
            value = value.strip()

            if key == "company" and not value:
                raise ValueError(
                    "Der Firmenname darf nicht leer sein."
                )

            customer[key] = value

        customer["updated_at"] = datetime.now().strftime(
            "%Y-%m-%d %H:%M"
        )

        save_customers(customers, expected=expected)

        return customer

    raise ValueError("Auftraggeber nicht gefunden.")


def add_customer_note(
    customer_id,
    note_type,
    text,
    *,
    original=None
):

    customers, expected = _read_store()

    for customer in customers:

        if customer["id"] == customer_id:

            if original is not None and customer != original:
                raise CustomerDataError(CONFLICT)
            add_note_to_customer(
                customer,
                note_type,
                text
            )

            save_customers(customers, expected=expected)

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

    except CustomerDataError:
        raise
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
