#!/usr/bin/env python3
"""Private bwrap entry point. Use vts.py run, never invoke this file directly."""
from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import nullcontext
import ctypes as c
import os
from pathlib import Path
import re
import resource
import select
import subprocess as sp
import sys
import tempfile
from threading import Event
import time

TRIAL = Path('/trial')
LOG = TRIAL / 'unity.log'
DISPLAY = ':55'


def check_isolation():
    namespaces = ('mnt', 'pid', 'ipc', 'net', 'user')
    if (Path(__file__) != Path('/desktop.py') or Path.cwd() != TRIAL / 'app'
            or os.environ.get('HOME') != '/trial/home' or os.environ.get('DISPLAY')
            or len(sys.argv) != 1 + len(namespaces)
            or any(os.stat('/proc/self/ns/' + ns).st_ino == int(host)
                   for ns, host in zip(namespaces, sys.argv[1:]))):
        sys.exit('Refusing to operate outside the private sandbox')
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def launch(log, *args, **kwargs):
    with (TRIAL / log).open('wb') as out:
        return sp.Popen(args, stdin=sp.DEVNULL, stdout=out, stderr=sp.STDOUT, **kwargs)


def ready(process, socket, log):
    end = time.monotonic() + 20
    while process.poll() is None and time.monotonic() < end:
        if Path(socket).is_socket():
            return
        time.sleep(.1)
    raise RuntimeError(f'{log} not ready: {(TRIAL / log).read_text(errors="replace")[-900:]}')


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(4)
        except sp.TimeoutExpired:
            process.kill()
            process.wait()


class Display:
    def __init__(self):
        self.x = x = c.CDLL('libX11.so.6')
        self.xt = c.CDLL('libXtst.so.6')
        x.XOpenDisplay.restype = c.c_void_p
        x.XDefaultRootWindow.restype = x.XStringToKeysym.restype = c.c_ulong
        self.d = c.c_void_p(x.XOpenDisplay(DISPLAY.encode()))
        if not self.d.value:
            raise RuntimeError('cannot open private Xwayland')
        self.root = c.c_ulong(x.XDefaultRootWindow(self.d))

    def name(self, window):
        text = c.c_char_p()
        if window.value > 1 and self.x.XFetchName(self.d, window, c.byref(text)):
            try:
                return (text.value or b'').decode(errors='replace')
            finally:
                self.x.XFree(text)
        return ''

    def focused(self):
        window = c.c_ulong()
        self.x.XGetInputFocus(self.d, c.byref(window), c.byref(c.c_int()))
        return self.name(window)

    def _target(self):
        child = c.c_ulong()
        self.x.XQueryPointer(self.d, self.root, c.byref(c.c_ulong()), c.byref(child),
                             *(c.byref(c.c_int()) for _ in range(5)))
        if 'VTube Studio' not in self.name(child):
            raise ValueError('move inside the VTube Studio window')
        return child

    def focus(self, *point):
        self.move(*point)
        self.x.XSetInputFocus(self.d, self._target(), 2, 0)
        self.sync()
        print('Focus:', repr(self.focused()))

    def sync(self, delay=.16):
        self.x.XSync(self.d, 0)
        time.sleep(delay)

    def move(self, x, y, delay=.16):
        if not (0 <= x < 1280 and 0 <= y < 800):
            raise ValueError('outside 1280x800 screen')
        if not self.xt.XTestFakeMotionEvent(self.d, -1, x, y, 0):
            raise OSError('XTest rejected pointer movement')
        self.sync(delay)

    def click(self, x, y, *end, arm=None):
        self.move(x, y)
        if arm:
            self._target()
            begin = arm()
        if not self.xt.XTestFakeButtonEvent(self.d, 1, 1, 0):
            raise OSError('XTest rejected button press')
        try:
            if arm:
                begin()
            self.sync()
            if end:
                for i in range(1, 16):
                    self.move(x + (end[0] - x) * i // 15, y + (end[1] - y) * i // 15, .08)
        finally:
            if not self.xt.XTestFakeButtonEvent(self.d, 1, 0, 0):
                raise OSError('XTest rejected button release')
            self.sync()

    def double(self, x, y):
        self.move(x, y)
        for down in (1, 0, 1, 0):
            self.xt.XTestFakeButtonEvent(self.d, 1, down, 0)
            self.sync(.11)

    def key(self, chord, *, arm=None):
        if 'VTube Studio' not in self.focused():
            raise ValueError('focus the VTube Studio window first')
        codes = []
        for symbol in chord.split('+'):
            sym = self.x.XStringToKeysym(symbol.encode())
            code = self.x.XKeysymToKeycode(self.d, c.c_ulong(sym)) if sym else 0
            if not code:
                raise ValueError('unknown X keysym: ' + symbol)
            codes.append(code)
        print('Keycodes:', codes)
        held = []
        try:
            for code in codes:
                begin = None
                if arm and len(held) == len(codes) - 1:
                    if 'VTube Studio' not in self.focused():
                        raise ValueError('VTube Studio lost focus during the chord')
                    begin = arm()
                if not self.xt.XTestFakeKeyEvent(self.d, code, 1, 0):
                    raise OSError(f'XTest rejected key press: {code}')
                held.append(code)
                if begin:
                    begin()
                self.sync(.25)
        finally:
            failed = []
            for code in reversed(held):
                if not self.xt.XTestFakeKeyEvent(self.d, code, 0, 0):
                    failed.append(code)
                self.sync(.25)
            if failed:
                raise OSError(f'XTest rejected key release: {failed}')


def _trace(log, partial, start, stop):
    # Timestamp when complete records become readable. Unity may flush several together.
    pending = b''
    limit = None
    while True:
        if limit is None and stop.is_set():
            # Drain the final poll interval without chasing later appends.
            pos = log.tell()
            limit = log.seek(0, os.SEEK_END)
            log.seek(pos)
        size = 65536 if limit is None else min(65536, limit - log.tell())
        if size <= 0:
            return
        chunk = log.read(size)
        if chunk:
            elapsed = time.monotonic() - start
            records = (pending + chunk).split(b'\n')
            pending = records.pop()
            for raw in records:
                if partial:
                    partial = False
                elif re.search(rb'HotkeyManager|ExpressionMixer', raw, re.I):
                    print(f'+{elapsed:.4f}s', raw[:320].decode(errors='replace').rstrip())
            if len(pending) > 65536:
                partial, pending = True, b''
        elif limit is not None:
            return
        else:
            stop.wait(.01)


def _burst(count, gap, start, stop):
    directory = Path(tempfile.mkdtemp(prefix='burst-', dir=TRIAL))
    for i in range(count):
        if stop.is_set() or (i and stop.wait(gap)):
            return
        before = time.monotonic() - start
        if before >= 20:
            raise ValueError('burst exceeded 20 seconds; use fewer frames')
        path = directory / f'{i:02}.png'
        sp.run(['import', '-window', 'root', '-define', 'png:compression-level=1', str(path)],
               check=True, timeout=min(12, 20 - before))
        print(f'+{before:.4f}..{time.monotonic() - start:.4f}s', path.relative_to(TRIAL))


def _observe(screen, cmd, args):
    if cmd == 'trace':
        if not args or not 0 < (seconds := float(args[0])) <= 60:
            raise ValueError('trace SECONDS (0 < seconds <= 60) followed by key or click')
        action = args[1:]
    else:
        if len(args) < 2 or not 2 <= (count := int(args[0])) <= 24 or not 0 <= (ms := int(args[1])) <= 500:
            raise ValueError('burst COUNT (2-24) GAP_MS (0-500) followed by key or click')
        action = args[2:]
    if len(action) == 2 and action[0] == 'key' and action[1].count('+') < 4:
        send, values = screen.key, (action[1],)
    elif len(action) == 3 and action[0] == 'click':
        send, values = screen.click, tuple(map(int, action[1:]))
    else:
        raise ValueError('expected key CHORD (up to four keys) or click X Y')
    if 'VTube Studio' not in screen.focused():
        raise ValueError('focus the VTube Studio window first')

    # Keep XTest on the main thread. Arm after pointer movement or modifier delays.
    go, stop = Event(), Event()
    start = None
    partial = False
    with LOG.open('rb') if cmd == 'trace' else nullcontext() as log, ThreadPoolExecutor(1) as pool:
        def observe():
            go.wait()
            if start is None:
                return
            if log:
                _trace(log, partial, start, stop)
            else:
                _burst(count, ms / 1000, start, stop)

        def begin():
            nonlocal start
            start = time.monotonic()
            go.set()

        def arm():
            nonlocal partial
            if log and log.seek(0, os.SEEK_END):
                log.seek(-1, os.SEEK_END)
                partial = log.read(1) != b'\n'
            return begin

        job = pool.submit(observe)
        try:
            send(*values, arm=arm)
            elapsed = time.monotonic() - start
            if log:
                wait([job], timeout=seconds)
                stop.set()
            job.result()
            print(f'Input complete +{elapsed:.4f}s')
        finally:
            stop.set()
            go.set()


def lines(app):
    # Observe Wine exiting even if the terminal or pipe stays open.
    pending = b''
    pid = os.pidfd_open(app.pid)
    try:
        while app.poll() is None:
            print('ready')
            while b'\n' not in pending:
                if pid in select.select([0, pid], [], [])[0]:
                    return
                chunk = os.read(0, 4096)
                if not chunk:
                    return
                pending += chunk
            line, pending = pending.split(b'\n', 1)
            yield line.decode(errors='replace')
    finally:
        os.close(pid)


def commands(screen, app):
    offset = 0
    for line in lines(app):
        if line.strip() == 'quit':
            return
        try:
            fields = line.split()
            cmd = fields[0] if fields else ''
            args = fields[1:]
            if cmd == 'shot' and not args:
                sp.run(['import', '-window', 'root', '/trial/screen.png'], check=True, timeout=12)
                print('screen.png')
            elif cmd in ('trace', 'burst'):
                _observe(screen, cmd, args)
            elif cmd == 'log' and not args:
                with LOG.open('rb') as log:
                    log.seek(offset)
                    for raw in log:
                        if re.search(rb'HotkeyManager|ExpressionMixer|Exception:|\[Error\]|Starting app \(v|Loaded model|ArtMeshOrderInfo', raw, re.I):
                            print(raw[:320].decode(errors='replace').rstrip())
                    offset = log.tell()
            elif cmd == 'status' and not args:
                print('Focus:', repr(screen.focused()))
            elif cmd in ('click', 'double', 'move', 'focus') and len(args) == 2:
                getattr(screen, cmd)(*map(int, args))
            elif cmd == 'drag' and len(args) == 4:
                screen.click(*map(int, args))
            elif cmd == 'key' and len(args) == 1:
                screen.key(args[0])
            elif cmd == 'wait' and len(args) == 1 and 0 <= float(args[0]) <= 60:
                time.sleep(float(args[0]))
            elif cmd == 'layout' and not args:
                sp.run(['setxkbmap', '-query'], check=True, timeout=5)
            else:
                print('Use shot, log, status, layout, focus X Y, move X Y, click X Y, double X Y, drag X Y X Y, key Alt_L+1, trace SECONDS key|click ..., burst COUNT GAP_MS key|click ..., wait SECONDS or quit')
        except (ValueError, OSError, sp.SubprocessError) as exc:
            print('Error:', exc)


def session(processes):
    Path('/tmp/.X11-unix').mkdir(mode=0o1777)
    kwin = launch('kwin.log', 'kwin_wayland', '--virtual', '--width', '1280', '--height', '800',
                  '--socket', 'wayland-vts', '--no-lockscreen')
    processes.append(kwin)
    ready(kwin, '/trial/run/wayland-vts', 'kwin.log')
    xwayland = launch('xwayland.log', 'Xwayland', DISPLAY, '-geometry', '1280x800', '-shm',
                      '-ac', '-nolisten', 'tcp', '-noreset', env=dict(os.environ, WAYLAND_DISPLAY='wayland-vts'))
    processes.append(xwayland)
    ready(xwayland, '/tmp/.X11-unix/X55', 'xwayland.log')
    os.environ['DISPLAY'] = DISPLAY
    screen = Display()
    boot = launch('boot.log', 'wineboot', '-u')
    processes.append(boot)
    if boot.wait(90):
        raise RuntimeError('wineboot failed')
    app = launch('wine.log', 'wine', 'VTube Studio.exe', '-nosteam', '-screen-fullscreen', '0',
                 '-screen-width', '1120', '-screen-height', '700', '-logFile', r'Z:\trial\unity.log')
    processes.append(app)
    commands(screen, app)
    if app.poll() is None:
        if 'VTube Studio' not in screen.focused():
            try:
                screen.focus(640, 400)
            except ValueError:
                pass
        if 'VTube Studio' in screen.focused():
            screen.key('Alt_L+F4')
        else:
            raise RuntimeError('cannot focus VTS for clean exit; discarding session')
    status = app.wait(15)
    sp.run(['wineserver', '-w'], timeout=15, check=True)
    if status:
        raise RuntimeError(f'VTS exited with status {status}')
    print('VTS and Wine exited')


if __name__ == '__main__':
    check_isolation()
    processes = []
    try:
        session(processes)
    except (RuntimeError, OSError, sp.SubprocessError) as exc:
        for name in ('boot.log', 'wine.log', 'unity.log'):
            path = TRIAL / name
            if path.is_file():
                with path.open('rb') as f:
                    f.seek(max(0, path.stat().st_size - 600))
                    print(name, f.read().decode(errors='replace'))
        sys.exit(str(exc))
    finally:
        for process in reversed(processes):
            stop(process)
