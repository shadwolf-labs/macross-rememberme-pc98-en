"""English of everything outside the scenes: text/program.tsv (MAC.EXE), data.tsv (MAC.DAT, PILOT.DAT, FS01.DAT and the two saved games on the disk, DT01/02.DAT), staff.txt (STA). Texts that do not fit stop the build.
The game reads the names in the data files up to the first space, so spaces inside names are written as character A0, which it shows as a blank."""
import os, re
import exe, game
DATA = exe.HEADER + 0x29430          # start of the data segment in MAC.EXE
def rows(n):
    for i, l in enumerate(open(os.path.join(game.ROOT, 'text', n), encoding='utf-8'), 1):
        if l.strip() and l[0] != '#': a, b = l.rstrip('\n').split('\t'); assert b.isascii(), (n, i); yield i, a, b
def program(b):
    b = bytearray(b); bad = []
    for i, a, t in rows('program.tsv'):
        p = DATA + int(a, 16); old = bytes(b[p:b.index(0, p)]); new = t.encode()
        if len(new) > len(old): bad.append(f'program.tsv:{i}: {len(new)} letters, room for {len(old)}: {t}'); continue
        if re.findall(rb'%\S*?[ds]', old) != re.findall(rb'%\S*?[ds]', new): bad.append(f'program.tsv:{i}: % codes differ: {old} {t}')
        b[p:p + len(old)] = new.ljust(len(old))
    if bad: raise SystemExit('\n'.join(bad))
    return bytes(b)
SQUAD = {'統合軍': 'U.N.'}           # as the name of the first squad there is room for 6 letters only (the side itself has 9)
def names(b, whole, part=0, squads=False):
    """whole = longest name allowed, as a function of the line before; part = width of the weapon names at the start of a line"""
    en = {a: t for _, a, t in rows('data.tsv')}; out = []; prev = ''
    for l in b.decode('cp932').split('\r\n'):
        k = l.strip(); t = SQUAD.get(k, en.get(k)) if squads else en.get(k); w = None
        if t is not None: n = whole(prev); assert len(t) <= n, (k, t, n); l = (t.rjust(6) if squads == 'save' else t).replace(' ' if squads != 'save' else '\0', '\xa0')
        elif part and re.match(r'.+ +\d+ +\d+ +\d+ +\d+ +\d', l) and not l.startswith(' '):
            x = l.encode('cp932'); w = x[:part].decode('cp932').strip(); t = en.get(w, w); assert t.isascii() and len(t) <= part, w; l = t.replace(' ', '\xa0').ljust(part) + x[part:].decode('cp932')
        if not out and part: out.append(l); continue                     # heading of MAC.DAT for the makers, never shown
        assert re.fullmatch('[\x00-\x7f\xa0]*', l), l
        prev = k; out.append(l)
    return b'\xa0'.join(x.encode('cp932') for x in '\r\n'.join(out).split('\xa0'))
def staff(old):
    l = open(os.path.join(game.ROOT, 'text', 'staff.txt'), encoding='ascii').read().split('\n')[:-1]; o = old.decode('cp932').replace('\x1a', '').rstrip().split('\r\n')
    assert len(l) == len(o) and max(map(len, l)) <= 46, (len(l), len(o), max(map(len, l))); return old.replace('\r\n'.join(o).encode('cp932'), '\r\n'.join(l).encode())
def build(ja):
    return {'MAC.DAT': names(ja('1/MAC.DAT'), lambda p: 24 if not p else 6, 7), 'PILOT.DAT': names(ja('1/PILOT.DAT'), lambda p: 12),
            'FS01.DAT': names(ja('1/FS01.DAT'), lambda p: 6, squads=True),
            **{f'DT0{i}.DAT': names(ja(f'1/DT0{i}.DAT'), lambda p: 6, squads='save') for i in (1, 2)}, 'STA': staff(ja('1/STA'))}
