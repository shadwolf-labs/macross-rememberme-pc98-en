"""Invisible runs of the private DOSBox-X copy (captures/dosbox-x) on a hidden desktop, without sound output. After the lead project's emu.py.

  python -X utf8 tools/emu.py NAME start IMAGE      start the computer from copies of the disks: IMAGE (disk 1, e.g. work/disk1.img, work/trial.img) in drive A, disk 2 (English one
                                                    if IMAGE is en1.img) in drive B; stays running: start it in the background. Copies: captures/runs/NAME; "start same" goes on with them (saves!)
  python -X utf8 tools/emu.py NAME do STEP [STEP ...]   steps for the running game
Steps: wait:S | shot:NAME | every:S:N:NAME (N pictures, S seconds apart) | watch:S:NAME:X0:Y0:X1:Y1[:HEX] (film up to S seconds, one picture per text; ends when byte HEX changes) | click[:X:Y] | tap[:X:Y] (short click, for fast-forward runs: a long one counts as several) | rclick[:X:Y] | move:X:Y | swap (disk 2 <-> disk 3 in drive B) | menu:TEXT (an entry of the emulator's own menu) | tour:S:NAME:DT (S seconds: a picture of every screen that stands still, then a click) | hold:S (right button down: the game skips its pauses) | peek:HEX:N, poke:HEX:HEXBYTES (data segment) | stop
Pictures: captures/runs/NAME/*.png.
DOSBox-X passes the mouse on only while it holds the real one, which must not happen here. So the first mouse step rewrites the game's own "ask the mouse driver"
routine (_mouse_get) in the running copy's memory: it then answers with our position and buttons. The game's files are not touched; the arrow on the screen does not move.
Environment for start: CONF="section|key=value;..." adds settings; CONF="cpu|turbo=true" = fast-forward. IDLE=seconds without a step after which the run closes itself (900).
Never start it under "timeout": that kills only this script and leaves the emulator running."""
import ctypes, ctypes.wintypes as wt, json, os, shutil, struct, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'capture'))
import exe, game, hidden_desktop as hd
from PIL import Image
user32, gdi32, k32 = ctypes.windll.user32, ctypes.windll.gdi32, ctypes.WinDLL('kernel32', use_last_error=True)
ctypes.windll.shcore.SetProcessDpiAwareness(2)
for f in (user32.GetDC, gdi32.CreateCompatibleDC, gdi32.CreateCompatibleBitmap, gdi32.SelectObject): f.restype = ctypes.c_void_p
k32.OpenProcess.restype = wt.HANDLE
EMU = os.path.join(game.ROOT, 'captures', 'dosbox-x', 'bin', 'x64', 'Release'); RUNS = os.path.join(game.ROOT, 'captures', 'runs')
DS, SIG = 0x29430, 0x1fbb0 + 0x5db           # places in the program: data segment, routine _mid
CONF = {'sdl': {'output': 'surface', 'autolock': 'false', 'mouse_emulation': 'always', 'showmenu': 'false', 'priority': 'normal,normal', 'windowresolution': 'original',
                'usescancodes': 'false'},
        'dosbox': {'machine': 'pc98', 'memsize': '8', 'quit warning': 'false', 'startbanner': 'false', 'fastbioslogo': 'true'},
        'render': {'scaler': 'none', 'aspect': 'false', 'doublescan': 'false'},
        'cpu': {'core': 'normal', 'cputype': '486', 'cycles': 'fixed 20000'},
        'pc98': {'pc-98 fm board': 'board86', 'pc-98 bus mouse': 'true'}, 'mixer': {'nosound': 'true'}}
class MBI(ctypes.Structure):
    _fields_ = [('base', ctypes.c_ulonglong), ('abase', ctypes.c_ulonglong), ('aprot', wt.DWORD), ('part', wt.DWORD), ('size', ctypes.c_ulonglong), ('state', wt.DWORD), ('prot', wt.DWORD), ('type', wt.DWORD), ('pad', wt.DWORD)]
class BIH(ctypes.Structure):
    _fields_ = [('size', wt.DWORD), ('w', wt.LONG), ('h', wt.LONG), ('planes', wt.WORD), ('bits', wt.WORD), ('rest', wt.DWORD * 6)]

class Emu:
    def __init__(self, name, image):
        self.out = os.path.join(RUNS, name); os.makedirs(self.out, exist_ok=True); a, b = (os.path.join(self.out, f'drive_{x}' + os.environ.get('EXT', '.img')) for x in 'ab')
        self.en = False
        if image != 'same': shutil.copyfile(image, a); shutil.copyfile(os.path.join(game.WORK, os.environ.get('DISK2', 'en2.img') if os.path.basename(image).startswith('en') else 'disk2.img'), b); self.en = os.path.basename(image).startswith('en')
        conf = {k: dict(v) for k, v in CONF.items()}; conf['dosbox']['captures'] = self.out; conf['sdl']['mapperfile'] = os.path.join(self.out, 'keys.map'); b3 = os.path.join(self.out, 'drive_b3.img'); shutil.copyfile(os.path.join(game.WORK, 'en3.img' if os.path.basename(image).startswith('en') else 'disk3.img'), b3)
        for x in filter(None, os.environ.get('CONF', '').split(';')): s, _, kv = x.partition('|'); k, _, v = kv.partition('='); conf.setdefault(s, {})[k] = v
        c = os.path.join(self.out, 'run.conf')
        with open(c, 'w') as f:
            for s, kv in conf.items(): f.write(f'[{s}]\n' + ''.join(f'{k}={v}\n' for k, v in kv.items()))
            f.write(f'[autoexec]\n@echo off\nimgmount a "{a}" -t floppy\nimgmount b "{b}" "{b3}" -t floppy\nboot a:\n')
        with open(os.path.join(self.out, 'keys.map'), 'w') as f: f.write('hand_swapimg "key 290"\n')           # F9 = next disk in the drives
        self.p = hd.HiddenProcess([os.path.join(EMU, 'dosbox-x.exe'), '-conf', c, '-log-file', os.path.join(self.out, 'dosbox.log')], cwd=self.out)
        self.h = k32.OpenProcess(0x1F0FFF, False, self.p.pid); self.hwnd = None; self.ram = None; self.xy = (320, 200)
        end = time.time() + 20
        while not self.hwnd and time.time() < end:
            time.sleep(.3); w = [x for x in self.windows() if x[2] >= 640]
            if w: self.hwnd = w[0][0]
        assert self.hwnd, f'no emulator window (exit code {self.p.poll()}) {self.windows()}'
        self.img = open(os.path.join(game.WORK, 'ja', '1', 'MAC.EXE'), 'rb').read()[exe.HEADER:]; self.sig = self.img[SIG:SIG + 0x2e]
    def windows(self):
        def f():
            r = []
            @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
            def cb(h, _):
                pid = wt.DWORD(); user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
                if pid.value == self.p.pid and user32.IsWindowVisible(h):
                    t = ctypes.create_unicode_buffer(200); user32.GetWindowTextW(h, t, 200); c = ctypes.create_unicode_buffer(200); user32.GetClassNameW(h, c, 200)
                    q = wt.RECT(); user32.GetClientRect(h, ctypes.byref(q)); r.append((h, t.value, q.right, q.bottom, c.value))
                return True
            user32.EnumDesktopWindows(ctypes.c_void_p(hd.desktop_handle()), cb, 0); return r
        return hd.on_desktop(f)
    def read(self, a, n):
        b = ctypes.create_string_buffer(n); g = ctypes.c_size_t(); k32.ReadProcessMemory(self.h, ctypes.c_ulonglong(a), b, ctypes.c_size_t(n), ctypes.byref(g)); return b.raw[:g.value]
    def find(self):
        """self.prog = where the game's program stands in the emulator's memory (found by the unchanged routine _mid)"""
        if self.ram and self.read(self.prog + SIG, len(self.sig)) == self.sig: return True
        self.ram = None; a, m = 0, MBI()
        while k32.VirtualQueryEx(self.h, ctypes.c_ulonglong(a), ctypes.byref(m), ctypes.c_size_t(ctypes.sizeof(m))):
            if m.state == 0x1000 and m.prot & 0x44 and 0x100000 <= m.size < 1 << 28:
                d = self.read(m.base, min(m.size, 0x100000)) if m.size > 0x200000 else self.read(m.base, m.size); i = d.find(self.sig)
                while i >= 0:
                    if i >= SIG and d[i - SIG + DS:i - SIG + DS + 4] == self.img[DS:DS + 4]: self.ram, self.prog = m.base, m.base + i - SIG; return True
                    i = d.find(self.sig, i + 1)
            a = m.base + m.size
        return False
    def write(self, a, b): k32.WriteProcessMemory(self.h, ctypes.c_ulonglong(a), b, ctypes.c_size_t(len(b)), None)
    def mouse(self, buttons=0):
        """_mouse_get 0A28:023C: xor ax / or cs:[E7] / je / mov ax,3 / int 33 -> mov cx,x / mov dx,y / mov bx,buttons"""
        assert self.find(), 'the game is not running'; self.write(self.prog + 0xa280 + 0x23c, struct.pack('<BHBHBH', 0xb9, self.xy[0], 0xba, self.xy[1], 0xbb, buttons) + b'\x90' * 6)
    def post(self, m, w=0, l=0): hd.on_desktop(lambda: user32.PostMessageW(self.hwnd, m, w, wt.LPARAM(l)))
    def shot(self, name): self.grab().save(os.path.join(self.out, name + '.png'))
    def grab(self):
        def grab():
            h = self.hwnd; r = wt.RECT(); user32.GetClientRect(h, ctypes.byref(r)); w, t = r.right, r.bottom
            dc = ctypes.c_void_p(user32.GetDC(h)); m = ctypes.c_void_p(gdi32.CreateCompatibleDC(dc)); b = ctypes.c_void_p(gdi32.CreateCompatibleBitmap(dc, w, t))
            o = ctypes.c_void_p(gdi32.SelectObject(m, b)); user32.PrintWindow(h, m, 3); buf = ctypes.create_string_buffer(w * t * 4)
            gdi32.SelectObject(m, o); gdi32.GetDIBits(m, b, 0, t, buf, ctypes.byref(BIH(40, w, -t, 1, 32)), 0)
            gdi32.DeleteObject(b); gdi32.DeleteDC(m); user32.ReleaseDC(h, dc); return w, t, buf.raw
        w, t, d = hd.on_desktop(grab); return Image.frombuffer('RGB', (w, t), d, 'raw', 'BGRX', 0, 1)
    def watch(self, sec, name, box, until):
        """films the area for some seconds and keeps the fullest picture of every text (when its white dots suddenly get fewer, the text was finished) -> sheets NAME_1.png ...
        until: ends early when the byte at this address of the data segment has changed"""
        end = time.time() + sec; best = None; top = 0; keep = []; first = until and self.read(self.prog + DS + until, 1)
        while time.time() < end and self.p.poll() is None and not (until and self.read(self.prog + DS + until, 1) != first):
            i = self.grab().crop(box); h = i.convert('L').point(lambda v: 255 if v >= 250 else 0).histogram()[255]
            if h < top * .8 - 3:
                if top > 60: keep.append(best)
                top = 0
            if h > top: best, top = i, h
            time.sleep(.004)
        if top > 60: keep.append(best)
        w, h = box[2] - box[0] + 4, box[3] - box[1] + 4; c = max(1, 1280 // w); r = 1200 // h
        for k in range(0, len(keep), c * r):
            q = keep[k:k + c * r]; s = Image.new('RGB', (w * c, h * -(-len(q) // c)), (90, 0, 90))
            for j, i in enumerate(q): s.paste(i, (j % c * w, j // c * h))
            s.save(os.path.join(self.out, f'{name}_{k // (c * r) + 1}.png'))
        return f'{len(keep)} texts'
    def step(self, st):
        k, *v = st.split(':'); say = ''
        if k == 'wait': time.sleep(float(v[0]))
        elif k == 'shot': self.shot(v[0])
        elif k == 'every':
            for i in range(int(v[1])): self.shot(f'{v[2]}_{i:02d}'); time.sleep(float(v[0]))
        elif k == 'watch': assert self.find(); say = self.watch(float(v[0]), v[1], tuple(map(int, v[2:6])), int(v[6], 16) if len(v) > 6 else 0)
        elif k in ('move', 'click', 'rclick', 'tap'):
            if v: self.xy = int(v[0]), int(v[1])
            self.mouse()
            if k != 'move': time.sleep(.1); self.mouse(2 if k == 'rclick' else 1); time.sleep(.02 if k == 'tap' else .15); self.mouse(); time.sleep(.2)
        elif k == 'swap': self.post(0x100, 0x78, 0x430001); time.sleep(.1); self.post(0x101, 0x78, 0xC0430001)
        elif k == 'menu': say = self.menu(':'.join(v))
        elif k == 'tour':
            end = time.time() + float(v[0]); n = same = 0; old = None; i = None
            while time.time() < end and self.p.poll() is None:
                i = self.grab(); b = i.tobytes(); same = same + 1 if b == old else 0; old = b
                if same == 1: i.save(os.path.join(self.out, f'{v[1]}_{n:03d}.png')); n += 1
                if same >= 4: self.step('tap:320:200'); same = -4
                time.sleep(float(v[2]))
            say = f'{n} pictures'
        elif k == 'hold': self.mouse(2); time.sleep(float(v[0])); self.mouse()
        elif k == 'peek': assert self.find(); say = self.read(self.prog + DS + int(v[0], 16), int(v[1])).hex(' ')
        elif k == 'poke': assert self.find(); self.write(self.prog + DS + int(v[0], 16), bytes.fromhex(v[1]))
        else: raise ValueError('unknown step ' + st)
        return say
    def menu(self, text):
        """chooses the entry of the emulator's own window menu whose path contains the text (needs CONF="sdl|showmenu=true"); without a text: lists all entries"""
        def f():
            user32.GetMenu.restype = user32.GetSubMenu.restype = ctypes.c_void_p; r = []
            def go(m, path):
                for i in range(user32.GetMenuItemCount(ctypes.c_void_p(m))):
                    t = ctypes.create_unicode_buffer(200); user32.GetMenuStringW(ctypes.c_void_p(m), i, t, 200, 0x400); p = path + '/' + t.value.split('\t')[0]; q = user32.GetSubMenu(ctypes.c_void_p(m), i)
                    if q: go(q, p)
                    else: r.append((p, user32.GetMenuItemID(ctypes.c_void_p(m), i)))
            m = user32.GetMenu(ctypes.c_void_p(self.hwnd))
            if m: go(m, '')
            return r
        r = hd.on_desktop(f)
        if not text: return '\n'.join(f'{p} = {i}' for p, i in r)
        p, i = next(x for x in r if text.lower() in x[0].lower()); self.post(0x111, i); return p
    def stop(self):
        if self.p.poll() is None: self.post(0x10)
        if self.p.wait(5) is None: print('had to force the emulator to stop'); self.p.terminate(); self.p.wait(5)

def patient(f):
    """another program (virus scanner, the other side) may hold the file for a moment"""
    for _ in range(100):
        try: return f()
        except PermissionError: time.sleep(.05)
    return f()
def serve(name, folder):
    e = Emu(name, folder); q, a = os.path.join(e.out, 'steps.json'), os.path.join(e.out, 'answer.json')
    for f in (q, a):
        if os.path.exists(f): os.remove(f)
    print('running', flush=True); last = time.time(); idle = float(os.environ.get('IDLE', 900))
    try:
        while e.p.poll() is None and time.time() - last < idle:                  # nobody asks for that long: close
            if not os.path.exists(q): time.sleep(.05); continue
            ident, steps = json.loads(patient(lambda: open(q, encoding='utf-8').read())); patient(lambda: os.remove(q)); out = []; last = time.time()
            for st in steps:
                if st == 'stop': break
                try: r = e.step(st)
                except Exception as x: out.append(f'{st}: {x!r}'); break
                if r: out.append(f'{st}: {r}')
                if e.p.poll() is not None: out.append('the emulator has ended'); break
            if e.p.poll() is None: out.append('game running' if e.find() else 'game not in memory')
            open(a + '~', 'w', encoding='utf-8').write(json.dumps([ident, out])); patient(lambda: os.replace(a + '~', a))
            if 'stop' in steps: break
    finally: e.stop()
def ask(name, steps):
    d = os.path.join(RUNS, name); q, a = os.path.join(d, 'steps.json'), os.path.join(d, 'answer.json')
    ident = f'{os.getpid()} {time.time()}'          # an answer to an earlier, interrupted request is thrown away
    open(q + '~', 'w', encoding='utf-8').write(json.dumps([ident, steps])); patient(lambda: os.replace(q + '~', q))
    while True:
        while not os.path.exists(a): time.sleep(.05)
        time.sleep(.05); i, out = json.loads(patient(lambda: open(a, encoding='utf-8').read())); patient(lambda: os.remove(a))
        if i == ident: print('\n'.join(out)); return
if __name__ == '__main__':
    if len(sys.argv) < 4: print(__doc__); sys.exit(2)
    n, what, *r = sys.argv[1:]
    serve(n, r[0]) if what == 'start' else ask(n, r)
