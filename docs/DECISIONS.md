# Decisions made while working unattended
(date, what, why, how to reverse)

- 2026-12-25: local git repository created (nothing pushed). Reverse: delete .git.
- 2026-12-25: DOSBox-X copied from the lead project to captures/dosbox-x. Reverse: delete that folder.
- 2026-12-25: program change: _kmid steps through real characters. Needed for half-width English, valid on a real PC-98. Reverse: CHANGES in tools/exe.py.
- 2026-12-25: test runs answer the game's mouse question in the running copy's memory only. Reverse: tools/emu.py.
- 2026-12-25: title: the Japanese logo is kept, only the small words over it became SUPER DIMENSION FORTRESS. Reverse: mop() in tools/pictures.py.
- 2026-12-25: "Translation by shadwolf-labs" is a text line under the title menu (program change in _m_menu; the text stands in two messages nobody uses). Reverse: tools/exe.py.
- 2026-12-25: names shortened to the room there is: squads 6 letters (Scarlt, Monstr, Shootr, U.N.), orders 4 (Fend, Fly, Rush, Aid, Scan...), Sqn / Plt / Co. Reverse: text/data.tsv, program.tsv.
- 2026-12-25: VV14 and other scenes with a wrong line count: counts are recomputed, so the last line shows instead of being cut. Reverse: tools/story.py.
- 2026-12-25: two battle lines the original never shows (time 0) stay hidden: Focker in SC0102, "Good grief. What a wedding!" in SC1100. Reverse: tools/story.py.
- 2026-12-25: longer texts stay on screen at least 3/5/6 time units for 1/2/3 lines, as English takes longer to read. Reverse: tools/story.py.
- 2026-12-25: ship numbers follow the original even where it disagrees with itself (4.8 million in the story, 6 million in the introductions). Reverse: text/story.
- 2026-12-25: names inside the two saved games on disk 1 are English too. Saves made with the Japanese disks keep Japanese squad names [likely, not tried]. Reverse: tools/tables.py.
- 2026-12-25: S0100, S0101, S0102 (old versions no routine loads) stay Japanese.
- 2026-12-26: the patches turn the .fdd originals into plain .hdm images (.fdd is read by few emulators; the English disks were built and tested as plain images). Reverse: write .fdd files and make new patches.
