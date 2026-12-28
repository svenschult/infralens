# P0-05a – Lokale Komplettsicherung und Wiederherstellung

**Entscheidungsvorlage auf Basis von b83a58c.** Die Funktion ist geplant. Sven hat age, das Zuordnungsregister und verwaltete Importkopien ausschließlich für isolierte Prototypen mit synthetischen Daten freigegeben. Die Anbindung an bestehende Modelle im separaten Teststand ist mit fiktiven Daten freigegeben. Die produktive Umsetzung und Bibliothekswahl bleiben offen. Eine Freigabe für Echtdaten steht aus. Ziel ist eine manuell erzeugte, lokal prüfbare Datei für alle Kunden. Eine Einzelkundenauswahl folgt frühestens nach erfolgreicher Gesamtrücksicherung.

## 1. Welche Daten gehören zusammen?

| Bestand und Fundstelle im Quellcode | Konsequenz für die Sicherung |
| --- | --- |
| `src/customers/customer_manager.py:13–73,96–133` speichert Stammdaten, das Feld `project` und Notizen gemeinsam in `data/customers.json`. Der normale Ladeweg kann eine fehlende Datei anlegen. | Den vollständigen Datensatz einschließlich IDs, Zeitstempeln und Notizen erhalten. Nur lesend öffnen. Eine fehlende Datei darf nie als leerer Bestand gelten. Der Projekttext allein ist keine eindeutige Projektkennung. |
| `src/engines/scan_engine.py:42–108` und `src/gui/pages/scanner.py:328–338,495–520` verwenden konfigurierte Scanpfade, lokale Dateien und frei gewählte Importe. `src/main.py` hält die geprüfte Importkopie nur während der Analyse im Speicher. | Die tatsächlich verwendete Version muss dauerhaft verfügbar und zugeordnet sein. Derselbe Pfad kann später andere Bytes enthalten. |
| `src/engines/report_engine.py:58–76,116 ff.` und `src/reporting/assignment.py` bilden Laufordner und Berichtskennzeichnungen. Je Lauf gibt es unterschiedliche Berichtsauswahlen. | Alle ausgewählten Markdown-, Sicherheits-PDF- und NIS2-Dateien eines abgeschlossenen Laufs erfassen. Weder der Ordnername noch ausgelesene Berichtstexte belegen die vollständige Zuordnung. |

**Sperrgrund heute.** Ein dauerhafter, vollständiger Nachweis über Aufträge, Quellversionen und erwartete Ausgaben fehlt. Eine Kopie der drei Verzeichnisse könnte Kundendaten auslassen oder fremde Dateien einschließen. Bis zur Klärung darf die Anwendung keine erfolgreiche Komplettsicherung melden.

### Vorgeschlagene Bestandsführung

- Der Betreiber benennt getrennte lokale Wurzeln für Stammdaten, verwaltete Scanversionen und Berichtshistorie. Nur die freigegebene Stammdatei, das Zuordnungsverzeichnis und registrierte Nutzdateien lesen. Programmcode, Einstellungen, Schlüssel, Protokolle, temporäre Dateien, Labor, Sicherungen und Wiederherstellungsziele bleiben ausgeschlossen.
- Ein versioniertes Register verknüpft Kunden-ID, Projekt-ID, Auftrag innerhalb des Kunden, Lauf-ID, Quellversion und erwartete Ausgabearten. Projekte ohne eigenen Schlüssel benötigen vorab eine bestätigte Zuordnung. Für jedes Objekt Typ, interne ID, relative Lage unter einer erlaubten Wurzel, Bytezahl und SHA-256 des freigegebenen Inhalts festhalten. Die Prüfsumme dient dem Inhaltsvergleich. Die Authentizität liefert das verschlüsselte Format.
- Externe Importe erst nach ausdrücklicher Zustimmung als unveränderliche Version in den verwalteten Bestand übernehmen. Keine Suche in fremden Ordnern. Für Altberichte, fehlende Originale, unregistrierte Dateien und Läufe ohne Auftraggeber vorab eine dokumentierte Entscheidung einfordern. Nachweislich kundenfremde Objekte begründet ausschließen. Ungeklärte Fälle, verwaiste Verweise, doppelte IDs und fehlende Pflichtdateien sperren den Abschluss. Keine automatische Migration.
- Alle schreibenden Instanzen müssen eine gemeinsame Wartungssperre beachten. Laufende Änderungen abschließen, neue Schreibvorgänge sperren und eine konsistente Registergeneration erfassen. Unter Windows Quellen über geprüfte Handles gegen Schreiben und Austausch sichern. Bestand vor und nach dem Lesen mit Register, Dateiidentitäten, Größen und Prüfsummen abgleichen. Bei Konflikt, fehlender Sperre oder Änderung abbrechen. Ein atomarer Austausch der JSON-Datei allein genügt nicht.

### Teilprüfung A · Register im Speicher

Der [Prototyp](../src/infralens_backup/import_register.py) verarbeitet ausschließlich synthetische Bytes. Aufruf im Projektstamm mit `python -B -m unittest tests.test_import_register`. Es gibt keinen Einstieg über GUI oder CLI der Anwendung.

- `snapshot(expected, candidate, copies)` erwartet einen unabhängig bestätigten Sollbestand. Schema 1 verwendet eine positive ganzzahlige Generation und logische Kennungen aus 1 bis 32 ASCII-Kleinbuchstaben oder Ziffern. Diese Testkonvention legt kein Produktformat fest.
- Ein Auftrag gehört innerhalb eines Kunden genau einem Projekt. Jeder Lauf bindet genau eine Importrevision. Pro Lauf gibt es eine Importkopie und je nach Sollbestand Markdown mit Sicherheits-PDF, NIS2-PDF, beide Kombinationen oder keine Ausgabe. Objektkennungen sind im Bestand eindeutig.
- Version, Generation, Beziehungen und Objektmenge müssen übereinstimmen. Länge und SHA-256 beziehen sich auf die unveränderlichen Bytes. Erst nach vollständigem Lesen erhält der Aufrufer alle Kopien in Sollreihenfolge. Ein Lesefehler liefert keinen Teilbestand.
- Der Test setzt die Richtigkeit des Sollbestands voraus. Er authentifiziert ihn nicht und erkennt keine bereits darin fehlenden Daten. Kundenstamm, Notizen, echte Dateien, konkurrierende Änderungen, dauerhafte Speicherung, Verschlüsselung und Rücksicherung bleiben außerhalb des Versuchs.

### Teststand · Zuordnung über die Anwendungsmodelle

Der [Adapter](../src/infralens_backup/register_adapter.py) stellt den expliziten Aufruf `collect_v1(expected=..., customers=..., bindings=..., runs=...)` bereit. Im Projektstamm unter Linux mit `PYTHONPATH=src python -B -m unittest tests.test_register_adapter` prüfen.

1. Der Aufrufer übergibt ein unabhängig bestätigtes Sollregister, genau die betroffenen synthetischen Kundensätze und die bestätigten Bindungen. Eine Bindung verbindet Firma und Projektbezeichnung mit logischer Projekt-ID, Auftrags-ID und der unveränderten `ReportAssignment`. Das aktuelle Kundenmodell bildet hier ein Projekt je Kunde ab. Mehrere Aufträge dieses Projekts sind möglich.
2. Der Adapter prüft die Kunden über `verify_customer` mit explizit übergebener Liste. Je Lauf müssen Generation, Laufkennung, Projekt-ID, Auftrag, Quellrevision und die von `report_label` erwartete Kennzeichnung übereinstimmen. Die Testdaten liefern Import- und Berichtskopien als unveränderliche Bytes.
3. Erst nach Ende der Lieferung und vollständigem Registerabgleich gibt die Schnittstelle alle Kopien in Sollreihenfolge zurück. Der Test prüft die Weitergabe an das unverschlüsselte Archivprofil im Speicher. Bei einem Lesefehler wird die Ausnahme weitergegeben und kein Teilergebnis geliefert.

Die Bindungen sind eine Vertrauensvoraussetzung. Die Schnittstelle ermittelt weder die Herkunft der Bytes noch die Richtigkeit eines bereits falsch bestätigten Sollstands. Sie prüft die übergebene Kennzeichnung und die Byteintegrität, liest aber keine Beschriftung aus PDF-Inhalten aus. Es gibt keine automatische Datenquelle, Speicherung, Migration oder Einbindung in die normalen GUI- und CLI-Abläufe.

### Sicherungsdienst im Teststand

Der [Diensteinstieg](../src/infralens_backup/service.py) ist als `infralens_backup.service.verified_archive_v1` mit dem absoluten Verzeichnis `src` im Python-Suchpfad erreichbar. Die drei bisherigen Prototypmodule reichen die geprüften Verträge weiter. Das Anwendungspaket importiert weder Tests noch Prototypen.

Der Aufrufer übergibt Sollregister, Kunden, Bindungen, Läufe, Sicherungs-ID und UTC-Zeit ausdrücklich. Der Dienst prüft die Metadaten vor dem Lesen der Laufquelle, ordnet die Kopien zu und erstellt das begrenzte USTAR-Archiv. Erst nach erneutem Einlesen und vollständigem Vergleich aller Kopien gibt er **unverschlüsselte Bytes im Speicher** zurück. Der Sollbestand bleibt eine externe Vertrauensvoraussetzung. Der Rückvergleich mit demselben Archivprofil prüft die interne Konsistenz.

Für einen isolierten Aufruf unter Linux aus einem beliebigen Verzeichnis die Variable `ROOT` auf den absoluten Projektstamm setzen.

```sh
PYTHONPATH="$ROOT/src" python3.13 -B "$ROOT/tests/test_backup_service.py"
```

Dieser Aufruf verwendet fiktive Daten. Keine automatische Ablage, kein age-Aufruf und keine Einbindung in GUI oder CLI. Die Schnittstelle ist noch kein Verfahren zur produktiven Komplettsicherung.

## 2. Formatentscheidung und Schlüssel

`requirements.txt` nennt requests, reportlab, matplotlib und PySide6. Keine dieser direkten Abhängigkeiten bietet ein vollständiges authentifiziertes Sicherungsformat. Das Python-Modul zipfile kann keine verschlüsselten Archive schreiben. Indirekt installierte Pakete sind keine freigegebene Grundlage.

| Option | Bewertung |
| --- | --- |
| [age v1](https://age-encryption.org/v1) mit [filippo.io/age](https://pkg.go.dev/filippo.io/age) im Passwortmodus | Empfehlung für einen isolierten Prototyp. Dokumentiertes Dateiformat, scrypt und authentifizierte Stromverschlüsselung mit geprüftem Abschluss. Erfordert ein zusätzliches lokal ausgeliefertes Hilfsprogramm und dessen Wartung für Windows. |
| [libsodium secretstream](https://doc.libsodium.org/secret-key_cryptography/secretstream) mit Argon2id über PyNaCl | Direkte Python-Anbindung möglich. Die Anwendung müsste zusätzlich ein interoperables Containerformat mit Parametern, Versionsbindung und Abschlussregeln festlegen und prüfen lassen. Höherer Prüfaufwand. |

**Vorschlag für Version 1.** Ein unkomprimierter TAR-Datenstrom im eingeschränkten USTAR-Format wird unmittelbar durch die age-Bibliothek verschlüsselt. Keine eigene Kryptografie. Nur den Passwortempfänger zulassen. Die Bibliothek erzeugt pro Sicherung Salt und Dateischlüssel und übernimmt Schlüsselableitung, Headerprüfung und authentifizierte Verschlüsselung. Die äußere Dateigröße und Dateisystemzeiten bleiben erkennbar. Der zufällige Dateiname enthält keine Kundenangaben.

Das erste verschlüsselte Element ist ein größenbegrenztes UTF-8-Manifest mit Schemaversion, Sicherungs-ID, UTC-Zeit, Registergeneration, Beziehungen, Objektliste, Größen, Prüfsummen und Summen je Typ. Danach folgen ausschließlich reguläre Dateien unter generierten Objekt-IDs in Manifestreihenfolge. Das Register für die Rücksicherung enthält nur logische Wurzeln und relative Zuordnungen. Keine absoluten Originalpfade übernehmen. USTAR-Grenzen einschließlich der Größe einzelner Dateien vorab prüfen. Bei Überschreitung verständlich abbrechen. Keine stillen Formatwechsel.

**Passwortdialog.** Eine lange, einzigartige Passphrase zweimal verdeckt eingeben. Verlust bedeutet ohne getrennt verwahrte Kopie Verlust des Zugangs. Der Betreiber regelt Verwahrung und Vertretung. Das lokale Hilfsprogramm erhält das Passwort über einen eigenen geschützten, nur an diesen Kindprozess vererbten Kanal. Keine Kommandozeile, Umgebungsvariable, Zwischenablage, Datei oder Diagnoseausgabe dafür verwenden. Hilfsprogramm aus festem, geprüftem Installationspfad ohne Shell starten. Speicher möglichst kurz halten, Eingabefelder leeren und veränderliche Puffer löschen. Vollständiges Löschen aller Python- und Qt-Speicherkopien ist nicht garantiert. Auslagerung und Speicherabbilder in der Betriebsprüfung berücksichtigen.

Vor Freigabe scrypt-Arbeitsfaktor auf der kleinsten Zielplattform messen und Mindestwert sowie Obergrenze für fremde Header verbindlich festlegen. Ressourcen vor der Ableitung begrenzen. Passwortwechsel erzeugt eine neue geprüfte Sicherung. Ältere Kopien bleiben mit dem bisherigen Passwort lesbar.

### Teilprüfung B · Isolierter Formatversuch unter Linux

Der [Testprozess](../prototypes/age_trial.py) läuft separat und ohne GUI. Aus dem Projektstamm mit `PYTHONPATH=src python -B -m prototypes.age_trial /absoluter/Pfad/zu/age` starten. Nur die verifizierte Cloud-Binärdatei von age v1.4.0 mit SHA-256 `a8142bbc30d4fcd45d5eaa9f1f6fe9750979fa8677f2034a7ef32b463b142181` verwenden. Der Testadapter prüft diesen Hash vor jedem Prozessstart. Er setzt eine vertrauenswürdige, während des Tests unveränderte Binärdatei voraus. Kein automatischer Download.

- Der eigenständige, einsträngige Versuch verwendet die offizielle CLI. Die zufällige Testphrase gelangt nur über ein eigenes Pseudoterminal mit Modus 0600 und deaktiviertem Eingabeecho zu age. Ein fehlender geschützter Dialog beendet den Versuch. Nutzdaten laufen über getrennte anonyme Pipes. Prozessargumente, Umgebung und Protokolle enthalten keine Phrase. Sichere Speicherlöschung, Schutz gegen privilegiertes Mitlesen und Windows-Eingabekanäle sind ungeprüft.
- Das [Archivprofil](../src/infralens_backup/snapshot_archive.py) begrenzt USTAR auf 512 KiB, 32 Objekte, 128 KiB je Objekt und 16 KiB für das JSON-Manifest. Der binäre age-Eingang darf höchstens 513 KiB umfassen. Nur ein einzelner scrypt-Empfänger mit Arbeitsfaktor 18 im getesteten Headerformat wird akzeptiert. Das ist eine Versuchsgrenze ohne Empfehlung für Zielhardware.
- Erst nach vollständig erfolgreichem Prozessende wird der entschlüsselte Speicherpuffer ausgewertet. Der Versuch kennt Sollregister, Sicherungs-ID und synthetische UTC-Zeit unabhängig vom Archiv. Er vergleicht Manifest, reguläre Header, Reihenfolge, Füllbytes und Abschluss bytegenau mit dem erwarteten Profil. Der Registerabgleich prüft die Inhalte. Erst dann erhält der Aufrufer einen neuen Satz von Kopien. Es gibt keine Extraktion ins Dateisystem.
- Die Grenzen gelten für die synthetischen Puffer. Der Versuch hält mehrere Kopien im Arbeitsspeicher und bietet keine produktive Ressourcenisolation. Ein eigenständiger Wiederanlauf ohne externen Sollstand, Bibliotheksintegration, native Windows-Abnahme und echte Rücksicherung bleiben offen.

### Verschlüsselter Dienstrundlauf mit Testadapter

Der [Dienst](../src/infralens_backup/encrypted.py) hat keinen Standardadapter und nimmt keine Passphrase entgegen. Nur der separate Linux-Testprozess stellt den geprüften age-Adapter bereit. Die regulären Diensttests verwenden eine Strukturattrappe ohne Kryptografie.

- `backup_v1` prüft zunächst alle Zuordnungen und das Archiv im Speicher. Der Adapter verschlüsselt es. Erst wenn Headerprofil und Größe zulässig sind und die vollständige Gegenentschlüsselung bytegenau mit dem geprüften Archiv übereinstimmt, gibt der Dienst die verschlüsselten Bytes zurück.
- `restore_v1` verlangt ein unabhängig bestätigtes Sollregister, die Sicherungs-ID und den UTC-Zeitpunkt. Es prüft das Profil vor dem Entschlüsselungsaufruf. Erst nach vollständig erfolgreicher Authentifizierung durch den Adapter prüft es das gesamte Archiv und liefert neue Kopien in Sollreihenfolge. Fehler beenden den Aufruf ohne Teilresultat.
- Die Vertrauensgrenze liegt beim bereitgestellten Adapter. Eine Headerprüfung allein belegt keine Verschlüsselung. Der Test setzt den geprüften Build, eine geschützte Prozessumgebung und einen korrekten externen Sollstand voraus. Es gibt keine produktive Schlüsselverwaltung oder Wiederherstellung ohne diesen Sollstand.

## 3. Ablauf und Fehlerverhalten

1. **Alle Kundendaten sichern.** Berechtigung prüfen. Unter Sperre Anzahl der Kunden, Projekte, Aufträge, Notizen, Scans und Berichte sowie geschätzten Platzbedarf und Ziel anzeigen. Bei ungeklärtem Umfang die Bestätigung sperren. Nur freigegebene lokale Ziele außerhalb aller Quellen zulassen. Netzpfade und synchronisierte Ordner ausschließen. Wechselträger nur mit geprüften Schutz- und Dateisystemeigenschaften zulassen.
2. **Schreiben und prüfen.** Eine neue, exklusiv angelegte temporäre Datei im Zielverzeichnis enthält ausschließlich verschlüsselte Bytes. Keine unverschlüsselte TAR-Datei erzeugen. Nach vollständigem Abschluss puffern, auf Datenträger synchronisieren, schließen und vollständig zurücklesen. Beim Entschlüsseln ohne Dateiausgabe jedes Objekt gegen das unabhängige Ausgangsinventar prüfen. Erst nach erfolgreichem Prozessende und geprüftem Stromende unter neuem Namen im selben Dateisystem ohne Ersetzen veröffentlichen.
3. **Wiederherstellen.** Datei schreibgeschützt gegen Austausch öffnen, Passwort abfragen und vor der Vorschau den gesamten Strom bis zum authentifizierten Ende lesen. Unbekannte Versionen, doppelte JSON-Schlüssel, fehlende, zusätzliche oder doppelte Objekte, unzulässige Typen, Größenabweichungen, unerwartete Daten nach dem TAR-Ende und fehlerhafte Beziehungen ablehnen. TAR-Endmarkierungen allein reichen nicht. Grenzen für Anzahl, Einzelgröße, Summe, Pfadlänge und Laufzeit auch beim tatsächlichen Lesen erzwingen.
4. **Getrennt ausgeben.** Geprüften Umfang, Zeitpunkt und Platzbedarf anzeigen. Ein neues, noch nicht vorhandenes Ziel außerhalb des Betriebsbestands bestätigen lassen. Aus demselben gesicherten Handle erneut vollständig entschlüsseln und prüfen. Nur in einen privaten neuen Arbeitsordner auf einem verschlüsselten lokalen Volume mit restriktiven Zugriffsrechten schreiben. Inhalt erneut lesen und vergleichen. Erst dann den gesamten Ordner kollisionsfrei umbenennen. Keine automatische Aktivierung, kein Zusammenführen und kein Öffnen wiederhergestellter Dokumente.
5. **Fehler und Wiederanlauf.** Bei falschem Passwort oder Authentifizierungsfehler „Passwort falsch oder Sicherung beschädigt“ anzeigen. Bei fehlender Quelle, Platzmangel auch während des Schreibens, Abbruch oder Prozessfehler keinen Erfolg melden. Vorherige Sicherungen und Produktivdaten bleiben bestehen. Handles schließen, Sperren lösen und nur eindeutig eigene Zwischenstände bereinigen. Nach Absturz anhand geschützter Vorgangskennung und geprüfter Dateiidentität aufräumen. Unklare Reste sperren und melden. Von vorn beginnen. Auf SSDs keine sichere Einzeldateilöschung versprechen.

### Pfadsicherheit unter Windows

Keine allgemeine Archivextraktion verwenden. Aus validierten IDs und einer festen Zuordnung von Typ zu Verzeichnis und Endung neue Pfade erzeugen. Absolute Pfade, Laufwerks- und UNC-Präfixe, Punktsegmente, alternative Datenströme, reservierte Gerätenamen, abschließende Punkte oder Leerzeichen und Namenskollisionen nach Windows-Normalisierung ablehnen. Keine Archivberechtigungen übernehmen.

Bei Quelle, Ziel und Zwischenablage jede Komponente einschließlich der Wurzel prüfen. Symlinks, Junctions, sonstige Reparse Points und mehrfach hart verknüpfte Dateien ablehnen. Verzeichnisse gegen Austausch sichern, endgültigen Ort und Volume am geöffneten Handle kontrollieren und Dateien exklusiv anlegen. Eine einmalige Pfadauflösung genügt nicht. Wenn der Datenträger die erforderlichen Garantien nicht bietet, den Vorgang verweigern.

## 4. Umsetzung und Abnahme

| Schritt | Abnahmekriterium mit synthetischen Daten |
| --- | --- |
| A. Inventar und Registervertrag | Zwei gleichnamige Kunden mit Projekten, Notizen, gleichen Dateinamen und verschiedenen Berichtsauswahlen vollständig unterscheiden. Fehlende Quelle, unklare Altdatei und parallele Änderung verhindern die Freigabe. |
| B. Formatprototyp nach Freigabe | Auf unterstützten Windows-Versionen mit unabhängiger age-Implementierung gegenprüfen. Falsches Passwort, geänderter Header, beschädigter Datenblock, abgeschnittenes Ende und überhöhte Ressourcenanforderungen führen zu keiner freigegebenen Ausgabe. |
| C. Lokales Schreiben | Zielkollision, voller Datenträger, Medienverlust, Abbruch und Neustart einzeln prüfen. Alte Sicherung bytegleich, keine Klartextarchive, keine Übertragung und keine falsche Erfolgsmeldung. |
| D. Rücksicherung | Traversal, Junction-Wechsel, Hardlink, doppelte Namen, falsche Zuordnung und fehlender Anhang scheitern auch bei gültig verschlüsseltem Testarchiv. Erfolgsfall auf leerem Zweitsystem gegen unabhängige Sollwerte prüfen, einschließlich Dateiinhalten, Notizen, Beziehungen und Zugriffsrechten. |
| E. Betriebsübung | Wiederherstellungszeit bis zur fachlichen Nutzbarkeit messen. Alter der jüngsten verwendbaren Sicherung beim Ausfall bestimmen. Beide Werte müssen die vorab festgelegten Ziele des Betreibers erfüllen. |

## 5. Freigaben und Nachweise

Der Betreiber legt vor dem Pilotbetrieb maximalen Datenverlust (RPO), Wiederanlaufzeit (RTO), manuelle Sicherungsintervalle, Verantwortliche, getrennte Offline-Aufbewahrung, Rotation und Löschfristen fest. Überfällige Sicherungen eskalieren. Wiederherstellung regelmäßig sowie nach Format- oder Bibliothekswechsel üben. Vor einer gesonderten Übernahme Löschungen und Sperren seit dem Sicherungszeitpunkt aus einem unabhängigen aktuellen Nachweis erneut anwenden. Fehlt dieser Nachweis, bleibt die Übernahme gesperrt.

Für die [Nachweismatrix](SICHERHEIT_UND_DATENSCHUTZ.md) D05–D07 die Bestandsprüfung, Rechte, Löschübung und Wiederanlaufmessung dokumentieren. Prüfprotokolle enthalten nur Vorgangskennung, Zeitpunkt, Versionen, Summen, Messwerte, Status und Fehlerklasse. Protokollzugriff und Fristen begrenzen. Maßgeblich sind insbesondere Art. 5, 25 und 32 DSGVO sowie die dort beschriebene fachliche Orientierung an BSI-Standard 200-2 und CON.3. Rechtsgrundlage, Rollen und Schutzbedarf sind je Betrieb zu prüfen. Das Konzept begründet keine Zertifizierung oder Konformitätszusage.

**Vor Umsetzung freizugeben:** Sven entscheidet über Register, verwaltete Importkopien und zusätzliche Laufzeitkomponente. Die technische Leitung prüft Pflegezustand, konkrete Versionen, Lizenzen, Lieferkette, Signaturen, Aktualisierung und Windows-Kompatibilität der Bibliothek. Eine externe Fachprüfung bewertet Format, Schlüsselhandhabung, Ressourcengrenzen und Datenschutz. Die Verschlüsselung der produktiven Ablage bleibt eine eigene Entscheidung. Ohne bestandene Rücksicherung und dokumentierte Betreiberfreigabe bleibt G1 gesperrt.
