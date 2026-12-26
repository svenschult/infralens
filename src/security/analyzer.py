EVIDENCE_NOTE = (
    "Beobachtungen aus der Nmap-Datei umfassen Portstatus, Dienstbezeichnungen, "
    "Banner und Betriebssystemhinweise. Rollen und Risikostufen sind Hypothesen. "
    "Diese Angaben bestätigen keine Schwachstelle. Dafür sind unabhängige Nachweise erforderlich."
)

# Dienstbezeichnung, Heuristik und Sollmaßnahme. Die Bezeichnung allein belegt
# weder die tatsächliche Konfiguration noch die Erreichbarkeit von außen.
_SERVICE_RULES = {
    "ftp": ("High", "Bedarf und Transportverschlüsselung prüfen."),
    "telnet": ("High", "Verschlüsselte Verwaltung vorsehen."),
    "rlogin": ("High", "Verschlüsselte Verwaltung vorsehen."),
    "rexec": ("High", "Verschlüsselte Verwaltung vorsehen."),
    "ssh": ("Medium", "Zugriffsrechte und Authentisierungsrichtlinie prüfen."),
    "http": ("Medium", "TLS und Freigabe des Webdienstes prüfen."),
    "https": ("Medium", "Zertifikate und Aktualisierungsstand prüfen."),
}
for name in ("mysql", "postgresql", "ms-sql-s"):
    _SERVICE_RULES[name] = ("High", "Datenbankzugriff auf erforderliche Systeme begrenzen.")
for name in ("netbios-ssn", "microsoft-ds", "smb"):
    _SERVICE_RULES[name] = ("High", "Freigaben und Berechtigungen mit dem Sollzustand abgleichen.")


_BANNER_SERVICES = {"openssh": {"ssh"}, "apache httpd": {"http", "https"}, "vsftpd": {"ftp"}}


def has_service_rule(service: str) -> bool:
    return service.lower() in _SERVICE_RULES


def analyze_findings(findings: list[dict]) -> list[dict]:
    """Beobachtungen unverändert lassen und Hinweise getrennt ableiten."""
    analyzed = []
    for finding in findings:
        service = finding["service"].lower()
        version = finding["version"].lower()
        risk, recommendation = _SERVICE_RULES.get(
            service, ("Nicht bewertet", "Dienst und Zweck anhand der Systemdokumentation klären.")
        )
        limit = "Dienst und Version müssen am System unabhängig geprüft werden."
        if risk == "Nicht bewertet":
            limit = "Keine passende Dienstregel. Das Risiko bleibt offen."
        if any(token in version and service not in expected for token, expected in _BANNER_SERVICES.items()):
            limit = "Möglicher Widerspruch zwischen Dienst und Banner. Produkt und Version prüfen."

        analyzed.append({
            **finding,
            "evidence_type": "observation" if risk == "Nicht bewertet" else "hypothesis",
            "evidence_limit": limit,
            "risk": risk,
            "priority": "High" if service in ("http", "https") else risk,
            "recommendation": recommendation,
            "notes": [limit],
        })
    return analyzed
