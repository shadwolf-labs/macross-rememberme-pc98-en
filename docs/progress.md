# Progress

## 2026-12-25 Feasibility study
- Finished: see NOTES.md and milestone 0 in PLAN.md.
- Next: milestone 1.


## 2026-12-25 Milestone 1: half-width English without junk
- Finished: fix in tools/exe.py; tools/emu.py (invisible runs with clicks), tools/symbols.py (names and listings of the program), tools/trial.py extended to four kinds of
  scenes. Read the notes of the lead project, Harlock and Bubblegum Crisis. Local git repository, nothing pushed.
- Learned: the program still has its debugger names; longest line for each kind of scene (NOTES).
- Not checked: ending and staff list on screen (same routine), messages in the bottom line, a battle played, saving, sound.
- Next: milestone 2, the build tool, with the line limits built in.

## 2026-12-25 Milestones 2 to 6 (unattended)
- Finished: complete English version of all four disks: `python -X utf8 tools/build.py` writes work/en1.img to en4.img. Scenes, introductions, endings, menus, names, staff list, pictures,
  copyright notice, installer messages, credit on the title.
- Tested on screen (DOSBox-X), partly side by side with the Japanese: opening, title, planning menus, all battle menus, launching, own attack, enemy attack, saving and loading (also after
  a restart), two defeat screens, chapters 3 to the last with forced wins, branches 11->14 and 13->17, all three endings, staff list. Story parts and battle scenes were filmed in fast-forward,
  so not every single line was seen; the line limits are checked by the build.
- Not tested: a real play-through, sound, a real disk change to disk 3 (message seen; endings run with a combined test disk), branches to chapters 12, 13 and 15, 16, disk 4 on screen
  (black in this emulator, in the original too), Neko Project, a real PC-98.
- Next: the user's review; then repo name, README, patch and release when the user says so.
