# ==========================================
# InfraLens Management Intelligence Engine
# ==========================================


def calculate_infralens_security_index(asset_inventory, action_plan):
    if not any(
        asset.get("services") and asset.get("risk") in {"Low", "Medium", "High", "Critical"}
        for asset in asset_inventory
    ):
        return {
            "score": None,
            "level": "Nicht bewertbar",
            "deductions": [],
            "potential_score": None,
            "improvement_potential": None,
            "summary": "Keine bewertbaren Dienstbeobachtungen. Die Sicherheitslage bleibt offen."
        }

    # Startwert
    score = 100

    deductions = []
    improvement_potential = 0

    # Gerätebasierte Bewertung
    for asset in asset_inventory:
        risk = asset.get("risk", "Low")
        ip = asset.get("host_id", asset.get("ip", "Unbekannt"))
        hostname = asset.get("hostname", "Unbekannt")
        os_info = asset.get("os", "Unbekannt")

        if risk == "Critical":
            score -= 20
            improvement_potential += 20

            deductions.append({
                "category": "Hosthypothese",
                "points": 20,
                "reason": f"Kritische Einstufung: {hostname} ({ip})",
                "detail": os_info
            })

        elif risk == "High":
            score -= 10
            improvement_potential += 10

            deductions.append({
                "category": "Hosthypothese",
                "points": 10,
                "reason": f"Hohe Einstufung: {hostname} ({ip})",
                "detail": os_info
            })

        elif risk == "Medium":
            score -= 5
            improvement_potential += 5

            deductions.append({
                "category": "Hosthypothese",
                "points": 5,
                "reason": f"Mittlere Einstufung: {hostname} ({ip})",
                "detail": os_info
            })

    # Maßnahmenplan berücksichtigen
    for action in action_plan:
        priority = action.get("priority", "Low")

        if priority == "Critical":
            improvement_potential += 10

        elif priority == "High":
            improvement_potential += 5

        elif priority == "Medium":
            improvement_potential += 2

    # Score begrenzen
    if score < 0:
        score = 0

    potential_score = score + improvement_potential

    if potential_score > 100:
        potential_score = 100

    return {
        "score": score,
        "level": get_score_level(score),
        "deductions": deductions,
        "potential_score": potential_score,
        "improvement_potential": potential_score - score,
        "summary": create_management_summary(score, asset_inventory, action_plan)
    }


def get_score_level(score):
    return f"{100 - score} Punkte Abzug im Regelmodell"


def create_management_summary(score, asset_inventory, action_plan):
    assessed = sum(item["risk"] != "Nicht bewertet" for item in asset_inventory)
    return (
        f"Der heuristische Index von {score}/100 beruht auf "
        f"{assessed} von {len(asset_inventory)} Hostblöcken. "
        "Mehrere Blöcke können dasselbe System beschreiben. "
        "Der Index belegt weder Sicherheit noch eine Schwachstelle. "
        f"Vorgeschlagene Maßnahmen: {len(action_plan)}."
    )
