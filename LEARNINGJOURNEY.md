# InfraLens Platform – Lern- & Entwicklungsdokumentation

## Rebranding

Das Projekt wurde ursprünglich unter dem Namen
"Mini Mythos Platform" entwickelt.

Mit wachsendem Fokus auf Infrastruktur-, Netzwerk-
und Security-Analysen erfolgte die Umbenennung zu:

# InfraLens

Der neue Name beschreibt das Projektziel besser:

Infra = Infrastruktur
Lens = Sichtbarkeit, Analyse und Verständnis

## Stichwortliste

* Python
* Git
* GitHub
* Visual Studio Code
* Refactoring
* modulare Architektur
* Security Assessment
* Infrastruktur-Analyse
* Netzwerkverständnis
* Homelab
* Kali Linux
* Windows Server
* VirtualBox
* Nmap
* Ollama
* KI-Integration
* Angriffspfad-Simulation
* Defensive Recommendations
* Netzwerk-Topologie
* Host Inventory
* Risikoanalyse
* API-Kommunikation
* Reporting
* Markdown
* Automatisierung
* Dokumentation
* Branching
* Git Workflow
* Security Engineering
* laterale Bewegungen
* Netzwerksegmentierung

## Ziel dieses Dokuments

Dieses Dokument dient zur Dokumentation der bisherigen Lernfortschritte, Architekturentscheidungen und technischen Erkenntnisse innerhalb des Projekts „InfraLens Platform“.

Das Projekt begann ursprünglich als kleines Pentest-Tool und entwickelte sich schrittweise zu einer modularen Security- und Infrastructure-Analysis-Plattform.

---

# Tag 1 – Projektstart & Grundlagen

## Gelernt

* Erstellung eines Python-Projekts in Visual Studio Code
* Arbeiten mit Git und GitHub
* Repository-Struktur verstehen
* grundlegender Git-Workflow:

  * git init
  * git add
  * git commit
  * git push
* Arbeiten mit Branches
* Einrichtung eines Homelab-Workflows

## Technische Inhalte

* Projektstruktur aufgebaut
* erstes Python-Skript erstellt
* erste Parser-Logik entwickelt
* Nmap-Scans eingelesen
* Reports als Markdown generiert

## Erkenntnisse

* saubere Projektstruktur ist wichtig
* Dokumentation gehört von Anfang an dazu
* GitHub dient nicht nur als Speicherort, sondern als Portfolio

---

# Tag 2 – Analyse-Logik & Risiko-Bewertung

## Gelernt

* Arbeiten mit Listen und Dictionaries in Python
* modulare Funktionen erstellen
* Analyse-Logik strukturieren
* Risiken kategorisieren
* erste Security-Heuristiken entwickeln

## Technische Inhalte

* Risikoanalyse integriert
* Priorisierung von Diensten eingeführt
* Top-Ziele identifiziert
* erste Pentest-Hinweise generiert

## Erkenntnisse

* Security bedeutet Kontext, nicht nur offene Ports
* Automatisierung spart Zeit bei wiederkehrenden Analysen
* Reports müssen lesbar und strukturiert sein

---

# Tag 3 – KI-Integration & Ollama

## Gelernt

* lokale KI-Modelle verstehen
* Ollama einrichten
* Requests in Python verwenden
* APIs ansprechen
* Fehleranalyse bei Timeouts

## Technische Inhalte

* Ollama integriert
* automatische KI-Initialisierung erstellt
* Modellprüfung automatisiert
* KI-Erklärungen in Reports integriert

## Erkenntnisse

* KI kann Security-Analyse ergänzen
* lokale KI bietet Datenschutz-Vorteile
* Fehlerbehandlung wird immer wichtiger

---

# Tag 4 – Zielerkennung & Infrastruktur-Verständnis

## Gelernt

* Parsing von Infrastrukturinformationen
* Umgang mit Hostname, IP, OS und MAC-Adressen
* Infrastruktur-Kontext verstehen
* Netzwerkdenken statt nur Portdenken

## Technische Inhalte

* automatische Zielerkennung
* dynamische Infrastrukturinformationen
* Unterstützung verschiedener Systeme
* flexible Scan-Datei (`scan.txt`)

## Erkenntnisse

* Infrastruktur-Analyse ist mehr als Schwachstellenanalyse
* Kontext macht Security-Bewertungen besser
* strukturierte Daten erleichtern Erweiterungen

---

# Tag 5 – Plattform-Refactoring

## Gelernt

* modulare Architektur planen
* Python-Pakete strukturieren
* `__init__.py` verstehen
* Import-Fehler analysieren
* saubere Verantwortlichkeiten definieren

## Technische Inhalte

* Projekt von „Pentest Assistant“ zu „InfraLens Platform“ umgebaut
* neue Modulstruktur eingeführt:

  * core
  * security
  * automation
  * infrastructure
* Refactor-Branch aufgebaut

## Erkenntnisse

* Architektur ist wichtiger als schnelle Features
* Refactoring gehört zur echten Softwareentwicklung
* Branches sind essenziell für größere Umbauten

---

# Tag 6 – Angriffspfade & Defensive Empfehlungen

## Gelernt

* Angreiferperspektive nachvollziehen
* Security-Kontext strukturieren
* defensive Maßnahmen ableiten
* Module voneinander trennen

## Technische Inhalte

* Angriffspfad-Simulation erstellt
* defensive Empfehlungen ausgelagert
* Security Findings erweitert
* professionelle Reportstruktur aufgebaut

## Erkenntnisse

* Security bedeutet nicht nur Exploits
* Defensive Security ist genauso wichtig wie Offensive Security
* strukturierte Reports erhöhen die Aussagekraft enorm

---

# Tag 7 – Infrastructure Layer

## Gelernt

* Netzwerkanalyse mit Python
* Arbeiten mit `ipaddress`
* Infrastruktur-Kontext ableiten
* Rollen-Erkennung für Hosts

## Technische Inhalte

* `network_analysis.py`
* `host_inventory.py`
* erste Topologie-Hinweise
* Netzwerksegment-Erkennung
* Rollen-Erkennung:

  * Webserver
  * Datenbankserver
  * Windows-Systeme
  * SMB/File-Server

## Erkenntnisse

* Infrastruktur-Verständnis ist ein zentraler Bestandteil moderner Security
* Netzwerk-Kontext verbessert Risiko-Bewertungen erheblich
* Security Engineering geht weit über Pentesting hinaus

---

# Tag 8 – Topologie & laterale Bewegungen

## Gelernt

* grundlegendes Topologie-Denken
* laterale Bewegungen verstehen
* Beziehungen zwischen Systemen analysieren

## Technische Inhalte

* `topology.py`
* Topologie-Hinweise im Report
* Infrastruktur-Kontext erweitert

## Erkenntnisse

* Netzwerke müssen als Gesamtsystem betrachtet werden
* Segmentierung ist essenziell für Sicherheit
* laterale Bewegungen sind ein wichtiger Bestandteil realistischer Angreifer-Szenarien

---

# Git & Entwicklungsworkflow

## Gelernt

* Arbeiten mit Branches
* Unterschiede zwischen `main` und Entwicklungs-Branches
* Konflikte und Versionsstände verstehen
* Umgang mit:

  * `git pull`
  * `git fetch`
  * `git checkout`
  * `git branch`
  * `git status`

## Erkenntnisse

* Git ist essenziell für professionelle Entwicklung
* Struktur und Konsistenz sind extrem wichtig
* Dokumentation spart später sehr viel Zeit

---

# Dokumentation & Portfolio

## Gelernt

* README professionell strukturieren
* CHANGELOG pflegen
* Projektpläne erstellen
* Screenshots organisieren
* GitHub als Portfolio nutzen

## Erkenntnisse

* Recruiter achten stark auf Struktur und Dokumentation
* verständliche Präsentation ist genauso wichtig wie Code
* kontinuierliche Entwicklung wirkt professionell

---

# Bisherige technische Schwerpunkte

## Infrastruktur

* Netzwerkverständnis
* Homelab-Aufbau
* Windows Server
* Kali Linux
* VirtualBox
* Netzwerksegmentierung

## Security

* Risikoanalyse
* Angriffspfade
* defensive Empfehlungen
* Security Findings
* Infrastruktur-Kontext

## Entwicklung

* Python
* modulare Architektur
* Refactoring
* Git/GitHub
* API-Kommunikation
* Reporting
* Dokumentation

---

# Aktueller Stand

InfraLens Platform ist aktuell eine modulare Security- und Infrastructure-Analysis-Plattform mit:

* Nmap-Analyse
* Infrastruktur-Erkennung
* Netzwerk-Analyse
* Host Inventory
* Angriffspfad-Simulation
* defensive Empfehlungen
* KI-Unterstützung
* professionellem Reporting
* modularer Architektur

---

# Langfristige Ziele

## Infrastructure

* Netzwerk-Topologie
* Asset Discovery
* Infrastruktur-Korrelation
* mehrere Hosts analysieren

## Security

* laterale Bewegungsanalyse
* Hardening-Checks
* Schwachstellen-Korrelation
* erweiterte Angriffspfade

## Automation

* automatische Nmap-Scans
* Vergleich mehrerer Scans
* geplante Analysen

## Reporting

* PDF-Export
* Dashboard
* modernes Web UI

---

# Persönliche Erkenntnisse

Das Projekt hat gezeigt:

* echte Projekte entwickeln sich schrittweise
* Refactoring ist normal
* Fehleranalyse gehört zur Entwicklung dazu
* Architektur wird mit wachsender Projektgröße immer wichtiger
* Security bedeutet Verständnis von Infrastruktur, Kontext und Prozessen
* kontinuierliches Lernen ist wichtiger als Perfektion

# Tag 9 – Compliance, PDF-Reporting & Plattform-Automatisierung

## Gelernt

- plattformübergreifende Entwicklung
- Dependency Management
- automatisierte Tool-Erkennung
- automatisches Netzwerk-Scanning
- PDF-Generierung mit Python
- Diagramm-Visualisierung
- Risiko-Visualisierung
- technische Compliance-Orientierung
- Architektur-Erweiterung durch neue Layer

## Technische Inhalte

- `dependency_checker.py`
- `nmap_runner.py`
- `asset_discovery.py`
- `nis2_mapper.py`
- `nis2_pdf_report.py`

## Neue Funktionen

- automatischer Netzwerk-Scan
- plattformübergreifende Nmap-Erkennung
- Asset Discovery
- NIS2-orientierte Risikoanalyse
- PDF-Reporting
- Donut-Chart für Risiko-Visualisierung
- Verlaufshistorie für Reports
- Zeitstempel-basierte Report-Erstellung

## Erkenntnisse

- Plattformen benötigen Dependency Management
- Cross-Platform-Support erhöht die Komplexität erheblich
- Security-Analyse benötigt Infrastruktur-Kontext
- Visualisierung verbessert die Verständlichkeit von Risiken
- Compliance-orientiertes Denken unterscheidet sich von klassischem Pentesting
- Reports und Dokumentation sind ein zentraler Bestandteil moderner Security-Prozesse

---

# Aktueller Entwicklungsstand

InfraLens Platform entwickelt sich zunehmend zu einer modularen Infrastructure- & Security-Analysis-Plattform mit Fokus auf:

- Infrastruktur-Verständnis
- Netzwerk-Analyse
- Security Assessment
- Angriffspfad-Simulation
- Asset Discovery
- Compliance-Orientierung
- Reporting & Visualisierung
- Automatisierung
- Homelab-Integration

---

# Persönliche Entwicklung

Durch das Projekt wurden insbesondere folgende Bereiche vertieft:

- Python-Architektur
- Refactoring
- Plattform-Denken
- Security Engineering
- Infrastruktur-Analyse
- Git/GitHub Workflow
- Dokumentation
- Automatisierung
- Fehleranalyse
- strukturiertes Softwaredesign

# Tag 10 – Clean Architecture & Softwarestruktur

## Gelernt

* modulare Softwarearchitektur
* Trennung von Verantwortlichkeiten (Single Responsibility Principle)
* Engine-basierte Projektstruktur
* Refactoring größerer Python-Projekte
* saubere Projektorganisation
* strukturierte Softwareentwicklung

## Technische Inhalte

* `runtime_engine.py`
* `customer_engine.py`
* `scan_engine.py`
* `analysis_engine.py`
* `report_engine.py`

## Neue Funktionen

* Einführung einer modularen Engine-Architektur
* `main.py` zu einem Orchestrator umgebaut
* Analyse-Logik vollständig ausgelagert
* Report-Erstellung vollständig ausgelagert
* Kundenverwaltung ausgelagert
* Scan-Steuerung ausgelagert
* Runtime-Initialisierung ausgelagert

## Architektur

Neue Projektstruktur:

* `reporting/`
* `customers/`
* `ai/`
* `config/`
* `parsing/`
* `engines/`

Zusätzlich erstellt:

* `ARCHITECTURE.md`
* `PRODUCT_VISION.md`
* Sprint-Dokumentation
* deutsche Projekt-Dokumentation (`README_DE.md`)

## Erkenntnisse

* Eine gute Software besteht nicht nur aus funktionierendem Code.
* Eine saubere Architektur erleichtert zukünftige Erweiterungen erheblich.
* Refactoring ist ein fester Bestandteil professioneller Softwareentwicklung.
* Ein schlanker Einstiegspunkt (`main.py`) verbessert Wartbarkeit und Übersichtlichkeit.
* Eine modulare Struktur erleichtert Teamarbeit und langfristige Projektpflege.

---

# Git & Entwicklungsworkflow

## Gelernt

* Arbeiten mit Feature- und Refactoring-Branches
* größere Architekturänderungen über eigene Branches entwickeln
* strukturierte Commits erstellen
* Projektdokumentation kontinuierlich pflegen

## Erkenntnisse

* Architekturänderungen sollten unabhängig von neuen Funktionen entwickelt werden.
* Dokumentation gehört zum Entwicklungsprozess.
* Git dient nicht nur der Versionsverwaltung, sondern unterstützt auch professionelle Softwareentwicklung.

---

# Dokumentation & Produktentwicklung

## Gelernt

* Produktvision dokumentieren
* Architektur dokumentieren
* Projektstruktur planen
* technische Roadmaps erstellen
* Sprint-Dokumentation führen

## Erkenntnisse

* Gute Software benötigt eine klare Vision.
* Architektur- und Produktdokumentation erleichtern spätere Entscheidungen.
* Struktur und Planung sparen langfristig Entwicklungszeit.

---

# Aktueller Entwicklungsstand

InfraLens entwickelt sich zunehmend zu einer professionellen Infrastructure- & Security-Assessment-Plattform mit:

* modularer Engine-Architektur
* Infrastruktur-Analyse
* Asset Inventory
* Security Assessment
* Executive Action Center
* Management Dashboard
* Security Index
* PDF- und Markdown-Reporting
* NIS2-Unterstützung
* Kundenverwaltung
* KI-Unterstützung
* professioneller Projektstruktur

---

# Persönliche Entwicklung

Durch diesen Entwicklungsschritt wurden insbesondere folgende Bereiche vertieft:

* Softwarearchitektur
* Refactoring
* Projektstrukturierung
* Python-Modularisierung
* Clean Architecture
* Git-Workflow
* Dokumentation
* Produktentwicklung
* langfristige Softwareplanung

---

# Nächste Schritte

## Corporate Design

* professionelles PDF-Layout
* Inhaltsverzeichnis
* Kopf- und Fußzeilen
* Corporate Design
* Executive Dashboard

## Artificial Intelligence

* Auditor Assistant
* Management Summary
* Gesprächsleitfaden
* Executive Recommendations

## Produktentwicklung

* GUI
* Scan-Historie
* Kundenhistorie
* Vergleich mehrerer Scans
* weitere Compliance-Standards

---

# DEV · Fehler und Lernfälle bis 1247d7a

Die Einträge bis Tag 10 beschreiben frühere Entwicklungsstände. Für den heutigen Funktionsumfang gelten die [README](README.md) und das [Changelog](CHANGELOG.md). Dieser Nachtrag ergänzt die [Roadmap](docs/ENTWICKLUNGSROADMAP.md) um die Ursachen und die zugehörigen Regressionstests. Historische Versuche sind keine aktuellen Bedienhinweise.

Die Kurz-IDs führen zu den Änderungen. Die Testnamen beziehen sich auf den Stand `1247d7a`. Jeder Fall lässt sich über die Testanleitung in der README und die angegebene Methode in `tests/` nachverfolgen. Ein Test belegt das erwartete Verhalten mit synthetischen Daten. Wo nur eine Schwachstelle im Ablauf oder ein möglicher Fehlerpfad belegt ist, steht das ausdrücklich dabei.

## Was bei der Auswertung schiefging

**01 · Ein Gerät ohne Dienstzeile verschwand.** Die Analyse brach ab, wenn die flache Portliste leer war. Außerdem konnten Portzeilen mehrerer Hosts den Metadaten des ersten Hosts zugeordnet werden. Seit `e69b999` verarbeitet die Analyse Hostblöcke getrennt. Eine reine Erkennung liefert ein Inventar ohne Index. Eine leere Datei liefert keine Analyse. Geschlossene oder gefilterte Ports bleiben Beobachtungen. Auch Dashboard und Berichte müssen einen fehlenden Wert darstellen können.

Belege in `test_stabilization.py` und `src/engines/analysis_engine.py` · `test_discovery_produces_inventory_without_score`, `test_empty_scan_has_no_analysis`, `test_non_open_ports_are_observations_without_risk_findings`, `test_multiple_hosts_keep_metadata_and_findings_separate`, `test_gui_displays_worker_results_with_and_without_score`.

**02 · Offline war nicht durchgängig offline.** Der Schalter erreichte nicht jeden Exportpfad. Startlogik konnte einen Dienst starten oder ein Modell nachladen. Die lokale Adressermittlung konnte schon beim Import eine Netzverbindung anstoßen. Seit `396e735` bleibt der Import ohne Adressermittlung, das GUI-Ziel leer und die Modellbereitstellung manuell. Nur ausdrücklich gesetztes boolesches True erlaubt Erklärungen. Die Tests ersetzen HTTP, Prozesse und Netzwerkzugriffe durch Attrappen. Sie belegen keinen tatsächlich erfolgten Datenabfluss.

Belege in `test_offline.py` und `src/engines/runtime_engine.py` · `test_runtime_never_provisions_models`, `test_cli_import`, `test_gui_start_and_import_context`, `test_direct_exports`.

**03 · Inventar und Bewertung betrachteten unterschiedliche Hosts.** Im Fall `MULTI_HOST` verschwand 192.0.2.10 trotz ausgeschaltetem Ausschluss aus dem Inventar, blieb aber in den Diensthinweisen. Der historische Index zeigte 100 statt 95. Der Filter griff zu spät und ignorierte das Flag. Seit `16a9e3b` gilt derselbe Prüfumfang vor der Bewertung für Inventar, Maßnahmen, NIS2 und Berichte. Gleichartige Dienste auf zwei Hosts bleiben auch bei vertauschter Reihenfolge zugeordnet. Mehrfachadressen erhalten Blockkennungen. Einzelhostansichten bleiben auf den ersten einbezogenen Block begrenzt.

Belege in `test_host_scope.py` und `src/engines/analysis_engine.py` · `test_no_implicit_exclusion`, `test_same_service_in_both_orders`, `test_repeated_address_keeps_blocks_separate`, `test_real_exports_use_filtered_scope`.

**04 · Zwei Schreibweisen sahen eindeutig aus.** Bei der manuellen Auswahl konnten IPv4 und die entsprechende IPv4-mapped-IPv6-Adresse als getrennte Kandidaten gelten. Seit `e931ce0` normalisiert der Filter zuerst. Bei zwei passenden Blöcken, Loopback, unbekannter Adresse, Abbruch oder fehlender Bestätigung bleibt der Umfang vollständig. GUI und CLI verwenden für Auswahl und Auswertung dieselbe Textkopie. Wird der einzige Block ausdrücklich ausgeschlossen, entsteht keine Auswertung. Eine IP beweist keine physische Geräteidentität.

Belege in `test_host_scope.py` und `src/infrastructure/scan_context.py` · `test_mapped_addresses_cannot_bypass_scope_checks`, `test_unknown_and_nonunique_scanner`, `test_confirmed_exclusion_precedes_analysis`. Vergleich beider Einstiege in `test_inventory_gui.py` · `test_offline_scope_matches_cli_export`.

**05 · Aus einem Hinweis wurde eine zu starke Aussage.** Eine reine Erkennung mit dem OS-Hinweis Windows XP ergab „Critical“ und eine Maßnahme, obwohl kein Index vorlag. Dienstbezeichnung, Banner und Betriebssystemhinweis waren als Belege überinterpretiert worden. Seit `30fe563` trennen die Standardberichte Beobachtung, Hypothese, Nachweisgrenze und defensive Empfehlung. Widersprüche bleiben sichtbar. Unbekannte Dienste bleiben unbewertet. Eine bestätigte Schwachstelle erfordert unabhängige Nachweise. Frühere aktive Anweisungen gehören nicht zum heutigen Standardbericht.

Belege in `test_evidence.py` und `src/security/analyzer.py` · `test_os_only_is_not_a_risk_finding`, `test_unknown_service_is_observation`, `test_conflicting_banner_and_repeated_address`, `test_banner_does_not_establish_os_or_vulnerability`, `test_cli_markdown_and_both_pdfs`.

**06 · Falsche Entwarnung und scheinbar sichere Punktgewinne.** Host- und Dienstregeln liefen auseinander. SMB konnte trotz hoher Dienststufe einen Index von 100 ergeben. Das frühere Potenzial addierte die Abzüge wieder hinzu und erreichte bei vorhandenem Index stets 100. Die Prognose entfiel aus den Berichten und mit `f5c406e` auch aus den Standardergebnissen. Regelversion 1.1 übernimmt je bewertbarem Block mindestens die höchste Dienststufe und behält stärkere begründete Hostregeln. Der stärkste Abzug zählt einmal (20, 10 oder 5 Punkte). SMB ergibt im Einzeltest 90. HTTP und SSH auf getrennten Hosts plus ein Block ohne Dienste ergeben 90 bei zwei von drei bewertbaren Blöcken. Null ist ein gültiger Wert. Bei fehlenden oder mehrdeutigen Adressen oder ohne bewertbare Dienste entfällt der Gesamtindex. Einzelhinweise bleiben erhalten. Vergleiche benötigen Regelversion und Abdeckung.

Belege in `test_index.py` und `src/security/management_intelligence.py` · `test_service_floor_and_stronger_host_rule`, `test_highest_only_once_per_host`, `test_no_aggregate_for_ambiguous_addresses`, `test_missing_identity_prevents_aggregation`, `test_coverage_and_floor`, `test_same_index_across_views`.

## Wo Daten verloren gehen oder falsch zugeordnet werden konnten

**07 · Zwei Exporte erhielten denselben Namen.** Minutenzeitstempel erzeugten identische Pfade. Diagramme teilten sich temporäre Dateinamen. Ein Abbruch konnte Teilausgaben hinterlassen. Seit `80e721b` entstehen Diagramme im Speicher und alle gewählten Dateien in einer eigenen temporären Laufmappe. Die Engine prüft die Dateiliste und veröffentlicht sie unter Windows mit einem einzigen Verzeichniswechsel. Belegte Ziele und ältere Einzelberichte bleiben erhalten. Die CLI meldet bei Fehlern keinen Erfolg. Ein erzwungener Neustart kann Reste hinterlassen. Eine nicht leere PDF ist noch kein Beleg für inhaltliche Richtigkeit.

Belege in `test_report_protection.py` und `src/engines/report_engine.py` · `test_parallel_exports_same_time`, `test_existing_run_is_preserved`, `test_publish_once_with_all_files_and_keep_flat_history`, `test_failed_and_cancelled_export`, `test_reject_unexpected_files_and_empty_output`, `test_cli_failure_does_not_claim_success`.

**08 · Auswahl und Bericht waren nicht fest verbunden.** Die CLI reichte den Kunden nicht bis zum Export weiter. Ein Projektwechsel bei gleicher ID konnte alte Analysedaten stehen lassen. Seit `41c964e` müssen Kennung, bestätigte Auftragsreferenz, Analyse und Ziel übereinstimmen. Nur eine ausdrückliche Wahl erlaubt in der CLI einen Bericht ohne Auftraggeber. Wechsel von Firma oder Projekt leeren die GUI-Analyse. Ein tatsächlicher Fremdversand ist nicht belegt. Eine manuelle Bestätigung ersetzt keine Berechtigung.

Belege in `test_assignment.py` und `src/reporting/assignment.py` · `test_invalid_choice_never_falls_back_to_unassigned`, `test_invalid_or_ambiguous_id`, `test_two_customers_same_names_separate_runs`, `test_mismatched_export_target`, `test_gui_clears_analysis_on_project_change`.

**09 · Bestätigter Pfad, anderer Inhalt.** Beim CLI-Import mit Kunde öffnete der Parser die Quelle erst nach der Bestätigung. Ein Dateiaustausch konnte den Auftrag mit anderem Inhalt verbinden. Seit `b83a58c` vergleicht die CLI die Bytes erneut und analysiert die bestätigte Kopie. Austausch, Löschung oder ungültiger Inhalt stoppen den Export. Spätere Schreibzugriffe ändern die Kopie nicht. Gleichzeitiges Schreiben beim ersten Lesen und die Herkunft der Datei bleiben ungeklärt.

Belege in `test_assignment.py` und `src/main.py` · `test_source_changed_during_report_selection`, `test_source_replaced_after_confirmation`, `test_missing_or_invalid_source_stops_export`, `test_late_write_cannot_change_parsed_content`.

**10 · Fremdtext veränderte die Berichtsdarstellung.** Dynamische Absätze konnten importierte Zeichen als Formatierung interpretieren. Seit `7a2d098` maskieren die Ausgabefunktionen externe Werte für ReportLab und Markdown. Die Tests verwenden harmlose Bild- und Linksyntax und lange Namen. Die NIS2-Tabelle kann Namen umbrechen. Automatische Links fremder Markdown-Anzeigen und die unabhängige visuelle PDF-Abnahme bleiben offen.

Belege in `test_evidence.py` und `src/reporting/output_text.py` · `test_literal_report_text`, `test_no_active_links_or_images`.

**11 · Der Import vertraute unvollständigen Portangaben.** Die Suche nach einer TCP-Kennung prüfte die Portnummer nicht ausreichend. Ungültiges UTF-8 und große Eingaben waren nicht kontrolliert begrenzt. Seit `38c64eb` stoppen unter anderem Port 0, 65536 und ungültige Bytes den Import ohne Export. Vorläufig gelten 4 MiB, 20.000 Zeilen und 8.192 Bytes je Zeile einschließlich Zeilenende. Auch beim Lesen gelten die Grenzen. Erkannte nicht unterstützte Zeilen werden als Einschränkung ausgewiesen. Vollständige Hostvalidierung und Lasttests stehen aus.

Belege in `test_import_limits.py` und `src/parsing/import_limits.py` · `test_cli_rejects_invalid_input`, `test_gui_worker_reports_line_error`, `test_exact_limits_and_growth`, `test_port_boundaries`, `test_unsupported_rows_are_visible`.

**12 · Eine gültige JSON-Liste war noch kein gültiger Kundenbestand.** Die Prüfung der äußeren Liste übersah fehlerhafte Datensätze und doppelte IDs. Schon Lesen konnte eine Datei anlegen. Eine gemeinsame temporäre Datei und konkurrierende Änderungen gefährdeten den letzten gültigen Stand. Seit `072fb72` blockieren beschädigte oder mehrdeutige Daten das Schreiben. Eigene temporäre Dateien, Sperre und Konfliktprüfung schützen vor konkurrierenden Änderungen. Scheitert das Entfernen der Sperre nach erfolgreichem Ersetzen, lautet das Ergebnis „gespeichert, Sperre verblieben“. Nicht blind wiederholen. Fehlerhafte Zusatzfelder und Unicode-Werte werden ohne Wiedergabe von Nutzerinhalten abgewiesen. Fremde Schreibprogramme beachten die Sperre möglicherweise nicht. Die ergänzten Ignore-Regeln für Import-, Berichts- und Kundenarbeitsdateien schützen keine bereits versionierten Daten.

Belege in `test_customer_storage.py` und `src/customers/customer_manager.py` · `test_invalid_records_block_read_and_write`, `test_missing_file_is_not_created_on_read`, `test_interleaved_writes_preserve_winner`, `test_concurrent_writers`, `test_failed_replace`, `test_saved_but_locked`, `test_invalid_extra_fields_never_reach_disk`, `test_invalid_unicode_on_read_is_neutral`, `test_linked_paths_refused_before_read_or_write`. Für die Ablage zusätzlich `.gitignore` und `git check-ignore` mit fiktiven Pfaden prüfen.

## Warum der Start vom Arbeitsverzeichnis abhing

**13 · Falsche oder fehlende Konfiguration.** Die relative Suche konnte aus einem fremden Ordner andere Einstellungen übernehmen. Fehlende Dateien und ungültiges JSON führten zu rohen Ausnahmen. Seit `afdb0de` sind Konfiguration und relative CLI-Basisordner am Projekt verankert. Doppelte Schlüssel, fehlende Pflichtfelder, nicht boolesche Schalter sowie NaN und Unendlichkeitswerte führen zu einem neutralen Hinweis und Code 2 vor der Kundenauswahl. Es gibt keine automatische Reparatur oder Migration. Die Prüfung bestätigt keine späteren Schreibrechte.

Belege in `test_startup.py` und `src/config/config.py` · `test_foreign_directory`, `test_invalid_configuration_stops_both_entries`.

**14 · Die Diagnose kam nach dem Importfehler.** Ein fehlendes Qt-Modul konnte den Einstieg vor der Prüfung beenden. Der frühe Import von requests koppelte auch den Offline-Bericht an die optionale Modellfunktion. Seit `0d2d3e7` suchen die Skripte zuerst die jeweils benötigten Pakete und melden fehlende oder nicht ladbare Komponenten mit Code 3. Die Prüfung importiert keine Pakete zur Erkennung. Der benutzerspezifische Ollama-Pfad entfiel. Ohne requests bleiben regelbasierte Auswertungen möglich. Lokale Programmpfade belegen keine Dienstbereitschaft. Native Qt-Plattformfehler sind separat zu prüfen.

Belege in `test_startup.py` und `src/automation/dependency_checker.py` · `test_missing_required_packages`, `test_broken_gui_import`, `test_offline_without_optional_components`, `test_missing_requests_does_not_block_report_import`.

## Neue Bedienwege und ihre Schutzprüfungen

Die folgenden Fälle dokumentieren neue Funktionen und bewusst ausgelöste Fehlerpfade. Eine frühere Fehlfunktion ist daraus allein nicht ableitbar.

| Stand | Was geprüft wird und was offen bleibt | Synthetischer Beleg in tests/ |
| --- | --- | --- |
| Inventarliste `caff1e1` | Eine leere Auswahl darf nicht auf alle Geräte zurückfallen. Vorschau und PDF verwenden dieselbe Auswahl, auch über mehrere Seiten. | `test_inventory_print.py` · `test_empty_never_falls_back_to_all`, `test_filtered_preview_matches_pdf`, `test_multiple_pages_with_services` |
| Geräteansicht `7ac960a` | Änderungen an Filter, Kunde oder Projekt entwerten die Bestätigung. Veraltete Vorschauen schließen. Externe Änderungen werden nicht laufend überwacht. | `test_inventory_gui.py` · `test_changed_filter_invalidates_confirmation`, `test_preview_closes_when_context_changes`, `test_output_rechecks_selection_and_customer` |
| Speichern und Drucken `d7cf610` | Die PDF bleibt bytegleich. Platzmangel, belegte Ziele und Druckabbruch werden simuliert. Die Seitenauswahl ist mit Attrappen geprüft. Treiber und Papierausgabe bleiben offen. | `test_inventory_output.py` · `test_save_exact_bytes_and_no_overwrite`, `test_full_disk_and_late_collision`, `test_print_cancel_and_changed_context`, `test_print_selected_preview_pages` |
| GUI-Bericht `69f3f3a` | Nur ein manueller Import mit Kunde, bestätigtem Auftrag und lokalem Ziel darf exportiert werden. Geänderte Quellbytes oder ein nicht mehr lokales Ziel verhindern die Ausgabe. Eine Ausnahme führt weder zu Erfolg noch zu automatischer Wiederholung. Der synchrone Export kann die Oberfläche blockieren. Gleichzeitiger Dateiaustausch bleibt möglich. | `test_inventory_gui.py` · `test_offline_report_files`, `test_report_changes_during_confirmation`, `test_invalid_paths_rejected_before_drive_lookup`, `test_missing_folder_and_linked_parents`, `test_report_target_no_longer_local`, `test_report_engine_failure_is_not_retried` |
| Security `ce47353` | Klartext und schreibgeschützte Empfehlungen stammen aus der bestehenden Analyse. Schon die Auswahl einer neuen Datei löscht die alte Ansicht, auch bei anschließendem Importfehler. Keine laufende Quellenüberwachung. | `test_security_page.py` · `test_import_text_and_rule_values`, `test_scope_and_empty_analysis`, `test_clear_after_change_or_failed_import` |
| NIS2 `1247d7a` | Nur ausdrücklich aktiviert und mit passenden Daten sichtbar. Ein Hinweis kann mehrfach zugeordnet sein. 100 % in einer Kategorie beschreibt ausschließlich die Verteilung der Zuordnungen. Daraus folgt keine Aussage zur Erfüllung von Anforderungen. | `test_security_page.py` · `test_nis2_distribution_and_plain_text`, `test_nis2_requires_explicit_enablement`, `test_nis2_empty_and_stale`, `test_nis2_single_category_is_not_a_compliance_score` |

## Was wir am Prüfverfahren ändern mussten

- **Unabhängige Testdaten.** Ein Test des Offline-Standards darf keine persönlich geänderten Einstellungen voraussetzen. Wiederverwendete Ausgabeordner können einen fehlenden zweiten Export verdecken. Deshalb verwendet `test_offline.py` synthetische Schalter, simuliert fehlende Werkzeuge und trennt die Ausgaben der Varianten.
- **Die zu prüfende Grenze erhalten.** Eine vollständig ersetzte Zielprüfung sagte nichts über lokale Laufwerke aus. Die erste Laufwerksattrappe verfälschte außerdem den Elternpfad der Quelle. Die korrigierten Tests in `test_inventory_gui.py` verwenden echte temporäre Verzeichnisse und simulieren gezielt Laufwerkseigenschaften und Verknüpfungen. Ein zulässiges Ziel dient als Positivkontrolle.
- **Erwartungen präzisieren.** Die Suche nach „ausgeschlossen“ traf auch „Kein Host aus dem Prüfumfang ausgeschlossen.“ Der Test prüft beide vollständigen Aussagen. Bei NIS2 muss der Test die passende Kategorie auswählen, statt ein bestimmtes Banner in der zuerst angezeigten Kategorie zu erwarten.
- **Plattformgrenzen nennen.** Die [Roadmap](docs/ENTWICKLUNGSROADMAP.md) dokumentiert für diesen DEV-Stand 123 bestandene synthetische Cloud-Tests mit simulierten Windows-Dateioperationen. Die Ansichtstests liefen mit Qt ohne Anzeige und simuliertem Worker-Start. Die Zahl ist ein übernommener Prüfnachweis. Dieses Dokumentationsaudit hat die Suite nicht erneut ausgeführt. Native Windows-Abnahme, Linux-Exportfreigabe und physischer Druck sind damit nicht belegt.

**Für jede weitere reproduzierte Fehlerbehebung** halten wir hier Fehlerbild, minimale synthetische Reproduktion, belegte oder unbekannte Ursache, Korrektur, Testergebnis und offene Grenzen fest. Bei Änderungen am Nutzerverhalten ergänzen wir auch das Changelog. Einen bereits erfassten Fall aktualisieren wir am bestehenden Eintrag.

### DEV · Verschachtelter Aufruf beim Berichtsexport

In `tests/test_inventory_gui.py` ruft `test_report_nested_start` während der simulierten Bestätigung einmal gezielt die Exportmethode erneut auf. Die Engine-Attrappe wurde vor der Korrektur zweimal aufgerufen. Ein gewöhnlicher Doppelklick unter Windows wurde damit nicht nachgewiesen.

Die Prüfung auf laufende Analysen erfasste den eigenen Exportdialog nicht. Die Berichtsseite sperrt jetzt den Einstieg bis zum Ende des Versuchs und gibt ihn auch bei Fehlern wieder frei. Im Test erreicht nur ein Aufruf die Engine.

Als Vorsorge prüft `test_report_retry_requires_fresh_confirmation` die manuelle Neuauswahl nach einem simulierten Schreibfehler, Abbruch, erneute Bestätigung und die Ablehnung geänderter Quellbytes. Eine automatische Wiederholung war kein beobachteter Fehler.

### DEV · Cloud-Testumgebung vor der Abnahme prüfen

Beim ersten Prüflauf zur Kundenzuordnung fehlten PySide6 und requests. Die 15 Qt-Importfehler waren umgebungsbedingt. Da auch `ensurepip` fehlte, richtete die Projektleitung mit `uv` eine isolierte Python-3.13-Umgebung mit den vier bestehenden Anforderungen aus `requirements.txt` ein. Anschließend bestanden alle 127 Tests ohne Änderung am Produkt. Vor dem nächsten Lauf zuerst Interpreter und Paketimporte prüfen.

### DEV · Reihenfolge beim isolierten age-Test

Der erste Entschlüsselungsversuch wartete auf die Passphrase-Abfrage, während age noch auf den Datenstrom wartete. Der Test brach nach Ablauf der Wartezeit vor der Eingabe ab. Der Prüfprozess übergibt jetzt zuerst bis zu 4096 verschlüsselte Bytes über die Eingabepipe. Erst bei sichtbarer Abfrage und abgeschaltetem Echo sendet er die zufällige Testphrase über das private Terminal. Der Rundlauf mit einem mehrteiligen Datenstrom gelang. Die Korrektur betrifft ausschließlich den Linux-Testprozess.

### DEV · Zusammenführung und Zählung von Hostblöcken

Der neue CLI-Test `test_cli_defensive_report_preserves_network_and_service_context` in `tests/test_offline.py` erwartete zunächst zwei Hostblöcke, weil zwei Dienste vorlagen. Die synthetische Vorlage `MULTI_HOST` enthält zusätzlich einen dritten Host ohne Dienstzeile. Die Ausgabe zählte ihn korrekt mit. Nach Korrektur des Testwerts auf drei bestand der Test einschließlich der getrennten Empfehlungen für HTTP und SSH. Dies war ein Fehler der Testannahme. Die Zähllogik blieb unverändert.
