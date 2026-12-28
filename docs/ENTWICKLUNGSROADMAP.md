# InfraLens – Entwicklungsroadmap für Windows

**Stand: 26. Dezember 2026 · Basis `feature/gui-foundation` · `57d7b0dc7f676c788876d4a49dbe28d9cca8c2bb`**

## Ziel und Entscheidung

Ein KMU soll eine vorhandene Prüfdatei offline auswerten, den Umfang der Bewertung erkennen und einen Bericht eindeutig dem richtigen Auftrag zuordnen können. Vor einer Pilotfreigabe stehen Datenintegrität, belastbare Aussagen und kontrollierte Verarbeitung an erster Stelle. P0 sperrt den Pilotbetrieb mit Kundendaten. P1 liefert den vollständigen Desktop-Ablauf. P2 erweitert den Nutzen nach dessen Abnahme. Die Reihenfolge ist ein Vorschlag ohne Versions- oder Terminzusage.

Alle Quellpfade beziehen sich auf `src/`, Zeilennummern auf den Basiscommit. Befunde beruhen auf Quellprüfung, soweit kein Test genannt ist.

## Bestand und Nachweis

| Bereich | Implementiert | Geprüft oder noch offen |
|---|---|---|
| Desktop | `gui_main.py:10–39`, `gui/main_window.py:32–97,315–496` verbinden Kunden, Scanner, Dashboard, Assets und Analyse-Worker. `gui/pages/scanner.py:304–541` trennt Prozess und Dateiimport. | Start mit Qt offscreen und Schließen erfolgreich. `tests/test_stabilization.py` ruft den Worker synchron auf. Echter Threadwechsel, Abbruch, Dialoge und Kundenwechsel bleiben offen. Security Assessment, Compliance, Berichte, Historie und Einstellungen sind Platzhalter (`gui/main_window.py:147–163`). |
| CLI | `main.py:18–96` verbindet Laufzeit, Kundenauswahl, Quelle, Analyse und Export. `engines/report_engine.py:10–132` unterstützt Markdown, Sicherheits-PDF und NIS2-PDF. | Synthetischer Durchlauf über `src/main.py` mit Menüfolge 3 → 1 → 3, 95/100, eine Markdown-Datei und zwei PDFs. Konfiguration, Prüfgerät, Eingaben und Diagrammpfade ersetzt. Keine visuelle PDF-Abnahme. |
| Analyse | `engines/analysis_engine.py:22–116` erhält Zustände und übergibt nur offene Dienste an die Bewertung. `gui/pages/dashboard.py:277–417` und `assets.py:119–267` zeigen Ergebnisse. | Tests belegen leere Eingabe, Discovery, nicht offene Zustände, getrennte Hostmetadaten, 0 gegenüber fehlendem Score, Exporte und Schalterverhalten in den geprüften Pfaden. |
| Kunden | `engines/customer_engine.py:16–89`, `gui/pages/customers.py:296–573` und **05c · Kundendatei abgenommen.** Beim Laden und Speichern prüft InfraLens Struktur, eindeutige IDs, Stammdaten und Notizen. Ein exklusiver Sperrpfad, der Vergleich mit dem gelesenen Stand und ein eigener temporärer Dateiname schützen lokale Schreibvorgänge. Veraltete Bearbeitungsdialoge müssen neu geladen werden. Synthetische Tests prüfen Konkurrenz, Abbruch, defekte Daten, nicht serialisierbare Zusatzfelder und den Fall einer verbliebenen Sperre nach erfolgreichem Speichern. Die Pfadprüfung umfasst die Kundendatei und ihren direkten Elternordner. Git ignoriert auch verschachtelte Scan- und Berichtsausgaben. Offen bleiben die Absicherung gegen externe Schreibzugriffe, die Behandlung von Restdateien nach Systemausfall und die Prüfung individueller Speicherorte.
| Modellintegration | `ai/ai_assistant.py:4–34` spricht lokales Ollama mit llama3 an. `tests/ai/benchmark.py:134–318` enthält eigene Antwortprüfung und echte Modellaufrufe. | Benchmark nicht ausgeführt. Die acht unversionierten Dateien unter `src/ai/` (ai_provider, data_sanitizer, ollama_provider, openai_provider, prompts, security_assessment), `src/engines/ai_engine.py` und `src/gui/workers/ai_worker.py` sind lokale WIP. Inhalt, Integration und Tests sind ungeprüft. Kein Bestandteil dieses Stands. |

**Prüfbasis.** Python 3.13.17 mit requests 2.34.2, reportlab 5.2.0, matplotlib 3.11.2 und PySide6 6.12.1 aus der bestehenden Umgebung. Acht von acht Tests bestanden. Wiederholung aus dem Projektstamm in PowerShell mit aktiviertem Projektinterpreter und temporärem Diagrammverzeichnis für Zusatzprüfungen.

```powershell
$env:PYTHONPATH = "src"
$env:QT_QPA_PLATFORM = "offscreen"
$env:MPLBACKEND = "Agg"
python -B -m unittest -v tests.test_stabilization
```

Die Zusatzprüfungen erfolgten separat mit temporären Dateien und gesperrten Python-Socketverbindungen und Prozessstarts. Beim GUI-Start waren Kundenliste und Scanumgebung ersetzt. Keine realen Scans, Kundendaten oder Modellaufrufe. Die Zusatzfälle sind noch keine eingecheckten Tests.

## P0 – Vor dem ersten Kundeneinsatz

### 01 · Offlinebetrieb als sichere Ausgangslage

**Status im Entwicklungsbranch:** Zur Prüfung umgesetzt. Standardwert aus, ausschließlich boolesches True aktiviert Erklärungen. Automatisches Setup entfernt, Bereitstellung erfolgt separat von Hand. Import und GUI-Start ohne Netzwerkermittlung. Alle 13 Tests bestanden. `tests/test_offline.py` prüft den CLI-Import mit synthetischen Einstellungen, getrennten Ausgaben und simuliert fehlendem Nmap und Ollama. Die Testsuite griff weder auf Kundendateien noch auf die lokale Konfigurationsdatei zu. Die fachliche Validierung aktivierter Modellantworten bleibt bei P2. Die folgenden Fundstellen beschreiben den Ausgangsstand.

`config/settings.json` aktiviert die Modellfunktion. `main.py:27–38`, `engines/runtime_engine.py:5–19` und `automation/setup_ai.py:6–50` können vor der Quellenauswahl einen Dienst starten und ein Modell nachladen. Der Verfügbarkeitstest hat kein Zeitlimit. `reporting/markdown_report.py:53,256` und `engines/report_engine.py:82` verwenden standardmäßig True. Der Assistent gibt unvalidierten Text oder Fehlerdetails zurück.

**Abnahme.** Ausgeschaltet, fehlend oder ungültig führt zu null Modellanfragen, Dienststarts und Downloads, auch bei direktem Export. Tests überwachen die tatsächliche Laufzeitinitialisierung und den HTTP-Transport. Reiner Import benötigt weder Netzverbindung noch Nmap oder Ollama. Externe Verarbeitung bleibt deaktiviert. Aktivierung und Modellinstallation sind getrennte, bewusste Entscheidungen.

### 02 · Einheitlicher Prüfumfang und eindeutige Hosts

**Status im Entwicklungsbranch:** Der Filter arbeitet vor der Bewertung. Nur wenn `scanner_confirmed` und `exclude_from_inventory` beide den booleschen Wert True haben und die IP eindeutig passt, entfällt der Host. Ohne verbleibenden Host entsteht keine Auswertung. Eine lokale IP allein genügt nicht. Für Offline-Importe siehe 02b. Die Tests in `tests/test_host_scope.py` prüfen auch die umgekehrte Reihenfolge, Mehrfachadressen, den Worker und den Berichtsexport. Die nachstehenden Befunde beziehen sich auf den Ausgangsstand.

`infrastructure/scan_context.py:4–45` ermittelt die lokale Adresse über einen UDP-Verbindungsaufruf und ignoriert beim Filtern das Ausschlussflag. `gui/main_window.py:357–371` setzt den Kontext auch nach lokalem Lauf zurück. Die CLI verwendet ihn auch bei Importen. `engines/analysis_engine.py:28–70,86–96` filtert erst beim Inventar. Netzwerk, Topologie und Hostinventar beziehen sich auf den ersten Host. `security/attack_paths.py:56–60` verliert die Hostkennung.

**Reproduziert.** Mit MULTI_HOST aus der Testsuite, Prüfgerät 192.0.2.10 und Ausschluss False fehlt dieser Host im Inventar, bleibt im Dienstbefund und der Index liegt bei 100 statt 95.

**Abnahme.** Herkunft und Ausschluss explizit führen. Import ohne bestätigtes Prüfgerät behält alle drei Hosts. Bei bestätigtem Ausschluss erscheint das Gerät nur im Prüfkontext. Dieselben Host-IDs gelten in Inventar, Maßnahmen, Index, NIS2 und Export. Zwei Hosts mit gleichem Dienst und vertauschter Reihenfolge liefern dieselben Zuordnungen. Einzelhostansichten nennen ihren Geltungsbereich.

**02b · Zur Prüfung.** Die GUI bietet eine einmalige Auswahl vor dem Dateiimport, die CLI die Option `--pruefgeraet`. Erst nach Eingabe einer eindeutigen IP und ausdrücklicher Bestätigung entfällt genau ein Hostblock. Die Analyse verwendet dieselbe Textkopie wie die Auswahl. Synthetische Tests vergleichen GUI-Inventar, CLI-Export, Maßnahmen, Index und NIS2 bei Zustimmung, Ablehnung, Abbruch und doppelter IP. Keine Geräteerkennung oder dauerhafte Zuordnung. Grenzen bleiben fehlerhafte Hostangaben im Quelltext, weitere Adressen desselben Geräts und Änderungen während des ersten Lesens. Aktive Scans bleiben unverändert.

### 03 · Nachweis und Bewertung trennen

**03a · Zur Prüfung umgesetzt.** Beobachtungen aus der Nmap-Datei bleiben von den regelbasierten Hypothesen getrennt. Der Import kann keine Schwachstelle bestätigen. Die Nachweisgrenze steht bei den Diensthinweisen. Die Standardberichte enthalten defensive Sollmaßnahmen. Der bisherige Ergebnisschlüssel `attack_paths` enthält aus Kompatibilitätsgründen nur noch diesen defensiven Teil mit Hostbezug. Optionale Modelltexte bleiben ungeprüft. Die Erkennung widersprüchlicher Banner ist auf ausgewählte Produktnamen begrenzt.

**Historische Erwartungswerte aus 03a vor Regelversion 1.1.** Ein alleiniger OS-Hinweis oder ausschließlich unbekannte Dienste ergeben keinen Index und keine risikobasierte Maßnahme. Ein HTTP-Dienst mit widersprüchlicher Betriebssystemangabe nur im Banner ergibt 95 statt 80 Punkten. Das Banner belegt kein installiertes Altsystem. Bei zwei gleich adressierten Blöcken mit HTTP und FTP im ersten und nur einem OS-Hinweis im zweiten verbleiben 90 Punkte. Die bisherigen Mehrhost- und Nullpunktfälle bleiben bei 95 und 0. Die Höhe der Abzüge wurde nicht geändert.

**03b · Regelversion 1.1 zur Prüfung umgesetzt.** Eine gemeinsame Dienstregel bestimmt die Untergrenze für die jeweilige Hosthypothese. Höhere Hostregeln bleiben erhalten. Die stärkste Einstufung zählt pro Hostblock einmal mit 20, 10 oder 5 Punkten Abzug. Untergrenze ist null. Ohne bewertbare Dienste oder bei fehlender oder mehrfach vorkommender Adresse entfällt der Gesamtwert. Einzelhinweise und die Abdeckung sind weiterhin sichtbar. Prognosen zu Punktgewinnen werden nicht berechnet.

| Synthetischer Prüfstand | Vor 03b | Version 1.1 | Grund |
|---|---|---|---|
| HTTP und SSH auf getrennten Hosts, ein Block ohne Dienste | 95 | 90 | Zwei mittlere Hinweise, zwei von drei Blöcken bewertbar |
| Nach bestätigtem Ausschluss des HTTP-Hosts | 100 | 95 | Der SSH-Hinweis bleibt auf Hostebene erhalten |
| Ein Host mit SMB als Dienstname | 100 | 90 | Die hohe Dienststufe gilt auch für den Host |
| HTTP und FTP im ersten Block, nur OS-Hinweis im zweiten, gleiche IP | 90 | Nicht bewertbar | Die Anzahl unabhängiger Systeme ist ungeklärt |
| Fünf kritische Hostblöcke mit verschiedenen Adressen | 0 | 0 | Die Untergrenze bleibt ein gültiger Messwert |
| Reine Erkennung ohne bewertbare Dienste | Nicht bewertbar | Nicht bewertbar | Es fehlt eine Grundlage für Abzüge |

Die Tests in `tests/test_index.py` vergleichen Dashboard, CLI, Markdown und Sicherheits-PDF. Historische Ausgaben bleiben unverändert. Ein späterer Verlaufsvergleich muss unterschiedliche oder fehlende Regelversionen und Änderungen der Abdeckung kennzeichnen.

**Ausgangsstand vor 03a.**

`security/analyzer.py:16–72` leitet aus Diensten und Versionszeichenketten teils unbelegte Aussagen ab. `security/attack_paths.py:4–62` und `reporting/markdown_report.py:249–295` enthalten aktive Prüfanweisungen. `infrastructure/asset_inventory.py:48–125` bewertet unabhängig davon. Synthetische Discovery mit dem OS-Hinweis Windows XP ergab Critical und eine Maßnahme bei fehlendem Index. `security/management_intelligence.py:18–90,145–149` addiert Abzüge wieder zum Potenzial und zählt unbewertete Geräte als bewertet. Das Potenzial erreicht damit stets 100, sofern ein Score existiert.

**Abnahme nach 02.** Beobachtung, Hypothese und bestätigter Befund besitzen Quelle, Host und Nachweisstatus. Ein Port oder Banner allein bestätigt keine Schwachstelle. Unbelegte Aussagen und aktive Prüfanweisungen durch defensive Empfehlungen ersetzen. OS-Hinweise ohne Dienstprüfung separat ausweisen. Mischbestände zeigen erfasst, bewertet und ungeprüft getrennt. Index, Abzüge und Grenzen sind nachvollziehbar. Unbegründete Punktgewinne entfallen auch in `security/executive_actions.py:56–74` und PDF. Tests decken 0, fehlende Daten, unbekannte Dienste und widersprüchliche Hinweise ab.

### 04 · Auftrag und Dateien gegen Verwechslung schützen

**04a · Berichtsschutz zur Prüfung umgesetzt.** Die Export-Engine erzeugt die Auswahl in einer eigenen temporären Ablage unterhalb der Berichtshistorie. Sie prüft die genaue Dateiliste und verlangt reguläre, nicht leere Dateien. Ein einzelner Windows-Verzeichniswechsel im selben übergeordneten Ordner veröffentlicht die Auswahl gemeinsam. Belegte Ziele werden nicht ersetzt. Diagramme bleiben im Arbeitsspeicher. `tests/test_report_protection.py` prüft parallele Läufe, die Sichtbarkeit vor und nach dem Umbenennen, bestehende Ziele, fehlende, leere und zusätzliche Ausgaben, Fehler und Abbruch.

**Grenzen.** Der gemeinsame Export über `generate_reports` ist für Windows ausgelegt. Andere Plattformen werden vor dem Schreiben der Berichte abgewiesen. Die Prüfung umfasst weder den fachlichen Inhalt noch die dauerhafte Speicherung bei Stromausfall. Ein erzwungener Prozessabbruch oder gesperrte Dateien können temporäre Ordner hinterlassen. Vor der Produktivfreigabe Wiederanlauf und das Verhalten auf den vorgesehenen Wechselmedien einschließlich exFAT prüfen. Einzelne Renderer sind interne Schreibfunktionen.

**04b · Berichtsexport abgenommen.** Die CLI verlangt eine eindeutige Kunden-ID und eine bestätigte Auftragsreferenz oder die ausdrückliche Wahl ohne Auftraggeber. Analyse und Exportziel müssen dieselbe Zuordnung tragen. Synthetische Tests prüfen gleichnamige Kunden, geänderte Projekte, widersprüchliche Ziele und die Kennzeichnung aller drei Berichtsarten. Die GUI verwirft die Analyse beim Projektwechsel.

**04c · Manueller CLI-Import mit Kunde abgenommen.** Der frühere Parser öffnete den bestätigten Pfad erst zur Analyse. Jetzt vergleicht die CLI die bei der Auswahl gelesenen Bytes nach der Bestätigung erneut mit der Datei. Bei Übereinstimmung verarbeitet der Parser die Kopie im Arbeitsspeicher. Tests decken Änderungen während der Berichtsauswahl, Austausch und Löschung nach Bestätigung, ungültiges UTF-8 und spätere Schreibzugriffe ab.

Die Prüfung erfasst keine Änderungen vor dem ersten Lesen und garantiert keine konsistente Dateiversion bei gleichzeitigem Schreiben während des Lesens. Gleichlautende Inhalte bleiben zulässig. Der Schreibschutz gemeinsam genutzter Quellen bleibt offen. Zum GUI-Import siehe 08d. Die manuelle Bestätigung prüft weder die Herkunft der Datei noch die Berechtigung für den Auftrag. Die folgenden Fundstellen beschreiben den Ausgangsstand.

`main.py:46,64–94` reicht den Kunden nicht zum Export weiter. `engines/report_engine.py:53–79` erzeugte bei zwei Aufrufen in derselben Minute identische Pfade. `engines/scan_engine.py:82–108` nutzt denselben konfigurierten Pfad für Bestand und neuen Lauf. Die GUI verwendet bereits eine Zufallskomponente (`gui/pages/scanner.py:328–338`). `reporting/report_charts.py:11–17` verwendet gemeinsame temporäre Namen. Bereinigung erfolgt im regulären Ablauf (`reporting/security_pdf_report.py:419–425,470–476`, `compliance/nis2_pdf_report.py:166–176`).

**Abnahme.** Lauf-ID und Kunden-ID oder ausdrücklich anonymer Auftrag begleiten jede Ausgabe. Zwei gleichzeitige Aufträge mit identischem Zeitstempel überschreiben weder Quelle noch Bericht und teilen keine Diagramme. Temporär je Lauf schreiben, bei Fehler aufräumen und nur vollständige Ausgaben als erfolgreich melden. Kundenwechsel leert alle vorherigen Details. Tests vergleichen synthetische Markierungen zweier Kunden und simulieren einen abgebrochenen PDF-Export.

### 05 · Eingaben und lokale Speicherung absichern

**05b · Importgrenzen abgenommen.** Die manuellen Importwege prüfen UTF-8, Dateigröße, Zeilen und Portnummern. Die vorläufigen Grenzen von 4 MiB, 20.000 Zeilen und 8.192 Bytes je Zeile gelten auch beim erneuten Lesen bestätigter Quellen. Die Analyse benennt erkannte Einschränkungen in CLI, Dashboard, Markdown und beiden PDF-Arten. Offen bleiben die vollständige Host- und Formatprüfung sowie Lasttests für Laufzeit, Arbeitsspeicher und Berichtsgröße.

`customers/customer_manager.py:10–71` prüft nur die äußere Liste und ersetzt JSON über eine feste temporäre Datei. Paralleles Lesen und Schreiben kann Änderungen verlieren. `.gitignore` deckt beispielsweise `scans/*.nmap` nicht ab.

**Berichtstexte abgenommen.** Beide PDF-Berichte und Markdown behandeln externe Werte über `reporting/output_text.py` als Text. Die NIS2-Zieltabelle bricht lange Namen um. Synthetische Tests prüfen Markup, Bild- und Linksyntax, Sonderzeichen, Zeilenumbrüche und einen Namen mit über 600 Zeichen. Die Prüfung der GUI-Textfelder bleibt offen.

**Abnahme.** Ungültige Hosts, Portwerte, Kodierung und übergroße Dateien führen zu verständlichen Meldungen. Nicht unterstützte Inhalte erscheinen als Bewertungsgrenze. Sonderzeichen, Markup und lange Namen bleiben in GUI, PDF und Markdown reiner Text. Ungültige Kundensätze werden ohne Überschreiben gemeldet. Zwei Schreibende erzeugen einen erkennbaren Konflikt oder erhalten beide Änderungen. Schreibschutz und Abbruch lassen den letzten gültigen Stand lesbar. Datenverzeichnis, Zugriff, Aufbewahrung, Löschung und Sicherung dokumentieren. Mit synthetischen Pfaden und `git check-ignore` prüfen, dass lokale Daten aus der Versionsverwaltung bleiben.

### 05a · Verschlüsselte Komplettsicherung vor dem Produktivbetrieb

**Als Entscheidungsvorlage abgenommen.** Das [Sicherungskonzept](SICHERUNGSKONZEPT.md) beschreibt die Schritte A bis E. Zuerst die offenen Zuordnungen und die dauerhafte Verfügbarkeit der verwendeten Importversionen klären. Register und Bibliothekswahl vor der Umsetzung freigeben. Die Funktion ist noch nicht implementiert.

**P0, nach 04 und 05.** Berechtigte Personen wählen „Alle Kundendaten sichern“ und bestätigen Umfang und lokalen Zielpfad. Eine verschlüsselte Datei enthält sämtliche Kundenstammdaten, Projekte, Aufträge, Notizen, zugehörigen Scans und Berichte samt Zuordnungen. Keine automatische Cloud-Übertragung. Die Auswahl einzelner Kunden ist eine spätere Erweiterung.

**Abnahme nach D07.** Das dokumentierte, authentifizierte Sicherungsformat und die sichere Passwortableitung einer etablierten, geprüften Bibliothek fachlich prüfen lassen. Die Bibliothekswahl bleibt offen. Mit zwei synthetischen Kunden den vollständigen Bestand in ein getrenntes Ziel zurückspielen. Bei falschem Passwort, Manipulation, Defekt, fehlenden Dateien oder Abbruch bleiben frühere Sicherungen und Produktivdaten unverändert. Die Verschlüsselung der laufenden Datenablage separat unter D05 beurteilen.

## P1 – Durchgängiger Desktop-Ablauf

| Reihenfolge und Abhängigkeit | Umsetzung und Abnahme |
|---|---|
| 06 · Start und Fehlerbehandlung nach 01 und 05 | **P1-06a · Startprüfung abgenommen.** GUI und CLI laden die Projektkonfiguration unabhängig vom Startordner. Relative CLI-Basisordner beziehen sich auf das Projekt. Bei Lese-, JSON- und Feldfehlern endet der Start mit neutralem Hinweis und Code 2 vor der Kundenauswahl. Beide Starttests bestanden unter Linux mit synthetischen Einstellungen aus einem fremden Arbeitsverzeichnis (CLI und Qt ohne Anzeige). Die Gesamtsuite bestand dort mit 104 von 104 Tests unter Verwendung von Attrappen für Windows-spezifische Export- und Dateioperationen. Ohne diese Attrappen bleiben die Windows-Exporte unter Linux gesperrt. Eine Freigabe für native Linux-Exporte, Windows-Treiber oder physische Drucker lässt sich daraus nicht ableiten. **P1-06b · Startdiagnose abgenommen.** Beide Skripte prüfen ihre Pflichtpakete vor den Anwendungsimporten. Fehlende Pakete und frühe Importfehler führen zu Code 3. Die CLI benennt Offline-Grenzen ohne benutzerspezifischen Ollama-Pfad. Alle sechs Starttests bestanden unter Linux mit simulierten Ausfällen und Qt ohne Anzeige. Für die Gesamtsuite (108 von 108 bestanden) wurden Windows-spezifische Dateioperationen durch Testattrappen ersetzt. Der abschließende Prüflauf verzeichnete keine blockierten Netzwerk-, Prozess- oder Echtdatenzugriffe. Der native Linux-Export bleibt gesperrt. Offen bleiben die GUI-Korrekturhilfe, das Datenpfadmodell und die Prüfung nativer Qt-Plattformfehler. Keine automatische Migration oder Einrichtung. |
| 07 · Analyseansicht nach 02 und 03 | **07a · Teilabnahme erfolgt.** Security zeigt die offenen Dienste der aktuellen Offline-Analyse mit Dateiname, Prüfumfang, Hostblock, Banner, Nachweisgrenze, Priorität und Empfehlung aus denselben Daten wie der Markdown-Bericht. Synthetische Qt-Tests prüfen Klartext, unbekannte Dienste, widersprüchliche Banner, leere Ergebnisse, Ausschluss und Kontextwechsel. Alle 119 Cloud-Tests bestanden mit simulierten Windows-Dateioperationen. Die Ansichtstests nutzten Qt ohne Anzeige und simulierten den Start des Analyse-Workers. Die Ansicht verwendet die bestehenden Regeln ohne Netzwerkzugriff. Die native Windows-Darstellung wurde nicht geprüft. Eine laufende Überwachung der Quelldatei ist nicht vorgesehen und wurde nicht getestet. **Offen.** Rollen aus `infrastructure/asset_discovery.py:1–51`, `host_inventory.py:1–55` und `asset_inventory.py:1–45` abgleichen. Vermutungen aus `network_analysis.py:4–29` und `topology.py:4–40` kennzeichnen. `security/action_plan.py:1–27` und `defensive_recommendations.py:1–60` auf denselben Befund beziehen. Den ungenutzten zweiten Index in `security/security_score.py:6–80` nach Prüfung der Aufrufer stilllegen. GUI und CLI liefern dieselben Werte pro Testfall. |
| 08 · Berichte und Compliance nach 04–07 | Fortschrittsanzeige und Wiederholung nach Fehlern bleiben offen. `compliance/nis2_mapper.py:18–78` zählt Mehrfachzuordnungen. Anteile als Verteilung von Zuordnungen beschriften, niemals als Erfüllungsgrad. Orientierungshinweis aus `nis2_pdf_report.py:166–169` auch in der GUI zeigen. Bei deaktiviertem NIS2 keine Auswahl und kein Export. Alle drei Exportkombinationen mit leeren und gemischten Befunden sowie Seitenumbrüchen prüfen. |
| 08a · Inventarliste | **Komponente abgenommen.** Eigenständige A4-PDF und Qt-Vorschau verwenden dieselben Bytes. Gerät, IP, Betriebssystemhinweis, vermutete Rolle und optional Dienste sowie Datum, Seitenzahl und Auftrag auf jeder Seite. Synthetische Tests decken lange Namen, Sonderzeichen und mehrseitige Ausgaben ab. |
| 08b · Vorschau im Geräteinventar | **Abgenommen.** Alle Hostblöcke oder nur Filtertreffer bewusst auswählen. Leere Listen, Abbruch, geänderte Zuordnung und Kontextwechsel prüfen. Kunden-ID und Auftragsreferenz bestätigen oder ohne aktive Kundenauswahl ausdrücklich „Ohne Auftraggeber“ wählen. Der Bestätigungsdialog ersetzt keinen Herkunfts- oder Berechtigungsnachweis. |
| 08c · Speichern und Drucken nach 04–07 | **Zur Prüfung.** Die Vorschau speichert dieselben PDF-Bytes unter neuem Namen auf einem lokalen Windows-Laufwerk. Systemdruck nur auf ausdrücklichen Wunsch nach erneuter Kontextprüfung. Synthetisch geprüft sind Kollision, Platzmangel, Kontextwechsel, Abbruch und Seitenauswahl mit Druckattrappen. Offen bleiben die praktische Abnahme von Windows-Dialogen, Treibern, Skalierung und Papierausgabe sowie die Prüfung der zugelassenen Ablageorte und Druckdienste durch den Betreiber. Die Produktivfreigabe bleibt gesperrt. |
| 08d · Manueller GUI-Berichtsexport | **Teilabnahme erfolgt.** Nach dem Dateiimport mit Kunde und manueller Bestätigung von Auftrag und Ziel prüft die GUI Quellinhalt, Kunde, Projekt und Ziel erneut. Alle drei Berichtskombinationen nutzen die bestehende Engine ohne KI. Alle 116 Regressionstests bestanden mit temporären synthetischen Daten und simulierten Windows-Dateioperationen. Native Windows-Ausgabe und physischer Druck wurden nicht geprüft. Der synchrone Export kann die Oberfläche vorübergehend blockieren. Ein gleichzeitiger Austausch von Dateien oder Ordnern bleibt möglich. |
| 08e · NIS2-Orientierung | **Teilabnahme erfolgt.** Die schreibgeschützte Ansicht zeigt bei ausdrücklich aktiviertem `enable_nis2` die Kategorien, Anzahlen, Anteile und Hinweise der aktuellen Offline-Analyse. Mehrfachzuordnungen sind möglich. Die Anteile beschreiben die Verteilung der Zuordnungen und erlauben keine Aussage zur Erfüllung von Anforderungen. Alle 123 synthetischen Cloud-Tests bestanden mit simulierten Windows-Dateioperationen. Die Ansichtstests liefen mit Qt ohne Anzeige und simuliertem Start des Analyse-Workers. Die native Windows-Abnahme steht aus. |
| 08f · Rückmeldung beim Berichtsexport | **Zur Prüfung.** Status für Abbruch, Fehler und Speicherung. Jeder neue Versuch erfordert die vollständige Auswahl, Prüfung und Bestätigung. Qt-Tests laufen offscreen mit simuliertem Analyse-Start und nachgebildeten Windows-Dateioperationen. Native Windows-Bedienung bleibt offen. Die Engine veröffentlicht selbst innerhalb des synchronen Aufrufs. Ein Hintergrundexport erfordert eine sichere Prüfung des Kontexts vor der Veröffentlichung und ein geregeltes Schließen. |
| 09 · Historie und Einstellungen nach 04, 06 und 08 | Läufe nach Kunde und Datum filtern, Quelle und Bewertungsstand anzeigen. Fehlende Dateien kontrolliert behandeln. Löschung mit Umfangsvorschau und Bestätigung prüfen. Schalter bleiben nach Neustart erhalten. Ein abgebrochener Dialog verändert keine Einstellung. |
| 10 · Bedienung und Auslieferung parallel zu 06–09 | `gui/workers/analysis_worker.py:26–48`, `gui/main_window.py:216–257,465–496,528–543` und `gui/pages/scanner.py:402–495` per Qt-Ereignisschleife mit Prozessattrappe testen. Doppelklick, Abbruch, Fehler, Schließen und erneuter Import hinterlassen keine veralteten Ergebnisse oder blockierten Schaltflächen. Tastatur, Skalierung und Kontrast unter Windows prüfen. |

**Dokumentation und Abhängigkeiten.** `requirements.txt:1–4` nennt vier Pakete ohne Versionsgrenzen. Einen reproduzierbaren, geprüften Windows-Stand festhalten und Updates in separaten Testläufen bewerten. Die [deutsche README](../README.md) bündelt Desktopstart, Offlineimport, Testanleitung und Bewertungsgrenzen. `docs/project_plan.md:36,225` führt PySide6 noch als geplant. `docs/ARCHITECTURE.md` zeigt nur den CLI-Fluss. Versionsangaben aus `gui_main.py:15`, `CHANGELOG.md:5–42` und Produktplan abstimmen. Lernchronik als historischen Stand kennzeichnen. `app.py:1–39` und `templates/` gehören zu einem alten Webpfad mit fehlender Flask-Abhängigkeit, veralteten Imports, ungeprüften Dateipfaden und Debugmodus. Aus der Auslieferung ausschließen und über Archivierung separat entscheiden. Abnahme durch dokumentierten Start beider unterstützter Einstiegspunkte auf einem sauberen Windows-Testsystem.

## P2 – Erweiterungen nach dem Desktop-Pilot

1. **Veränderungsvergleich nach 09.** Zwei Läufe desselben Kunden nach Host und Dienst vergleichen. Neue, unveränderte und nicht erneut geprüfte Beobachtungen getrennt zeigen. Fehlende Abdeckung gilt nie als Behebung. Kundenübergreifende Vergleiche sperren.
2. **Maßnahmenverfolgung nach 07 und 09.** Verantwortliche, Termin, Status und Nachweis erfassen. Änderungen bleiben nachvollziehbar. Eine Statusänderung überschreibt keine technische Beobachtung. Wiederöffnung und erneute Prüfung mit synthetischen Fällen testen.
3. **Optionale lokale Assistenz nach 01, 03 und 08.** Lokale WIP separat prüfen. Erst danach über AIProvider und Ollama mit Qwen3:8b entscheiden. Nur minimierte Daten übergeben, strukturierte Antworten validieren und Vorschläge zur menschlichen Prüfung kennzeichnen. Zeitüberschreitung, ungültige Antworten und manipulative Eingabetexte dürfen weder Fakten ändern noch Befehle auslösen oder den deterministischen Export verhindern. Tests mit Attrappen. Externe Anbieter bleiben standardmäßig deaktiviert und erfordern vor jeder Datenweitergabe eine ausdrückliche Freigabe.


### Weiterer Produktplan nach der Desktop-Freigabe

- v1.1: Audit-Checklisten, Gesprächsleitfaden, Notizen und Maßnahmenverfolgung.
- v1.2: nachvollziehbarer Schwachstellenabgleich anhand bestätigter Quellen, defensive Website-Bewertung und Orientierung an ISO 27001, CIS Controls und BSI IT-Grundschutz.
- v1.5: kundenbezogene Verlaufsvergleiche und Follow-up-Dashboard.
- v2.0: interaktive Topologie, zentrale Projektverwaltung, Windows-Installationspaket und mögliche DeskFlow-Anbindung.

Die Meilensteine sind keine Terminzusagen. Umfang, Datenschutz und Abnahme werden vor der jeweiligen Umsetzung konkretisiert.

## Freigabekriterien und Risiken

Die [Nachweismatrix für Sicherheit und Datenschutz](SICHERHEIT_UND_DATENSCHUTZ.md) ist verbindlicher Bestandteil der Abnahme. Die Prüfpunkte D01–D12 gelten zusätzlich zu den funktionalen Kriterien.

- **G0 – Korrekturbasis.** 01, 02, 04 und 05 können unabhängig beginnen. 03 folgt auf 02. Jeden reproduzierten Fehler zuerst als fehlschlagenden Regressionstest sichern. Alle 13 Regressionstests des Stands c08c7f5 und neue Negativfälle müssen bestehen. Für D01–D12 Zuständigkeit, Anwendbarkeit und Prüfumgebung dokumentieren. Nur synthetische Daten verwenden. Fachlich beabsichtigte Änderungen an Erwartungswerten einzeln begründen.
- **G1 – Pilotentscheidung.** Sämtliche P0-Kriterien erfüllt, keine offenen Risiken für Datenverlust, Kundenvermischung oder unbelegte Bestätigungen. Zwei synthetische Kunden, parallele Exporte und Offlinebetrieb über beide Einstiegspunkte nachweisen. Berichte fachlich und visuell gegen dieselben Eingaben prüfen. Für D01–D11 die anwendbaren Nachweise einschließlich Grundschutz-Check und bestandenem Wiederherstellungstest der verschlüsselten Komplettsicherung nach P0-05a und D07 vorlegen. Vor einem Pilotbetrieb mit Echtdaten sind externe fachkundige Prüfungen zu Datenschutz und Informationssicherheit sowie die dokumentierte Einsatzentscheidung des konkreten Betreibers erforderlich. Fehlende Pflichtnachweise sperren die Freigabe.
- **G2 – Desktop-Freigabe.** 06–10 abgeschlossen, dokumentierte Windows-Installation reproduzierbar, Wiederherstellung aus synthetischer Sicherung getestet. Offene Einschränkungen, Rückkehr zum vorherigen Stand und Testprotokoll mit Commit und Paketversionen vorlegen. Für den konkreten Release Candidate die Nachweismatrix erneut prüfen und Abweichungen schließen. Bei D12 die Abwesenheit des geplanten Labors dokumentieren oder bei Auslieferung die vollständige Isolation nachweisen. Vorabversionen erteilen keine betriebliche Freigabe. P2-Funktionen einzeln abnehmen.
- **Entscheidungsvorbehalt.** Grundlegende Architekturwechsel, Änderungen an Main und die stabile Produktveröffentlichung benötigen eine Freigabe. Ein v1.0.0 Release Candidate darf nach G0–G2 als Vorabversion eines geprüften Entwicklungscommits veröffentlicht werden; Main bleibt unverändert. Insbesondere vor einem Wechsel des Speicherformats Migration, Sicherung und Rückweg vorlegen. Diese Roadmap erteilt keine Freigabe für reale Netzwerkscans oder externe Datenverarbeitung.
