"""Scripted, invisible runs of the private Neko Project 21/W copy (captures/np21w, hidden desktop, no sound).

  python -X utf8 tools/np21.py NAME DISK1 DISK2 STEP    (or a hard disk image X.hdi and - in place of the two) [STEP ...]

Writes to captures/runs/NAME/. The disks are copied there first: the game may write to them, the originals stay as they are.
Steps: wait:S | shot:NAME | every:S:N:NAME (N screenshots S seconds apart) | key:K[*n] (Enter Esc Space Up Down Left
Right Home Tab F1-F10, N0-N9 = number pad, letters, digits) | tap:K[@SECONDS] (short press, default 0.02) | save:N / load:N (save state 0-9)
Machine ROMs, supplied by the user, go in captures/np21w/ (bios.rom, font.rom, sound.rom). Without them the emulator
uses its own stand-in BIOS. Environment SND=2 (PC-9801-26K) or 4 (86) fits a sound board, still at volume 0;
NOSNDROM=1 leaves sound.rom out; INI="key=value;key=value" adds emulator settings;
CORE=np2x64w uses the simpler PC-9801 emulator (286 processor) instead of np21x64w. Several runs with different NAMEs may go at the same time."""
import ctypes, ctypes.wintypes as wt, os, shutil, sys, time, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'capture'))
import game, hidden_desktop as hd
from PIL import Image
user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
ctypes.windll.shcore.SetProcessDpiAwareness(2)          # real pixels: display scaling would shrink the screenshots
for f in (user32.GetDC, gdi32.CreateCompatibleDC, gdi32.CreateCompatibleBitmap): f.restype = ctypes.c_void_p
EMU = os.path.join(game.ROOT, 'captures', 'np21w'); RUNS = os.path.join(game.ROOT, 'captures', 'runs')
VK = dict(ENTER=13, ESC=27, SPACE=32, LEFT=37, UP=38, RIGHT=39, DOWN=40, HOME=36, TAB=9, **{f'F{i}': 111 + i for i in range(1, 11)})
VK.update({f'N{i}': 96 + i for i in range(10)})   # number pad
EXT = {36, 37, 38, 39, 40}
# READONLY: never writes settings back. Sound board none and all volumes 0. backgrnd=0: keeps running without focus.
INI = """[NekoProject21]
READONLY=true
pc_model=VX
clk_base=2457600
clk_mult=8
DIPswtch=3e 73 7b
MEMswtch=48 05 04 00 01 00 00 6e
ExMemory=1
USE_BIOS=true
STATSAVE=true
SNDboard=0
BEEP_vol=0
volume_M=0
volume_F=0
volume_S=0
volume_A=0
volume_P=0
volume_R=0
volume_V=0
Seek_Snd=false
backgrnd=0
DispSync=true
s_NOWAIT=false
SkpFrame=1
skipline=false
comfirm_=false
e_resume=false
DRAWTYPE=0
"""
class BIH(ctypes.Structure):
    _fields_ = [('size', wt.DWORD), ('w', wt.LONG), ('h', wt.LONG), ('planes', wt.WORD), ('bits', wt.WORD),
                ('rest', wt.DWORD * 6)]

class Emu:
    def __init__(self, name, disks):
        self.out = os.path.join(RUNS, name); os.makedirs(self.out, exist_ok=True)
        core = os.environ.get('CORE', 'np21x64w'); exe = os.path.join(self.out, core + '.exe')           # own folder and window class per run
        for f in os.listdir(EMU):
            if f.lower() == 'sound.rom' and os.environ.get('NOSNDROM'): continue
            if f.lower().endswith(('.exe', '.rom', '.bmp')): shutil.copy2(os.path.join(EMU, f), self.out)
        wid = 'H' + '%02X' % (zlib.crc32(name.encode()) & 255)
        own = {x.partition('=')[0] for x in os.environ.get('INI', '').split(';')}; base = '\n'.join(l for l in INI.split('\n') if l.partition('=')[0] not in own or not l)
        ini = os.path.join(self.out, 'np21x64w.ini'); open(ini, 'w').write(base.replace('Project21', 'Project21' if '21' in core else 'ProjectII').replace('SNDboard=0', 'SNDboard=' + os.environ.get('SND', '0')) + os.environ.get('INI', '').replace(';', '\n') + '\n' + f'np2winid={wid}\n')
        copies = []
        for i, d in enumerate((x for x in disks if x != '-'), 1):
            c = os.path.join(self.out, f'drive{i}' + os.path.splitext(d)[1].replace('.img', '.hdm')); shutil.copyfile(d, c); copies.append(c)
        for c in [c for c in copies if c.endswith('.hdi')]: open(ini, 'a').write(f'HDD1FILE={c}\n'); copies.remove(c)
        self.p = hd.HiddenProcess([exe, '/i' + ini] + copies, cwd=self.out); self.hwnd = None
        end = time.time() + 15
        while not self.hwnd and time.time() < end:
            time.sleep(.3); w = self.windows()
            if w: self.hwnd = max(w, key=lambda x: x[2] * x[3])[0]
        assert self.hwnd, f'no emulator window (exit code {self.p.poll()})'
    def windows(self):
        """(handle, title, width, height, class) of every visible window of this process, dialogs included."""
        def f():
            r = []
            @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
            def cb(h, _):
                pid = wt.DWORD(); user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
                if pid.value == self.p.pid and user32.IsWindowVisible(h):
                    t = ctypes.create_unicode_buffer(200); user32.GetWindowTextW(h, t, 200)
                    c = ctypes.create_unicode_buffer(200); user32.GetClassNameW(h, c, 200)
                    q = wt.RECT(); user32.GetClientRect(h, ctypes.byref(q)); r.append((h, t.value, q.right, q.bottom, c.value))
                return True
            user32.EnumDesktopWindows(ctypes.c_void_p(hd.desktop_handle()), cb, 0); return r
        return hd.on_desktop(f)
    def key(self, k, hold=.12, after=.25):
        vk = VK.get(k.upper()) or ord(k.upper()); lp = 1 | user32.MapVirtualKeyW(vk, 0) << 16 | (vk in EXT) << 24
        hd.on_desktop(lambda: user32.PostMessageW(self.hwnd, 0x100, vk, lp)); time.sleep(hold)
        hd.on_desktop(lambda: user32.PostMessageW(self.hwnd, 0x101, vk, wt.LPARAM(lp | 0xC0000000))); time.sleep(after)
    def menu(self, i): hd.on_desktop(lambda: user32.PostMessageW(self.hwnd, 0x111, i, 0)); time.sleep(1.5)
    def shot(self, name):
        def grab():
            h = self.hwnd; r = wt.RECT(); user32.GetClientRect(h, ctypes.byref(r)); w, t = r.right, r.bottom
            dc = ctypes.c_void_p(user32.GetDC(h)); m = ctypes.c_void_p(gdi32.CreateCompatibleDC(dc))
            b = ctypes.c_void_p(gdi32.CreateCompatibleBitmap(dc, w, t)); old = gdi32.SelectObject; old.restype = ctypes.c_void_p
            o = ctypes.c_void_p(old(m, b)); user32.PrintWindow(h, m, 3); buf = ctypes.create_string_buffer(w * t * 4)
            old(m, o); gdi32.GetDIBits(m, b, 0, t, buf, ctypes.byref(BIH(40, w, -t, 1, 32)), 0)
            gdi32.DeleteObject(b); gdi32.DeleteDC(m); user32.ReleaseDC(h, dc); return w, t, buf.raw
        w, t, d = hd.on_desktop(grab); im = Image.frombuffer('RGB', (w, t), d, 'raw', 'BGRX', 0, 1)
        im.save(os.path.join(self.out, name + '.png')); return im
    def stop(self):
        """Close normally: the emulator writes the last disk track to the .d88 only then. Force it only if that fails."""
        if self.p.poll() is None: hd.on_desktop(lambda: user32.PostMessageW(self.hwnd, 0x10, 0, 0))
        end = time.time() + 5
        while self.p.poll() is None and time.time() < end: time.sleep(.2)
        if self.p.poll() is None: print('had to force the emulator to stop'); self.p.terminate(); self.p.wait(5)

def main(a):
    if len(a) < 4: print(__doc__); return 2
    e = Emu(a[0], a[1:3]); t0 = time.time()
    try:
        for st in a[3:]:
            k, _, v = st.partition(':')
            if k == 'wait': time.sleep(float(v))
            elif k == 'shot': e.shot(v)
            elif k == 'every':
                s, n, name = v.split(':')
                for i in range(int(n)): e.shot(f'{name}_{i:02d}'); time.sleep(float(s))
            elif k == 'key':
                c, _, n = v.partition('*')
                for _ in range(int(n or 1)): e.key(c)
            elif k == 'tap': e.key(v.split('@')[0], float((v.split('@') + ['.02'])[1]))
            elif k == 'save': e.menu(40201 + int(v))
            elif k == 'load': e.menu(40251 + int(v))
            else: raise SystemExit('unknown step ' + st)
            print(f'[{time.time() - t0:5.1f}s] {st}', flush=True)
        print('windows:', [w[1:] for w in e.windows()], 'exit', e.p.poll())
    finally: e.stop()
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
