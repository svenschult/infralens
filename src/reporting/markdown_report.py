from reporting.output_text import md
from security.analyzer import EVIDENCE_NOTE
from datetime import datetime
from ai.ai_assistant import generate_ai_explanation


def count_risks(findings):
    risk_count = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0,
        "Nicht bewertet": 0
    }

    for finding in findings:
        risk = finding.get("risk", "Low")

        if risk in risk_count:
            risk_count[risk] += 1

    return risk_count


def count_asset_risks(asset_inventory):
    risk_count = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0,
        "Nicht bewertet": 0
    }

    for asset in asset_inventory:
        risk = asset.get("risk", "Low")

        if risk in risk_count:
            risk_count[risk] += 1

    return risk_count


def create_markdown_report(
    findings,
    output_path,
    target_info,
    attack_paths,
    network_analysis,
    host_inventory,
    topology_notes,
    assets,
    asset_inventory,
    action_plan,
    scan_context,
    management_intelligence,
    *,
    enable_ai: bool = False
) -> None:
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    risk_count = count_risks(findings)
    asset_risk_count = count_asset_risks(asset_inventory)

    score = management_intelligence.get("score")
    level = management_intelligence.get("level", "Unbekannt")
    summary = management_intelligence.get("summary", "")
    deductions = management_intelligence.get("deductions", [])

    content = "# InfraLens Security Assessment Report\n\n"
    if "report_label" in scan_context:
        content += md(scan_context["report_label"]) + "\n\n"
    content += f"Erstellt am: {now}\n\n"

    content += "---\n\n"

    # Management Summary
    content += "## 1. Management Summary\n\n"
    content += "### InfraLens Security Index\n\n"
    score_label = f"{score} / 100" if score is not None else "Nicht bewertbar"
    content += f"**{md(score_label)}**\n\n"
    content += f"**Indexklasse:** {md(level)}\n\n"
    if score is not None:
        content += f"`{create_score_bar(score)}`\n\n"
    content += f"{md(summary)}\n\n"

    content += EVIDENCE_NOTE + "\n\n"

    content += "### Wichtigste Gründe für Punktabzug\n\n"

    if deductions:
        for deduction in deductions[:8]:
            content += (
                f"- {md(deduction.get('category', 'Unbekannt'))}: "
                f"-{md(deduction.get('points', 0))} Punkte – "
                f"{md(deduction.get('reason', 'Keine Begründung'))}\n"
            )
    elif score is None:
        content += "- Ohne Bewertung sind keine Abzüge bestimmbar.\n"
    else:
        content += "- Keine relevanten Punktabzüge erkannt.\n"

    content += "\n---\n\n"

    # Executive Summary
    content += "## 2. Executive Summary\n\n"
    content += f"- Erfasste Hostblöcke: {len(asset_inventory)}\n"
    content += f"- Gefundene offene Dienste: {len(findings)}\n\n"

    content += "### Heuristische Einstufung der Hostblöcke\n\n"
    content += f"- Kritisch: {asset_risk_count['Critical']}\n"
    content += f"- Hoch: {asset_risk_count['High']}\n"
    content += f"- Mittel: {asset_risk_count['Medium']}\n"
    content += f"- Niedrig: {asset_risk_count['Low']}\n"
    content += f"- Nicht bewertet: {asset_risk_count['Nicht bewertet']}\n\n"

    content += "### Heuristische Einstufung der Dienste\n\n"
    content += f"- Kritisch: {risk_count['Critical']}\n"
    content += f"- Hoch: {risk_count['High']}\n"
    content += f"- Mittel: {risk_count['Medium']}\n"
    content += f"- Niedrig: {risk_count['Low']}\n"
    content += f"- Nicht bewertet: {risk_count['Nicht bewertet']}\n\n"

    content += "---\n\n"

    # Scan-Kontext
    content += "## 3. Scan-Kontext\n\n"
    content += f"- Prüfgerät / Scan-System: {md(scan_context.get('scanner_ip', 'Unbekannt'))}\n"
    content += f"- Rolle: {md(scan_context.get('scanner_role', 'Unbekannt'))}\n"
    content += f"- Hinweis: {md(scan_context.get('note', 'Keine Hinweise'))}\n\n"

    content += "---\n\n"

    # Top Risiken
    content += "## 4. Top Risiken & To-do-Liste\n\n"

    top_items_found = False

    for asset in asset_inventory:
        if asset.get("risk") in ["Critical", "High"]:
            top_items_found = True

            content += f"### {md(asset['risk'])} - {md(asset.get('host_id', asset['ip']))}\n\n"
            content += f"- Hostname: {md(asset['hostname'])}\n"
            content += f"- OS-Hinweis: {md(asset['os'])}\n"

            content += "- Gründe:\n"
            for reason in asset["risk_reasons"]:
                content += f"  - {md(reason)}\n"

            content += "- Empfohlene Maßnahmen:\n"
            for recommendation in asset["recommendations"]:
                content += f"  - {md(recommendation)}\n"

            content += "\n"

    if score is None and not top_items_found:
        content += "Keine ausreichenden Dienstbefunde für eine Bewertung.\n\n"
    elif not top_items_found:
        content += "Keine hohe oder kritische Einstufung durch die Hostregeln.\n\n"

    content += "---\n\n"

    # Maßnahmenplan
    content += "## 5. Maßnahmenplan\n\n"

    if action_plan:
        for index, action in enumerate(action_plan, start=1):
            content += f"### {index}. {md(action['priority'])} - {md(action['title'])}\n\n"
            content += f"- Gerät: {md(action['hostname'])} ({md(action.get('host_id', action['ip']))})\n"
            content += f"- Grund: {md(action['reason'])}\n"
            content += f"- Status: {md(action['status'])}\n\n"
    else:
        content += "Keine priorisierten Maßnahmen erkannt.\n\n"

    content += "---\n\n"

    # Asset Inventar
    content += "## 6. Inventar nach Hostblock\n\n"

    if asset_inventory:
        for asset in asset_inventory:
            content += f"### {md(asset.get('host_id', asset['ip']))}\n\n"
            content += f"- Hostname: {md(asset['hostname'])}\n"
            content += f"- OS-Hinweis: {md(asset['os'])}\n"
            content += f"- MAC/Hersteller: {md(asset['mac'])}\n"
            content += f"- Heuristische Einstufung: {md(asset['risk'])}\n"

            content += "- Vermutete Rollen:\n"
            for role in asset["roles"]:
                content += f"  - {md(role)}\n"

            content += "- Risikogründe:\n"
            for reason in asset["risk_reasons"]:
                content += f"  - {md(reason)}\n"

            content += "- Dienste:\n"

            if asset["services"]:
                for service in asset["services"]:
                    content += (
                        f"  - {md(service['port'])} / "
                        f"{md(service['service'])} / "
                        f"{md(service['state'])} / "
                        f"{md(service['version'])}\n"
                    )
            else:
                content += "  - Keine offenen Dienste dokumentiert\n"

            content += "- Maßnahmen:\n"
            for recommendation in asset["recommendations"]:
                content += f"  - {md(recommendation)}\n"

            content += "\n"
    else:
        content += "Keine Hostblöcke erfasst.\n\n"

    content += "---\n\n"

    # Infrastructure Overview
    content += "## 7. Einzelhostansicht – erster Host im Prüfumfang\n\n"
    content += f"- Primäres Ziel / erster Host: {md(target_info.get('host_id', target_info['ip']))}\n"
    content += f"- Hostname: {md(target_info['hostname'])}\n"
    content += f"- OS-Hinweis: {md(target_info['os'])}\n"
    content += f"- MAC/Hersteller: {md(target_info['mac'])}\n\n"

    content += "### Möglicher Netzkontext\n\n"

    if network_analysis:
        for item in network_analysis:
            content += f"- {md(item)}\n"
    else:
        content += "- Keine Netzwerk-Analyse verfügbar\n"

    content += "\n### Topologie-Hinweise\n\n"

    if topology_notes:
        for note in topology_notes:
            content += f"- {md(note)}\n"
    else:
        content += "- Keine Topologie-Hinweise verfügbar\n"

    content += "\n---\n\n"

    # Dienstbeobachtungen und Hypothesen
    content += "## 8. Dienstbeobachtungen und Hypothesen\n\n"

    for finding in findings:
        content += f"### Beobachtung: Port {md(finding['port'])} - {md(finding['service'])}\n\n"
        content += f"- Host: {md(finding.get('host_id', finding.get('host_ip', 'Unbekannt')))}\n"
        content += f"- Status: {md(finding['state'])}\n"
        content += f"- Banner: {md(finding['version'])}\n"
        content += f"- Heuristische Einstufung: {md(finding['risk'])}\n"
        content += f"- Priorität: {md(finding['priority'])}\n"
        content += f"- Empfehlung: {md(finding['recommendation'])}\n"
        content += f"- Nachweisgrenze: {md(finding['evidence_limit'])}\n"
        if enable_ai is True:
            content += f"- KI-Erklärung (ungeprüfter Entwurf): {md(generate_ai_explanation(finding))}\n"

        content += "\n"

    content += "---\n\n"

    content += "## 9. Defensive Sollmaßnahmen nach Dienst\n\n"
    if not attack_paths:
        content += "Keine dienstspezifische Empfehlung ableitbar.\n\n"
    for item in attack_paths:
        host = item.get("host_id", item.get("host_ip", "Unbekannt"))
        content += f"### Host {md(host)} – {md(item['service'])}\n\n"
        for defense in item["defense"]:
            content += f"- {md(defense)}\n"
        content += "\n"

    content += "Vor Änderungen den tatsächlichen Dienst und die Konfiguration prüfen.\n\n"

    # Hinweis
    content += "## Hinweis\n\n"
    content += (
        "Dieser Bericht dient ausschließlich der Analyse in einer kontrollierten "
        "Homelab- oder autorisierten Umgebung.\n"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(content)


def create_score_bar(score):
    filled_blocks = int(score / 10)
    empty_blocks = 10 - filled_blocks

    return "█" * filled_blocks + "░" * empty_blocks
