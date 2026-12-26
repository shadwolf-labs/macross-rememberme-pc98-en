"""Our changes to MAC.EXE. Every change keeps the file's length and is only written over the exact original bytes.
_kmid (names: tools/symbols.py; 1FBB:0609) = "give me character number N of this text". The original always takes the two bytes at N x 2, which is only right
for full-width text. The letter-by-letter printer _paku counts real characters, so on half-width text it ran on into whatever stands behind the line.
Ours walks through the text: one byte for a half-width letter, two for a full-width one, nothing behind the end. All-Japanese text prints as before."""
HEADER = 0x3200
KMID_OLD = bytes.fromhex('558bec8b460ed1e0c45e0a03d8268a07c45e062688078b460ed1e0c45e0a03d8268a4701c45e0626884701c45e0626c64702005dcb')
KMID_NEW = bytes.fromhex(
    '558bec1e5657'      # push bp / mov bp,sp / push ds, si, di
    'c47e06c5760a'      # les di,[bp+6] target / lds si,[bp+0A] text
    '8b4e0efc'          # mov cx,[bp+0E] number / cld
    'ac'                # next: lodsb
    '8ae080f42080eca180fc3cb400'   # mov ah,al / xor ah,20 / sub ah,A1 / cmp ah,3C: below = first half of a full-width character / mov ah,0
    '7303'              # jnc single
    '8a2446'            # mov ah,[si] / inc si
    '0ac07403'          # single: or al,al / jz store (end of the text)
    '4979e6'            # dec cx / jns next
    'ab26c60500'        # store: stosw / mov byte es:[di],0
    '5f5e1f5dcb')       # pop di, si, ds, bp / retf
# Credit: _m_menu prints "SELECT" (0A50:0BE3); ours is followed by a cursor command and the credit in the lowest line. It stands at DS:7E8D, in place of two messages
# of _a_disk, which only the never used _demo calls. (Tried first and dropped: a taller "Remember me" picture; the copy routine _gp ran out of memory.)
DATA = HEADER + 0x29430
CREDIT_OLD = b'Disk[%1d]\x82\xf0Drive[B]\x82\xc9\x82\xa2\x82\xea\x82\xc4\0'
CREDIT_NEW = b'SELECT\x1b[25;27H\x1b[37mTranslation by shadwolf-labs\0'
CHANGES = [(HEADER + 0x1fbb0 + 0x609, KMID_OLD, KMID_NEW.ljust(len(KMID_OLD), b'\x90')), (HEADER + 0xa500 + 0xbe3, b'\xb8\xcf\x66', b'\xb8\x8d\x7e')]
def patch(b):
    b = bytearray(b)
    for at, old, new in CHANGES:
        assert len(old) == len(new) and b[at:at + len(old)] == old, f'MAC.EXE is not the expected one at {at:x}'
        b[at:at + len(old)] = new
    p = DATA + 0x7e8d; assert b[p:p + len(CREDIT_OLD)] == CREDIT_OLD and len(CREDIT_NEW) <= 0x7ec2 - 0x7e8d; b[p:p + len(CREDIT_NEW)] = CREDIT_NEW
    return bytes(b)
