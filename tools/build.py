"""Builds the English disk images: work/en1.img ... (only disks that change). Checks: every file reads back as written, all other files are unchanged."""
import os
import exe, fat, game, installer, pictures, story, tables, unpack
def ja(p): return open(os.path.join(game.WORK, 'ja', p), 'rb').read()
def files():
    """{disk: {path: bytes}}"""
    one = {'MCS/' + n: d for n, d in story.build().items()}; one['MAC.EXE'] = exe.patch(tables.program(ja('1/MAC.EXE'))); one.update(tables.build(ja)); return {1: one, **pictures.build(ja), 4: installer.build(ja)}
if __name__ == '__main__':
    for k, new in files().items():
        img = open(os.path.join(game.WORK, f'disk{k}.img'), 'rb').read(); d = fat.Disk(img)
        for p in sorted(new, key=lambda p: len(new[p]) - len(d.read(p))): d.write(p, new[p])     # shrinking files first
        a, b = dict(unpack.fat(img)), dict(unpack.fat(bytes(d.b))); assert a.keys() == b.keys()
        for p in a: assert b[p] == new.get(p, a[p]), p
        used = []
        for p in list(a) + sorted({q.rsplit('/', 1)[0] for q in a if '/' in q}): e = d.find(p); used += d.chain(int.from_bytes(d.b[e + 26:e + 28], 'little'))
        same = bytes(d.b[d.fat:d.rd]) == img[d.fat:d.rd]                          # disk 4: its two FATs already differ in the original, near AUTOEXEC.BAT; ours leaves both alone
        assert same or len(used) == len(set(used)) and d.b[d.fat:d.fat + d.spf * d.bps] == d.b[d.fat + d.spf * d.bps:d.rd], 'disk structure'
        open(os.path.join(game.WORK, f'en{k}.img'), 'wb').write(d.b); print(f'work/en{k}.img: {len(new)} files changed, {len(a)} checked, {d.free() // 1024} KB free')
