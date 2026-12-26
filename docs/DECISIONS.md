# Decisions made while working unattended
(date, what, why, how to reverse)

- 2026-12-25: local git repository created (nothing pushed). Reverse: delete .git.
- 2026-12-25: DOSBox-X copied from the lead project to captures/dosbox-x. Reverse: delete that folder.
- 2026-12-25: program change: _kmid steps through real characters. Needed for half-width English, valid on a real PC-98. Reverse: CHANGES in tools/exe.py.
- 2026-12-25: test runs answer the game's mouse question in the running copy's memory only. Reverse: tools/emu.py.
