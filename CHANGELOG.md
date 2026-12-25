# Changelog

## 0.1.0-alpha.2 — Oklob retreat loop — 2026-12-25

- Fix developed and tested on 2026-12-22: track observed stationary Oklob
  plants on the current Dungeon level; after three damaging encounters
  followed by lost line of sight, defer the threat with a local exclusion.
- Prefer a known corrosion-resistance ring at full HP in a safe situation,
  using bounded equipment valuation. Preserve emergency combat and retreat.
- Keep the deliberate exclusion during normal exploration; the memory is
  rebuilt after level/coordinate-frame changes or reload.
- Validation on 2026-12-22: 361 regression assertions (21 new), 118 direct
  Lua APIs checked and a 1,000-turn smoke test. An isolated real save replay
  reached D:8 from D:7 at 79/79 HP with rCorr active. The plant was avoided,
  not killed. This does not guarantee survival in later runs.
- No game-version change: DCSS 0.35.0, Minotaur Hunter with Okawaru only.
- Update bilingual README and porting notes; include the Oklob regression test.

## 0.1.0-alpha.1 — DCSS 0.35.0 development candidate — 2026-12-22

- Separate DCSS 0.35 runtime and game state.
- Replaced removed Lua path API calls; updated Gulch and Abyss recognition.
- Carry forward MiHu ranged strategy, equipment and resistance scoring,
  resource shopping, tactical retreats, enemy pursuit and escape handling.
- Carry forward regression, API, save/reload and real-game tests.
- Private release preparation: bilingual documentation, configurable Linux
  launcher and backup watcher, recommended dedicated game data directory.
- Upstream redistribution permission is pending; not a public release.
