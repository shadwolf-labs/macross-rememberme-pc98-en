"""The game's pictures (.IMG). decode(bytes) -> (screen position, width in bytes, height, 4 planes blue/red/green/bright as bytes, row by row); encode() = the reverse.
Format: 3 words (position in screen memory, width-1 in bytes, height-1); then the planes one after the other, each column by column from top to bottom; every byte is
stored XORed with the one before; 0 = the byte before is repeated, followed by how often (one byte, or 0 and a word)."""
import struct
def decode(b):
    pos, w, h = struct.unpack('<3H', b[:6]); w += 1; h += 1; n = w * h * 4; out = bytearray(); p = 6; v = 0
    while len(out) < n:
        if p >= len(b): out += bytes(n - len(out)); break
        c = b[p]; p += 1
        if c: v ^= c; out.append(v); continue
        k = b[p]; p += 1
        if not k: k = struct.unpack('<H', b[p:p + 2])[0]; p += 2
        out += bytes([v]) * k
    pl = []
    for q in range(4): s = out[q * w * h:(q + 1) * w * h]; pl.append(bytes(s[x * h + y] for y in range(h) for x in range(w)))
    return pos, w, h, pl
def encode(pos, w, h, planes):
    s = bytes(p[y * w + x] for p in planes for x in range(w) for y in range(h)); o = bytearray(struct.pack('<3H', pos, w - 1, h - 1)); v = i = 0
    while i < len(s):
        if s[i] != v: o.append(s[i] ^ v); v = s[i]; i += 1; continue
        k = i
        while k < len(s) and s[k] == v and k - i < 0xffff: k += 1
        o += bytes([0, k - i]) if k - i < 256 else b'\0\0' + struct.pack('<H', k - i); i = k
    return bytes(o)
def picture(b, pal=None):
    """as an image with colour numbers 0-15"""
    from PIL import Image
    import numpy as np
    _, w, h, pl = decode(b); a = sum(np.unpackbits(np.frombuffer(p, 'u1').reshape(h, w), axis=1).astype('u1') << i for i, p in enumerate(pl)); im = Image.fromarray(a, 'P')
    im.putpalette(pal or [x for i in range(16) for x in ((255 if i & 8 else 170) * (i >> 1 & 1), (255 if i & 8 else 170) * (i >> 2 & 1), (255 if i & 8 else 170) * (i & 1))]); return im
def planes(im):
    import numpy as np
    a = np.array(im); return [np.packbits(a >> i & 1, axis=1).tobytes() for i in range(4)]
