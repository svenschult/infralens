# InfraLens

**v1.0.0 · Portfolio-Version · Nicht für den Produktivbetrieb freigegeben.** Nur fiktive Daten für lokale Tests verwenden. Keine echten Kundendaten importieren und keine realen Scans starten.

<img src="assets/logo/infralens_logo.png" alt="InfraLens" width="260">

InfraLens wertet Nmap-Textdateien lokal unter Windows aus. IT-Verantwortliche in kleinen und mittleren Unternehmen können damit Geräte und Dienste erfassen, Prüfhinweise priorisieren und Berichte für die technische und kaufmännische Leitung erstellen.

Die Desktop-Oberfläche eignet sich zur interaktiven Auswertung. Berichte lassen sich über die CLI und nach einem Dateiimport mit Auftraggeber auch über die Oberfläche erstellen. Vor einem Einsatz mit Kundendaten sind insbesondere die Trennung von Aufträgen und die fachliche Bewertung zu prüfen. Die [Entwicklungsroadmap](docs/ENTWICKLUNGSROADMAP.md) beschreibt die offenen Aufgaben und Freigabekriterien.

Das [Sicherheits- und Datenschutzkonzept](docs/SICHERHEIT_UND_DATENSCHUTZ.md) beschreibt die geplanten Schutzmaßnahmen und die vor einem Einsatz erforderlichen Nachweise. Der Labormodus ist noch nicht implementiert.

Der [Sicherungsdienst](docs/SICHERUNGSKONZEPT.md) wurde mit fiktiven Daten im Speicher erprobt. GUI und CLI bieten keine vollständige Sicherung oder Wiederherstellung auf Datenträger. Der Dienst ersetzt keine Datensicherung.

## Umfang und Teststand

v1.0.0 übernimmt die Funktionen von v1.0.0-dev.1. Der Windows-Praxistest vom 30.12.2026 betraf ausschließlich diese frühere Entwicklungsfassung. Bestätigt wurden der sichtbare GUI-Start, der Import einer fiktiven Datei mit drei Hosts und die Inventar-PDF-Vorschau nach Zuordnung zu einem fiktiven Kunden. **v1.0.0 wurde nicht nativ unter Windows getestet.** Eine vollständige GUI-Abnahme, physischer Druck und die Wiederherstellung auf Datenträger stehen aus.

## Funktionen im Überblick

Die Desktop-Oberfläche ergänzt die CLI. Der Import erfasst mehrere Hostblöcke. Berichte enthalten defensive Empfehlungen mit Hostbezug und trennen Beobachtungen von Hypothesen. Der frühere Abschnitt zur Angriffspfadsimulation entfällt. Die CLI liest ihre Pfade aus der Projektkonfiguration und startet keine automatische Modellinstallation. Neue Berichte liegen in getrennten Laufordnern. Ältere Ausgaben werden nicht migriert.

Für den Test einen frischen Ordner und eine eigene virtuelle Umgebung verwenden. Keine bestehenden Konfigurationen oder Datenverzeichnisse übernehmen. Die [Release-Vorbereitung](docs/RELEASE_VORBEREITUNG.md) beschreibt offene Prüfungen und den Rückweg. „Version 5.0“ im Changelog bezeichnet einen historischen Meilenstein der früheren Zählung.

### Aufbau

| Pfad | Aufgabe |
|---|---|
| `src/gui_main.py`, `src/main.py` | Desktop- und Kommandozeileneinstieg |
| `src/parsing/`, `src/engines/` | Import, Analyse und Steuerung der Ausgabe |
| `src/infrastructure/`, `src/security/` | Netzkontext und defensive Prüfhinweise |
| `src/reporting/`, `src/compliance/` | Markdown, PDF und optionale NIS2-Orientierung |
| `src/infralens_backup/` | Isolierter Testdienst ohne automatischen Aufruf |

Die früheren Abbildungen zu [Modularchitektur](docs/screenshots/current/architecture.png) und [Systemerkennung](docs/screenshots/current/target_detection.png) zeigen historische Projektstände.

## Einrichtung unter Windows

Vorausgesetzt werden Python 3.13 und die Pakete PySide6, requests, matplotlib und reportlab aus [requirements.txt](requirements.txt). Die PowerShell-Beispiele gehen vom Projektstamm aus. Aus einem anderen Arbeitsverzeichnis die vollständigen Pfade zum Python-Interpreter und zum Einstiegsskript verwenden.

### Konfiguration beim Start

GUI und CLI lesen ausschließlich `config/settings.json` im Projekt. Die CLI bezieht relative Angaben für `scan_directory` und `report_directory` auf den Projektstamm. Relative Angaben für `scan_file` und `history_directory` gelten innerhalb des jeweiligen Basisordners. Absolute Pfade bleiben maßgeblich. Wer bisher aus einem anderen Ordner gestartet hat, sollte die Zuordnung vor der ersten Verarbeitung prüfen. Dateien werden weder gesucht noch verschoben.

Alle vier Pfade müssen als nicht leere Zeichenketten vorliegen. Für die optionalen Schalter `enable_ai` und `enable_nis2` sind nur `true` und `false` zulässig. Fehlt die Konfiguration oder schlägt die Prüfung fehl, zeigt die GUI einen Fehlerdialog, die CLI schreibt einen Hinweis auf die Standardfehlerausgabe. Beide beenden den Start mit Code 2. Die Datei manuell prüfen, gegebenenfalls aus einer vertrauenswürdigen Kopie wiederherstellen und erneut starten. Die Startprüfung prüft keine Zugriffsrechte der späteren Datenziele.

### Python-Umgebung

Für eine neue Umgebung zuerst prüfen, ob `python --version` Python 3.13 anzeigt. Anschließend einmalig ausführen.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Ist die Umgebung bereits eingerichtet, direkt mit dem gewünschten Einstieg fortfahren. Das Herunterladen der Pakete kann eine Internetverbindung erfordern. Für den Dateiimport, die regelbasierte Analyse und den Export mit deaktivierten Modellerklärungen sind weder Netzwerkzugang noch Nmap oder Ollama erforderlich.

### Startdiagnose

Die Oberfläche benötigt beim Start PySide6 und ReportLab, die CLI ReportLab und Matplotlib. Fehlt eines dieser Pakete oder scheitert ein früher Import mit einem Import- oder Betriebssystemfehler, endet das jeweilige Skript mit Code 3. Die Meldung erscheint in der Standardfehlerausgabe. Falls kein Fenster erscheint, das Skript aus PowerShell starten und die verwendete Python-Umgebung mit `requirements.txt` abgleichen.

Die CLI meldet fehlende optionale Komponenten. Ohne `requests` entfallen Modellerklärungen. Die Suche nach Nmap und Ollama prüft lokale Programmpfade, keine Dienstbereitschaft. Die Diagnose startet keine Werkzeuge und installiert nichts.

## Datei in der Desktop-Oberfläche auswerten

```powershell
.\.venv\Scripts\python.exe src\gui_main.py
```

1. Optional unter **Kunden** einen Auftraggeber anlegen oder auswählen. Dort lassen sich auch Stammdaten und Notizen bearbeiten.
2. Unter **Netzwerkscan** auf **Scan importieren** klicken und eine Nmap-Textdatei mit der Endung `.txt` oder `.nmap` auswählen. Die Analyse startet nach dem Import.
3. Im **Dashboard** den Security Index und die vorgeschlagenen Maßnahmen prüfen. Unter **Asset Inventory** Geräte suchen und Details zu Diensten und Risikohinweisen einsehen.

Das Ziel für einen neuen Scan bleibt beim Start leer. Nur für einen aktiven Scan wird Nmap benötigt. Netzwerke ausschließlich mit ausdrücklicher Genehmigung prüfen.

### Prüfhinweise lesen

Unter **Security** erscheint nach dem Dateiimport je ausgewertetem offenen Dienst eine Zeile. Die Tabelle zeigt Hostblock, Port, Dienst, Risikohypothese und Priorität. Eine Zeile auswählen, um Banner, Versionshinweis, Nachweisgrenze und Empfehlung aus der Analyse zu lesen. Dateiname und Prüfumfang stehen über der Tabelle. Die Hinweise beziehen sich auf den Stand beim Import. Spätere Änderungen der Quelldatei werden in dieser Ansicht nicht überwacht.

Die Ansicht ist schreibgeschützt und führt keine Prüfungen aus. Fehlende Hinweise belegen keine sichere Umgebung. Ein Wechsel von Kunde oder Projekt sowie die Auswahl einer neuen Datei leeren die bisherige Analyse, auch wenn der neue Import anschließend fehlschlägt.

### NIS2-Zuordnungen ansehen

Wenn `enable_nis2` ausdrücklich auf `true` steht, zeigt **Compliance** nach dem Dateiimport die vorhandenen Zuordnungen. Eine Kategorie auswählen, um die Hinweise im Klartext zu lesen. Ein Hinweis kann mehreren Kategorien zugeordnet sein. Ein Anteil von 100 % bedeutet nur, dass alle Zuordnungen auf diese Kategorie entfallen. Die Ansicht liefert keinen Erfüllungsgrad und ersetzt weder Rechtsberatung noch eine vollständige Compliance-Prüfung.

Historie und Einstellungen sind Platzhalter.

### Berichte aus einem Dateiimport speichern (Windows)

1. Vor dem Import den Auftraggeber auswählen. Nach der Analyse unter **Berichte** auf **Berichte lokal exportieren** klicken. Die Ausgabe umfasst die gesamte Analyse unabhängig vom Inventarfilter.
2. Sicherheitsbericht (Markdown und PDF) wählen. Bei ausdrücklich aktiviertem `enable_nis2` und vorliegender Zuordnung lässt sich die NIS2-Orientierung als PDF einzeln oder zusätzlich auswählen. Sie belegt keine Konformität.
3. Auftragsreferenz angeben und einen vorhandenen lokalen Ordner wählen. Firma, Kunden-ID, Projekt, Auftrag, Quelle, Prüfumfang und Ziel kontrollieren. Erst **Ja** startet den Export ohne Modellerklärungen in einen neuen Laufordner.

Vor der Ausgabe prüft InfraLens die Kundenzuordnung, die Analyse, den Quellinhalt und das Ziel erneut. Bei Änderungen die Zuordnung prüfen und die Datei erneut importieren. Die Prüfung belegt weder Herkunft noch Berechtigung und verhindert keinen gleichzeitigen Austausch beim Lesen oder Schreiben. Nur geschützte, nicht synchronisierte Ordner verwenden. Ohne Kunden oder nach aktivem Scan steht dieser GUI-Export nicht zur Verfügung.

Die Seite **Berichte** zeigt an, ob die Auswahl abgebrochen wurde, der Export fehlgeschlagen ist oder die Berichte gespeichert wurden. Bei einem Fehler zuerst den Zielordner prüfen. Für einen neuen Versuch **Berichte lokal exportieren …** erneut anklicken, Berichtsart, Auftrag und Ziel neu wählen und bestätigen. Es gibt keine automatische Wiederholung. Während der Erstellung kann die Oberfläche vorübergehend nicht reagieren. Ein Abbruch ist nur vor der Erstellung möglich.

### Inventarliste ansehen

1. Unter **Asset Inventory** bei Bedarf die Suche eingrenzen und **Inventarliste – Vorschau** öffnen.
2. Alle Hostblöcke oder bei aktiver Suche nur die Filtertreffer wählen. Eine markierte Tabellenzeile bestimmt den Umfang nicht. Optional Port und Dienst aufnehmen.
3. Quelle und Auswahl prüfen. Bei aktivem Auftraggeber Firma, Projekt und Kunden-ID kontrollieren, die Auftragsreferenz eingeben und die Zuordnung bestätigen. Ohne Kunden die Ausgabe **Ohne Auftraggeber** ausdrücklich bestätigen. Anschließend **Vorschau öffnen** wählen.

Die lokale A4-Vorschau enthält Gerät, IP beziehungsweise Hostblock, Betriebssystemhinweis und vermutete Rolle. Versionsbanner, Notizen und die Sicherheitsbewertung bleiben außen vor. Bei leerer Auswahl entsteht keine PDF. Ein Wechsel von Kunde, Projekt oder Analyse schließt die Vorschau.

Die Vorschau nutzt die vorliegende Auswertung im Arbeitsspeicher. Die Anwendung prüft die Kundenzuordnung vor dem Öffnen, überwacht danach keine externen Änderungen und belegt weder Herkunft noch Berechtigung. Vor einer Ausgabe prüft InfraLens die Auswahl und die Zuordnung erneut. Bei einer Abweichung schließt sich die Vorschau. Die Auftragsreferenz gilt für diese Vorschau und wird nicht mit einem externen Auftragsregister abgeglichen.

- **PDF speichern …** speichert die angezeigte PDF unverändert. Einen neuen Dateinamen mit der Endung `.pdf` auf einem lokalen Windows-Laufwerk wählen. Vorhandene Dateien bleiben erhalten. InfraLens lehnt Netzwerkpfade, Netzlaufwerke und erkannte symbolische Links oder Junctions im Zielpfad ab. Nur vertrauenswürdige, zugriffsgeschützte Ordner verwenden. Lokale Synchronisationsdienste können Kopien übertragen. Die Pfadprüfung verhindert keinen gleichzeitigen Austausch eines Ordners. Bei einem Systemabbruch können vertrauliche temporäre Dateien im Zielordner zurückbleiben.
- **Drucken …** öffnet den Systemdialog. Erst nach Bestätigung übergibt InfraLens alle oder die gewählten Seiten als gerasterte Vorschauseiten an das Drucksystem. Für eine unveränderte PDF die Speicherfunktion verwenden. Vor der Bestätigung Druckziel und Berechtigung prüfen. Windows, Druckwarteschlangen und ausgewählte Druckdienste können Daten speichern oder übertragen. Nach einem Fehler vor einer Wiederholung die Warteschlange prüfen, da bereits übergebene Seiten noch gedruckt werden können.

## Berichte über die Kommandozeile erstellen

In `config/settings.json` bestimmen `scan_directory` und `scan_file` die Eingabedatei. Vor dem Start prüfen, ob diese Datei zum gewünschten Auftrag gehört. Für den Offlinebetrieb `enable_ai` auf `false` setzen.

```powershell
.\.venv\Scripts\python.exe src\main.py
```

1. Auftraggeber auswählen oder mit **3** ohne Auftraggeber fortfahren.
2. In der Scan-Auswahl **1** für die vorhandene Datei wählen.
3. In der Berichtsauswahl **1** für Markdown und Sicherheits-PDF wählen. Bei aktiviertem `enable_nis2` erzeugt **2** nur das NIS2-PDF und **3** alle drei Dateien.

4. Bei ausgewähltem Kunden eine Auftragsreferenz ohne personenbezogene Angaben eingeben (1 bis 32 Zeichen, A–Z, a–z, Ziffern und Bindestriche, kein Bindestrich am Anfang). Firma, Projekt, Kunden-ID, Referenz und Quelldatei prüfen und die Zuordnung mit `ja` bestätigen.

Die CLI bricht bei ungültiger Auswahl, fehlender oder doppelter Kunden-ID sowie bei einer erkannten Änderung von Firma oder Projekt vor dem Export ab. Markdown und beide PDF-Arten nennen Kunden-ID, Auftragsreferenz und Laufkennung. Nur die ausdrückliche Wahl **3** führt in der CLI zu „Ohne Auftraggeber“. Auch diese Berichte können sensible Daten enthalten. Die Zuordnung der Datei zum Auftrag liegt in der Verantwortung der ausführenden Person.

Für manuelle Importe in GUI und CLI gelten zunächst folgende Grenzen. Die Datei muss UTF-8 enthalten (optional mit BOM), ohne NUL-Zeichen und mit LF oder CRLF als Zeilenende. Zulässig sind höchstens 4 MiB, 20.000 Zeilen und 8.192 Bytes je Zeile einschließlich Zeilenende. Bei einem Fehler die Quelldatei prüfen. InfraLens schneidet sie nicht automatisch ab.

In erkannten Porttabellen akzeptiert InfraLens dezimale Ports von 1 bis 65535 ohne führende Nullen. Ungültige Portnummern brechen den Import mit Zeilennummer ab. Nur vollständige TCP-Zeilen mit Status `open` fließen in die Dienstbewertung ein. Erkannte andere Protokolle, unvollständige Zeilen und unklare Zustände schränken die Bewertung ein. Die Zusammenfassung weist darauf hin. Das Textformat wird nicht vollständig validiert.

Beim manuellen CLI-Import mit ausgewähltem Kunden hält InfraLens den Dateiinhalt ab der ersten Lektüre nach der Auswahl im Arbeitsspeicher. Nach der Bestätigung vergleicht es die Datei byteweise mit dieser Kopie. Bei Abweichung oder Lesefehler endet der Vorgang ohne Export. Die Analyse verwendet ausschließlich die geprüfte Kopie. Spätere Änderungen am selben Pfad bleiben damit ohne Einfluss auf diesen Bericht. Große Dateien benötigen entsprechend mehr Arbeitsspeicher.

Die Berichte behandeln externe Angaben wie Hostnamen und Banner als Text. Im Markdown-Quelltext erscheinen einzelne Sonderzeichen als numerische Zeichenreferenzen. PDF-Tabellen können lange Werte umbrechen. Die Darstellung von Leerraum und ungewöhnlichen Schriftzeichen hängt vom Anzeigeprogramm und der Schriftart ab. Manche Programme erkennen sichtbare Adressen selbstständig als Links.

Im konfigurierten `history_directory` unter `report_directory` erhält jeder CLI-Export einen eigenen Ordner mit dem Namen `run_<Zeitstempel>_<Kunden-ID oder ohne>_<Laufkennung>`. Je nach Auswahl enthält er `report.md` und `security_report.pdf`, nur `nis2_report.pdf` oder alle drei Dateien. Ältere Berichte bleiben an ihrem bisherigen Ort.

Unter Windows erstellt InfraLens die Auswahl in einem temporären Unterordner und benennt ihn nach der Prüfung in einem Schritt um. Ein belegter Zielname bricht den Export ab. Das Laufwerk muss das Umbenennen von Verzeichnissen erlauben. Nach einem Stromausfall oder erzwungenen Prozessende können Arbeitsordner mit dem Präfix `.infralens-` zurückbleiben. Sie gelten als unvollständig und dürfen nicht weitergegeben werden.

Für verschiedene Aufträge getrennte Ausgabeordner verwenden. Die Kundenauswahl allein trennt die Berichte noch nicht zuverlässig.

## Ergebnisse einordnen

- Der Parser wertet TCP-Dienstzeilen im Nmap-Textformat aus. Einzelhostansichten einschließlich der Topologie beschreiben den ersten Host im Prüfumfang. Inventar, Maßnahmen und NIS2-Zuordnungen berücksichtigen alle einbezogenen Hosts.
- Ein Import schließt kein Gerät anhand der lokalen IP-Adresse aus. Ein Ausschluss setzt im Analysekontext eine ausdrücklich bestätigte Identität, einen aktivierten Ausschluss und genau einen passenden Host voraus. Für den nächsten Dateiimport in der GUI „Beim nächsten Dateiimport eigenes Prüfgerät auswählen“ markieren oder die CLI mit `python src/main.py --pruefgeraet` starten. Die IP aus der Datei eingeben und den Ausschluss mit „Ja“ bestätigen. Bei leerer, ungültiger oder mehrfach vorkommender Adresse, Abbruch der Auswahl oder Ablehnung bleiben alle Hostblöcke erhalten. Bleibt nach der Bestätigung kein Host übrig, entfällt die Auswertung.
- Die Auswahl gilt nur für diesen Import. Bestätigung und Analyse beziehen sich auf dieselbe im Speicher gelesene Fassung. Eine eindeutige IP im Import beweist weder die Geräteidentität noch die Herkunft der Datei. Weitere Adressen desselben Geräts bleiben enthalten.
- Mehrfach vorkommende IP-Adressen bleiben getrennte Blöcke. Die Blocknummer gilt nur innerhalb dieser Auswertung. Sie belegt weder die Anzahl physischer Geräte noch deren Identität über mehrere Läufe hinweg.
- **Beobachtung:** Die Datei meldet einen Portstatus, eine Dienstbezeichnung, einen Bannertext oder einen Betriebssystemhinweis. Diese Angaben können unvollständig oder widersprüchlich sein.
- **Hypothese:** Regeln leiten pro Hostblock mögliche Rollen, Risikostufen und defensive Sollmaßnahmen ab. Bei ausgewählten Widersprüchen zwischen Dienst und Banner erscheint ein Prüfhinweis. Die tatsächliche Version und Konfiguration sind gesondert zu verifizieren.
- **Bestätigter Befund:** Dafür sind unabhängige Nachweise erforderlich. Der Import bestätigt keine Schwachstellen. Ein leerer Bestand bestätigter Befunde ist kein Sicherheitsnachweis.
- Fehlt für alle offenen Dienste eine passende Regel oder liegt nur ein Betriebssystemhinweis vor, erscheint der Index als **Nicht bewertbar**. Bei gemischten Daten zeigt die Zusammenfassung, wie viele Hostblöcke in die Bewertung einfließen. Das unterscheidet sich von einem berechneten Wert von 0 Punkten. Auch ein hoher Wert belegt keine vollständige Prüfung.
- Die NIS2-Zuordnung dient der Orientierung. Sie liefert weder eine Zertifizierung noch eine rechtsverbindliche Compliance-Bewertung.

### Security Index – Regelversion 1.1

Der Index beschreibt die Anwendung der Regeln auf die vorliegenden Hostblöcke. Er erlaubt keine Aussage zur Gesamtsicherheit. Die Zusammenfassung nennt die Regelversion und weist aus, wie viele Blöcke einzeln bewertbar sind und wie viele unbewertet bleiben.

Für jeden bewertbaren Hostblock zählt die höchste Dienststufe. Eine höhere Hostregel, etwa ein zusätzlicher Betriebssystemhinweis bei einem bewertbaren Dienst, bleibt wirksam. Von 100 Punkten werden je Block einmalig 20 Punkte für Critical, 10 für High oder 5 für Medium abgezogen. Low ergibt keinen Abzug. Die Untergrenze ist 0. Mehrere Dienste desselben Blocks führen zu keinem weiteren Abzug.

Ein Beispiel mit HTTP und SSH auf zwei unterschiedlichen Adressen sowie einem dritten Block ohne Dienstangaben ergibt 90/100 bei zwei von drei bewertbaren Blöcken. Frühere Auswertungen konnten hier 95/100 anzeigen, weil SSH auf Hostebene zu niedrig eingestuft wurde.

Fehlt eine eindeutige Adresse oder kommt dieselbe IP mehrfach vor, bleibt der Gesamtindex **Nicht bewertbar**. Die Einzelhinweise bleiben sichtbar. Ältere Berichte ohne Regelversion bleiben unverändert. Für Vergleiche nur dieselbe Regelversion bei vergleichbarem Prüfumfang und vergleichbarer Abdeckung verwenden.

## Lokale Daten und optionale Erklärungen

Kundendaten und Notizen liegen lokal in `data/customers.json`. Zugriff auf diese Datei, Eingabedateien und Berichte beschränken. Für die Entwicklung ausschließlich synthetische Daten verwenden und vertrauliche Dateien aus der Versionsverwaltung heraushalten.

Eine fehlende Kundendatei wird erst beim ersten Speichern angelegt. Bei beschädigtem JSON, mehrfachen Kunden-IDs oder ungültigen Datensätzen die Datei sichern und fachkundig prüfen lassen. InfraLens führt keine automatische Reparatur durch.

Meldet InfraLens „Änderung gespeichert“ mit einer verbliebenen Sperre, ist der neue Stand bereits gespeichert. Die Eingabe nicht wiederholen. Bestand und Sperre prüfen. Ungültige Zusatzfelder oder nicht als UTF-8 speicherbare Werte stoppen den Schreibvorgang vor dem Anlegen der Zwischenkopie.

Die Kundendatei und ihr unmittelbarer Datenordner dürfen keine symbolischen Links oder Junctions sein. Übergeordnete Verzeichnisse müssen vertrauenswürdig sein. Die Pfadprüfung schützt nicht vor einem Austausch während des Zugriffs oder vor Hardlinks.

Bei einem Schreibkonflikt die Kundenliste neu laden, Änderungen vergleichen und erneut eingeben. Nach einem harten Abbruch können `data/customers.json.lock` und temporäre Kopien zurückbleiben. Alle Instanzen schließen und den Bestand prüfen, bevor eine verwaiste Sperre entfernt wird. Temporäre Kopien wie Kundendaten schützen. Die Sperre koordiniert nur mitwirkende InfraLens-Instanzen auf einem lokalen Dateisystem. Externe Bearbeitung während des Speicherns vermeiden.

Git ignoriert den lokalen Kundenbestand samt Arbeitsdateien und die Projektordner `scans/` und `reports/`. Bereits versionierte Dateien und abweichende Ablageorte separat prüfen. Die Ignore-Regeln ersetzen weder Zugriffsschutz noch Sicherungen.

Nur der boolesche JSON-Wert `true` für `enable_ai` aktiviert ergänzende Erklärungen im Markdown-Bericht. Bestehende Einstellungen bleiben wirksam. Dafür müssen Ollama und das Modell `llama3` separat bereitgestellt werden. InfraLens startet keinen Dienst und lädt kein Modell herunter. Bei aktivierter Funktion gehen Dienst, Port, Version und Risikostufe an das lokale Modell. Diese optionalen Freitexte sind ungeprüfte Entwürfe und können fehlerhafte Aussagen enthalten. Vor einer Weitergabe fachlich prüfen.

## Regressionstests

Für die Tests in einer PowerShell-Sitzung das Quellverzeichnis in den Python-Suchpfad aufnehmen und Qt ohne sichtbares Fenster starten.

```powershell
$env:PYTHONPATH = "src"
$env:QT_QPA_PLATFORM = "offscreen"
$env:MPLBACKEND = "Agg"
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -t . -v
```

Die Tests verwenden synthetische Daten und prüfen unter anderem Mehrhostdateien, den Offlinebetrieb, die Anzeige im Dashboard und den Berichtsexport. Der separate Modellbenchmark gehört nicht zu diesem Testlauf.

Änderungen am Projekt sind im [Changelog](CHANGELOG.md) dokumentiert.

## Rechte

Dieses Projekt ist ausschließlich für Lern-, Analyse- und Demonstrationszwecke in eigenen oder ausdrücklich autorisierten Testumgebungen bestimmt.

Copyright © 2026 Sven Schult. Alle Rechte vorbehalten.

Eine Nutzung, Vervielfältigung, Veränderung, Weitergabe oder kommerzielle Verwertung bedarf der vorherigen ausdrücklichen Genehmigung des Rechteinhabers, soweit gesetzlich nicht anders gestattet.

## Autor

[Sven Schult](https://github.com/svenschult)
