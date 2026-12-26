"""English in the pictures: strategy screen (STA.IMG), small words over the logo (MOP.IMG), copyright notice after the staff list (disk 3, GR18.IMG). Letters are our own (from the lead project's labels.py).
python -X utf8 tools/pictures.py OUT.png = look at the result. Nothing else in the pictures changes."""
import os, sys
import numpy as np
import game, img
from PIL import Image
_F = """A .##. #..# #..# #### #..# #..# #..#|B ###. #..# #..# ###. #..# #..# ###.|C .##. #..# #... #... #... #..# .##.|D ###. #..# #..# #..# #..# #..# ###.
E #### #... #... ###. #... #... ####|F #### #... #... ###. #... #... #...|G .##. #..# #... #.## #..# #..# .##.|H #..# #..# #..# #### #..# #..# #..#
I ### .#. .#. .#. .#. .#. ###|L #... #... #... #... #... #... ####|M #...# ##.## #.#.# #.#.# #...# #...# #...#|N #..# ##.# ##.# #.## #.## #..# #..#
O .##. #..# #..# #..# #..# #..# .##.|P ###. #..# #..# ###. #... #... #...|R ###. #..# #..# ###. #.#. #..# #..#|S .### #... #... .##. ...# ...# ###.
T ### .#. .#. .#. .#. .#. .#.|U #..# #..# #..# #..# #..# #..# .##.|Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..|W #...# #...# #...# #.#.# #.#.# ##.## #...#|. . . . . . . #|, .. .. .. .. .. .# #."""
FONT = {g.split()[0]: g.split()[1:] for l in _F.split('\n') for g in l.split('|')}
TALL = {7: range(7), 10: (0, 1, 1, 2, 2, 3, 4, 4, 5, 6), 12: (0, 1, 1, 2, 2, 2, 3, 4, 4, 5, 5, 6)}
def mask(t, font, rows, gap=1, space=4):
    """the text as a table of dots"""
    x = 0; dots = []
    for c in t:
        if c == ' ': x += space; continue
        g = font[c]
        for y, r in enumerate(rows):
            if r < len(g): dots += [(y, x + i) for i, d in enumerate(g[r]) if d == '#']
        x += len(g[0]) + gap
    m = np.zeros((len(rows), x - gap), bool)
    for y, i in dots: m[y, i] = True
    return m
def sta(a):
    a[286:361, 101:192] = 1
    for y, t in ((296, 'DURABILITY'), (314, 'PRODUCTION'), (331, 'CULTURE'), (349, 'TECHNOLOGY')):
        m = mask(t, FONT, TALL[10]); a[y:y + 10, 190 - m.shape[1]:190][m] = 14
    return a
def mop(a):
    m = mask('SUPER DIMENSION FORTRESS', FONT, TALL[12], 3, 6); green = a[30, 300]; y, x = 10, 280 - m.shape[1] // 2
    a[5:28, x - 8:x + m.shape[1] + 8] = 0; a[y:y + 12, x:x + m.shape[1]][m] = green; return a
def warning(a):
    """copyright notice after the staff list: maker and software copyright association (ACCS). The old letters (colour 15) take the colour of the nearest dot beside them"""
    rows = slice(120, 176); t = a[rows].copy(); old = t == 15; ys, xs = np.nonzero(~old)
    for y, x in zip(*np.nonzero(old)): t[y, x] = t[ys[k := np.argmin((ys - y) ** 2 + (xs - x) ** 2)], xs[k]]
    for y, w, gap, space in ((6, 'FAMILY SOFT CO., LTD.', 3, 7), (38, 'ASSOCIATION OF COPYRIGHT FOR COMPUTER SOFTWARE', 1, 5)):
        m = mask(w, FONT, TALL[12], gap, space); x = (320 - m.shape[1]) // 2; t[y:y + 12, x:x + m.shape[1]][m] = 15
    a[rows] = t; return a
def one(b, change): r = change(np.array(img.picture(b))); return img.encode(img.decode(b)[0], r.shape[1] // 8, r.shape[0], img.planes(r))
def build(ja): return {2: {n: one(ja('2/' + n), f) for n, f in (('STA.IMG', sta), ('MOP.IMG', mop))}, 3: {'MAG5/GR18.IMG': one(ja('3/MAG5/GR18.IMG'), warning)}}
if __name__ == '__main__':
    o = build(lambda p: open(os.path.join(game.WORK, 'ja', p), 'rb').read()); s = Image.new('RGB', (1300, 900))
    q = [img.picture(b).convert('RGB') for b in (o[2]['STA.IMG'], o[2]['MOP.IMG'], o[3]['MAG5/GR18.IMG'])]
    s.paste(q[0].crop((95, 260, 415, 400)).resize((640, 280)), (0, 0)); s.paste(q[1], (0, 300)); s.paste(q[2].resize((640, 400), 0), (650, 0)); s.save(sys.argv[1])
