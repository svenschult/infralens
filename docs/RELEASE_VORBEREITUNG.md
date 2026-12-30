# InfraLens v1.0.0 – Vorbereitung des Portfolio-Releases

**Keine Produktivfreigabe.** Nur fiktive Daten verwenden. Keine echten Kundendaten, realen Scans oder Pilotprojekte. Die reguläre Versionsnummer ändert die offenen Abnahmekriterien nicht.

## Umfang und Herkunft

Basis ist der geprüfte Main-Commit `f490625afb039e261ed2fdba611b10628ae8961a` (v1.0.0-dev.1). Die Portfolio-Fassung übernimmt dessen Funktionen unverändert. Die Seitenleiste und die Qt-Metadaten zeigen `1.0.0`. Die frühere Bezeichnung „Version 5.0“ im [Changelog](../CHANGELOG.md) ist ein historischer Meilenstein der alten Zählung. Vor der Veröffentlichung den geprüften Commit und den vorgesehenen Tag v1.0.0 abgleichen.

## Windows-Praxistest vom 30.12.2026 · nur v1.0.0-dev.1

Sven prüfte auf Airster eine frische Arbeitskopie des genannten Main-Commits. Unter Python 3.13.17 waren requests 2.34.2, reportlab 5.2.0, matplotlib 3.11.2 und PySide6 6.12.1 installiert. `pip check` meldete keine Konflikte.

- Die Oberfläche startete sichtbar über `src/gui_main.py`.
- Die fiktive Importdatei ergab drei Hosts. Beim Host ohne Angaben zu Betriebssystem und Diensten blieben diese Informationen unbekannt.
- Nach Zuordnung zu einem fiktiven Kunden bestätigte Sven die Inventar-PDF-Vorschau.

Der Praxistest umfasste keinen physischen Druck, keinen realen Scan, keine produktive Wiederherstellung auf Datenträger und keine vollständige GUI-Abnahme. **Für v1.0.0 liegt kein nativer Windows-Test vor.**

## Synthetische Prüfung von v1.0.0

Unter Cloud-Linux mit Python 3.13.5 und den oben genannten Paketversionen bestanden 161/161 Tests in 37,343 Sekunden. Keine übersprungenen Tests oder blockierten Zugriffsversuche. Der separat wiederholte Starttest `test_foreign_directory` bestand ebenfalls. Er ruft CLI und GUI aus einem fremden Arbeitsverzeichnis mit synthetischer Konfiguration auf und prüft den Anwendungsversionseintrag in Qt und Seitenleiste auf `1.0.0`.

Qt lief offscreen. Der Starttest ersetzte Fensteranzeige und Ereignisschleife, die GUI-Importtests simulierten den Worker-Start. Windows-Laufwerkserkennung und Dateiveröffentlichung ohne Überschreiben wurden gezielt nachgebildet. Die Tests liefern keine native Windows-, Drucker- oder Datenträgerabnahme.

## GitHub-Release-Notiz · Entwurf

**InfraLens v1.0.0 – Portfolio-Version**

InfraLens wertet vorhandene Nmap-Textdateien lokal aus. Die Desktop-Oberfläche zeigt das Geräteinventar, eine PDF-Vorschau und defensive Prüfhinweise. Berichte lassen sich nach bestätigter Zuordnung als Markdown und PDF erstellen. Die optionale NIS2-Ansicht dient der Orientierung und belegt keine Konformität.

Nur mit fiktiven Daten verwenden. Keine Produktivfreigabe. Der Windows-Praxistest bezog sich auf v1.0.0-dev.1. Die native Prüfung von v1.0.0 und die Wiederherstellung auf Datenträger stehen aus.

## Historische Nachweise zur Basis v1.0.0-dev.1

Die folgenden Elternstände und Teilprüfungen dokumentieren die frühere Zusammenführung bis zum Main-Commit f490625. Sie gelten für die jeweils genannten Entwicklungsstände.

| Elternstand | Commit | Einordnung |
|---|---|---|
| main | `9069a4258223370dbd6dd7c3228b245011d8f15e` | Erster Elternstand mit 12 eigenen Commits |
| feat/sicherungsdienst-rundlauf | `615e4e6faf8618eda10bb962304a5ce14b40021d` | Zweiter Elternstand mit 66 eigenen Commits |

### Änderungen gegenüber dem ersten Elternstand

- Die Desktop-Oberfläche ergänzt die CLI. Der synthetische Dateiimport, die Auftragsbestätigung, Inventarvorschau, Prüfhinweise und optionale NIS2-Orientierung verwenden die neuere Analysekette. Der Sicherungsdienst bleibt ein separater Speichertest.
- Der frühere CLI-Aufruf mit festem Berichtsziel und automatischer Modellinitialisierung entfällt. `src/main.py` verwendet den geprüften Offline-Einstieg. Die Module unter `src/parsing`, `src/reporting` und `src/engines` ersetzen den früheren internen Parser und `core.report`. Bestehende eigene Python-Aufrufer dieser internen Funktionen sind nicht kompatibel. Keine automatische Migration. Im neuen Stand ist der frühere versionierte Pfad `scans/scan.txt` entfallen. Einen frischen Testordner verwenden und bestehende Arbeitsverzeichnisse unangetastet lassen.
- Der Netzkontext ordnet private IPv4-Bereiche ein. Rückschlüsse auf Heimnetz, weitere Geräte oder externe Erreichbarkeit sind aus der Adresse allein nicht zulässig. Die bisherigen defensiven Diensteempfehlungen bleiben erhalten. Der alte Simulationsabschnitt und seine Schrittfolgen werden nicht übernommen.
- Die historischen Abbildungen behalten die Ordnerstruktur von Main. Der [Projektplan](project_plan.md) dient der Einordnung früherer Ziele. Die [Roadmap](ENTWICKLUNGSROADMAP.md) bestimmt die aktuellen Kriterien.

### Prüfung der Zusammenführung

161/161 synthetische Tests unter Cloud-Linux bestanden. Keine übersprungenen Tests oder blockierten Zugriffsversuche. `tests/test_startup.py` prüft beide Einstiege aus fremdem Arbeitsverzeichnis einschließlich der Versionsanzeige. Die GUI lief mit Qt offscreen, ersetzter Anzeige und Ereignisschleife im Starttest sowie simuliertem Worker-Start in den Importtests. Windows-Laufwerksprüfung und nicht überschreibende Dateioperationen wurden gezielt simuliert.

`tests/test_offline.py` prüft beim CLI-Import die tatsächliche Markdown-Ausgabe mit drei Hostblöcken, Netzkontext und dienstbezogenen Schutzmaßnahmen. Der zusätzliche Test ersetzt die PDF-Erstellung durch eine Attrappe. Die übrige Suite umfasst eigene synthetische PDF-Tests. Keine neuen age-Prozess-, Windows-, Drucker- oder Datenträgernachweise. Die [Laborcheckliste](LABOR_CHECKLISTE.md) bleibt offen. Vor einer Weitergabe insbesondere Paketinhalt, Rechte und historische Beispieldateien gesondert prüfen.

### Änderungen seit dem ursprünglichen Prüfstand

Früherer Teilvergleich bis d3907a8 mit dem Vorfahren `57d7b0dc7f676c788876d4a49dbe28d9cca8c2bb` über `git diff --stat 57d7b0d d3907a8`. Die [LearningJourney](../LEARNINGJOURNEY.md) ordnet Fehler und Regressionstests zu.

- Dateiimporte funktionieren ohne automatische Modellinitialisierung. Startdiagnose und Importgrenzen helfen bei fehlenden Paketen, ungültiger Konfiguration oder fehlerhaften Eingaben.
- Der vollständige Prüfumfang ist voreingestellt. Ein eindeutig ausgewähltes Prüfgerät lässt sich nach Bestätigung ausschließen. Die Oberfläche trennt Beobachtungen von Hypothesen. Indexregel 1.1 weist Abdeckung und Mehrdeutigkeit aus. NIS2-Anteile beschreiben Zuordnungen, keinen Erfüllungsgrad.
- Das Inventar bietet A4-Vorschau, PDF und Druckdialog. Für GUI-Berichte nach Dateiimport werden Kunde, Auftrag, Quelle und Ziel geprüft. Jeder neue Versuch erfordert eine erneute Bestätigung. Getrennte Laufordner schützen ältere Ausgaben. Der synchrone Export kann die Oberfläche blockieren.
- Die Kundenablage erkennt beschädigte Daten und Schreibkonflikte. Manuelle Zuordnung beweist keine Berechtigung. Gleichzeitiger Dateiaustausch bleibt ein Risiko.

## Geplanter Windows-Test

In einem leeren, zugriffsbeschränkten lokalen Ordner mit Python 3.13 aus dem Projektstamm starten. Nur eine geprüfte synthetische `config/settings.json` nach [README](../README.md) mit separaten Testpfaden und `enable_ai: false` verwenden. Die folgenden PowerShell-Befehle beschreiben den Entwicklungsstand. Die Installation kann Netzzugang erfordern.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\gui_main.py
.\.venv\Scripts\python.exe src\main.py
```

GUI und CLI getrennt mit derselben synthetischen Textdatei testen, ausschließlich Dateiimport wählen. Nmap und Ollama werden dafür nicht benötigt. Für die Tests in einer eigenen Sitzung die Umgebungsvariablen und den unittest-Aufruf der README verwenden.

**Vorliegender Nachweis:** 125/125 synthetische Tests für den geprüften Änderungsstand unabhängig bestätigt. Cloud-Linux, Qt offscreen, simulierte Worker-Startsequenz in GUI-Tests und begrenzte Attrappen für Windows-Laufwerke und Dateioperationen. Die Zugriffskontrolle meldete keine blockierten Zugriffe. Dieser frühere Lauf umfasst die beiden nachfolgenden Abnahmetests noch nicht. Weder native Windows-Ausgabe noch Linux-Exportfreigabe, Druckertreiber oder physischer Ausdruck sind damit geprüft.

### Ergänzende Teilprüfung G1, D04 und D11 auf Basis a7e9a60

- **CLI bestanden.** `tests/test_customer_runs.py` ruft `main()` unter Cloud-Linux mit Python 3.12.16 auf. Konfiguration, Kundenspeicher und Tastatureingaben sind synthetisch. Die Windows-Veröffentlichung wird durch Umbenennen mit Kollisionsprüfung nachgebildet. Import, Analyse und Berichtserstellung laufen tatsächlich. Zwei Kunden und Projekte wechseln sich bei gleicher IP und gleichem Quelldateipfad ab. Unterschiedliche Inhalte und Aufträge ergeben je einen normalen, einen NIS2- und einen kombinierten Export pro Kunde. Sechs getrennte Laufordner, unveränderte frühere Dateien, Projektbestätigung, Inventar und Indexwerte 95 bzw. 90 wurden geprüft.
- **PDF-Stichprobe.** Ein separater Prüflauf mit vorhandenem PyMuPDF fand in allen acht PDFs die erwartete Kunden-ID, Auftragsreferenz und Quellmarkierung ohne entsprechende Fremdmarker. Alle vier Sicherheits-PDFs enthielten den erwarteten Index. Visuell geprüft wurden nur die ersten Seiten beider Berichtsarten des kombinierten Laufs für REF-A. Die Projektangabe wurde im Bestätigungsablauf geprüft. Die PDF-Prüfung ist kein automatischer Bestandteil des Tests.
- **Erster Cloud-Versuch.** Ohne PySide6 und requests bestanden 13 Tests. Der fehlende Qt-Import verursachte 15 Fehler (13 Module und zwei Einzeltests). Der GUI-Test konnte in dieser Umgebung nicht starten.
- **Unabhängige Wiederholung bestanden.** Alle 127 synthetischen Tests am unveränderten Prüfstand bestanden in 73,905 Sekunden ohne blockierte Zugriffe. Die isolierte uv-Umgebung verwendete Python 3.13.5, requests 2.34.2, reportlab 5.2.0, matplotlib 3.11.2 und PySide6 6.12.1. In `tests/test_inventory_gui.py` prüfte `test_same_address_alternating_gui` sechs aufeinanderfolgende Exporte mit Kundenwechsel über Qt-Schaltflächen im Offscreen-Betrieb. Dialogantworten und Worker-Start waren simuliert, Windows-Dateioperationen eng begrenzt nachgebildet. Native Windows-Abnahme, parallele Kundenläufe über beide Einstiege und vollständige Sichtprüfung bleiben offen.

### D04 und D07 · Isolierter Registerversuch auf Basis 288b106

Alle 137 synthetischen Cloud-Tests bestanden ohne übersprungene Tests oder blockierte Zugriffsversuche. Bei der unabhängigen Wiederholung bestanden alle zehn Registertests (10/10). Die bisherigen Qt- und Windows-Simulationsgrenzen gelten weiter. Zehn neue Tests prüfen den [Registervertrag](SICHERUNGSKONZEPT.md) im Speicher, darunter Kunden- und Auftragswechsel, fehlende oder doppelte Objekte, geänderte Bytes trotz aktualisierter Prüfsumme, ungültige Versionen und einen abgebrochenen Lesevorgang. Das sind Vorsorgeprüfungen. Es wurde kein Produktfehler reproduziert.

Die Anwendung verwendet das Register nicht. Weder Vollständigkeit gegenüber einem realen Bestand noch eine verschlüsselte Sicherung oder Wiederherstellung sind damit nachgewiesen. D04 bleibt teilweise erfüllt, D07 und G1 bleiben offen.

### D07 · Formatversuch auf Basis 72f840a

142/142 synthetische Tests bestanden ohne übersprungene Tests oder blockierte Zugriffe. Die bisherigen Qt- und Windows-Simulationsgrenzen gelten weiter. Fünf zusätzliche Archivtests prüfen USTAR-Lesbarkeit, Manifest und Zuordnung, fehlende, doppelte oder zusätzliche Einträge, Reihenfolge, Inhaltsänderungen, Abschluss und Größenlimits.

Separat lief der [Linux-Test mit age v1.4.0](SICHERUNGSKONZEPT.md) über den eigenständigen Prozesseinstieg. Eine synthetische Importkopie mit 81.000 Bytes und zwei weitere Objekte kamen vollständig im neuen Speicherziel an. Falsche Phrase, geändertes letztes Byte und abgeschnittener Datenstrom scheiterten bei age. Ein gültig verschlüsseltes abweichendes Manifest scheiterte beim Archivvergleich. Übergröße und abweichender Arbeitsfaktor wurden vor der Entschlüsselung abgelehnt.

Kein produktiver Aufrufer und keine Wiederherstellung auf Datenträger. D07, G1 und G2 bleiben offen.

### D04 und D07 · Registeranbindung im Teststand auf Basis 4719ee2

Acht neue [Adaptertests](../tests/test_register_adapter.py) bestanden einzeln und im vollständigen Lauf mit 150/150 synthetischen Tests unter Cloud-Linux. Keine übersprungenen Tests oder blockierten Zugriffsversuche. Die bestehenden GUI-Tests liefen mit Qt offscreen, simuliertem Worker-Start und eng begrenzten Windows-Dateiattrappen.

Geprüft wurden zwei gleichnamige Kunden mit identischen Projektbezeichnungen und Auftragsreferenzen, zwei Aufträge eines Kunden, vertauschte und fehlende Zuordnungen, doppelte Einträge, veränderte Importbytes sowie ein Lesefehler nach dem letzten Lauf. Der Einstieg war der explizite Adapteraufruf mit fiktiven Daten und anschließendem Archivvergleich im Speicher. Diese Negativtests dienen der Vorsorge. Ein Anwendungsfehler wurde nicht reproduziert.

Kein neuer age-Prozesslauf, keine praktische Labor- oder Windows-Abnahme und keine Rücksicherung auf Datenträger. Die normale Anwendung ruft den Adapter nicht auf. D04 bleibt teilweise erfüllt, D07, G1 und G2 bleiben offen.

### D04 und D07 · Sicherungsdienst auf Basis eb92805

Alle 155 synthetischen Cloud-Tests bestanden ohne übersprungene Tests oder blockierte Zugriffe. Qt lief offscreen mit simulierter Worker-Startsequenz und eng begrenzten Windows-Dateiattrappen. Die fünf neuen [Servicetests](../tests/test_backup_service.py) bestanden zusätzlich aus einem leeren temporären Arbeitsverzeichnis mit isoliertem Python, alleiniger Projektquelle `src` und gesperrten Importen aus `tests` und `prototypes`. Die 23 bisherigen Register-, Adapter- und Archivtests bestanden auch separat.

Geprüft wurden der vollständige Rückvergleich im Speicher, ungültige Metadaten und Zuordnungen sowie simulierte abgeschnittene Archive und unvollständige Rückgaben. Die Negativfälle sind Vorsorgeprüfungen. Keine neue age-Prüfung, native Windows-Abnahme, Laborprüfung oder Wiederherstellung auf Datenträger. D04 bleibt teilweise erfüllt, D07, G1 und G2 bleiben offen.

### D07 · Verschlüsselter Dienstrundlauf auf Basis 8967f1a

160/160 synthetische Cloud-Tests bestanden ohne übersprungene Tests oder blockierte Zugriffe. Die zehn Diensttests liefen zusätzlich in einem leeren Arbeitsverzeichnis mit ausschließlich `src` als Projektquelle. Adapterattrappen prüften die Reihenfolge der Prüfungen und die Ablehnung von Klartext, unvollständigen und abweichenden Rückgaben. Die bisherigen Qt- und Windows-Simulationsgrenzen gelten weiter.

Separat bestand der [Linux-Prozessversuch](SICHERUNGSKONZEPT.md) mit hashgeprüftem age v1.4.0. Die Dienste verschlüsselten und prüften einen synthetischen Import mit 81.000 Bytes und einen fiktiven NIS2-Bericht. Die Wiederherstellung lieferte beide Kopien vollständig im Speicher. Falsche Phrase, geändertes letztes Byte, abgeschnittener Datenstrom, abweichendes Manifest, anderer Auftrag, Übergröße und abweichender Arbeitsfaktor wurden abgelehnt.

Keine produktiven Aufrufer, keine Sicherungsdatei, keine Rücksicherung auf Windows. Die [Laborcheckliste](LABOR_CHECKLISTE.md) ist noch abzuarbeiten. D07, G1 und G2 bleiben offen.

## Freigabeentscheidung

Maßstab sind die [Roadmap](ENTWICKLUNGSROADMAP.md) und die [Nachweismatrix](SICHERHEIT_UND_DATENSCHUTZ.md). Teilnachweise schließen kein Gate.

| Gate | Stand | Beleg und ausstehende Abnahme |
|---|---|---|
| G0 Korrekturbasis | Teilweise | Regressionen einschließlich Negativfällen bestanden. Testhistorie und geänderte Sollwerte gegen die Basis c08c7f5 prüfen. Für D01–D12 Anwendbarkeit, Verantwortliche und Testumgebung verbindlich festhalten. |
| G1 Pilotentscheidung | Offen | P0 vollständig abnehmen. Zwei synthetische Kunden mit gleichen Adressen und parallelen Läufen über GUI und CLI offline prüfen. Berichte fachlich und visuell vergleichen. Datenverlust und Vermischung ausschließen, D01–D11 belegen, Grundschutz-Check und Wiederherstellung abschließen. |
| G2 Desktop | Offen | 06–10 einschließlich Historie und Einstellungen abschließen. Frische Windows-Installation, Start aus fremdem Ordner, Dialoge, Druck, Exportfehler und Rückweg am Paket prüfen. Protokoll mit Commit, Paketversionen, Einschränkungen und erneuter D-Prüfung vorlegen. |

### Einzelnachweise

Testdateien liegen unter `tests/`. „Offen“ bezeichnet einen fehlenden Abnahmenachweis.

| Punkt | Stand | Vorhandener Beleg oder nächster erforderlicher Nachweis |
|---|---|---|
| D01 | Offen | Betreiber dokumentiert Zwecke, Rollen, Rechtsgrundlagen, Empfänger und erforderliche Folgenabschätzung. |
| D02 | Offen | Minimierung, getrennte Auskunft, Berichtigung und zulässige Löschung über alle Ablagen prüfen. |
| D03 | Offen | Schriftliche Autorisierung mit Umfang, Zeitfenster und Abbruchregeln vor jedem realen Scan erforderlich. Hier keinen Scan durchführen. |
| D04 | Teilweise | `test_assignment.py`, `test_report_protection.py` und `test_customer_storage.py` prüfen Zuordnung, Export und Konflikte. Serielle CLI- und GUI-Tests bestanden. Parallele Kundenläufe bleiben offen. |
| D05 | Teilweise | `test_inventory_gui.py` prüft lokale Ziele mit Attrappen. Rechte mit zweitem Windows-Konto, Verschlüsselung und Schlüsselverwaltung nachweisen. |
| D06 | Offen | Fristen, Sperren, Löschung und Sicherungsrotation mit Testuhr prüfen. |
| D07 | Offen | [Sicherungskonzept](SICHERUNGSKONZEPT.md) ist eine Entscheidungsvorlage. Verfahren freigeben, Verlustgrenze und Wiederanlaufzeit festlegen. Verschlüsselte Komplettsicherung in leeres Ziel zurückspielen, Zuordnung, Vollständigkeit und Rechte prüfen. Falsches Passwort, Manipulation, fehlende Dateien und vollen Datenträger ohne Überschreiben testen. |
| D08 | Teilweise | `test_offline.py` und Cloud-Prüflauf stützen den Offlinebetrieb. Datenflüsse einschließlich Druckdiensten im Zielsystem separat prüfen. |
| D09 | Offen | Minimale Ereignisdaten, Zugriffsrechte, Manipulationserkennung, Testmarker und Vorfallverfahren prüfen. |
| D10 | Offen | `requirements.txt` nennt vier Pakete ohne Versionsbindung. Transitive Pakete, Quellen, Prüfsummen, Risiken und Ablehnung manipulierter Pakete nachweisen. |
| D11 | Teilweise | `test_evidence.py`, `test_index.py` und `test_host_scope.py` belegen Regeltests. Fachliche und visuelle Abnahme aller Ausgabewege fehlt. |
| D12 | Teilweise | README und Quelltextsuche nach Laborschaltern ergeben keinen implementierten Labormodus. Abwesenheit am fertigen Paket bestätigen. Keine Umgehung von Schutzpflichten. |

Vor Echtdatenbetrieb sind externe fachkundige Prüfungen zu Datenschutz und Informationssicherheit sowie die dokumentierte Entscheidung des Betreibers erforderlich. Die Orientierung an DSGVO und BSI IT-Grundschutz begründet weder eine Konformitätsaussage noch eine Zertifizierung.

## Spätere Verpackung und Rückweg

1. Nach Freigabe der Versionsfolge den endgültigen Commit festhalten. Aus sauberer Arbeitskopie nur geprüfte Programmdateien, Ressourcen, neutrale Konfigurationsvorlage und Dokumentation anhand einer Positivliste übernehmen. Auch versionierte Inhalte prüfen. Keine lokalen Einstellungen, Kundenbestände, Scans, Berichte, Schlüssel, Protokolle, Git-Metadaten oder virtuelle Umgebung einpacken.
2. Paket mit festgelegten Abhängigkeiten reproduzieren, Inhaltsliste und SHA-256 protokollieren. Installation und Wiederherstellung auf sauberem Windows-System mit synthetischen Daten prüfen. Bei Änderungen die betroffenen Nachweise erneuern.
3. Bei Fehlern Test beenden und Kandidaten isolieren. Vorherigen geprüften Teststand aus separat aufbewahrtem Paket oder dokumentiertem Commit in eigener Umgebung starten. Nur verifizierte synthetische Sicherung in getrenntes Ziel übernehmen. Fehlt ein geprüfter Rückweg, bleibt der Betrieb gestoppt.
