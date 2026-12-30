"""Exercise private staging and observation without launching a desktop."""
from contextlib import chdir, redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
import os
import subprocess
import sys
import tempfile
from threading import Event
import time
import unittest

import desktop
import vts


class Observation(unittest.TestCase):
    def test_split_records_and_stale_tail(self):
        # End the first read inside the manager name. Drop the pre-trigger record.
        stale = b'HotkeyManager previous action\n'
        records = stale + b'x' * (65536 - len(stale) - 4) + b'\nHot'
        records += b'keyManager new action\nExpressionMixer released\nHotkeyManager unfinished'
        output = StringIO()
        stop = Event()
        stop.set()
        with redirect_stdout(output):
            desktop._trace(BytesIO(records), True, time.monotonic(), stop)
        self.assertEqual([line.split(' ', 1)[1] for line in output.getvalue().splitlines()],
                         ['HotkeyManager new action', 'ExpressionMixer released'])

    def test_release_in_final_poll_interval(self):
        log = BytesIO(b'HotkeyManager triggered\n')

        class Cutoff(Event):
            def wait(self, timeout):
                pos = log.tell()
                log.write(b'ExpressionMixer released\n')
                log.seek(pos)
                self.set()

        output = StringIO()
        with redirect_stdout(output):
            desktop._trace(log, False, time.monotonic(), Cutoff())
        self.assertIn('ExpressionMixer released', output.getvalue())

    def test_reject_invalid_observation_before_input(self):
        for command in ('trace nan key a', 'trace 61 key a', 'trace 1 key a+b+c+d+e',
                        'burst 25 0 key a', 'burst 2 -1 click 1 1', 'burst 2 0 quit'):
            cmd, *args = command.split()
            with self.subTest(command=command), self.assertRaises(ValueError):
                desktop._observe(None, cmd, args)


class Staging(unittest.TestCase):
    def setUp(self):
        self.enterContext(chdir(self.enterContext(tempfile.TemporaryDirectory())))
        self.source = Path('export')
        self.source.mkdir()
        (self.source / 'a.model3.json').write_text('{"Version":3}')
        self.profile = vts.ROOT / 'profiles' / 'avatar'

    def test_only_program_assets(self):
        for directory in ('Language', 'Effects', 'Config', 'Live2DModels', 'Items'):
            path = self.source / directory
            path.mkdir()
            (path / 'record').write_text(directory)
        dest = Path('copy')
        vts.walk(self.source, dest, vts.PROGRAM[vts.DATA][vts.ASSETS])
        self.assertEqual({p.name for p in dest.iterdir()}, {'Language', 'Effects'})
        self.assertEqual((dest / 'Language/record').read_text(), 'Language')

    def test_saved_changes_survive_reseed_attempt(self):
        vts.seed(self.source, self.profile)
        settings = self.profile / 'Config/setting'
        settings.write_text('saved')
        with self.assertRaises(FileExistsError):
            vts.seed(self.source, self.profile)
        self.assertEqual(settings.read_text(), 'saved')

    def test_never_stage_inside_installation(self):
        with self.assertRaisesRegex(ValueError, 'outside the installation'):
            vts.prepare(Path.cwd(), vts.ROOT / 'apps' / 'test')
        self.assertFalse(vts.ROOT.exists())

    def test_reject_nested_links_and_clean_partial_copy(self):
        folder = self.source / 'textures'
        folder.mkdir()
        (folder / 'link').symlink_to('..')
        with self.assertRaisesRegex(ValueError, 'link'):
            vts.seed(self.source, self.profile)
        self.assertFalse(self.profile.exists())

    def test_reject_link_after_seed(self):
        vts.seed(self.source, self.profile)
        os.link(self.source / 'a.model3.json', self.profile / 'Config/alias')
        with self.assertRaisesRegex(ValueError, 'hard link'):
            vts.run(Path('absent'), self.profile)

    def test_changed_program_prevents_launch(self):
        vts.seed(self.source, self.profile)
        app = vts.ROOT / 'apps' / 'test'
        with vts.create_once(app):
            vts.walk(self.source, app / 'program')
            (app / 'ready').write_text(vts.fingerprint(app / 'program'))
        (app / 'program/a.model3.json').write_text('{"Version":4}')
        with self.assertRaisesRegex(ValueError, 'application copy changed'):
            vts.run(app, self.profile)

    def test_no_approval_no_staging(self):
        result = subprocess.run([sys.executable, '-IB', vts.__file__, 'seed', '--profile', 'a',
                                 '--model', self.source], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'--approved', result.stderr)
        self.assertFalse(vts.ROOT.exists())


if __name__ == '__main__':
    unittest.main()
