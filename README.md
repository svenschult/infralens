# InfraLens

InfraLens (ehemals Mini Mythos Platform) ist ein privates Python- und Homelab-Projekt zur Auswertung von Netzwerk- und Servicedaten und zur automatisierten Erstellung technischer Berichte.

Das Projekt dient der praktischen Vertiefung von Systemintegration, TCP/IP-Netzwerken, Python-Automatisierung und IT-Dokumentation. Es ist kein fertiges Netzwerkmanagement- oder Auditprodukt.

## Aktueller Entwicklungsstand

Die Anwendung verarbeitet eine vorhandene Nmap-Textdatei für ein einzelnes Testsystem und erstellt einen Markdown-Bericht. Die Auswertung läuft über eine Kommandozeilen-Anwendung.

| Bereich | Aktueller Umfang |
| --- | --- |
| Datenimport | Einlesen der Datei `scans/scan.txt`; TCP-Port, Status, Dienst und Version aus normalem Nmap-Textformat erfassen. |
| Systeminformationen | IP-Adresse, Hostname, Betriebssystem und MAC-Adresse/Hersteller übernehmen, soweit im Scan enthalten. |
| Netzwerkkontext | Einfache Hinweise anhand der ermittelten IP-Adresse. |
| Technische Auswertung | Regelbasierte Priorisierung und Hinweise zu Diensten; keine verifizierten Schwachstellennachweise. |
| Dokumentation | Automatisch erzeugter Markdown-Bericht mit Systemdaten, Dienstinformationen und Empfehlungen. |
| Lokale KI | Für ergänzende Erklärungen ist eine Anbindung an Ollama vorgesehen; das Programm versucht beim Start, Ollama und das Modell `llama3` bereitzustellen. |

Die bestehenden Module enthalten auch modellhafte Sicherheitsbewertungen und Angriffspfad-Szenarien. Diese dienen der Veranschaulichung im Homelab und sind kein Nachweis realer Angriffsmöglichkeiten.

## Einblick in das Projekt

![Beispiel eines technischen Berichts](docs/screenshots/current/report_v4.png)

Weitere Abbildungen: [Modularchitektur](docs/screenshots/current/architecture.png), [Systemerkennung](docs/screenshots/current/target_detection.png).

Die Screenshots stammen aus früheren Entwicklungsständen und können noch den bisherigen Projektnamen zeigen.

## Architektur

| Pfad | Aufgabe |
| --- | --- |
| `src/main.py` | Einstiegspunkt und Ablaufsteuerung |
| `src/core/parser.py` | Verarbeitung der Nmap-Textdatei und Systeminformationen |
| `src/core/report.py` | Erstellung des Markdown-Berichts |
| `src/core/ai_assistant.py` | Schnittstelle zur lokalen Ollama-API |
| `src/infrastructure/network_analysis.py` | Einordnung des Netzwerkkontexts |
| `src/security/` | Regelbasierte Bewertungen und Empfehlungen |
| `src/automation/setup_ai.py` | Start- und Modellprüfung für Ollama |

## Technologien

Python, Nmap (Quelldaten), Requests, Ollama, Markdown und Git/GitHub.

## Einrichtung und Nutzung

Voraussetzungen: Python 3, Git, eine Nmap-Textdatei aus einem eigenen oder ausdrücklich freigegebenen Testsystem sowie eine lokale [Ollama-Installation](https://ollama.com/) für die KI-Erklärungen.

```bash
git clone https://github.com/svenschult/infralens.git
cd infralens
python -m pip install -r requirements.txt
```

Die Scan-Datei als `scans/scan.txt` ablegen. Falls die Verzeichnisse `scans` und `reports` fehlen, diese vor dem Start anlegen.

```bash
python src/main.py
```

Der Bericht wird unter `reports/report.md` erstellt. Beim Start kann Ollama das Modell herunterladen; dafür können Internetzugang und zusätzlicher Speicherplatz erforderlich sein.

## Grenzen und geplante Erweiterungen

- Der Parser unterstützt derzeit nur ausgewählte Zeilen des Nmap-Textformats. Eine zuverlässige Mehrhost-Inventarisierung ist noch nicht umgesetzt.
- Die Netzwerkhinweise und Risikoeinstufungen sind heuristisch und müssen fachlich überprüft werden. KI-Ausgaben können fehlerhaft sein.
- Automatisierte Scans, vollständige Asset-Verwaltung, Topologie, historische Vergleiche, grafische Oberfläche und PDF-Export sind nicht als fertig implementierte Funktionen dieses Entwicklungsstands zu verstehen.
- Eine umfassende Funktions-, Sicherheits- und Produktionsprüfung steht aus.

Weitere Informationen zum bisherigen Entwicklungsverlauf: [Changelog](CHANGELOG.md).

## Nutzung und Urheberrecht

Dieses Projekt ist ausschließlich für Lern-, Analyse- und Demonstrationszwecke in eigenen oder ausdrücklich autorisierten Testumgebungen bestimmt.

Copyright © 2026 Sven Schult. Alle Rechte vorbehalten.

Eine Nutzung, Vervielfältigung, Veränderung, Weitergabe oder kommerzielle Verwertung bedarf der vorherigen ausdrücklichen Genehmigung des Rechteinhabers, soweit gesetzlich nicht anders gestattet.

## Autor

[Sven Schult](https://github.com/svenschult)
