"""Original disk zips -> work/disk1.img ... disk4.img (plain disk images, DOSBox-X boots them) and work/ja/1..4 (each disk's files)"""
import os, struct, zipfile
import game
def vfd(b):
    """.fdd ("VFD1.00") -> plain disk image. Table at DC: 160 tracks x 26 sectors x 12 bytes: track, head, sector, size, fill byte, 3 flags, position (FFFFFFFF = only fill bytes)"""
    out = {}
    for t in range(160):
        for s in range(26):
            o = 0xdc + (t * 26 + s) * 12; c, h, r, n, d = b[o:o + 5]; at = struct.unpack('<I', b[o + 8:o + 12])[0]
            if c < 255 and n < 8: out[t, r] = bytes([d]) * (128 << n) if at == 0xffffffff else b[at:at + (128 << n)]
    return b''.join(out[k] for k in sorted(out))
def fat(b):
    """(path, data) of every file on a FAT12/16 volume"""
    bps, spc, res, nf, root, tot, _, spf = struct.unpack('<HBHBHHBH', b[11:24]); tot = tot or struct.unpack('<I', b[32:36])[0]
    f = b[res * bps:(res + spf) * bps]; rd = (res + nf * spf) * bps; data = rd + root * 32; f16 = (tot - data // bps) // spc >= 4085
    def chain(c):
        o = b''
        while 2 <= c < (0xfff0 if f16 else 0xff0):
            o += b[data + (c - 2) * spc * bps:data + (c - 1) * spc * bps]
            v = struct.unpack('<H', f[c * 2:c * 2 + 2] if f16 else f[c * 3 // 2:c * 3 // 2 + 2])[0]; c = v if f16 else v >> 4 if c & 1 else v & 0xfff
        return o
    def walk(d, p):
        for i in range(0, len(d), 32):
            e = d[i:i + 32]
            if not e[0]: return
            if e[0] in (0xe5, 0x2e) or e[11] & 8: continue
            n = e[:8].decode('cp932').rstrip() + ('.' + e[8:11].decode('cp932').rstrip() if e[8:11].strip() else '')
            c, z = struct.unpack('<HI', e[26:32])
            if e[11] & 16: yield from walk(chain(c), p + n + '/')
            else: yield p + n, chain(c)[:z]
    yield from walk(b[rd:data], '')
if __name__ == '__main__':
    assert len(game.ZIPS) == 4, 'disk zips not found'
    for k, p in enumerate(game.ZIPS, 1):
        z = zipfile.ZipFile(p); b = vfd(z.read(z.namelist()[0])); n = 0; os.makedirs(game.WORK, exist_ok=True); open(os.path.join(game.WORK, f'disk{k}.img'), 'wb').write(b)
        for f, d in fat(b): o = os.path.join(game.WORK, 'ja', str(k), f); os.makedirs(os.path.dirname(o), exist_ok=True); open(o, 'wb').write(d); n += 1
        print('disk', k, n, 'files')
