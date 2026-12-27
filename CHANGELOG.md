# MILA-MB – Entwicklungsprotokoll

## 2026-12-21 – Reserve-Haltepunkt und Treppenverfolger
- Reservemangel darf die Lair-/Orc-Vorbereitung nur zugunsten D:1-10 verdrängen, nicht in D:13-15 hinein. Behebt den beobachteten Lair:1/D:14-Pendelverkehr.
- Animierte Waffen ausdrücklich als schnelle Verfolger erkennen; bei bestätigtem unmittelbarem Treppenaufstieg mit gleichem beobachtetem Waffennamen Verfolgung fortschreiben. Bestehende Notfall-/Kampfprüfungen bleiben maßgeblich; Haste nur bei tatsächlichem Vorrat vor Nahkontakt und ohne nahe sichere Flucht.
- 278 Assertions, Syntax/Makros, 1000-Zug-Smoke und Reload bestanden. Aus isolierter bak1-Kopie: D:14 Zug 18467 -> D:9 Zug 18886, 118/118 HP; separat gespeicherter Stand mit passender Persistenz und geprüftem unverändertem Reload. 550-Zug-Replay überlebt. Erzwungener D:14-Kampf weiterhin nicht zuverlässig; aggressiven Gegenangriff verworfen. Details in diagnostics/pursuit-20261221-report.txt.

## 2026-12-21 – Dex-bewusste Körperrüstung
- Starre AC-Grenze bleibt Standard; begrenzte Ausnahme bei klar höherer Dex und geringerer Belastung. Maximal 3,25 geschätzte AC Verlust, mindestens +4 Dex und 2 weniger Encumbrance sowie ausreichende verbleibende AC. Keine vorhandene wichtige Resistenz/Regeneration oder andere wertvolle Eigenschaft dafür opfern.
- Identifizierte Artefakt-Dex/AC/EV auch aus sichtbarer Beschreibung lesen, falls API-Eintrag fehlt; keine Doppelzählung. Rüstungsbewertung protokolliert auch Ablehnungen.
- Frühspiel-AC-Bonus darf eine sinnvolle Dex-Wahl nicht direkt rückgängig machen. Körperrüstung nur in sicherer, erholter Lage wechseln.
- 270 Assertions; isolierter D:9-Spielstand legt Theory autonom an (AC 7, EV 21, Dex 23, HP 90/90), 1000-Zug-Smoke und Reload bestanden.

## 2026-12-21 – Händler-Loop und Rebranding
- Erster Ebenenwechsel nach Laden erkennt die bisherige Ebene korrekt; Map-Cache-Slots besitzen nun eine explizite Ebenen-Zuordnung.
- Händler ausschließlich anhand der aktuellen nativen Kartenkenntnis verifizieren; veraltete gespeicherte Shop-Koordinaten entfernen und ausverkaufte Shops weiterhin merken.
- Händler-Ziel halten, Fortschritt und Positionen prüfen; 60 Schritte je Route, 90 je Detour, wiederholte Positionen begrenzen und problematische Shops 500 Spielzüge zurückstellen. Bei einem floorweiten Bewegungsloop 1000 Spielzüge normale Planung statt Händler-Detour.
- Rebranding nur für den aktiv getragenen identifizierten Nicht-Artefakt-Fernkampfwaffen-Slot bei sicherer Lage und vollen HP; mindestens zwei Rollen, eine Reserve. Chaos darf auch mit der letzten Rolle entfernt werden.
- Dauerhaft brauchbare Launcher (Longbow, Arbalest, Triple Crossbow, Hand Cannon; Orcbow ab +2 bzw. andere Launcher ab +3); Feuer/Frost und andere gute Brands behalten, Draining im späten Spiel, langsames Heavy (>1,5 Zug) bzw. langsames Electrocution bei spätem hohem Schaden neu bewerten. Nach jeder Rolle tatsächlichen Brand und Bestand prüfen, bei Fehlschlag Cooldown.
- Validierung: 166 vorhandene + 67 neue Assertions; echtes DCSS-Rebranding im isolierten Wizard-Test (2 auf 1 Rolle, zweite Anwendung abgelehnt); privater D:7-Spielstand erreicht D:8 ohne Phantom-Shops; 1000-Zug-Smoke mit F6/F7 und Reload.

## 2026-12-19 – Projektbranding
- Einheitliche MILA-MB-Oberfläche und Mila & Kolki als Projektpflege.
- Ahnenname und Namensprüfung konsistent auf kolki geändert.
- Slaying-Inschrift auf MILA-MB umgestellt.
- Einmalige Gedächtnismigration nach erfolgreicher Übernahme aus dem
  Starter entfernt; keine Abhängigkeit von einem anderen Bot-Ordner.
- Historische Herkunft und Beiträge zentral in NOTICE.md bewahrt.
- Keine Änderungen an der Kampf-, Flucht-, Ausrüstungs- oder Trainingsstrategie.

## 2026-12-22 – Orc Sorcerer / frühzeitiger Notfallrückzug
- Mehrere Orc Sorcerers werden als gefährliche Beschwörer und priorisierte Ziele erkannt; in entsprechenden Gruppen früher festgelegter Rückzug und in Orc frühzeitiger Blink (bis 92% HP). Treppenrettung bleibt vorrangig und unverändert.
- Cancellation bei gleichzeitiger Markierung und Verlangsamung während festgelegtem Orc-Rückzug. Dieser Pfad wurde im erfolgreichen Replay nicht ausgelöst.
- Isolierter Original-Backup-Replay starb mit unverändertem Bot; Kandidat überlebte zweimal (Orc:1 t27987 HP132/132 und D:14 t28214 HP128/128). 282 Assertions, Syntax/Makros, 1000-Züge-Smoke und Reload bestanden.
- Geprüfter Orc:1-Rettungsstand samt passender Persistenz live installiert; beide ursprünglichen Backups unverändert. Kein automatischer Spielstart. Details: diagnostics/orc-rescue-20261222-report.txt.

## 2026-12-22 – Einkaufslogik und Versorgung
- Gleichnamige, identische Angebote bei identischem Preis sicher alphabetisch zuordnen; bei uneindeutigen Angeboten nur geprüfte eindeutige Preiszuordnung. Alte Ladenbestände auf D:1-10 nach Mapping-Migration bei echtem Bedarf erneut prüfen.
- Begrenzter Kauf sichtbarer besserer Waffenbasen für Hunter mit Shortbow; Acquirement mit Budgetgrenze; keine erzwungenen Ausrüstungswechsel. Sekundäre Notfallvorräte bei Mangel berücksichtigen. Shopwege bei nachweisbarem Fortschritt bis 100 Schritte, bei fehlendem Fortschritt abbrechen/anderen Laden wählen.
- Kein neuer Zwangsstopp oder D:14-Verbot, wenn erreichbare Versorgung ausgeschöpft ist. 305 Assertions, 1000-Züge-Smoke, Reload, zwei echte Shop-Replays erfolgreich. Details diagnostics/resupply-20261222-report.txt.

## 2026-12-22 – Nikola / Elektrizitätsschutz
- Sichtbaren Nikola ohne rElec vor offensiven Buffs/Aktionen mit Resistenztrank abfangen (sofortige sichere Flucht und vorrangige Rettungsressourcen bleiben bevorzugt), alternativ sicheren bekannten rElec-Fernkämpfer anlegen. Kein zerstörerischer oder stat-null-Waffenwechsel. Bei fehlendem Schutz oder knappen Vorräten und HP-Verlust früher Rückzug; keine neue Zwangspause.
- In Shoals bei fehlender Heilung oder Fluchtscrolls vorbeugend verfügbaren rElec-Launcher in sicherer Lage wählen. Nicht erzwingen, wenn keine passende Reserve existiert; normalen Waffenwechsel nach Verlassen bzw. Wiederauffüllen freigeben. Bestätigten Nikola-Tod merken, nur beobachtete Information, Zukunftseinträge bei Backup-Restore entfernen.
- Resistenztrank allein überlebte den Replay nicht. Zwei Replays mit vorbeugender Reserve besiegten Nikola t39733; finale Version Shoals:1 t39985 HP157/157. Sofortiger Crossbow-Rückwechsel nach Nikola wurde verworfen (späterer Wind-Drake-Tod; nicht kausal bewiesen). 340 Assertions, Syntax/Makros, 1000-Zug-Smoke und zwei Reloads bestanden.
- Rettungspaket samt passender Persistenz live installiert; Originalbak1/bak2 und Vorzustand erhalten. Kein Spielstart. Details: diagnostics/nikola-20261222-report.txt.

## 2026-12-22 – 0.35 development port
- Parallel installation, isolated runtime, save/backup paths, view.beam_path adaptation, Gulch recognition (disabled by default), Abyss parent D13–15. 340 existing assertions, 118 API functions, 1000-turn smoke/reload and real brand test passed. See PORTING-0.35.md. Not released for normal runs yet.

## 2026-12-22 – Oklob acid retreat loop
- Track observed, stationary Oklob plants on the current Dungeon level. Three damaging contacts followed by lost LOS trigger a local exclusion, without weakening emergency combat or changing other enemies/builds.
- At full HP in a safe situation, prefer a known corrosion-resistance ring using bounded gear scores; preserve the required resistance on this floor. Avoid unsafe exploration into the deferred region and automatic clearing of the deliberate exclusion; reset the observation on level/waypoint change or turn rewind.
- 361 regression assertions, 118 API calls verified, 1000-turn smoke test, and isolated actual D:7 save replay (t31270 to D:8 t31461, HP79/79, rCorr active). Real replay excluded Oklob and continued; not a guaranteed kill. No live save or backup modified.

## 2026-12-25 – 0.1.0-alpha.3 (getesteter Kandidat)
- DCSS 0.35: Primärangriff für den getragenen Bogen, V-Menü für gezielte Evokables. Identität und eindeutigen Evocable-Buchstaben vor Aktion prüfen, maximal ein Versuch je Zug; fehlgeschlagene Evocation nicht als Erfolg zählen. Echter isolierter Test mit identischem Bogen-/Wand-Buchstaben: Flammenladung 5->4, Bogenschuss bei weiterhin gequiverter Wand 4->4.
- Okawaru-Geschenke anhand echter Ability-Verfügbarkeit statt alten Geschenkflags prüfen, Auswahl auf beste zulässige Reserve statt blind Index 1. Wenn alle Angebote ungeeignet sind, Geschenk auf dem Boden lassen.
- Turn-Wasserzeichen, datierte Shop-Sperre und begrenzte Retry-Fristen bei altem Save. Unverifizierbare ältere Kaufsperre bleibt bestehen. .cs-Checkpoint ist weiterhin NICHT automatisch mit dem externen Persist gepaart; für exakte Paare normal speichern/beenden und beide Dateien sichern.
- Aktiver Teleport / Scroll-Cooldown verhindert keinen validierten risikoärmeren Rückzug; frühere Bewertung schwerer Einzeltreffer, Notblink bei wirklich kritischem Schaden auch während Teleport. Keine neuen Pausen oder erzwungenen Stopps.
- Identische bekannte Launcher begrenzen, einen bekannten rElec-Launcher als Reserve erhalten; zwei nützliche identische Ringe erlauben (binäre Resistenz nur einmal); Engine-Kapazitäten 52 Gear / 75 gemeinsame Consumable-Slots sowie native Stapelprüfung. Waffenwert ergänzt um aktuellen Skill und tatsächliche Rüstungsbelastung; permanente Skill-Schätzung bei Heroism-Cap bewusst konservativ.
- Oklob-Exclusion gezielt bewahren und nur andere bekannte Exclusion-Zentren entfernen; Cache sofort aktualisieren. Reachable-Position, zweites Ziel und Enchant-Flag korrigiert, vier überschattete Altfunktionen entfernt; MiHu verbraucht keinen Might-Trank für Fernkampf.
- 407 Assertions (361 bestehend, 46 neu); Syntax/Makros, 118 echte Lua-API-Namen, isolierter Wizard-Wand-/Bogen-Test, 1000-Züge-Smoke und echter Reload bestanden. Keine vollständige Drei-Runen-Validierung; neue Rückzugs-, Inventar- und Acquirement-Fälle primär durch Regressionstests belegt.
- Noch nicht installiert, weil Live-Spiel und Launcher laufen. GitHub unverändert.

## 2026-12-25 – Alpha 3 Hotfix: Dungeon-Reiseschleife nach Rückzug
- D:3 -> D:2-Flucht bei t1484, volle HP danach; Navigation pendelte auf D:2, ohne den nativen Erkundungszustand erneut zu verifizieren. Lokales normales Dungeon-Ziel jetzt vor widersprüchlicher Treppenfinalisierung durch native Erkundung prüfen. Nach echter Full-/Partial-Bestätigung wieder normal weiterreisen; kein künstlicher Erkundungsabschluss.
- Normale Reiseziele zu Features separat verfolgen: dritte tatsächliche Positionswiederholung bricht die Route ab, alternative Ziele bleiben wählbar, dieselbe Treppe nach 50 Zügen wieder zulässig. Sichere Routen nicht auf dem nächsten Schritt ungewollt lockern; erfolgreiche Ankunft löscht die Besuchszählung. Notfallflucht und Orb-Rückweg nicht durch den neuen Cooldown sperren. Zwei Reise-Zielreferenzen korrigiert (result.dest, result.depth).
- Isolierter Originalspielstand t2007 D:2 HP38/38: Alpha 3 blieb nach Reload erneut auf D:2 ohne Fortschritt; Hotfix erreichte zweimal D:3 t2018 HP38/38 nach nativer Partial-Bestätigung. 407 bisherige + 36 neue Assertions, Syntax/Makros und 1000-Zug-Smoke bestanden. Kein vollständiger Spielgewinn nachgewiesen.

## 2026-12-27 – Alpha 4 local hotfix: priest line of sight and verified stair escape
- Register emergency stair escapes only after an actual paired upstairs arrival; blocked commands no longer increase quarantine counters.
- In an active injured Dungeon crowd retreat, allow an unpaired ordinary upstairs underfoot to a previously explored floor when no unsafe landing is remembered, while retaining reverse and unknown-floor protections. Prioritize a checked ascent over optional shots.
- Prefer a safe, mapped step breaking Orc Priest sight without increasing immediate melee exposure, revealing another ranged foe, or detouring by more than one map step.
- For a lone visible Orc Priest, with no healing/escape stock and no nearby stair or effective immediate cover, use bounded verified defensive launcher shots rather than an indefinitely exposed run. Stop after three unproductive shots or six total; normal emergency handling remains in charge.
- Isolated replay of the December 27 Backup 1 (seed 4290806276684282194, turn 7454): baseline died on D:6 at turn 7743, final candidate survived twice to D:5 turn 8104, 78/78 HP. Reloaded trajectory differs from original live death at turn 7523. 481 assertions and 1000-turn smoke passed; no full run validated.
