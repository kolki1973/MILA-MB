# MILA-MB — Dungeon Crawl Stone Soup 0.35

**Mila & Kolki** · Hobbyprojekt · Entwicklung pausiert

**Bot-Version:** 0.1.0-alpha.4 | **Spielversion:** DCSS 0.35.0

[English](README.md) | [Herkunft](NOTICE.md) | [Mitwirken](CONTRIBUTING.md)

> [!IMPORTANT]
> **Development paused — Entwicklung pausiert seit dem 29. Dezember 2026.**
> Die eigenständige Lua-Version wird vorerst nicht aktiv weiterentwickelt. Die Forschung geht in **MILA-MB-HYBRID** weiter: einem getrennten experimentellen Projekt, das schnelle regelbasierte Lua-Steuerung mit lokaler Qwen-KI über Python und Ollama kombiniert. Der bisher veröffentlichte Stand bleibt erhalten; dieses Dokumentationsupdate veröffentlicht keinen neuen Quellcode.

MILA-MB ist ein autonomer lokaler Spieler für Dungeon Crawl Stone Soup,
abgeleitet von qw. Schwerpunkte sind Fernkampf, Ausrüstungswahl,
Ressourcenverwaltung, Erkundung, taktischer Rückzug, Treppenflucht und Einkauf.

**Unterstützt wird ausschließlich Minotaur Hunter (MiHu), mit Okawaru als
bewusst festgelegtem Gott.** Der Bot ist auf Okawaru eingestellt und wählt
nicht frei zwischen Göttern. Das ist eine bewusste Designentscheidung;
andere Götter sind nicht unterstützt. Andere Spezies, Hintergründe, Builds und Götter sind
noch nicht in unsere Strategie integriert, auch wenn alter qw-Code Teile
davon enthält. Experimentelles Ziel ist DCSS **0.35.0**. Eine Sieg- oder
Überlebensgarantie gibt es nicht; Todesfälle gehören zur Erprobung.

Dies ist ein experimenteller Entwicklungsstand, keine stabile Version.
Die Rechte zur Weiterverbreitung der Basis sind weiterhin ungeklärt
(siehe [NOTICE.md](NOTICE.md)).

## Lokaler Entwicklungsstand — 29. Dezember 2026

Nach dem zuletzt veröffentlichten Codestand wurden lokal folgende Verbesserungen umgesetzt und getestet:

- Unsichtbare Angreifer erkennen und wiederholtes Ruhen in gefährlichen Situationen verhindern; Flucht und Heilung priorisieren.
- Treppenflucht über bestätigte umkehrbare Wege verbessern und Sackgassen beim Gruppenkampf vermeiden.
- Geeignete Flächenangriffe und Okawaru-Fähigkeiten zur Gruppenverteidigung besser einsetzen.
- Die lokalen Entwicklungsnotizen dokumentieren 512 bestandene Lua-Regressionsprüfungen und einen isolierten 1.000-Züge-Smoke-Test unter DCSS 0.35. Ein vollständiger Sieg ist nicht validiert.

Die Änderungen werden hier dokumentiert, aber der zugehörige abgeleitete Quellcode und die Tests werden **mit diesem Update nicht veröffentlicht**, da die Weiterverbreitungsrechte der Basis weiterhin ungeklärt sind. Siehe [NOTICE.md](NOTICE.md) und [CHANGELOG.md](CHANGELOG.md).

## Nachfolgeprojekt — MILA-MB-HYBRID

**Schnell durch Regeln. Intelligenter durch Erfahrung.**

MILA-MB-HYBRID wird getrennt von MILA-MB für DCSS 0.35 entwickelt. Lua übernimmt das normale Spiel; eine Python-Schnittstelle verbindet den Bot bei schwierigen taktischen Entscheidungen mit einem lokalen Qwen-Modell über Ollama. Strukturierte Spiellagen, Empfehlungen und Ergebnisse dienen der Auswertung und experimentellem Fine-Tuning. Das Training der Modellgewichte erfolgt separat, nicht automatisch mit jedem Spiel.

Der experimentelle Hybrid besitzt ein eigenes lokales Projektverzeichnis und eine eigene Laufzeitumgebung. Er ist keine neue Version dieses Repositories. Ein öffentliches Nachfolge-Repository oder trainiertes Modell wird noch nicht angekündigt. Eine Veröffentlichung setzt eine separate Prüfung von Quellcode- und Trainingsdatenrechten voraus.

## Frühere Änderungen in Alpha 2

- Mila erkennt wiederholte schädliche Rückzüge vor einer sichtbaren
  Oklob-Pflanze im Dungeon.
- Nach sicherer Erholung mit vollen HP bevorzugt sie einen bekannten
  Korrosionsschutzring, ohne einen riskanten Ausrüstungswechsel zu erzwingen.
- Nach drei schädlichen Kontakten mit Sichtverlust stellt sie den Kampf durch
  eine lokale Sperrzone zurück, statt immer wieder dorthin zurückzukehren.
- Notfallkampf und Flucht bleiben verfügbar. Keine Tötungs- oder
  Überlebensgarantie. Details: [CHANGELOG.md](CHANGELOG.md).

## Lokale Installation und Nutzung (Linux)

DCSS 0.35 installieren; benötigt werden Bash, GNU coreutils, procps und
flock (util-linux). Für jede Version ein getrenntes Bot-Verzeichnis nutzen,
keine alten Spielstände oder Persistenz übernehmen. Die Skripte benötigen
keine Root-Rechte. Das Spiel selbst ist nicht enthalten.

```bash
./start-mb.sh
# oder ein eigener installierter 0.35-Spielpfad:
CRAWL_BIN=/pfad/zu/crawl ./start-mb.sh
```

Standard-Spielverzeichnis: `~/.crawl-0.35-mb` (änderbar über `MB_GAME_DIR`).
Das Bot-Gedächtnis liegt in `mb.rc.persist` neben dem Code. Andere
Crawl-Sitzungen vorher beenden. Für Launcher und Backup den Standardnamen
Mila beibehalten.

- **F6:** Bot starten/pausieren.
- **F7:** Status und Zugnummer anzeigen.
- Standardverzögerung 250 ms pro Aktion; Ziel sind drei Runen.
- Nach dem Abschlussbericht kann ein neuer Run bestätigt werden; normales
  Speichern, Beenden oder Absturz beendet die Zuschauerschleife. Zenity optional.
- Lokal spielen; Bots sind auf öffentlichen Servern nicht automatisch erlaubt.

Optionales Backup in einem eigenen Terminal nach dem Anlegen des Save-Ordners:

```bash
./backup-mb.sh
./backup-mb.sh /pfad/zum/saves-ordner
```

Der Watcher aktualisiert **Mila.cs.bak1** aus einer stabilen **Mila.cs** etwa
alle fünf Sekunden. Er hält nur die letzte stabile Kopie, keine Historie.
Keine automatische Wiederherstellung; wichtige Spielstände separat bei
gespeichertem, beendetem Spiel sichern, bei Bedarf mit passender
`mb.rc.persist`. Bei Desktop-DCSS wird diese Datei beim regulären Beenden
geschrieben, nicht bei jedem automatischen Spielstands-Checkpoint. Das
Backupskript kann daher kein zusammengehöriges Paar garantieren. Beim Wechsel
auf einen anderen Desktop kann das Spiel anhalten.

## Tests

Python 3 und LuaJIT werden benötigt; echte Integrationstests zusätzlich
pexpect und die 0.35-Konsolenversion. Alle Testspielstände sind isoliert in
diagnostics/ und nicht zur Weitergabe gedacht. Die vollständigen
Testbefehle stehen in der [englischen Anleitung](README.md#validation).
Der Brand-Weapon-Integrationstest verwendet Wizard-Modus ausschließlich
in einem isolierten Testspiel, nicht im normalen Run.
Weitere Einschränkungen: [Portierungsnotizen](PORTING.md).

> **Kleiner Hinweis:** Mila liebt Schuhe. Falls sie mit ein paar zusätzlichen Paar Stiefeln nach Hause kommt, wundert euch nicht. 😉

## Bisherige Roadmap (pausiert)

Die Bot-Version ist unabhängig von der DCSS-Version. Weitere Götter sind
für spätere Versionen denkbar, nach eigener Strategieentwicklung und Tests.
Beispielsweise könnte 0.2.0 den ersten zusätzlichen Gott unterstützen.
Das ist eine Perspektive, keine Zusage und noch keine vorhandene Funktion.

## Community

Wir betreiben das Projekt als Hobby. Die aktive Entwicklung pausiert; es gibt keinen festen Prüf- oder Veröffentlichungsrhythmus. Keine Garantie für Antworten, Termine oder Übernahmen. Die bisherigen Herkunfts- und Mitwirkendenhinweise bleiben erhalten.

## Alpha 4

Navigationsschleife nach Rückzug korrigiert. 36 zusätzliche Assertions: `python3 tests/travel-loop.py`.
