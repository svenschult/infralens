import re
from io import StringIO

from parsing.import_limits import ImportProblem, decode_import, read_import


def _port_protocol(token, number):
    port, _, protocol = token.partition("/")
    if not re.fullmatch(r"[1-9][0-9]{0,4}", port) or int(port) > 65535:
        raise ImportProblem(f"Zeile {number}: Ungültiger Port (1 bis 65535).")
    return protocol


def parse_nmap_file(file_path):
    findings = []

    with StringIO(decode_import(read_import(file_path)), newline=None) as file:
        for number, line in enumerate(file, 1):
            line = line.strip()

            if not line or line.startswith("PORT"):
                continue

            parts = line.split()

            if len(parts) >= 3 and parts[0].endswith("/tcp") and _port_protocol(parts[0], number) == "tcp":
                port = parts[0]
                state = parts[1]
                service = parts[2]
                version = " ".join(parts[3:]) if len(parts) > 3 else "unknown"

                findings.append({
                    "port": port,
                    "state": state,
                    "service": service,
                    "version": version
                })

    return findings


def parse_target_info(file_path):
    hosts = parse_nmap_hosts(file_path)
    if hosts:
        return {
            field: hosts[0][field]
            for field in ("ip", "hostname", "os", "mac")
        }

    return {
        "ip": "Unbekannt",
        "hostname": "Unbekannt",
        "os": "Unbekannt",
        "mac": "Unbekannt"
    }


def parse_nmap_hosts(file_path, *, snapshot: str | None = None):
    hosts = []
    current_host = None
    port_section_started = False

    text = decode_import(read_import(file_path)) if snapshot is None else snapshot
    with StringIO(text, newline=None) as file:
        for number, line in enumerate(file, 1):
            line = line.strip()

            # Neuer Host im Nmap-Report
            if line.startswith("Nmap scan report for"):
                if current_host:
                    hosts.append(current_host)

                value = line.replace("Nmap scan report for", "").strip()

                hostname = "Unbekannt"
                ip = "Unbekannt"

                if "(" in value and ")" in value:
                    hostname = value.split("(")[0].strip()
                    ip = value.split("(")[1].replace(")", "").strip()
                else:
                    ip = value

                current_host = {
                    "hostname": hostname,
                    "ip": ip,
                    "os": "Unbekannt",
                    "mac": "Unbekannt",
                    "services": []
                }

                port_section_started = False

            # MAC-Adresse erfassen
            elif current_host and line.startswith("MAC Address:"):
                current_host["mac"] = line.replace("MAC Address:", "").strip()

            # Betriebssystem erfassen
            elif current_host and line.startswith("OS details:"):
                current_host["os"] = line.replace("OS details:", "").strip()

            elif current_host and line.startswith("Running:"):
                if current_host["os"] == "Unbekannt":
                    current_host["os"] = line.replace("Running:", "").strip()

            # Port-Tabelle beginnt
            elif current_host and line.startswith("PORT"):
                port_section_started = True

            # Dienste erfassen
            elif current_host and port_section_started:
                if not line:
                    continue

                parts = line.split()
                token = parts[0]
                if token.startswith(("|", "#")):
                    continue
                # Freitext wie „OS/Service Info“ gehört nicht zur Porttabelle.
                has_state = len(parts) > 1 and parts[1] in ("open", "closed", "filtered")
                if not (has_state or token.endswith(("/tcp", "/udp", "/sctp"))
                        or re.match(r"[0-9]+/", token)):
                    continue
                protocol = _port_protocol(token, number)
                if protocol != "tcp" or len(parts) < 3:
                    current_host["limited"] = True
                    continue
                state, service = parts[1:3]
                if state not in ("open", "closed", "filtered"):
                    current_host["limited"] = True
                current_host["services"].append({
                    "port": token,
                    "state": state,
                    "service": service,
                    "version": " ".join(parts[3:]) or "unknown",
                })

        # letzten Host hinzufügen
        if current_host:
            hosts.append(current_host)

    return hosts
