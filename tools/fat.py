"""Writes files into a FAT12 floppy image (a bytearray): frees the old blocks, allocates new ones, both FATs, directory entry. Files keep their date."""
import struct
class Disk:
    def __init__(s, img):
        s.b = bytearray(img); s.bps, s.spc, s.res, s.nf, s.root, s.tot, _, s.spf = struct.unpack('<HBHBHHBH', s.b[11:24])
        s.fat = s.res * s.bps; s.rd = s.fat + s.nf * s.spf * s.bps; s.data = s.rd + s.root * 32; s.cb = s.bps * s.spc; s.n = (s.tot * s.bps - s.data) // s.cb + 2
    def get(s, c): v = struct.unpack_from('<H', s.b, s.fat + c * 3 // 2)[0]; return v >> 4 if c & 1 else v & 0xfff
    def set(s, c, x):
        for f in range(s.nf):
            p = s.fat + f * s.spf * s.bps + c * 3 // 2; v = struct.unpack_from('<H', s.b, p)[0]; struct.pack_into('<H', s.b, p, v & 0xf | x << 4 if c & 1 else v & 0xf000 | x)
    def chain(s, c):
        o = []
        while 2 <= c < 0xff0: o.append(c); c = s.get(c)
        return o
    def at(s, c): return s.data + (c - 2) * s.cb
    def free(s): return sum(s.get(c) == 0 for c in range(2, s.n)) * s.cb
    def find(s, path):
        spots = range(s.rd, s.data, 32)
        for i, part in enumerate(path.split('/')):
            a, _, x = part.partition('.'); key = (a.ljust(8) + x.ljust(3)).encode('cp932')
            e = next((p for p in spots if s.b[p:p + 11] == key), None)
            if e is None: raise KeyError(path)
            c = struct.unpack_from('<H', s.b, e + 26)[0]; spots = [q for k in s.chain(c) for q in range(s.at(k), s.at(k) + s.cb, 32)]
        return e
    def read(s, path): e = s.find(path); c, z = struct.unpack_from('<HI', s.b, e + 26); return b''.join(bytes(s.b[s.at(k):s.at(k) + s.cb]) for k in s.chain(c))[:z]
    def write(s, path, d):
        e = s.find(path); old = s.chain(struct.unpack_from('<H', s.b, e + 26)[0]); need = -(-len(d) // s.cb); new = old[:need]
        for c in old[need:]: s.set(c, 0)
        if need > len(new): new += [c for c in range(2, s.n) if s.get(c) == 0][:need - len(new)]
        if len(new) < need: raise SystemExit(f'disk full: {path}')
        for i, c in enumerate(new): s.set(c, new[i + 1] if i + 1 < need else 0xfff); s.b[s.at(c):s.at(c) + s.cb] = d[i * s.cb:(i + 1) * s.cb].ljust(s.cb, b'\0')
        struct.pack_into('<HI', s.b, e + 26, new[0] if new else 0, len(d))
