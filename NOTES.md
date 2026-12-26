# Technical findings (feasibility study, 2026-12-25)
**[proved]** = checked on the data or by running the game, **[likely]** = strong inference, **[open]** = unknown.

## Language
All Japanese [proved]. The zip one folder up labelled "EN" holds exactly the same disk images as the zips here. No English translation turned up online.

## Disks
- 1 = boot disk with the program (MAC.EXE), scenes (MCS/), faces and music; 2 = pictures and maps; 3 = more scene pictures; 4 = system set-up and music demo.
  All sectors and files read without errors. Disk 1 starts MS-DOS 5 and has a few left-over .BAK files, so it is probably not a pristine copy [likely]; harmless.
- Runs in DOSBox-X from the floppy images, no PC-98 ROMs needed [proved]: opening, title, menu.
  `dosbox-x -conf tools/dosbox-x.conf -c "imgmount a work/disk1.img -t floppy" -c "imgmount b work/disk2.img -t floppy" -c "boot a:"`
  Two instances sharing one image file gave "disk read error": give every run its own copies.
- Started from ordinary folders (mount a / mount b) it showed garbled text and skipped the opening: don't use that. Installing to a hard disk: not tried.

## Scene texts: plain text files, no script compiler needed
- MCS/ on disk 1, Shift-JIS. Layout: header of tools/extract.py. SO = opening, S / SC = battle scenes, VV = story scenes, TT = chapter introductions.
- 2,370 different lines (about 29,000 characters); widest line 50 columns.
- S0101 (line 6), SC0102 (line 14), SC1100 (line 61) and VV14 (line 59) have a line more than their count says. Probably mistakes in the original [likely]: look how the game shows them.
- **Half-width English works** with ordinary spaces and apostrophes, and lines can be added by raising the count [proved in the opening, tools/trial.py].
- **Junk characters: solved** [proved]. The letter-by-letter printer `_paku` counts real characters, but its helper `_kmid` always took the two bytes at number x 2, so a
  half-width line ran on into the memory behind it. tools/exe.py rewrites `_kmid` (52 bytes, fits in its old place). Checked: all 2,395 full-width lines of the scenes and the
  staff list come out the same as before (processor simulator); same English on two disks, with and without the fix: junk only without it (captures/runs/nofix, fix).
  Seen clean on screen: opening, chapter introduction, story scene, battle scene.
- **Longest English line**, from the size of the program's text buffers and the boxes. Longer lines overwrite the program's memory: the build tool must refuse them.
  | Files | Routine | Memory allows | Box / screen |
  |---|---|---|---|
  | S, SC battle scenes | _mcs | 28 letters | 24 letters x 3 lines (seen) |
  | SO, VV story scenes | _mcs2 | 58 | widest Japanese 48 in SO, 40 in VV |
  | TT chapter introductions | _mcs3 | 60 | 54 letters seen; always reads exactly 6 lines |
  Speakers' names go through the same buffers. The last letter costs as much time as the first: English appears a little slower than Japanese [likely; not measured].

## Program (MAC.EXE)
- **The makers' debugger data is still in the file: every function and variable has its real name** [proved]. tools/symbols.py lists them, shows readable program
  listings and who calls what. File position = segment x 16 + offset + 3200h; data segment 2943h.
- _main: _m_title (opening, title), _m_menu, then per chapter _mcs3 (introduction), _mcs2 (story), _sta_system (strategy screen), _s_main (battle), _end_1.
  Chapter number = _Sno. After chapters 11 and 13 the story branches on a counter at DS:662E [read in the program, not played].
- _mes and _mes2 (messages in the bottom line) use _paku as well, so the fix covers them.
- The mouse is asked through a mouse driver (BROOM.COM, int 33h) in one place, _mouse_get.

## Emulator (tools/emu.py) [proved]
- Private DOSBox-X in captures/dosbox-x (copied from the lead project), own hidden desktop "macross1_capture", own disk copies per run, several runs at once.
- Clicks work through _mouse_get in the running copy's memory; the arrow on the screen stays where it is.
- Way to the first battle: opening starts by itself about 5 s after the start, one click skips to the title and the menu; click = FIRST CONTACT (new game); introduction and
  story run by themselves (about 75 s); strategy screen: click 475,359 (END), then 320,200 to confirm.

## Other texts
- MAC.EXE: roughly a hundred messages and menu texts (many menus are English already), including a long hidden joke text by a programmer dated Oct 27th, 1988.
- MAC.DAT (units and weapons), PILOT.DAT (pilots), FS01-17.DAT (maps: squads, half-width katakana names), STA (staff list): all plain text.
- DT01/DT02.DAT are the two saved games [proved].
- Strategy screen: 耐久度, 生産力, 文化, 技術 are drawn into the picture; 戦略モード終了 etc. are texts in MAC.EXE [seen].
- Pictures: .IMG, run-length [open: format]. Which hold Japanese: [open]. The title logo is Japanese plus "MACROSS / Remember me".
- The opening has Zentradi lines with a Japanese translation in brackets under them: keep the Zentradi, translate the brackets.

## Added while finishing (2026-12-25)
- **.IMG** [proved: 320 files re-encode identically]: 3 words (screen position, width-1 in bytes, height-1), 4 planes (blue, red, green, bright), column by column from the top, each byte
  XORed with the one before; 0 + count (or 0,0,word) = repeat. tools/img.py. A taller "Remember me" picture made the copy routine _gp run out of memory: keep picture sizes.
- Japanese was only in STA.IMG, MOP.IMG (disk 2) and MAG5/GR18.IMG (disk 3, copyright notice, shown after the staff list).
- Battle box: 22 letters x 3 lines (the 23rd touches the frame), corrects the 24 above.
- Names in data files are read up to a blank, so blanks inside names are byte A0h. Squad names: 6 letters, a longer one runs into the next.
- Commander's lines: start with a blank before the quote mark; the first column is not erased by the game.
- Which battle ends how (_end_1): goal type EBAD: 1 = hold out until turn EC72 is over, 2 = flagship DFBA gone, 3 = Skull (DF92/E14F) reaches ABD6/ABD7. Lost: DF91 Macross, DF92 Skull,
  DF93 Brown = 0. Chapter counter EBEC. Endings: chapters 15/16/17 -> scenes 18/19/20; disk 3 is asked for there.
- After 11: chapter 12 plus one for each limit the counter 662E is under (C8h, 96h). After 13: under AFh -> 17, AFh to E0h -> 16, from E1h -> 15. After 12 -> 15, after 14 -> 17.
- SC01xx = battle scenes of chapter 1 (used). S01xx without the C = left-overs.
- MAC.EXE texts 6538h and 6AF6h follow pointer bytes and are easy to miss when listing texts.
- Disk 4 = system set-up (INST.EXE copies COMMAND.COM) and a music demo (OUT.EXE, DATA.A), not a hard disk installer of the game as first thought. Its two FATs already differ in the original.
- Test helpers: tools/tourdisk.py (test disk that plays the campaign by itself from any chapter), tools/alltexts.py (all scenes in a row), emu.py steps watch, tour, tap, hold.
  Fast-forward: CONF="cpu|turbo=true;cpu|cycles=fixed 90000"; use tap instead of click then. Jumping to a chapter in a new game leaves the squads unloaded (a divide error followed once).
  The emulator's swap-disk key does not arrive on the hidden desktop; use the step "menu:B/Swap disk" with CONF="sdl|showmenu=true" [proved].
- Neko Project 21/W: private copy in captures/np21w, tools/np21.py (from Gatchman PC-98). No mouse there on the hidden desktop: tools/selfclick.py makes a disk that clicks by itself.
  INI="s_NOWAIT=true" = fast-forward. SND=4 = sound board 86.
- _mouse_get holds a segment word at 0A28:0237 that DOS adjusts at load time: never put code there.
- Fast-forward start of a new game: click:320:345, then look; tap is sometimes missed at the title menu.
