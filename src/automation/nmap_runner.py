
import os
import socket
import subprocess
import ipaddress
import shutil
import platform

from pathlib import Path


def find_nmap_executable():

    executable = shutil.which("nmap")

    if executable:
        return executable

    system = platform.system()

    possible_paths = []

    if system == "Windows":

        possible_paths = [
            r"C:\Program Files (x86)\Nmap\nmap.exe",
            r"C:\Program Files\Nmap\nmap.exe"
        ]

    elif system == "Linux":

        possible_paths = [
            "/usr/bin/nmap",
            "/usr/local/bin/nmap"
        ]

    elif system == "Darwin":

        possible_paths = [
            "/opt/homebrew/bin/nmap",
            "/usr/local/bin/nmap"
        ]

    for path in possible_paths:

        if os.path.isfile(path):
            return path

    return None


def get_local_ip():

    try:

        with socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        ) as sock:

            sock.connect(("8.8.8.8", 80))

            return sock.getsockname()[0]

    except OSError:

        return None


def get_network_range(local_ip):

    try:

        network = ipaddress.ip_network(
            f"{local_ip}/24",
            strict=False
        )

        return str(network)

    except ValueError:

        return None


def get_scan_environment():

    local_ip = get_local_ip()

    return {
        "nmap_path": find_nmap_executable(),
        "local_ip": local_ip,
        "suggested_network": (
            get_network_range(local_ip)
            if local_ip
            else None
        )
    }


def validate_scan_target(target):

    target = target.strip()

    if not target:

        raise ValueError(
            "Bitte ein Zielnetzwerk angeben."
        )

    try:

        network = ipaddress.ip_network(
            target,
            strict=False
        )

    except ValueError as error:

        raise ValueError(
            "Bitte eine gültige IP-Adresse "
            "oder ein CIDR-Netzwerk angeben."
        ) from error

    if network.version != 4:

        raise ValueError(
            "Derzeit werden nur IPv4-Ziele unterstützt."
        )

    if network.num_addresses > 256:

        raise ValueError(
            "In dieser Version sind maximal "
            "256 IP-Adressen pro Scan erlaubt."
        )

    return str(network)


def build_nmap_command(
    target,
    output_path,
    profile="standard"
):

    nmap_path = find_nmap_executable()

    if not nmap_path:

        raise FileNotFoundError(
            "Nmap wurde nicht gefunden."
        )

    target = validate_scan_target(target)

    profiles = {
        "discovery": ["-sn"],
        "standard": ["-sV"],
        "inventory": ["-sV", "-O"]
    }

    if profile not in profiles:

        raise ValueError(
            "Unbekanntes Scan-Profil."
        )

    output_path = Path(output_path).resolve()

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    return [
        nmap_path,
        *profiles[profile],
        "--stats-every",
        "5s",
        "-oN",
        str(output_path),
        target
    ]


# ==========================================
# CLI INTERFACE
# ==========================================

def run_nmap_scan(output_path="scans/scan.txt"):

    environment = get_scan_environment()

    if not environment["nmap_path"]:

        print("[!] Nmap wurde nicht gefunden.")

        return False

    local_ip = environment["local_ip"]

    network_range = environment["suggested_network"]

    if not local_ip or not network_range:

        print(
            "[!] Netzwerk konnte nicht erkannt werden."
        )

        return False

    print(f"[+] Lokale IP erkannt: {local_ip}")

    print(
        f"[i] Vorgeschlagener Netzwerkbereich: "
        f"{network_range}"
    )

    target = input(
        f"[?] Zielnetzwerk [{network_range}]: "
    ).strip() or network_range

    try:

        target = validate_scan_target(target)

    except ValueError as error:

        print(f"[!] {error}")

        return False

    confirm = input(
        f"[?] Autorisiertes Netzwerk scannen? "
        f"{target} (y/n): "
    ).strip().lower()

    if confirm != "y":

        print("[+] Scan abgebrochen.")

        return False

    try:

        command = build_nmap_command(
            target=target,
            output_path=output_path,
            profile="inventory"
        )

        print("[+] Starte Nmap-Scan ...")

        subprocess.run(
            command,
            check=True
        )

        print(
            f"[+] Scan gespeichert: {output_path}"
        )

        return True

    except (
        OSError,
        ValueError,
        subprocess.CalledProcessError
    ) as error:

        print(f"[!] Scan fehlgeschlagen: {error}")

        return False
