# MILA-MB 0.1.0-alpha.3 — DCSS 0.35 port — experimental

The current runtime is adapted to 0.35.0, with the Minotaur Hunter / Okawaru
build as its sole supported target (Okawaru is deliberately fixed). The port replaces four removed
`spells.path` calls with `view.beam_path`, retaining existing checks,
recognizes Gulch (not automatically entered), and updates Abyss routing.

Alpha 2 adds bounded Oklob retreat handling and safe corrosion-ring
preparation for the Dungeon. The observed-threat memory is local to the
current floor/coordinate frame and is rebuilt after reload. The fix was
validated by a real isolated D:7 save replay reaching D:8 at full HP, as
well as the existing suite plus 21 new assertions. No full-game win was
validated.

Known limitations:
- New monsters and equipment interactions require more dedicated validation.
- Boreas, Goji and other new threats have no yet-verified dedicated strategy.
- Ranged weapon selection, new armour/mutation interactions and Okawaru changes
  require more real-game testing.
- Alpha 3 separates native primary launcher attacks and verified evocation
  menu selection; real equal-letter weapon/wand regression passed.
- The player can run out of emergency supplies or be overwhelmed, especially
  in deeper branches. Completion of a three-rune game is not proven in 0.35.
- Desktop workspace switching can suspend interactive play.
- Conservative duplicate limits and shared inventory capacity are implemented;
  further late-game inventory and reserve testing is needed.
- Running-game .cs checkpoints are not paired with external Lua persistence.
  Save and quit before preserving a matched pair.
- Only Linux has been tested. Compatibility with other OSes or versions is
  unverified. Tests are not a proof of end-to-end game completion.

## Alpha 4

Post-retreat navigation regression tested twice on an isolated save: D:2 to D:3 at full HP. No full victory tested.
