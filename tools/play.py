"""Copy for playing by hand: python -X utf8 tools/play.py -> work/play with the four English disks and the starter "Play en.bat" (window, sound, real mouse).
Refreshing after a new build keeps the saved games (DT01.DAT, DT02.DAT) of the copy."""
import os
import fat, game
d = os.path.join(game.WORK, 'play'); os.makedirs(d, exist_ok=True)
for k in (1, 2, 3, 4):
    new = open(os.path.join(game.WORK, f'en{k}.img'), 'rb').read(); p = os.path.join(d, f'disk{k}.img')
    if k == 1 and os.path.exists(p):
        old = fat.Disk(open(p, 'rb').read()); n = fat.Disk(new)
        for s in ('DT01.DAT', 'DT02.DAT'): n.write(s, old.read(s))
        new = bytes(n.b)
    open(p, 'wb').write(new)
x = r'..\..\captures\dosbox-x\bin\x64\Release\dosbox-x.exe'
open(os.path.join(d, 'Play en.bat'), 'w', newline='\r\n').write(f'@echo off\ncd /d "%~dp0"\nstart "" "{x}" -conf "..\\..\\tools\\dosbox-x.conf" -c "imgmount a disk1.img -t floppy" -c "imgmount b disk2.img disk3.img -t floppy" -c "boot a:"\n'); print(d)
