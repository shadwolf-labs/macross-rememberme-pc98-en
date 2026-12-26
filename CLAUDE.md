# Macross: Remember Me (PC-98) translation - project guide

Our own English translation of *Choujikuu Yousai Macross: Remember Me* (Family Soft, spring 1993, 4 disks), the first of the three games. It is **not** in the
Complete Pack and has a different, older program: the lead project's script and program tools do not fit. Glossary, wording and emulator set-up do. Not a port.

**Read NOTES.md first**, then docs/PLAN.md. A feasibility study was done on 2026-12-25; its tools are in tools/.
**Lead project: ..\Macross Skull Leader Complete Pack.** It goes first. Before starting here, read its CLAUDE.md, NOTES.md and docs/ and take over what it
has solved (invisible DOSBox-X, mouse, picture format, glossary, wording). Read it, copy from it into this folder, never write there.

## The user
- Not a programmer. Plain English, explain any jargon. Short reports; say clearly what you need from them.
- Decisions: the options, what each means for the game, and a recommendation with reasons. One step at a time when they must do something.
- Never claim something works without proof (screenshots, test runs); say what is a guess.
- Ask before anything that can't be undone (deleting, pushing to GitHub, publishing).

## Ground rules
- This project lives entirely in this folder. Never modify, move or rename the original disk zips; work on copies in work/.
- It is our own translation. Nothing from the 2017 fan translation of the Complete Pack.
- Names: the original Macross names (not Robotech), as in D:\claude\Macross Eternal Love Song and the lead project's docs/GLOSSARY.md.
- Only translation-related program changes, valid on a real PC-98. "Translation by shadwolf-labs" on the title screen.
- Emulator automation stays invisible (hidden desktop, private emulator copy in captures/, never take focus).
- Git: user shadwolf-labs, 344594856+shadwolf-labs@users.noreply.github.com. Commit after each working step. Never commit game data or anything extracted from it.
- **Released: v1.0 (2026-12-26)**, github.com/shadwolf-labs/macross-rememberme-pc98-en. New versions, pushes and releases only when the user says so. Release patches: smallpatch.py from ..\..\_patch tool (read CLAUDE_section.md there).
- At the end of every task update docs/progress.md. Working unattended: log decisions in docs/DECISIONS.md with how to reverse them.

## Tools (`python -X utf8 tools/X.py`, plain Python 3)
unpack.py (first! disks -> disk images and work/ja) · extract.py (scene texts -> work/script.tsv) · trial.py (trial disk: English in the first scenes) ·
**build.py (makes work/en1.img to en4.img from text/)** ·
story.py, tables.py, pictures.py, installer.py (parts of the build: scenes, program and names, pictures, disk 4) · fat.py, img.py (disk and picture formats) · exe.py (our changes to MAC.EXE) ·
symbols.py (names and listings of the program) · emu.py (invisible runs, clicks, screenshots) · play.py (copy to play by hand: work/play/Play en.bat) · np21.py (the same in Neko Project) · tourdisk.py, selfclick.py, alltexts.py, sheet.py (test disks, contact sheets) ·
dosbox-x.conf (settings that run the game) · game.py (paths). The English is in text/ (story/*.txt, program.tsv, data.tsv, names.tsv, staff.txt).
