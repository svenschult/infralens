from security.analyzer import service_rule


def detect_device_role(host):
    services = [
        service.get("service", "").lower()
        for service in host.get("services", [])
    ]

    versions = " ".join([
        service.get("version", "").lower()
        for service in host.get("services", [])
    ])

    os_info = host.get("os", "").lower()
    hostname = host.get("hostname", "").lower()

    roles = []

    # Router / Gateway Hinweise
    if "router" in hostname or "gateway" in hostname:
        roles.append("Router / Gateway")

    if "domain" in versions or "kerberos" in versions or "ldap" in services:
        roles.append("Möglicher Domain Controller")

    if "http" in services or "https" in services:
        roles.append("Webserver / Webinterface")

    if "mysql" in services or "postgresql" in services or "ms-sql-s" in services:
        roles.append("Datenbankserver")

    if "microsoft-ds" in services or "netbios-ssn" in services:
        roles.append("SMB/File-Server")

    if "ssh" in services:
        roles.append("Remote-Management-System")

    if "windows" in os_info or "microsoft" in versions:
        roles.append("Windows-System")

    if "linux" in os_info or "ubuntu" in versions or "debian" in versions:
        roles.append("Linux-System")

    if not roles:
        roles.append("Unbekanntes Gerät")

    return roles


def assess_asset_risk(host):
    os_info = host.get("os", "").lower()
    services = host.get("services", [])

    risk = "Nicht bewertet"
    reasons = []
    recommendations = []
    service_names = sorted({item.get("service", "").lower() for item in services})
    for name in service_names:
        service_risk, recommendation = service_rule(name)
        if service_risk == "Nicht bewertet":
            continue
        risk = max_risk(risk, service_risk)
        reasons.append(f"Diensthinweis {name}: {service_risk}")
        if recommendation not in recommendations:
            recommendations.append(recommendation)

    if risk == "Nicht bewertet":
        return {
            "risk": risk,
            "reasons": ["Keine bewertbaren offenen Dienste. OS-Hinweise allein reichen nicht aus."],
            "recommendations": ["Systemangaben und Dienstumfang mit dem Inventar abgleichen."],
        }

    versions = " ".join([
        service.get("version", "").lower()
        for service in services
    ])

    # Alte Betriebssysteme
    if "windows xp" in os_info:
        risk = max_risk(risk, "Critical")
        reasons.append("Windows XP als OS-Hinweis, unbestätigt")
        recommendations.append("Version verifizieren und bei Bedarf Ersatz planen.")

    elif "windows 7" in os_info:
        risk = max_risk(risk, "High")
        reasons.append("Windows 7 als OS-Hinweis, unbestätigt")
        recommendations.append("Supportstatus prüfen und bei Bedarf ein Upgrade planen.")

    elif "windows server 2003" in os_info:
        risk = max_risk(risk, "Critical")
        reasons.append("Windows Server 2003 als OS-Hinweis, unbestätigt")
        recommendations.append("Version verifizieren und bei Bedarf Ersatz planen.")

    elif "windows server 2008" in os_info:
        risk = max_risk(risk, "High")
        reasons.append("Windows Server 2008 als OS-Hinweis, unbestätigt")
        recommendations.append("Supportstatus prüfen und bei Bedarf eine Migration planen.")

    # Zusätzliche Hostregel für Telnet.
    if "telnet" in service_names:
        risk = max_risk(risk, "Critical")
        reasons.append("Hinweis auf Telnet")
        recommendations.append("Telnet deaktivieren und SSH verwenden.")

    if "fritz" in versions or "openwrt" in versions or "router" in versions:
        risk = max_risk(risk, "Medium")
        reasons.append("Router-/Firmware-Hinweis erkannt")
        recommendations.append("Firmware-Version prüfen und Updates einspielen.")

    return {
        "risk": risk,
        "reasons": reasons,
        "recommendations": recommendations
    }


def max_risk(current, new):
    order = {
        "Nicht bewertet": 0,
        "Low": 1,
        "Medium": 2,
        "High": 3,
        "Critical": 4
    }

    if order[new] > order[current]:
        return new

    return current


def create_asset_inventory(hosts):
    inventory = []

    for host in hosts:
        risk_assessment = assess_asset_risk(host)

        asset = {
            "hostname": host.get("hostname", "Unbekannt"),
            "host_id": host.get("host_id", host.get("ip", "Unbekannt")),
            "ip": host.get("ip", "Unbekannt"),
            "os": host.get("os", "Unbekannt"),
            "mac": host.get("mac", "Unbekannt"),
            "roles": detect_device_role(host),
            "services": host.get("services", []),
            "risk": risk_assessment["risk"],
            "risk_reasons": risk_assessment["reasons"],
            "recommendations": risk_assessment["recommendations"]
        }

        inventory.append(asset)

    inventory.sort(
        key=lambda item: risk_sort_value(item["risk"]),
        reverse=True
    )

    return inventory


def risk_sort_value(risk):
    values = {
        "Critical": 4,
        "High": 3,
        "Medium": 2,
        "Low": 1
    }

    return values.get(risk, 0)
