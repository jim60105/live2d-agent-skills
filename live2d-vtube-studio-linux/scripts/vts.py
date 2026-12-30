#!/usr/bin/env python3
"""Prepare, check or run an explicitly approved local VTube Studio test copy."""
import argparse
from contextlib import contextmanager
import ctypes
import errno
import fcntl
import hashlib
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile

DATA = 'VTube Studio_Data'
ASSETS = 'StreamingAssets'
STATE = ('Live2DModels', 'Config')
TREES = {'D3D12', 'MonoBleedingEdge', 'Managed', 'Plugins', 'Resources', 'Language', 'Effects'}
# Select paths directly. Never enumerate StreamingAssets or copy it as a unit.
PROGRAM = {
    **dict.fromkeys(('VTube Studio.exe', 'UnityPlayer.dll', 'UnityCrashHandler64.exe',
                     'D3D12', 'MonoBleedingEdge', 'dstorage.dll', 'dstoragecore.dll')),
    DATA: {
        **dict.fromkeys(('Managed', 'Plugins', 'Resources', 'RuntimeInitializeOnLoads.json',
                         'ScriptingAssemblies.json', 'app.info', 'boot.config', 'globalgamemanagers',
                         'globalgamemanagers.assets', 'globalgamemanagers.assets.resS', 'level0',
                         'resources.assets', 'resources.assets.resS', 'sharedassets0.assets',
                         'sharedassets0.assets.resS', 'sharedassets0.resource')),
        ASSETS: {'Language': None, 'Effects': None},
    },
}
ROOT = Path('.local-runtime/vtube-studio')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def label(text):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}', text):
        raise argparse.ArgumentTypeError('use 1-64 letters, digits, dots, hyphens or underscores; start with a letter or digit')
    return text


def private(path, create=False):
    for part in reversed((path, *path.parents)):
        if part == Path('.'):
            continue
        if create:
            part.mkdir(mode=0o700, exist_ok=True)
        info = part.lstat()
        require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid(), f'unsafe directory: {part}')
        mask = 0o022 if part == ROOT.parent else 0o077
        require(not info.st_mode & mask, f'check permissions on {part}')


@contextmanager
def create_once(path):
    private(path.parent, create=True)
    path.mkdir(mode=0o700)  # Reserve this name; never replace a previous copy.
    try:
        yield
    except BaseException:
        shutil.rmtree(path)
        raise


@contextmanager
def opened(name, parent=None, directory=False):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    fd = os.open(name, flags | (os.O_DIRECTORY if directory else 0), dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def clone(src, dest):
    with dest.open('xb') as out:
        try:
            fcntl.ioctl(out, 0x40049409, src.fileno())  # Linux FICLONE
        except OSError as exc:
            if exc.errno not in (errno.EXDEV, errno.EOPNOTSUPP, errno.ENOTTY, errno.EINVAL):
                raise
            shutil.copyfileobj(src, out, 1024 * 1024)


def walk(source, dest=None, selection=None, digest=None, writable=False):
    """Copy, hash or validate a trusted directory without following nested links."""
    def visit(parent, target, names):
        if target is not None:
            target.mkdir()
        for name in sorted(os.listdir(parent) if names is None else names):
            info = os.stat(name, dir_fd=parent, follow_symlinks=False)
            folder = stat.S_ISDIR(info.st_mode)
            require(folder or stat.S_ISREG(info.st_mode), f'link or special entry: {name}')
            require(not writable or folder or info.st_nlink == 1, f'hard link in writable profile: {name}')
            subset = names[name] if names is not None else None
            if names is not None:
                require(folder == (subset is not None or name in TREES), f'unexpected program entry type: {name}')
            if digest is not None:
                digest.update((b'd' if folder else b'f') + os.fsencode(name) + b'\0')
            child = target / name if target is not None else None
            if folder:
                with opened(name, parent, True) as fd:
                    visit(fd, child, subset)
                if digest is not None:
                    digest.update(b'/')
            elif child is not None or digest is not None:
                with opened(name, parent) as fd, os.fdopen(fd, 'rb', closefd=False) as stream:
                    require(stat.S_ISREG(os.fstat(fd).st_mode), f'expected regular file: {name}')
                    if child is not None:
                        clone(stream, child)
                    if digest is not None:
                        digest.update(hashlib.file_digest(stream, 'sha256').digest())
    with opened(source, directory=True) as root:
        visit(root, dest, selection)


def fingerprint(source, selection=None):
    digest = hashlib.sha256()
    walk(source, selection=selection, digest=digest)
    return digest.hexdigest()


def marker(path):
    private(path)
    with opened(path / 'ready') as fd:
        require(stat.S_ISREG(os.fstat(fd).st_mode), 'invalid ready marker')
        return os.read(fd, 128).decode('ascii')


def prepare(source, app):
    require(not app.resolve().is_relative_to(source.resolve()), 'project must be outside the installation')
    with create_once(app):
        walk(source, app / 'program', PROGRAM)
        checksum = fingerprint(app / 'program')
        (app / 'ready').write_text(checksum)
    print('Prepared', app, checksum)


def seed(source, profile):
    require(not source.is_symlink() and source.is_dir(), 'supply a real export directory')
    require(len(list(source.glob('*.model3.json'))) == 1, 'supply one model export with one top-level .model3.json')
    require(not profile.resolve().is_relative_to(source.resolve()), 'profile must be outside model directory')
    with create_once(profile):
        models = profile / 'Live2DModels'
        models.mkdir()
        walk(source, models / 'export')
        (profile / 'Config').mkdir()
        (profile / 'ready').write_text('profile-v1')
    print('Seeded', profile)


def sandbox(trial, profile):
    assets = trial / 'app' / DATA / ASSETS
    for name in (*STATE, 'Logs', 'Backup', 'Items', 'TempVTSFiles', 'WorkshopCredits',
                 'WorkshopPreviews', 'Backgrounds'):
        (assets / name).mkdir()
    for name in ('home', 'run'):
        (trial / name).mkdir(mode=0o700)
    cmd = ['bwrap', '--unshare-all', '--hostname', 'vts', '--die-with-parent', '--new-session', '--clearenv',
           '--ro-bind', '/usr', '/usr', '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp',
           '--tmpfs', '/run', '--bind', str(trial), '/trial', '--chdir', '/trial/app',
           '--ro-bind', str(Path(__file__).resolve().with_name('desktop.py')), '/desktop.py']
    for name in ('bin', 'sbin', 'lib', 'lib64'):
        if Path('/usr', name).is_dir():
            cmd += ['--symlink', 'usr/' + name, '/' + name]
    for name in ('fonts', 'ld.so.cache', 'os-release', 'localtime', 'xdg', 'alternatives',
                 'ImageMagick-7', 'ImageMagick-6'):
        path = '/etc/' + name
        if os.path.exists(path):
            cmd += ['--ro-bind', path, path]
    for name, text in [('passwd', f'tester:x:{os.getuid()}:{os.getgid()}::/trial/home:/bin/sh'),
                       ('group', f'tester:x:{os.getgid()}:')]:
        (trial / name).write_text(text + '\n')
        cmd += ['--ro-bind', str(trial / name), '/etc/' + name]
    for name in STATE:
        cmd += ['--bind', str(profile.absolute() / name), f'/trial/app/{DATA}/{ASSETS}/{name}']
    env = dict(PATH='/usr/bin:/bin', HOME='/trial/home', XDG_RUNTIME_DIR='/trial/run', LANG='C.UTF-8',
               WINEPREFIX='/trial/home/wine', WINEDEBUG='-all', WINEDLLOVERRIDES='mscoree,mshtml=',
               LIBGL_ALWAYS_SOFTWARE='1', KWIN_COMPOSE='Q', QT_QPA_PLATFORM='offscreen', USER='tester',
               __EGL_VENDOR_LIBRARY_FILENAMES='/usr/share/glvnd/egl_vendor.d/50_mesa.json',
               __GLX_VENDOR_LIBRARY_NAME='mesa')
    for key, value in env.items():
        cmd += ['--setenv', key, value]
    namespaces = [str(os.stat('/proc/self/ns/' + ns).st_ino) for ns in ('mnt', 'pid', 'ipc', 'net', 'user')]
    cmd += ['dbus-run-session', '--', 'python3', '-IBu', '/desktop.py', *namespaces]
    # This CLI owns just the sandbox. Adopt its orphans if bwrap is interrupted.
    if ctypes.CDLL(None, use_errno=True).prctl(36, 1, 0, 0, 0):  # PR_SET_CHILD_SUBREAPER
        raise OSError(ctypes.get_errno(), 'cannot supervise sandbox processes')
    print('Trial:', trial, flush=True)
    with subprocess.Popen(cmd, close_fds=True) as box:
        try:
            if box.wait():
                raise RuntimeError(f'sandbox exited {box.returncode}')
        finally:
            if box.poll() is None:
                box.terminate()
                try:
                    box.wait(5)
                except subprocess.TimeoutExpired:
                    box.kill()
                    box.wait()
            # Hold the profile lock until every adopted descendant exits.
            while True:
                try:
                    os.waitpid(-1, 0)
                except ChildProcessError:
                    break


def run(app, profile):
    require(marker(profile) == 'profile-v1', 'incomplete profile')
    with opened(profile, directory=True) as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('profile is already running') from None
        for name in STATE:
            walk(profile / name, writable=True)
        checksum = marker(app)
        with tempfile.TemporaryDirectory(prefix='vts-', dir='/var/tmp') as tmp:
            trial = Path(tmp)
            walk(app / 'program', trial / 'app')
            require(fingerprint(trial / 'app') == checksum, 'application copy changed; prepare a new tag')
            sandbox(trial, profile)
    print('Removed trial:', trial)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    for action in ('prepare', 'check', 'seed', 'run'):
        cli = actions.add_parser(action)
        cli.add_argument('--approved', action='store_true', required=True,
                         help='confirm explicit user permission for this task and these resources')
        if action != 'seed':
            cli.add_argument('--app', type=label, default='default')
        if action in ('prepare', 'check'):
            cli.add_argument('--source', type=Path, required=True, help='approved installation directory')
        if action in ('seed', 'run'):
            cli.add_argument('--profile', type=label, required=True)
        if action == 'seed':
            cli.add_argument('--model', type=Path, required=True, help='approved clean export directory')
    args = parser.parse_args()
    app = ROOT / 'apps' / getattr(args, 'app', 'default')
    profile = ROOT / 'profiles' / getattr(args, 'profile', 'default')
    os.umask(0o077)
    if args.action == 'prepare':
        prepare(args.source, app)
    elif args.action == 'check':
        checksum = marker(app)
        require(fingerprint(app / 'program') == checksum, 'application copy changed')
        require(fingerprint(args.source, PROGRAM) == checksum, 'source differs; prepare a new tag')
        print('Match:', checksum)
    elif args.action == 'seed':
        seed(args.model, profile)
    else:
        run(app, profile)


if __name__ == '__main__':
    def interrupt(*_):
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, signal.SIG_IGN)
        raise KeyboardInterrupt
    signal.signal(signal.SIGINT, interrupt)
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGHUP, interrupt)
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except (OSError, RuntimeError, ValueError) as exc:
        sys.exit(f'VTS: {exc}')
