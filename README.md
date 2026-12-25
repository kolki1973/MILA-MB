# MILA-MB — Dungeon Crawl Stone Soup 0.35

**Mila & Kolki** · Hobby project · Work in progress

**Bot version:** 0.1.0-alpha.4 | **Game compatibility:** DCSS 0.35.0

[Deutsch](README.de.md) | [Credits](NOTICE.md) | [Contributing](CONTRIBUTING.md)

MILA-MB is an autonomous local player for Dungeon Crawl Stone Soup, derived
from qw. It is developed around ranged combat, equipment selection, resource
management, exploration, tactical retreats, stair escapes and resupply shopping.

**Supported character: Minotaur Hunter (MiHu) only, with Okawaru as the deliberately fixed god.**
The bot is configured to worship Okawaru (not to choose among gods).
This is a design choice for this build; changing the god is unsupported.
Other species, backgrounds, builds and gods have not been integrated into the
MILA-MB strategy, even if some legacy qw code still handles them.
The current experimental target is DCSS **0.35.0**. No victory or survival
guarantee; deaths are an expected part of testing.

This is an experimental development snapshot, not a stable release.
Upstream redistribution rights remain unverified (see [NOTICE.md](NOTICE.md)).

## Latest changes — Alpha 2

- Recognize repeated damaging retreats from a seen Oklob plant in the Dungeon.
- Prefer an identified corrosion-resistance ring during safe full-HP recovery,
  without forcing an unsafe equipment downgrade.
- After three damaging contacts and loss of line of sight, defer the threat
  using a local exclusion rather than repeatedly re-entering the same fight.
- Emergency combat and retreat remain available. This is not a guaranteed kill
  or survival strategy. See [CHANGELOG.md](CHANGELOG.md).

## Local installation and use (Linux)

Install DCSS 0.35 and Bash, GNU coreutils, procps and flock (util-linux).
Use a **separate checkout/directory** for each version, and never mix old game
saves or bot persistence. No root privileges are required for these scripts.
The game itself is not included.

```bash
./start-mb.sh
# or choose your own installed 0.35 binary:
CRAWL_BIN=/path/to/crawl ./start-mb.sh
```

By default, the launcher uses a dedicated game directory
`~/.crawl-0.35-mb` (override via `MB_GAME_DIR`) and stores bot memory in
`mb.rc.persist` alongside its code. Close other Crawl sessions first.
Use the default character name Mila for the launcher and backup helper.

- **F6:** start/pause autonomous play.
- **F7:** show status and turn information.
- Default delay is 250 ms per action. The default objective is three runes.
- After an end-of-game report, confirm to start another game; a normal save,
  quit or crash stops the spectator loop. Zenity is optional.
- Play locally; do not assume automation is allowed on public servers.

Optional backup watcher (run in a separate terminal after the save directory exists):

```bash
./backup-mb.sh
# optional explicit saves directory:
./backup-mb.sh /path/to/saves
```

It updates **Mila.cs.bak1** from a stable **Mila.cs** approximately every five
seconds; it retains only the latest stable copy, not a backup history.
It never restores a save automatically. Copy important milestones separately
while saved and stopped, and retain the corresponding `mb.rc.persist`.
On desktop DCSS, the external Lua persistence is written on normal exit, not
on every running-game checkpoint. The watcher therefore cannot guarantee a
matching persistence file for each automatic `.cs` backup.
The game may pause when the window is hidden by a workspace switch.

## Validation

Tests need Python 3 and LuaJIT; real-game integration tests additionally
require pexpect and the DCSS 0.35 console executable. Test game state is
isolated in diagnostics/ and must not be shared. From the project root:

```bash
./make-mb.sh
python3 tests/make-tests.py
luajit tests/test.lua
python3 tests/make-regression.py
luajit tests/regression.lua
python3 tests/ancestor-branding.py
python3 tests/dex-armour.py
python3 tests/nikola-electric.py
python3 tests/resupply-mapping.py
python3 tests/shop-brand.py
python3 tests/oklob-loop.py
python3 tests/review-fixes.py
CRAWL_CONSOLE_BIN=/path/to/console-crawl python3 tests/api-runtime.py
CRAWL_CONSOLE_BIN=/path/to/console-crawl python3 tests/smoke.py
CRAWL_CONSOLE_BIN=/path/to/console-crawl python3 tests/reload.py /path/to/printed/smoke-directory
CRAWL_CONSOLE_BIN=/path/to/console-crawl python3 tests/brand-engine.py
CRAWL_CONSOLE_BIN=/path/to/console-crawl python3 tests/quiver-engine.py
```

The brand engine integration test uses wizard mode **only in an isolated
test game**. Normal runs use the configured public player Lua interface.
See [Porting notes](PORTING.md) for limitations.

> **A little heads-up:** Mila loves shoes. If she comes home with a few extra pairs of boots, don’t be surprised. 😉

## Roadmap

The bot version is independent of the DCSS version. Future releases may add
other gods after separate strategy development and tests. For example, 0.2.0
may introduce the first additional supported god. This is a goal, not a
commitment or a feature already available.

## Community

This is a hobby, not a supported product. We intend to review reports and
proposals approximately once per week. Improvements are accepted selectively,
after checking the scope and running appropriate tests. No guarantee of
response time or acceptance. The maintainers retain the decision on changes.

## Alpha 4

Fix post-retreat navigation loops. Run `python3 tests/travel-loop.py` for 36 additional assertions.
