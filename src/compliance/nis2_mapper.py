def map_findings_to_nis2(findings, guidance, network_analysis, host_inventory):
    nis2_mapping = {
        "Risk Management": [],
        "Access Control": [],
        "Cyber Hygiene": [],
        "Incident Handling": [],
        "Business Continuity": [],
        "Supply Chain / System Security": [],
        "Secure Communication": []
    }

    for finding in findings:
        service = finding.get("service", "").lower()
        risk = finding.get("risk", "Low")
        port = finding.get("port", "Unbekannt")
        version = finding.get("version", "Unbekannt")

        host_ip = finding.get("host_id", finding.get("host_ip", "Unbekannt"))
        finding_text = f"Host {host_ip} / Port {port} / {service} / Heuristische Einstufung: {risk} / Banner: {version}"
        if finding.get("evidence_limit"):
            finding_text += f" / {finding['evidence_limit']}"

        if risk in ["Critical", "High"]:
            nis2_mapping["Risk Management"].append(finding_text)

        if service in ["ssh", "ftp", "telnet", "netbios-ssn", "microsoft-ds"]:
            nis2_mapping["Access Control"].append(finding_text)

        if service in ["ftp", "telnet"]:
            nis2_mapping["Cyber Hygiene"].append(finding_text)

        if service in ["http", "https"]:
            nis2_mapping["Supply Chain / System Security"].append(finding_text)

        if service in ["http", "https", "ssh"]:
            nis2_mapping["Secure Communication"].append(finding_text)

        if service in ["mysql", "postgresql", "ms-sql-s"]:
            nis2_mapping["Business Continuity"].append(finding_text)

    host = host_inventory.get("host_id", host_inventory.get("ip", "Unbekannt"))
    if guidance:
        nis2_mapping["Incident Handling"].append(
            f"Host {host} / Prüfhinweis: Vorfallbearbeitung und Monitoring prüfen."
        )

    for item in network_analysis:
        if item.startswith("Privater IPv4-Adressbereich"):
            nis2_mapping["Risk Management"].append(
                f"Host {host} / Möglicher Netzkontext: {item}"
            )

    roles = host_inventory.get("roles", [])
    for role in roles:
        if "Server" in role or "System" in role:
            nis2_mapping["Risk Management"].append(
                f"Host {host} / Mögliche Rolle: {role}"
            )

    return nis2_mapping


def calculate_nis2_statistics(nis2_mapping):
    total_items = sum(len(items) for items in nis2_mapping.values())

    statistics = {}

    for category, items in nis2_mapping.items():
        count = len(items)

        if total_items == 0:
            percentage = 0
        else:
            percentage = round((count / total_items) * 100, 2)

        statistics[category] = {
            "count": count,
            "percentage": percentage
        }

    return statistics
