from io import StringIO


def parse_nmap_file(file_path):
    findings = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("PORT"):
                continue

            parts = line.split()

            if len(parts) >= 3 and "/tcp" in parts[0]:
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

    stream = StringIO(snapshot, newline=None) if snapshot is not None else open(file_path, encoding="utf-8")
    with stream as file:
        for line in file:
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

                if len(parts) >= 3 and "/tcp" in parts[0]:
                    port = parts[0]
                    state = parts[1]
                    service = parts[2]
                    version = " ".join(parts[3:]) if len(parts) > 3 else "unknown"

                    current_host["services"].append({
                        "port": port,
                        "state": state,
                        "service": service,
                        "version": version
                    })

        # letzten Host hinzufügen
        if current_host:
            hosts.append(current_host)

    return hosts
