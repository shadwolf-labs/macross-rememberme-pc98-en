"""test-only disks: all story scenes (work/en_v0-3.img) or battle scenes (en_s0-2.img) in a row, to film them with emu.py watch"""
import sys,os
sys.path.insert(0,'tools')
import fat,story
b=open('work/en1.img','rb').read(); S=story.build()
def cat(ns):
    o=[]
    for n in ns:
        for l in S[n].decode().replace('\x1a','').split('\r\n'):
            if l.startswith('9 9') or not l.strip(): continue
            o.append(l)
    return o
vv=sorted(n for n in S if n[:2]=='VV'); sc=sorted(n for n in S if n[:2]=='SC')
import math
h=lambda L,k:[x for x in L if len(L)*k//P<=L.index(x)<len(L)*(k+1)//P]
P=4
for k in range(4):
    d=fat.Disk(b); o=cat(h(vv,k)); d.write('MCS/VV01','\r\n'.join(o+['9 99 99 99 9 9','']).encode()); open(f'work/en_v{k}.img','wb').write(d.b); print('v',k,h(vv,k)[0],h(vv,k)[-1],sum(l.startswith('1 ') for l in o))
P=3
for k in range(3):
    d=fat.Disk(b); o=cat(h(sc,k)); d.write('MCS/SC0100','\r\n'.join(o+['9 99 99 9','']).encode()); open(f'work/en_s{k}.img','wb').write(d.b); print('s',k,h(sc,k)[0],h(sc,k)[-1],sum(l.startswith('1 ') for l in o))
