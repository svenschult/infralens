# AGENTS.md – Entwicklungsrichtlinien für InfraLens

Diese Richtlinien gelten verbindlich für die Entwicklung in diesem Repository.

## Projekt

- Projektname ist InfraLens.
- Zielgruppe sind kleine und mittelständische Unternehmen.
- Verwende Python 3.13 und PySide6 für die Desktop-Oberfläche.
- Unterstütze zunächst Windows als Zielplattform.
- Gestalte die Architektur modular, wartbar, testbar und erweiterbar.
- Verwende für lokale KI Ollama mit Qwen3:8b.
- Externe KI ist optional und standardmäßig deaktiviert.

## Zusammenarbeit

- Kommuniziere auf Deutsch.
- Erkläre wichtige Architekturentscheidungen verständlich.
- Verwende deutsche Git-Commit-Nachrichten.
- Erstelle Commits und führe Pushes nur mit ausdrücklicher Freigabe durch.
- Wechsle Branches nur mit Freigabe.
- Arbeite in kleinen, nachvollziehbaren Entwicklungsschritten.
- Vermeide unnötige Änderungen außerhalb des jeweiligen Auftrags.
- Bewahre vorhandene, funktionsfähige Komponenten.
- Überschreibe keine bestehenden Benutzeränderungen.
- Dokumentiere bekannte Einschränkungen und technische Schulden.

## Codequalität

- Verwende aussagekräftige englische Variablen-, Klassen- und Funktionsnamen.
- Schreibe Kommentare und Dokumentation auf Deutsch.
- Nutze Type Hints für neue öffentliche Schnittstellen.
- Vermeide redundanten Code.
- Trenne Benutzeroberfläche, Geschäftslogik und Datenhaltung.
- Bevorzuge strukturierte Datenmodelle gegenüber unübersichtlichen Dictionaries.
- Implementiere nachvollziehbare Fehlerbehandlung.
- Ergänze automatisierte Tests für neue Funktionen und Fehlerkorrekturen.
- Verwende synthetische Testdaten.
- Installiere zusätzliche Abhängigkeiten nur mit Freigabe.

## IT-Sicherheit

- Berücksichtige Sicherheit und Datenschutz von Anfang an (Security by Design und Privacy by Design).
- Wende das Prinzip der geringsten Berechtigungen an.
- Behandle sämtliche externen Eingaben als nicht vertrauenswürdig.
- Führe reale Netzwerkscans nur mit ausdrücklicher Freigabe aus.
- Lies während der Entwicklung keine echten Kundendaten, Scan-Ergebnisse, generierten Berichte oder Zugangsdaten.
- Speichere keine Zugangsdaten im Quellcode.
- Übertrage Kundendaten nur mit ausdrücklicher Freigabe an externe KI-Anbieter.

## Sicherheitsbewertung

- Erfasse offene Ports als technische Beobachtungen. Ein bestätigter Schwachstellenbefund erfordert zusätzliche Nachweise.
- Unterscheide Beobachtungen, Hypothesen und bestätigte Befunde.
- Erfinde keine CVEs oder Sicherheitslücken.
- Ordne sämtliche Befunde eindeutig einem Host zu.
- Kennzeichne fehlende Prüfdaten als Bewertungsgrenze. Leite daraus keine Aussage über die Sicherheit ab.
- Verwende NIS2-Mapping ausschließlich zur Orientierung. Es stellt weder eine Zertifizierung noch eine rechtsverbindliche Compliance-Bewertung dar.

## KI-Integration

- Stelle sicher, dass die deterministische Analyse unabhängig von KI funktioniert.
- Validiere KI-Antworten.
- Schütze technische Beobachtungen vor Änderungen durch KI.
- Unterbinde die eigenständige Befehlsausführung durch KI.
- Unterziehe KI-Empfehlungen einer menschlichen Prüfung.
- Deaktiviere externe KI-Verarbeitung standardmäßig.
- Verhindere bei deaktiviertem KI-Schalter sämtliche KI-Anfragen.

## Entwicklungsablauf

1. Auftrag und betroffene Komponenten analysieren.
2. Vorgehensweise und mögliche Auswirkungen erläutern.
3. Freigegebene Änderungen implementieren.
4. Automatisierte Tests durchführen.
5. Ergebnisse und verbleibende Risiken dokumentieren.
6. Git-Diff zusammenfassen.
7. Auf Freigabe warten.
