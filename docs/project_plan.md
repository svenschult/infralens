# InfraLens – historischer Projektplan

Der Plan dokumentiert die Entwicklung von Mini Mythos zu InfraLens und frühere Ziele. Angaben zu vorgesehenen Funktionen und Versionsnummern sind historische Planung. Für den heutigen Stand gelten die [Entwicklungsroadmap](ENTWICKLUNGSROADMAP.md) und die [Freigabekriterien](RELEASE_VORBEREITUNG.md). Der Entwicklungsstand v1.0.0-dev.1 ist ausschließlich für synthetische Tests vorgesehen.

## 1. Produktvision

InfraLens ist eine modulare Infrastructure- und Security-Analysis-Plattform
zur technischen Analyse, Risikobewertung und Sicherheitsberatung.

Die Plattform richtet sich langfristig insbesondere an:

- Kleine und mittlere Unternehmen
- IT-Dienstleister
- IT-Sicherheitsberater
- Systemadministratoren
- Infrastructure Auditors
- Homelab- und Lernumgebungen

InfraLens verbindet technische Analyse mit verständlicher
Management-Kommunikation.

### Strategische Ziele

- Infrastruktur verstehen
- Sicherheitsrisiken erkennen
- Risiken nachvollziehbar bewerten
- Maßnahmen priorisieren
- Verbesserungen dokumentieren
- Kunden bei Sicherheitsentscheidungen unterstützen

---

## 2. Technologie

- Python
- Nmap
- Ollama
- PySide6 (geplant)
- Git und GitHub
- Markdown
- PDF-Reporting

### Entwicklungs- und Testumgebungen

- Windows
- Kali Linux
- Windows Server
- Metasploitable
- VirtualBox Homelab

---

## 3. Softwarearchitektur

InfraLens verwendet eine modulare Engine-Architektur.

Die Benutzeroberfläche wird von der Geschäftslogik getrennt.

### Projektstruktur

infralens/
    assets/
    config/
    docs/
    reports/
    scans/
    src/
        ai/
        automation/
        compliance/
        config/
        customers/
        engines/
        infrastructure/
        parsing/
        reporting/
        security/
        gui/ (geplant)
        main.py
    tests/ (geplant bzw. auszubauen)

### Engine Layer

#### Runtime Engine

- Laufzeitumgebung
- Dependency Management
- Systeminitialisierung
- KI-Verfügbarkeit

#### Customer Engine

- Kundenverwaltung
- Kundenauswahl
- Kundenkontext

#### Scan Engine

- Netzwerkscans
- Scan-Import
- Scan-Kontext

#### Analysis Engine

- Infrastruktur-Analyse
- Security Assessment
- Risikobewertung
- Compliance-Analyse

#### Report Engine

- Markdown-Reporting
- Security PDF
- NIS2-orientiertes PDF-Reporting

### Presentation Layer (geplant)

- Desktop-GUI
- Dashboard
- Benutzerinteraktion
- Visualisierung
- Fortschrittsanzeigen

Die GUI verwendet die vorhandenen Engines.

Die CLI bleibt weiterhin verfügbar.

---

## 4. Historische Entwicklungsmeilensteine

Die bisherigen internen Entwicklungsversionen werden als
Pre-Release-Meilensteine betrachtet.

### Meilenstein 1 - Foundation

- [x] Projektstruktur
- [x] Nmap-Parser
- [x] Einfaches Reporting

### Meilenstein 2 - Security Analysis

- [x] Risikoanalyse
- [x] Priorisierung
- [x] CLI

### Meilenstein 3 - AI Integration

- [x] KI-Modul
- [x] Ollama-Anbindung
- [x] Automatische KI-Initialisierung
- [x] Dynamische Zielsystem-Erkennung

### Meilenstein 4 - Infrastructure Platform

- [x] Modulare Plattform-Architektur
- [x] Angriffspfad-Simulation
- [x] Defensive Empfehlungen
- [x] Infrastructure Layer
- [x] Host Inventory
- [x] Asset Discovery
- [x] Rollen-Erkennung
- [x] Topologie-Hinweise
- [x] Infrastruktur-Kontext
- [x] Automatische Netzwerkscans
- [x] Dependency Management
- [x] Plattformübergreifende Nmap-Erkennung
- [x] NIS2-orientiertes Reporting
- [x] Statistische Risikoanalyse
- [x] Report-Historie

### Meilenstein 5 - Professional Architecture

- [x] Kundenverwaltung
- [x] Security Index
- [x] Management Intelligence
- [x] Executive Action Center
- [x] Management Dashboard
- [x] Modulare Engine-Architektur
- [x] Trennung der Verantwortlichkeiten
- [x] Architektur-Dokumentation
- [x] Produktdokumentation
- [x] Englische README
- [x] Deutsche README

---

## 5. Product Roadmap

### Version 1.0.0 - Professional Foundation

Status: In Entwicklung

Ziel:
Erster stabiler Produktrelease mit Desktop-Oberfläche
und professionellem Security Reporting.

#### Infrastructure

- [x] Netzwerk-Analyse
- [x] Asset Discovery
- [x] Asset Inventory
- [x] Host-Erkennung
- [x] Service-Erkennung
- [x] Topologie-Hinweise
- [ ] Ausschluss des Prüfgeräts abschließend verifizieren

#### Security

- [x] Risikoanalyse
- [x] Angriffspfad-Simulation
- [x] Defensive Empfehlungen
- [x] Security Index
- [x] Executive Action Center
- [ ] Plausibilitätsprüfung der Sicherheitsbewertung
- [ ] Nachvollziehbarkeit der Risikobewertung prüfen

#### Customer Management

- [x] Kundenverwaltung
- [x] Kundenkontext
- [x] Report-Historie
- [ ] Kundendaten in GUI integrieren

#### Desktop GUI

- [ ] PySide6 integrieren
- [ ] GUI-Grundgerüst
- [ ] Corporate Design
- [ ] Hauptfenster
- [ ] Navigationsleiste
- [ ] Dashboard
- [ ] Kundenauswahl
- [ ] Kunden anlegen
- [ ] Netzwerkscan starten
- [ ] Scan-Dateien importieren
- [ ] Scan-Fortschritt anzeigen
- [ ] Hintergrundprozesse
- [ ] Asset Inventory anzeigen
- [ ] Security-Ergebnisse anzeigen
- [ ] Compliance-Ergebnisse anzeigen
- [ ] Berichte generieren
- [ ] Fehlerbehandlung
- [ ] Einstellungen
- [ ] CLI-Kompatibilität sicherstellen

#### Professional Reporting

- [x] Markdown-Reporting
- [x] Security PDF
- [x] NIS2-orientiertes PDF
- [x] Management Dashboard
- [ ] Einheitliches Corporate Design
- [ ] Professionelles Deckblatt
- [ ] Kundendaten
- [ ] Inhaltsverzeichnis
- [ ] Kopf- und Fußzeilen
- [ ] Seitenzahlen
- [ ] Einheitliche Diagramme
- [ ] Management Summary
- [ ] Priorisierter Maßnahmenplan

#### Quality Assurance

- [ ] Funktionstests
- [ ] Regressionstests
- [ ] GUI-Tests
- [ ] Fehlerbehandlung prüfen
- [ ] Datenschutzprüfung
- [ ] Gitignore prüfen
- [ ] Abhängigkeiten prüfen
- [ ] Lizenzbedingungen prüfen
- [ ] Installation auf sauberem Testsystem
- [ ] Dokumentation finalisieren

#### Release

- [ ] CHANGELOG finalisieren
- [ ] Deutsche README.md vor der Veröffentlichung prüfen
- [ ] Learning Journey aktualisieren
- [ ] Merge in main
- [ ] Git Tag v1.0.0
- [ ] GitHub Release

---

### Version 1.1 - Auditor Intelligence

Status: Geplant

- [ ] Interner Auditor Assistant
- [ ] KI-gestützter Gesprächsleitfaden
- [ ] Kundenspezifische Fragen
- [ ] Gesprächsprotokolle
- [ ] Kundenbezogene Notizen
- [ ] Individuelle Handlungsempfehlungen
- [ ] KI-Ergebnisse nachvollziehbar kennzeichnen
- [ ] Erweiterte GUI-Funktionen

---

### Version 1.2 - Advanced Security

Status: Geplant

- [ ] CVE-Abgleich
- [ ] Schwachstellen-Korrelation
- [ ] Website Security Assessment
- [ ] Hardening-Checks
- [ ] Erweiterte Angriffspfade
- [ ] Laterale Bewegungsanalyse
- [ ] Firmware-Erkennung
- [ ] Netzwerksegmentierungsanalyse

---

### Version 1.5 - Continuous Monitoring

Status: Geplant

- [ ] Scan-Vergleiche
- [ ] Geplante Netzwerkscans
- [ ] Automatisierte Folgeanalysen
- [ ] Erweiterte Kundenhistorie
- [ ] Sicherheitsentwicklung visualisieren
- [ ] Security Index Verlauf
- [ ] Veränderungen der Infrastruktur erkennen
- [ ] Follow-up Dashboard
- [ ] Maßnahmenverfolgung

---

### Version 2.0 - Professional Platform

Status: Geplant

- [ ] Interaktive Netzwerktopologie
- [ ] Active Directory Analyse
- [ ] Erweitertes Compliance Dashboard
- [ ] Zentrale Kundendatenbank
- [ ] Infrastruktur-Korrelation
- [ ] Erweiterte Multi-Host-Analyse
- [ ] Erweiterte Management-Berichte
- [ ] Installationspaket
- [ ] Optionales Web Interface

---

### Version 3.0 - Enterprise

Status: Produktvision

- [ ] Benutzerverwaltung
- [ ] Rollen- und Rechteverwaltung
- [ ] API
- [ ] Zentrale Scan-Verwaltung
- [ ] Optionale Cloud-Anbindung
- [ ] Skalierbare Analyseprozesse
- [ ] Erweiterte Automatisierung
- [ ] Mehrbenutzerbetrieb

---

## 6. Entwicklungsprinzipien

- Separation of Concerns
- Modular Architecture
- Maintainability
- Reusability
- Testability
- Security by Design
- Privacy by Design
- Local First
- Dokumentation
- Nachvollziehbare Sicherheitsbewertungen
- Menschliche Kontrolle über KI-Ergebnisse

---

## 7. Git Workflow

main
    Stabile Produktversionen

feature/*
    Neue Funktionen

refactor/*
    Architekturverbesserungen

fix/*
    Fehlerbehebungen

release/*
    Release-Vorbereitung

Neue Funktionen werden vor dem Merge getestet.

---

## 8. Risiken und Einschränkungen

- Heuristische Analysen können Fehlbewertungen erzeugen.
- KI-generierte Aussagen können ungenau sein.
- Erkannte Angriffspfade sind keine bestätigten Exploits.
- Der Security Index ist keine zertifizierte Sicherheitsbewertung.
- NIS2-Reporting ersetzt keine rechtliche Compliance-Prüfung.
- Externe Abhängigkeiten können ausfallen.
- Große Netzwerkscans können lange dauern.
- GUI-Prozesse dürfen die Oberfläche nicht blockieren.
- Kundendaten dürfen nicht unbeabsichtigt veröffentlicht werden.
- Netzwerkscans erfolgen ausschließlich mit entsprechender Autorisierung.
- Lizenzbedingungen externer Komponenten sind zu berücksichtigen.

---

## 9. Definition of Done

Eine Funktion gilt als abgeschlossen, wenn:

- [ ] Die Implementierung funktioniert.
- [ ] Die Funktion getestet wurde.
- [ ] Fehler angemessen behandelt werden.
- [ ] Die Architektur eingehalten wird.
- [ ] Die Dokumentation aktuell ist.
- [ ] Keine vertraulichen Daten veröffentlicht werden.
- [ ] Die Änderungen in Git eingecheckt wurden.

Ein stabiler Release setzt zusätzlich erfolgreiche
Integrations- und Regressionstests voraus.

---

## 10. Projektziele

InfraLens verbindet:

- Persönliche Weiterbildung
- Portfolio-Entwicklung
- Professionelle Softwareentwicklung
- Infrastructure Analysis
- IT Security
- Automatisierung
- KI-Integration
- Kundenberatung
- Langfristige kommerzielle Produktentwicklung
