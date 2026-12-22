# MILA-MB 0.1.0-alpha.1 — DCSS 0.35 port — experimental

The current runtime is adapted to 0.35.0, with the Minotaur Hunter / Okawaru
build as its sole supported target (Okawaru is deliberately fixed). The port replaces four removed
`spells.path` calls with `view.beam_path`, retaining existing checks,
recognizes Gulch (not automatically entered), and updates Abyss routing.

Known limitations:
- New monsters and equipment interactions require more dedicated validation.
- Boreas, Goji and other new threats have no yet-verified dedicated strategy.
- Ranged weapon selection, new armour/mutation interactions and Okawaru changes
  require more real-game testing.
- Wand/quiver selection may not always match the planned evocation; observed
  once in a live run. Needs an isolated reproduction.
- The player can run out of emergency supplies or be overwhelmed, especially
  in deeper branches. Completion of a three-rune game is not proven in 0.35.
- Desktop workspace switching can suspend interactive play.
- Inventory cleanup of redundant equipment is planned, not implemented.
- Only Linux has been tested. Compatibility with other OSes or versions is
  unverified. Tests are not a proof of end-to-end game completion.
