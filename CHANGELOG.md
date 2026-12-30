# Changelog

Alle wichtigen Änderungen am Projekt werden hier dokumentiert.

## v1.0.0 – Portfolio-Version

**Nicht für den Produktivbetrieb freigegeben.** Gegenüber v1.0.0-dev.1 ändern sich ausschließlich Versionsanzeige, Versionsprüfungen und Dokumentation. Die Anwendung zeigt in Qt und in der Seitenleiste 1.0.0 an. Der Windows-Praxistest vom 30.12.2026 gilt ausschließlich für v1.0.0-dev.1. Für v1.0.0 steht die native Windows-Prüfung aus.

## v1.0.0-dev.1 – vorheriger Entwicklungsstand

**Keine Produktivfreigabe.** Ausschließlich für synthetische Prüfungen. Die Windows- und Datenträgerabnahme steht aus.

- GUI und CLI nutzen den gemeinsamen Analyse- und Berichtsablauf. Das frühere interne Modul `core.report` und der feste Markdown-Ausgabepfad entfallen. Eigene Aufrufer müssen auf die neuen Schnittstellen umgestellt werden.
- Die Netzwerkeinordnung kennzeichnet private IPv4-Bereiche, ohne aus einer Adresse auf Heimnetz, weitere Geräte oder externe Erreichbarkeit zu schließen. Die Berichte enthalten hostbezogene Schutzmaßnahmen.
- Der isolierte Sicherungsdienst prüft Register, Archive und einen verschlüsselten Rundlauf mit Testadapter im Speicher. Eine produktive Wiederherstellung ist noch offen.

### Weitere Änderungen im Entwicklungszweig

- Die Berichtsseite zeigt das Ergebnis des letzten Versuchs an und verhindert einen zweiten Exportaufruf während der Auswahl und Erstellung.

- Bei ausdrücklich aktivierter NIS2-Option zeigt Compliance die Verteilung der Zuordnungen und die zugehörigen Hinweise aus dem Dateiimport.
- Unter Security lassen sich Prüfhinweise und Empfehlungen zu offenen Diensten aus dem aktuellen Dateiimport lesen.
- Nach einem Dateiimport mit Auftraggeber lassen sich Sicherheitsbericht und optionale NIS2-Orientierung in der Oberfläche manuell für einen bestätigten Auftrag speichern.
- Fehlende Python-Pakete melden die Startskripte mit Code 3. Ein fehlendes requests blockiert die Offline-Auswertung nicht mehr.
- GUI und CLI prüfen beim Start die Konfiguration im Projekt. Bei Fehlern brechen sie mit einem Hinweis und Code 2 ab. Relative CLI-Basisordner hängen nicht mehr vom Startverzeichnis ab.
- Beim Offline-Import können GUI und CLI ein ausdrücklich bestätigtes Prüfgerät für diesen Lauf ausschließen. Ohne eindeutige Auswahl bleibt der Prüfumfang vollständig.
- Die Inventarvorschau bietet das lokale Speichern als neue PDF und den Systemdruckdialog an. Vor der Ausgabe werden Analyse, Auswahl und Kundenzuordnung erneut geprüft.

- Eigenständige A4-Inventarliste mit optionalen Diensten und lokaler PDF-Vorschau ergänzt. Die Geräteansicht bietet die Vorschau für alle Hostblöcke oder die Filtertreffer nach ausdrücklicher Bestätigung der Zuordnung an.

- Die Kundenverwaltung meldet unlesbare oder mehrdeutige Datensätze und erkennt konkurrierende Änderungen vor dem Ersetzen der lokalen Datei. Das bloße Laden legt keine Datei mehr an.

- GUI und CLI lehnen fehlerhaft kodierte und übergroße Importdateien sowie ungültige Portnummern ab. Erkannte Einschränkungen der Portauswertung erscheinen auch in den Berichten.

- Sicherheits-PDF, NIS2-PDF und Markdown geben Markup in externen Angaben als Text aus. Lange Namen in der NIS2-Zieltabelle werden umbrochen.

- Bei manuellen CLI-Importen mit Kunde verhindert ein Inhaltsvergleich, dass eine nach der Auswahl ausgetauschte Datei unter dem bestätigten Auftrag ausgewertet wird.

- Die CLI bricht ungültige Kundenauswahlen ab. Für zugeordnete Exporte bestätigt die ausführende Person die Quelle und Auftragsreferenz. Alle drei Berichtsarten tragen die Zuordnung und Laufkennung. Bestehende Berichte bleiben unverändert.
- Die GUI verwirft die bisherige Analyse auch bei geändertem Projekt oder Firmennamen unter derselben Kunden-ID.

### Security Index – Regelversion 1.1

- Hostblöcke übernehmen mindestens die höchste Stufe ihrer bewertbaren Dienste. Die Abzüge von 20, 10 und 5 Punkten bleiben erhalten.
- Wiederholte oder fehlende Hostadressen verhindern die Gesamtbewertung. Einzelne Beobachtungen und Maßnahmen bleiben erhalten.
- Die Ausgaben nennen Regelversion und Abdeckung. Prognosen über künftige Punktgewinne entfallen auch intern. Berichte ohne Versionsangabe sind nur mit Kenntnis der damaligen Regeln einzuordnen.

### Befundqualität

- Standardberichte trennen technische Beobachtungen, vermutete Risiken und defensive Empfehlungen. Aktive Prüfanleitungen und unbelegte Punktgewinne entfallen.
- Ohne bewertbare Dienstangaben bleiben Hostblöcke unbewertet. Ein Banner allein bestimmt keine Betriebssystemstufe. Dadurch können Ergebnisse von älteren Auswertungen abweichen.
- Die Zusammenfassung nennt den Bewertungsumfang in Hostblöcken. NIS2-Anteile beschreiben Zuordnungen, keinen Erfüllungsgrad.

### Berichtsexport

- Windows veröffentlicht die gewählten Berichte gemeinsam in einem neuen Laufordner. Parallele Exporte bleiben getrennt. Bereits vorhandene Ordner und ältere Einzeldateien bleiben erhalten.
- Diagramme für Sicherheits- und NIS2-PDF entstehen im Arbeitsspeicher. Gemeinsame temporäre Bilddateien entfallen.
- Die CLI meldet den Erfolg erst nach Abschluss der gesamten Auswahl. Fehler und Abbrüche führen zu einem eigenen Rückgabecode.

### Prüfumfang und Hostzuordnung

- Der Ausschluss des Prüfgeräts erfolgt vor der Auswertung und erfordert eine ausdrückliche Bestätigung sowie eine eindeutige Adresse.
- Berichte und Maßnahmen ordnen gleichartige Dienste ihrem Host zu. Mehrfach erfasste Adressen erhalten eine Blockkennung.
- Die NIS2-Zuordnung berücksichtigt die Netz- und Rollenhinweise jedes einbezogenen Hosts. Dadurch können sich die Anzahlen gegenüber älteren Berichten ändern.

### Offlinebetrieb

- Modellanfragen im Markdown-Export erfordern eine ausdrückliche boolesche Aktivierung.
- Automatische Dienststarts und Modellinstallation entfallen.
- Dateiimport und GUI-Start verzichten auf die Netzwerkermittlung. Das GUI-Ziel bleibt zunächst leer.
- Die interne CLI-Quellenauswahl liefert zusätzlich zum Pfad die Herkunft des Scans.

### Hinzugefügt
- Engine-Architektur eingeführt
- `runtime_engine.py` hinzugefügt
- `customer_engine.py` hinzugefügt
- `scan_engine.py` hinzugefügt
- `analysis_engine.py` hinzugefügt
- `report_engine.py` hinzugefügt
- Deutsche Projektbeschreibung ergänzt und anschließend in `README.md` zusammengeführt
- `ARCHITECTURE.md` ergänzt
- `PRODUCT_VISION.md` ergänzt
- Sprint-Dokumentation für Clean Structure ergänzt

### Geändert
- `main.py` deutlich verschlankt
- Analyse-Logik in `analysis_engine.py` ausgelagert
- Report-Erzeugung in `report_engine.py` ausgelagert
- Scan-Auswahl in `scan_engine.py` ausgelagert
- Runtime-Initialisierung in `runtime_engine.py` ausgelagert
- Kunden-Auswahl in `customer_engine.py` ausgelagert
- Reporting-Dateien nach `src/reporting/` verschoben
- Kundendateien nach `src/customers/` verschoben
- KI-Dateien nach `src/ai/` verschoben
- Config-Dateien nach `src/config/` verschoben
- Parser nach `src/parsing/` verschoben
- README vollständig überarbeitet

### Verbessert
- Projektstruktur professionalisiert
- Architektur besser auf GUI, Auditor Assistant und weitere Reporttypen vorbereitet
- Verantwortlichkeiten klarer getrennt
- Wartbarkeit verbessert
- Codebasis stärker auf Produktentwicklung ausgerichtet

---

## Version 5.0

Historischer Entwicklungsmeilenstein der früheren Nummerierung. Die folgenden Einträge dokumentieren die Projektgeschichte. Sie belegen weder eine veröffentlichte Version 5.0 noch den heutigen Funktionsumfang.

### Geändert
- Projektname von "Mini Mythos Platform" auf "InfraLens" geändert
- Dokumentation vereinheitlicht
- Branding aktualisiert

---

## Version 4.4

### Hinzugefügt
- automatischer Netzwerk-Scan integriert
- plattformübergreifende Nmap-Erkennung
- Dependency Checker integriert
- Asset Discovery Modul ergänzt
- NIS2 PDF Reporting hinzugefügt
- statistische Risiko-Auswertung ergänzt
- Donut-Chart für NIS2-Risikoverteilung integriert
- Verlaufshistorie für Reports ergänzt
- automatische Zeitstempel für Reports eingeführt

### Verbessert
- Infrastruktur-Analyse erweitert
- Plattform-Architektur weiter modularisiert
- Report-Generierung erweitert
- Cross-Platform-Unterstützung verbessert
- Benutzerführung im CLI verbessert

### Neue Module
- `automation/dependency_checker.py`
- `automation/nmap_runner.py`
- `infrastructure/asset_discovery.py`
- `compliance/nis2_mapper.py`
- `compliance/nis2_pdf_report.py`

---

## Version 4.3

### Hinzugefügt
- `topology.py` hinzugefügt
- erste Topologie-Hinweise integriert
- Infrastruktur-Kontext im Report erweitert
- Hinweise zu privaten Netzbereichen, Homelab-Segmenten und möglichen lateralen Bewegungen

### Verbessert
- Infrastructure Layer weiter ausgebaut
- Report um Topologie-Hinweise erweitert

---

## Version 4.2

### Hinzugefügt
- Infrastructure Layer erweitert
- `host_inventory.py` hinzugefügt
- automatische Rollen-Erkennung für Zielsysteme
- offene Dienste werden als Host-Inventar dokumentiert

### Verbessert
- `main.py` als zentraler Orchestrator stabilisiert
- Report-Engine an neue Module angepasst
- Refactor-Branch konsolidiert

---

## Version 4.1

### Hinzugefügt
- `network_analysis.py` hinzugefügt
- einfache Netzwerk-Analyse integriert
- Erkennung privater Netzbereiche
- Homelab-/internes Netzwerk wird im Report erwähnt

---

## Version 4.0

### Plattform-Restrukturierung
- Projekt von einem einfachen Pentest-Tool zu einer modularen Security- und Infrastructure-Analysis-Plattform weiterentwickelt
- modulare Architektur eingeführt
- neue Modulstruktur aufgebaut:
  - core
  - security
  - automation
  - infrastructure

### Architektur
- Parser in eigenes Core-Modul verschoben
- Report-Engine modularisiert
- KI-Modul modularisiert
- Analyzer in Security-Modul ausgelagert
- automatische KI-Initialisierung in eigenes Automation-Modul verschoben

### Security Features
- Angriffspfad-Simulation hinzugefügt
- defensive Empfehlungen integriert
- Security Findings erweitert
- Priorisierung verbessert

### Reporting
- Report komplett restrukturiert
- neue Bereiche:
  - Executive Summary
  - Infrastructure Overview
  - Host Inventory
  - Security Findings
  - Attack Path Simulation
  - Defensive Recommendations
  - Next Steps

### Infrastruktur-Analyse
- automatische Zielerkennung verbessert
- Erkennung von:
  - Hostname
  - IP-Adresse
  - Betriebssystem
  - MAC-Adresse

### Projektorganisation
- README vollständig überarbeitet
- Projektplan aktualisiert
- Plattform-Fokus definiert
- Git-Workflow verbessert

---

## Version 3.1

### Hinzugefügt
- automatische Zielerkennung aus Nmap-Scans
- Erkennung von IP-Adresse, Hostname, Betriebssystem und MAC-Adresse

### Verbessert
- dynamischer Zielsystem-Block im Report
- vereinfachte Scan-Datei (`scan.txt`)

---

## Version 3.0

### Hinzugefügt
- KI-Modul über Ollama
- KI-gestützte Erklärungen
- automatische KI-Initialisierung
- automatischer Modell-Check

### Technologien
- Ollama
- Requests

---

## Version 2.2

### Hinzugefügt
- Pentest-Hinweise
- Priorisierung von Diensten
- Top-Targets im Report

### Verbessert
- Risikoanalyse erweitert

---

## Version 2.1

### Hinzugefügt
- CLI-Dateiauswahl

---

## Version 2.0

### Hinzugefügt
- Analyse realer Metasploitable-Scans
- verbesserte Risikoanalyse

---

## Version 1.0

### Erstes Release
- Projektstruktur erstellt
- Parser implementiert
- Report-Generator erstellt
- erste Analyse-Logik