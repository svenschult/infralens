from ipaddress import ip_address


RULE_VERSION = "1.1"
DEDUCTIONS = {"Critical": 20, "High": 10, "Medium": 5, "Low": 0}


def _scope_limit(assets: list[dict]) -> str:
    addresses = set()
    for asset in assets:
        try:
            address = ip_address(asset.get("ip"))
            if address.is_unspecified or address.is_multicast:
                return "Eine Hostadresse ist nicht eindeutig zuordenbar."
            address = getattr(address, "ipv4_mapped", None) or address
        except ValueError:
            return "Eine Hostadresse fehlt oder ist ungültig."
        if address in addresses:
            return "Eine IP-Adresse kommt mehrfach vor. Die Hostblöcke sind nicht eindeutig zuordenbar."
        addresses.add(address)
    return ""


def calculate_infralens_security_index(asset_inventory: list[dict], action_plan: list[dict]) -> dict:
    """Je eindeutigem Hostblock zählt nur die höchste belegte Regelstufe."""
    assessed = [
        asset for asset in asset_inventory
        if asset.get("services") and asset.get("risk") in DEDUCTIONS
    ]
    missing = len(asset_inventory) - len(assessed)
    limit = _scope_limit(asset_inventory)
    if not assessed and not limit:
        limit = "Keine bewertbaren Dienstbeobachtungen."

    deductions = []
    score = None
    level = "Nicht bewertbar"
    if not limit:
        for asset in assessed:
            risk = asset["risk"]
            points = DEDUCTIONS[risk]
            if points:
                deductions.append({
                    "category": "Hosthypothese",
                    "points": points,
                    "reason": f"{asset['ip']} – {risk}",
                    "detail": asset.get("risk_reasons", []),
                })
        total = sum(item["points"] for item in deductions)
        score = max(0, 100 - total)
        level = f"100 minus {total} Punkte, Untergrenze 0"

    outcome = f"Nicht bewertbar. {limit}" if limit else f"{score}/100. {level}."
    summary = (
        f"Regelversion {RULE_VERSION}. Regelbasierter Index: {outcome} "
        f"Abdeckung der Einzelbewertung: {len(assessed)} von {len(asset_inventory)} Hostblöcken bewertbar, "
        f"{missing} nicht bewertbar. Keine Aussage zur Gesamtsicherheit. "
        f"Vorgeschlagene Maßnahmen: {len(action_plan)}."
    )
    return {
        "rule_version": RULE_VERSION,
        "assessed": len(assessed),
        "unassessed": missing,
        "score": score,
        "level": level,
        "deductions": deductions,
        "potential_score": None,
        "improvement_potential": None,
        "summary": summary,
    }
