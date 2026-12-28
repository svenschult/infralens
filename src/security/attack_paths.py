"""Kompatibilität für den bisherigen Ergebnisschlüssel attack_paths."""

from security.defensive_recommendations import get_defensive_recommendations


def defensive_guidance(findings: list[dict]) -> list[dict]:
    return [
        {
            "service": finding["service"].upper(),
            "port": finding["port"],
            "defense": get_defensive_recommendations(finding["service"]),
        }
        for finding in findings if finding["evidence_type"] == "hypothesis"
    ]
