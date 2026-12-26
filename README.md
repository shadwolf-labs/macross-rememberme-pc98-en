# Super Dimension Fortress Macross: Remember Me (PC-98) — English Translation

An English fan translation of *Choujikuu Yousai Macross: Remember Me* (超時空要塞マクロス リメンバー・ミー, Family Soft, 1993) for the
NEC PC-98, by **shadwolf-labs**. A turn-based strategy game on a hex map: between story scenes you equip and launch the squadrons of the
SDF-1 Macross and fight the way home to Earth. The story branches and has three endings.

**Also known as:** Macross: Remember Me, Chou Jikuu Yousai Macross, SDF Macross, Macross 1 (Family Soft). **Platform:** NEC PC-98
(PC-9801 / PC-9821).

**Current version: 1.0** (26 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![The opening](screenshots/opening.png)

![A story scene](screenshots/story.png)
![The planning screen](screenshots/planning.png)

![The squadrons aboard](screenshots/squads.png)
![Choosing tactics](screenshots/tactics.png)

![An attack](screenshots/attack.png)
![The battle](screenshots/battle.png)

## Translated

- The whole story: opening, chapter introductions, story scenes, the talk during battles, all branches, all three endings and the staff list
- All menus, lists and messages
- Units, weapons, pilots and squadrons, also in the two saved games that come on the disk
- The pictures with Japanese writing: planning screen, the small words over the logo, the copyright notice
- The messages of the system set-up on disk 4
- A credit line on the title screen

Names follow the original Macross (Hikaru Ichijyo, Misa Hayase, Lynn Minmay, Zentradi), not Robotech. The Zentradi lines in the opening are
kept, with their translation in brackets, as in the original. The big Japanese title logo is kept too.

## Also adjusted

- **Half-width letters.** The game's text printer only handled full-width Japanese correctly and put stray characters behind English text.
  One small routine was rewritten.
- **Reading time.** Longer lines stay on screen a little longer.
- **A lost line.** One story scene had a wrong line count that cut off its last line; it is shown now.

## Patching

Each disk has its own patch. The patches turn the `.fdd` images into plain `.hdm` images, which more emulators can open.

| Your disk image | Patch |
|---|---|
| `Macross 1 - Remember Me (1991)(Family Soft)(Disk 1 of 4).fdd` | `Macross.Remember.Me.PC-98.Disk.1.English.1.0.xdelta` |
| `Macross 1 - Remember Me (1991)(Family Soft)(Disk 2 of 4).fdd` | `Macross.Remember.Me.PC-98.Disk.2.English.1.0.xdelta` |
| `Macross 1 - Remember Me (1991)(Family Soft)(Disk 3 of 4).fdd` | `Macross.Remember.Me.PC-98.Disk.3.English.1.0.xdelta` |
| `Macross 1 - Remember Me (1991)(Family Soft)(Disk 4 of 4).fdd` | `Macross.Remember.Me.PC-98.Disk.4.English.1.0.xdelta` |

Apply them with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher, and **give the patched files the
ending `.hdm`** (for example `Macross Remember Me Disk 1.hdm`). Your file names may differ; the checksums are what counts. The game writes its
saves to disk 1, so patch a clean copy: an image you have played on will not match.

Checksums before patching (`.fdd`):

| Disk | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 | 1,258,492 | D0A5C938 | 4b0955a0f10de4c503b1c6291ca55c00 | 45247a095b3bcc371d70e2581a2bedba268e4163 |
| 2 | 1,132,540 | FE33B710 | 126fff7db8e69e3b3d12cc113ca17ae3 | 26dd355a634455027591b51e38f752347e56780c |
| 3 | 270,332 | 287C8936 | 1a0f4eac312af84e81f7ddce2cf3a99f | 5b5384fc0c07e2329a91553ef8023586637f7d6d |
| 4 | 918,524 | B0F93CC5 | f6f387781b6d5a379600aaeb50ad1b84 | 22d98b560ddfa7aa9dcf36dd5baf8e72e9bfd9ec |

After patching (English 1.0, `.hdm`):

| Disk | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 | 1,261,568 | C92A6201 | 0bdbf942161ac8f79845f9608c65eafe | f1469d51ebeb909a97977031dda04ce3e28be692 |
| 2 | 1,261,568 | 6A09BFE1 | 478d0d2b818171e1ee9e9e85d5160259 | 7f84a4e28dbac7b517b8eb24eef0c3bfaa51710d |
| 3 | 1,261,568 | 9036C8D7 | b196a677a5486915ae8d66ca97e579b0 | 50c03cc00c033f99926343033271025fe80c03b6 |
| 4 | 1,261,568 | B291F1AC | 81c0eb049431236928e8586ec69257c3 | 6899f23eacec4bedbb3559ce208a8cc30e00bfa6 |

## Playing

Put disk 1 in the first drive and disk 2 in the second, and start the machine. Near the end the game asks for disk 3 in the second drive, and
afterwards for disk 2 again. Disk 4 (system set-up and a music demo) is not needed to play.

In **DOSBox-X**, set `machine=pc98` and use these commands; `Drive > B > Swap disk` in its menu changes between disk 2 and disk 3:

```
imgmount a "Macross Remember Me Disk 1.hdm" -t floppy
imgmount b "Macross Remember Me Disk 2.hdm" "Macross Remember Me Disk 3.hdm" -t floppy
boot a:
```

The game is played with the **mouse**: left button = choose, right button = back. A click skips the opening; holding the right button hurries
the story along. *FIRST CONTACT* starts a new game, *CONTINUE* loads one.

**Planning screen, before a battle:** the three buttons are supplies, squadrons (form and equip them) and END (go to battle).

**Battle:** click one of your units, then a button.

| Button | What it does |
|---|---|
| MOVE | shows where the unit can go; click a circle |
| FIRE | choose a weapon, then the enemy; `Rng.` is the range in hexes |
| MODE | the unit's tactics (table below) |
| SDF-1 | the squadrons aboard; launch them from here |
| OPTION | lists: Kits, Stats, Units, Squads |
| SYSTEM | Save, End Turn, Music, Sounds |

- **Launching:** SDF-1, choose a hangar and a squadron, then its add-on pack and weapons, and click one of the circles around the Macross.
- **Enemies** are visible only when one of your units has spotted them.
- **You lose** if the Macross, Skull Squadron or Brown Squadron is destroyed. In the first battle, hold out for 12 turns.
- **Saving:** SYSTEM, Save, in battle. There are two places; both come with a saved game at the first battle, which you can overwrite.

| Tactics | Meaning |
|---|---|
| Fend | intercept |
| Fly | cruise: moves farthest |
| Rush | assault: strongest attack |
| Aid | support other units |
| Scan | reconnaissance: spots farther |
| Move / Form | moving / deploying (shown in red: not on offer) |

Other short forms: Sqn squadron, Flt flight, Plt platoon, Co. company, AAM air-to-air missile, LR long range, Atk. attack, Def. defence. Squadron names have room for six
letters, so a few are shortened (Scarlt, Monstr, Shootr).

## Notes

- Tested in DOSBox-X and Neko Project 21/W.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, NumPy). No disk images are included
in this repository. Put the four zips with the disk images in the project folder, run `python -X utf8 tools/unpack.py` and then
`python -X utf8 tools/build.py`; the English disks appear in `work/` as `en1.img` to `en4.img`. The texts are in [`text/`](text/);
[`NOTES.md`](NOTES.md) describes the game's formats.

## Credits

Translation and tools by shadwolf-labs.

*The Super Dimension Fortress Macross* © Studio Nue / Big West, game by Family Soft 1993. This is an unofficial fan translation; it contains no
disk images or ROMs.
