import socket
from ipaddress import ip_address


def get_scanner_ip():
    # Lokale IP des Prüfgeräts ermitteln
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))

        scanner_ip = sock.getsockname()[0]

        sock.close()

        return scanner_ip

    except Exception:
        return "Unbekannt"


def create_scan_context(*, local_scan: bool = False) -> dict:
    return {
        "scanner_ip": get_scanner_ip() if local_scan else "Unbekannt",
        "scanner_role": "Prüfgerät / Scan-System",
        "scanner_confirmed": False,
        "exclude_from_inventory": False,
        "note": "Prüfgerät nicht bestätigt. Kein Host ausgeschlossen.",
    }


def _address(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    try:
        address = ip_address(value)
    except ValueError:
        return None
    if address.is_unspecified or address.is_multicast or address.is_loopback or str(address) == "255.255.255.255":
        return None
    return str(address)


def filter_scanner_from_assets(asset_inventory: list[dict], scan_context: dict) -> list[dict]:
    """Nur eine ausdrücklich bestätigte, im Lauf eindeutige Adresse ausschließen."""
    if (scan_context.get("exclude_from_inventory") is not True
            or scan_context.get("scanner_confirmed") is not True):
        return asset_inventory

    scanner = _address(scan_context.get("scanner_ip"))
    if scanner is None:
        return asset_inventory

    matches = [host for host in asset_inventory if _address(host.get("ip")) == scanner]
    if len(matches) != 1:
        return asset_inventory
    return [host for host in asset_inventory if host is not matches[0]]
