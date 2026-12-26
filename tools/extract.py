"""All scene texts (disk 1, MCS/) -> work/script.tsv: file, line number, speaker, Japanese ("|" between lines).
A scene file is plain Shift-JIS text: lines of numbers are commands; command 1 = speech, followed by the speaker's name and N lines of text.
N is the 3rd number in S / SC files (4 numbers a line) and the 5th in SO / VV files (6 numbers a line); the last number is a time.
TT files are plain text without commands."""
import os, re
import game
def lines(p): return open(p, 'rb').read().decode('cp932').replace('\x1a', '').split('\r\n')
def scene(n, l):
    at = 4 if n[:2] in ('SO', 'VV') else 2; i = 0; odd = []
    while i < len(l):
        q = l[i].split(); i += 1
        if not q: continue
        if not all(re.fullmatch('[0-9]+', x) for x in q): odd.append(i); yield i, '?', l[i - 1]; continue   # a line too many: see NOTES
        if q[0] == '1': k = int(q[at]); yield i + 1, l[i], '|'.join(l[i + 1:i + 1 + k]); i += 1 + k
    if odd: print(n, 'text where a command is expected, line', odd)
if __name__ == '__main__':
    d = os.path.join(game.WORK, 'ja', '1', 'MCS'); out = []
    for n in sorted(os.listdir(d)):
        if n.endswith('.BAK'): continue
        l = lines(os.path.join(d, n))
        out += [(n, 1, '', '|'.join(l).strip('|'))] if n.startswith('TT') else [(n, *r) for r in scene(n, l)]
    open(os.path.join(game.WORK, 'script.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(map(str, r)) for r in out))
    print(len(out), 'texts,', sum(len(re.sub(r'[|\s]', '', r[3])) for r in out), 'characters,', len({r[2] for r in out}), 'names')
