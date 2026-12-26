# InfraLens

<img src="assets/logo/infralens_logo.png" alt="InfraLens" width="260">

InfraLens wertet Nmap-Textdateien lokal unter Windows aus. IT-Verantwortliche in kleinen und mittleren Unternehmen können damit Geräte und Dienste erfassen, Prüfhinweise priorisieren und Berichte für die technische und kaufmännische Leitung erstellen.

**Entwicklungsstand (v1.0.0-dev):** Die Desktop-Oberfläche eignet sich zur interaktiven Auswertung. Berichte werden derzeit über die Kommandozeile erstellt. Vor einem Einsatz mit Kundendaten sind insbesondere die Trennung von Aufträgen und die fachliche Bewertung zu prüfen. Die [Entwicklungsroadmap](docs/ENTWICKLUNGSROADMAP.md) beschreibt die offenen Aufgaben und Freigabekriterien.

Das [Sicherheits- und Datenschutzkonzept](docs/SICHERHEIT_UND_DATENSCHUTZ.md) beschreibt die geplanten Schutzmaßnahmen und die vor einem Einsatz erforderlichen Nachweise. Der Labormodus ist noch nicht implementiert.

## Einrichtung unter Windows

Vorausgesetzt werden Python 3.13 und die Pakete PySide6, requests, matplotlib und reportlab aus [requirements.txt](requirements.txt). Alle Befehle in PowerShell im Projektstamm ausführen. Dort sucht InfraLens nach der Konfiguration.

Für eine neue Umgebung zuerst prüfen, ob `python --version` Python 3.13 anzeigt. Anschließend einmalig ausführen.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Ist die Umgebung bereits eingerichtet, direkt mit dem gewünschten Einstieg fortfahren. Das Herunterladen der Pakete kann eine Internetverbindung erfordern. Für den Dateiimport, die regelbasierte Analyse und den Export mit deaktivierten Modellerklärungen sind weder Netzwerkzugang noch Nmap oder Ollama erforderlich.

## Datei in der Desktop-Oberfläche auswerten

```powershell
.\.venv\Scripts\python.exe src\gui_main.py
```

1. Optional unter **Kunden** einen Auftraggeber anlegen oder auswählen. Dort lassen sich auch Stammdaten und Notizen bearbeiten.
2. Unter **Netzwerkscan** auf **Scan importieren** klicken und eine Nmap-Textdatei mit der Endung `.txt` oder `.nmap` auswählen. Die Analyse startet nach dem Import.
3. Im **Dashboard** den Security Index und die vorgeschlagenen Maßnahmen prüfen. Unter **Asset Inventory** Geräte suchen und Details zu Diensten und Risikohinweisen einsehen.

Das Ziel für einen neuen Scan bleibt beim Start leer. Nur für einen aktiven Scan wird Nmap benötigt. Netzwerke ausschließlich mit ausdrücklicher Genehmigung prüfen.

Die Menüpunkte Security, Compliance, Berichte, Historie und Einstellungen sind Platzhalter. Die nächsten Schritte umfassen die Detailansicht für Befunde und den Export aus der Oberfläche.

## Berichte über die Kommandozeile erstellen

In `config/settings.json` bestimmen `scan_directory` und `scan_file` die Eingabedatei. Vor dem Start prüfen, ob diese Datei zum gewünschten Auftrag gehört. Für den Offlinebetrieb `enable_ai` auf `false` setzen.

```powershell
.\.venv\Scripts\python.exe src\main.py
```

1. Auftraggeber auswählen oder mit **3** ohne Auftraggeber fortfahren.
2. In der Scan-Auswahl **1** für die vorhandene Datei wählen.
3. In der Berichtsauswahl **1** für Markdown und Sicherheits-PDF wählen. Bei aktiviertem `enable_nis2` erzeugt **2** nur das NIS2-PDF und **3** alle drei Dateien.

Im konfigurierten `history_directory` unter `report_directory` erhält jeder CLI-Export einen eigenen Ordner mit dem Namen `run_<Zeitstempel>_<Laufkennung>`. Je nach Auswahl enthält er `report.md` und `security_report.pdf`, nur `nis2_report.pdf` oder alle drei Dateien. Ältere Berichte bleiben an ihrem bisherigen Ort.

Unter Windows erstellt InfraLens die Auswahl in einem temporären Unterordner und benennt ihn nach der Prüfung in einem Schritt um. Ein belegter Zielname bricht den Export ab. Das Laufwerk muss das Umbenennen von Verzeichnissen erlauben. Nach einem Stromausfall oder erzwungenen Prozessende können Arbeitsordner mit dem Präfix `.infralens-` zurückbleiben. Sie gelten als unvollständig und dürfen nicht weitergegeben werden.

Für verschiedene Aufträge getrennte Ausgabeordner verwenden. Die Kundenauswahl allein trennt die Berichte noch nicht zuverlässig.

## Ergebnisse einordnen

- Der Parser wertet TCP-Dienstzeilen im Nmap-Textformat aus. Einzelhostansichten einschließlich der Topologie beschreiben den ersten Host im Prüfumfang. Inventar, Maßnahmen und NIS2-Zuordnungen berücksichtigen alle einbezogenen Hosts.
- Ein Import schließt kein Gerät anhand der lokalen IP-Adresse aus. Ein Ausschluss setzt im Analysekontext eine ausdrücklich bestätigte Identität, einen aktivierten Ausschluss und genau einen passenden Host voraus. GUI und CLI bestätigen die Identität derzeit nicht automatisch und bieten noch keinen Bestätigungsdialog.
- Mehrfach vorkommende IP-Adressen bleiben getrennte Blöcke. Die Blocknummer gilt nur innerhalb dieser Auswertung. Sie belegt weder die Anzahl physischer Geräte noch deren Identität über mehrere Läufe hinweg.
- **Beobachtung:** Die Datei meldet einen Portstatus, eine Dienstbezeichnung, einen Bannertext oder einen Betriebssystemhinweis. Diese Angaben können unvollständig oder widersprüchlich sein.
- **Hypothese:** Regeln leiten pro Hostblock mögliche Rollen, Risikostufen und defensive Sollmaßnahmen ab. Bei ausgewählten Widersprüchen zwischen Dienst und Banner erscheint ein Prüfhinweis. Die tatsächliche Version und Konfiguration sind gesondert zu verifizieren.
- **Bestätigter Befund:** Dafür sind unabhängige Nachweise erforderlich. Der Import bestätigt keine Schwachstellen. Ein leerer Bestand bestätigter Befunde ist kein Sicherheitsnachweis.
- Fehlt für alle offenen Dienste eine passende Regel oder liegt nur ein Betriebssystemhinweis vor, erscheint der Index als **Nicht bewertbar**. Bei gemischten Daten zeigt die Zusammenfassung, wie viele Hostblöcke in die Bewertung einfließen. Das unterscheidet sich von einem berechneten Wert von 0 Punkten. Auch ein hoher Wert belegt keine vollständige Prüfung.
- Die NIS2-Zuordnung dient der Orientierung. Sie liefert weder eine Zertifizierung noch eine rechtsverbindliche Compliance-Bewertung.

## Lokale Daten und optionale Erklärungen

Kundendaten und Notizen liegen lokal in `data/customers.json`. Zugriff auf diese Datei, Eingabedateien und Berichte beschränken. Für die Entwicklung ausschließlich synthetische Daten verwenden und vertrauliche Dateien aus der Versionsverwaltung heraushalten.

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

Copyright © 2026 Sven Schult. Alle Rechte vorbehalten.

Eine Nutzung, Vervielfältigung, Veränderung, Weitergabe oder kommerzielle Verwertung bedarf der vorherigen ausdrücklichen Genehmigung des Rechteinhabers, soweit gesetzlich nicht anders gestattet.
