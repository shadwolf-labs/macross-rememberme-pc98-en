"""MAC.EXE still holds the makers' debugger data (Turbo Debugger): the real names of its functions and variables.
python -X utf8 tools/symbols.py            all names with their addresses (segment:offset; file position = segment x 16 + offset + 3200h)
python -X utf8 tools/symbols.py _mcs ...   readable program listing of these functions (needs: pip install capstone)
python -X utf8 tools/symbols.py who _paku  which functions call this one
Texts are read from work/ja: run unpack.py first."""
import bisect, os, struct, sys
import game
b = open(os.path.join(game.WORK, 'ja', '1', 'MAC.EXE'), 'rb').read(); H, END, DS = 0x3200, 0x3b496, 0x2943
im, d = b[H:END], b[END:]
nsize, _, _, _, nsym, nglob = struct.unpack('<IHHHHH', d[4:18]); names = [''] + d[-nsize:].decode('latin1').split('\0')
S = []                                                                    # name, segment, offset; records of 9 bytes from 30h: name, type, offset, segment, flags
for i in range(nglob): n, _, o, s, _ = struct.unpack('<HHHHB', d[0x30 + i * 9:0x39 + i * 9]); S.append((names[n], s, o))
code = sorted((s * 16 + o, n) for n, s, o in S if 0x92a <= s < DS); lin = dict(code); data = sorted((o, n) for n, s, o in S if s == DS and n)
where = {n: (s, o) for n, s, o in S}
def text(o):
    e = im.find(b'\0', DS * 16 + o)
    try: t = im[DS * 16 + o:e].decode('cp932')
    except UnicodeDecodeError: return ''
    return repr(t) if 0 < len(t) < 80 and t.isprintable() else ''
def variable(o):
    i = bisect.bisect(data, (o, '~')) - 1
    return f'{data[i][1]}+{o - data[i][0]:x}' if i >= 0 and 0x6534 <= o < 0xecb0 else ''
def listing(name):
    from capstone import Cs, CS_ARCH_X86, CS_MODE_16
    s, o = where[name]; a = s * 16 + o; i = bisect.bisect(code, (a, '~')); end = code[i][0] if i < len(code) else a + 0x400
    print(f'--- {name} {s:04X}:{o:04X}, file position {a + H:x}, {end - a:x} bytes')
    for x in Cs(CS_ARCH_X86, CS_MODE_16).disasm(im[a:end], o):
        c = ''; ops = [int(p, 16) for p in x.op_str.replace('[', ' ').replace(']', ' ').replace(',', ' ').split() if p.startswith('0x')]
        if x.bytes[0] == 0x9a: q, t = struct.unpack('<HH', bytes(x.bytes[1:5])); c = lin.get(t * 16 + q, '?')
        elif x.mnemonic == 'call' and ops: c = lin.get(s * 16 + ops[0], '')
        elif ops and 'bp' not in x.op_str: c = (text(ops[-1]) if x.mnemonic == 'mov' and '[' not in x.op_str and ops[-1] >= 0x6534 else '') or variable(ops[-1])
        print(f'{x.address:04x} {x.bytes.hex():<14} {x.mnemonic} {x.op_str}' + (f'   ; {c}' if c else ''))
def callers(name):
    s, o = where[name]; far = b'\x9a' + struct.pack('<HH', o, s); r = {}
    for i in range(0x92a0, 0x29430):
        if im[i:i + 5] == far or im[i - 1:i + 1] == b'\x0e\xe8' and i + 3 + struct.unpack('<h', im[i + 1:i + 3])[0] == s * 16 + o:
            n = code[bisect.bisect(code, (i, '~')) - 1][1]; r[n] = r.get(n, 0) + 1
    print(name, 'is called by', ', '.join(f'{n} ({k}x)' for n, k in r.items()) or 'nobody')
if __name__ == '__main__':
    if sys.argv[1:2] == ['who']: [callers(n) for n in sys.argv[2:]]
    elif sys.argv[1:]: [listing(n) for n in sys.argv[1:]]
    else:
        for n, s, o in S: print(f'{s:04X}:{o:04X} {n}')
