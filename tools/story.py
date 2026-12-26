"""English of the scenes (text/story/*.txt) -> scene files of the game.
Text file: "=NAME" starts a scene file, "N text" is its Nth speech; "/" = new line by hand, otherwise lines break by themselves.
TT files (chapter introductions, endings): one text; "^" = the centred last line. "=TT13" followed by "=TT12" = same text as TT12.
Speakers come from text/names.tsv. Limits are checked: anything that does not fit stops the build."""
import glob, os, re, sys, textwrap
import game
MCS = os.path.join(game.WORK, 'ja', '1', 'MCS'); T = os.path.join(game.ROOT, 'text')
def read():
    out = {}; last = None
    for p in sorted(glob.glob(os.path.join(T, 'story', '*.txt'))):
        for n, l in enumerate(open(p, encoding='utf-8'), 1):
            l = l.rstrip('\n')
            if not l or l[0] == '#': continue
            if l[0] == '=':
                if last and not out[last]: out[last] = l[1:]; last = None        # same text as another file
                else: last = l[1:]; assert last not in out, last; out[last] = {}
                continue
            k, t = l.split(' ', 1); assert int(k) == len(out[last]) + 1, f'{p}:{n} number'; assert t.isascii(), f'{p}:{n} letters'; out[last][int(k)] = t
    return {k: out[v] if isinstance(v, str) else v for k, v in out.items()}
def names(): return dict(l.rstrip('\n').split('\t') for l in open(os.path.join(T, 'names.tsv'), encoding='utf-8') if '\t' in l)
def wrap(t, w): return [x for p in t.split('/') for x in (textwrap.wrap(p, w, break_on_hyphens=False) or [''])]
def intro(name, t):
    if int(name[2:]) >= 18: l = t.split('/'); assert len(l) <= 15 and max(map(len, l)) <= 46, (name, len(l), max(map(len, l))); return l + [''] * (15 - len(l))
    a, _, b = t.partition('^'); l = wrap(a, 54); n = 5 if b else 6
    if len(l) > n: sys.exit(f'{name}: {len(l)} lines, room for {n}')
    return l + [''] * (n - len(l)) + ([b.center(54).rstrip()] if b else [])
def speeches(l):
    """scene file as [command line, speaker, text lines] / [command line]; the numbers in the file are not always right, so blocks are found by their look"""
    out = []
    for x in l:
        if re.fullmatch(r'[0-9 ]+', x) or not x.strip() and (not out or len(out[-1]) < 2): out.append([x])
        else: out[-1].append(x)
    return out
def scene(name, en, nm):
    l = open(os.path.join(MCS, name), 'rb').read().decode('cp932'); tail = '\x1a' if '\x1a' in l else ''; l = l.split('\x1a')[0].split('\r\n')
    big = name[:2] in ('SO', 'VV'); at, w = (4, 48) if big else (2, 22); out = []; k = 0; cut = 0
    for b in speeches(l):
        if len(b) == 1: out += b; continue
        k += 1; q = b[0].split(); who = nm[b[1].strip('\u3000 ')]; t = wrap(en[k], w); assert len(who) <= w, who
        if big and len(t) > 3: sys.exit(f'{name} {k}: {len(t)} lines of 3: {en[k]}')
        for i in range(0, len(t), 3):
            p = t[i:i + 3]; q[at] = str(len(p)); q[-1] = str(max(int(b[0].split()[-1]), {1: 3, 2: 5, 3: 6}[len(p)])); out += [' '.join(q), who] + p; cut += i > 0
    if k != len(en): sys.exit(f'{name}: {len(en)} texts for {k} speeches')
    return ('\r\n'.join(out) + tail).encode('ascii'), cut
def build():
    """{file name: bytes}"""
    nm = names(); out = {}; cuts = 0
    for name, en in read().items():
        if name.startswith('TT'): out[name] = ('\r\n'.join(intro(name, en[1])) + '\r\n').encode('ascii')
        else: out[name], c = scene(name, en, nm); cuts += c
    left = {n for n in os.listdir(MCS) if not n.endswith('.BAK') and n not in out and re.search(rb'[\x80-\xff]', open(os.path.join(MCS, n), 'rb').read())}
    assert left == {'S0100', 'S0101', 'S0102'}, left                          # these three are never used by the game (old versions of SC0100...)
    print(len(out), 'scene files,', cuts, 'speeches go on in a second box'); return out
if __name__ == '__main__': build()
