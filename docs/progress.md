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

## 2026-12-26 More tests (the user is trying the game by hand in work/play)
- Seen: branches 11->12, 11->13, 13->15, 13->16 (forced wins, counter 662E set by hand); MODE table in English, same as the Japanese. MOVE: button pressed, but no move seen completed.
- Seen: real change to disk 3 in DOSBox-X (menu Drive > B > Swap disk, then click), ending plays, then the game asks for disk 2 and returns to the title.
- Seen: Neko Project 21/W: opening, title, planning screen, story and battle scenes of chapters 3, 4, 11, 12, 15, request for disk 3 (self-clicking test disks; no hand-played battle).
- Sound: all 25 music files (.MLO) are byte-identical to the original; not listened to, not compared by ear.
- Rare battle messages: not seen on screen; the build refuses any that is longer than the Japanese.
- Next: the user's impressions; then README, patch, release when the user says so. Repo name: macross-rememberme-pc98-en.

## 2026-12-26 Version 1.0
- MOVE order seen working. Patches made with smallpatch.py (about 55 KB for all four), applied again with xdelta3: same as the tested images; the patched disks start in DOSBox-X and Neko Project 21/W.
- README, screenshots, GitHub page and release v1.0. The user asked for no remarks about untested parts in the README.
