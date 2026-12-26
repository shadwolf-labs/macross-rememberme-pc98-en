"""test-only: selfclick.py IN.img OUT.img = the same disk with a mouse that clicks by itself at 320,345, for an emulator that gets no mouse on the hidden desktop"""
import sys, fat
P = 0xd6b1                                     # _mouse_get
A = 0x231
# the two bytes at 0237 are adjusted by DOS when it loads the program: they stay the operand of a harmless mov ax
def code(x, but=0, y=0, end=0):
    c = bytearray(bytes.fromhex('c8000000 90 b84329 8a4606 3c03')); j = lambda t: bytes([(t - len(c) - 2) & 255])
    c += b'\x74' + j(but); c += b'\x3c\x01'; c += b'\x74' + j(y); c += b'\xb8\x40\x01'; c += b'\xeb' + j(end)
    y = len(c); c += b'\xb8\x59\x01'; c += b'\xeb' + j(end); but = len(c); w = (A + x).to_bytes(2, 'little')
    c += b'\x2e\xff\x06' + w + b'\x2e\xa1' + w + b'\xc1\xe8\x06\x25\x01\x00'; end = len(c); c += b'\xc9\xcb'; x = len(c); c += b'\0\0'; return c, (x, but, y, end)
c, t = code(0); c, _ = code(*t)          # kind 3 = buttons (bit 6 of a counter), 1 = y, else x
assert len(c) <= 0x3a
d = fat.Disk(open(sys.argv[1], 'rb').read()); e = bytearray(d.read('MAC.EXE')); assert e[P:P + 4] == b'\xc8\0\0\0'; e[P:P + len(c)] = c
d.write('MAC.EXE', bytes(e)); open(sys.argv[2], 'wb').write(d.b)
if __name__ == '__main__' and '-l' in sys.argv:
    import capstone
    for i in capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_16).disasm(bytes(c), 0x231): print(hex(i.address), i.mnemonic, i.op_str)
