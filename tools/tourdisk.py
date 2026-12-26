"""test-only disks work/en_tKK.img: start in chapter KK, planning and both turns skipped, every battle won (the message follows the kind of goal)"""
import sys
sys.path.insert(0,'tools')
import fat
b=open('work/en1.img','rb').read()
for k in map(int,sys.argv[1:]):
    d=fat.Disk(b); e=bytearray(d.read('MAC.EXE')); seg=lambda s,o:0x3200+s*16+o
    def put(a,old,new): assert e[a:a+len(old)]==old,(hex(a),bytes(e[a:a+8])); e[a:a+len(new)]=new
    put(seg(0xa50,0x99),b'\xc6\x06\xec\xeb\x01',b'\xc6\x06\xec\xeb'+bytes([k]))
    i=-1
    while (i:=e.find(b'\xc6\x06\xec\xeb\x01',i+1))>=0: e[i+4]=k; print(hex(i))
    for s,o in ((0xcdf,0xbd2),(0x1757,5),(0x1d44,0x989)): put(seg(s,o),b'\x55\x8b\xec',b'\xcb')
    c=bytes.fromhex('33f6 a0adeb bf0500 c746f80000 3c01 740f bf0100 c646f802 3c02 7404 c646f801'); o=0xe5e; j=o+len(c)
    # targets of the two short jumps = the long jump behind them
    c=bytearray(c); p=c.index(b'\x3c\x01\x74'); c[p+3]=len(c)-(p+4); q=c.index(b'\x3c\x02\x74'); c[q+3]=len(c)-(q+4)
    put(seg(0xa50,o),b'\xa0\x92\xdf',bytes(c)+b'\xe9'+((0xf4c-(j+3))&0xffff).to_bytes(2,'little'))
    d.write('MAC.EXE',bytes(e)); open(f'work/en_t{k:02d}.img','wb').write(d.b)
# second kind (work/en_uKK.img with work/en2u.img): no disk question, drive B = disk 2 + the seven extra pictures of disk 3
import struct,os
D3=fat.Disk(open('work/en3.img','rb').read())
d=fat.Disk(open('work/en2.img','rb').read()); e0=d.find('MAG5/GR01.IMG')
for n in (8,9,10,11,12,13,18):
    p=e0
    while d.b[p] not in (0,0xe5): p+=32
    assert (p-d.data)//d.cb==(e0-d.data)//d.cb
    d.b[p:p+32]=d.b[e0:e0+32]; d.b[p:p+8]=b'GR%02d    '%n; struct.pack_into('<HI',d.b,p+26,0,0); d.write(f'MAG5/GR{n:02d}.IMG',D3.read(f'MAG5/GR{n:02d}.IMG'))
open('work/en2u.img','wb').write(d.b)
for k in map(int,sys.argv[1:]):
    d=fat.Disk(open(f'work/en_t{k:02d}.img','rb').read()); e=bytearray(d.read('MAC.EXE')); a=0x3200+0x19320; assert e[a:a+3]==b'\x55\x8b\xec'; e[a]=0xcb; d.write('MAC.EXE',bytes(e)); open(f'work/en_u{k:02d}.img','wb').write(d.b)
