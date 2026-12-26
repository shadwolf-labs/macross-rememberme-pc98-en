"""Trial disk: English in the opening, the first chapter introduction and the first story and battle scenes. -> work/trial.img (fixed MAC.EXE), work/trial-nofix.img (original MAC.EXE)
Only works because every file stays inside its own 1 KB blocks on the disk; the real build tool comes with milestone 2. Trial wording, not the final translation."""
import os, struct
import exe, game
J = os.path.join(game.WORK, 'ja', '1')
def scene(name, changes):
    """changes: line number (from 0) of a command -> (speaker, lines)"""
    l = open(os.path.join(J, 'MCS', name), 'rb').read().split(b'\r\n'); at = 2 if name[1] != 'O' and name[0] != 'V' else 4
    for i in sorted(changes, reverse=True):
        q = l[i].split(); n = int(q[at]); assert q[0] == b'1'; who, t = changes[i]; q[at] = str(len(t)).encode()
        l[i:i + 2 + n] = [b' '.join(q), who.encode('ascii')] + [x.encode('ascii') for x in t]
    return b'\r\n'.join(l)
def put(img, name, old, new):
    """same place on the disk, new length in the directory"""
    p = img.index(old); room = -(-len(old) // 1024) * 1024; assert len(new) <= room, name
    d, _, x = name.partition('.'); e = img.index((d.ljust(8) + x.ljust(3)).encode()); img[p:p + room] = new.ljust(room, b'\0'); struct.pack_into('<I', img, e + 28, len(new))
NEW = {
    'SO0000': scene('SO0000', {0: ('Britai', ['Das dacan de:zalug?', "(So that ship isn't one of ours?)"]),
                               4: ('Exsedol', ['Sa. utomikes', '(Yes, sir. Please take a look.)'])}),
    'TT01': b'\r\n'.join([b'In 1999 a giant alien object fell to Earth.', b'Mankind united under the Earth Unified Government, and', b'the object was reborn as SDF-1 Macross, the super-',
                          b'dimensional fortress. At its launching ceremony war', b'with the aliens began, and the Macross forced a fold.', b'            The year is 2009.', b'']),
    'VV01': scene('VV01', {4: ('Misa Hayase, Macross flight control', ['...Fold complete. Our present position is...', 'the orbit of Pluto?']),
                           9: ('Bruno J. Global, captain of the Macross', ["Impossible! We were supposed to come out", "in orbit around Mars!"])}),
    'SC0100': scene('SC0100', {2: ('Lt. Hayase', ['Delta 1 to Armd 1. All', 'Valkyrie squadrons,', 'stand by for launch.'])}),
}
if __name__ == '__main__':
    b = open(os.path.join(game.WORK, 'disk1.img'), 'rb').read(); m = open(os.path.join(J, 'MAC.EXE'), 'rb').read()
    for out, prog in (('trial.img', exe.patch(m)), ('trial-nofix.img', m)):
        img = bytearray(b); put(img, 'MAC.EXE', m, prog)
        for n, d in NEW.items(): put(img, n, open(os.path.join(J, 'MCS', n), 'rb').read(), d)
        open(os.path.join(game.WORK, out), 'wb').write(img); print('work/' + out)
