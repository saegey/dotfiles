"""Exercise post-pull setup in real, temporary Git repositories."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[2]


class GitHookTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='dotfiles-hooks-')
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.test_bin = self.root / '.git/test-bin'
        self.git('init', '-b', 'main')
        # Override inherited global configuration for reproducible hook behavior.
        self.git('config', '--local', 'core.hooksPath', '.git/hooks')
        for name in ('.githooks/post-merge', '.githooks/post-rewrite',
                     'scripts/check-herdr-update', 'scripts/setup-git-hooks'):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(SOURCE / name, target)
        (self.root / 'herdr').mkdir()
        (self.root / 'herdr/config').write_text('initial\n')
        (self.root / 'other').write_text('initial\n')
        (self.root / 'scripts/setup-screenshot-clipboard').write_text(
            'import sys\nfrom pathlib import Path\n'
            'Path(".git/screenshot-setup").write_text(" ".join(sys.argv[1:]))\n')
        self.test_bin.mkdir()
        self.set_platform('Darwin')
        self.git('add', '.')
        self.git('commit', '-m', 'Initial')
        self.git('config', '--local', '--unset', 'core.hooksPath')

    def set_platform(self, platform):
        uname = self.test_bin / 'uname'
        uname.write_text(f'#!/bin/sh\nprintf "%s\\n" {platform}\n')
        uname.chmod(0o755)

    def run_command(self, *args, check=True):
        env = os.environ.copy()
        env['PATH'] = f'{self.test_bin}{os.pathsep}{env["PATH"]}'
        return subprocess.run(args, cwd=self.root, text=True,
                              capture_output=True, check=check, env=env)

    def git(self, *args):
        return self.run_command('git', '-c', 'commit.gpgsign=false',
                                '-c', 'user.name=Hook Test',
                                '-c', 'user.email=hook@example.invalid', *args)

    def install(self, check=True):
        return self.run_command('bash', 'scripts/setup-git-hooks', '--apply', check=check)

    def change(self, path, content):
        (self.root / path).write_text(content)
        self.git('add', path)
        self.git('commit', '-m', 'Change ' + path)

    def test_fast_forward_reminds_for_herdr_changes(self):
        self.install()
        self.git('checkout', '-b', 'incoming')
        self.change('herdr/config', 'updated\n')
        self.git('checkout', 'main')
        result = self.git('merge', '--ff-only', 'incoming')
        self.assertIn('./scripts/update-herdr', result.stderr)
        self.assertEqual((self.root / '.git/screenshot-setup').read_text(), '--apply')

    def test_unrelated_merge_is_quiet(self):
        self.install()
        self.git('checkout', '-b', 'incoming')
        self.change('other', 'unrelated\n')
        self.git('checkout', 'main')
        result = self.git('merge', '--ff-only', 'incoming')
        self.assertNotIn('./scripts/update-herdr', result.stderr)

    def test_non_macos_merge_skips_screenshot_setup(self):
        self.set_platform('Linux')
        self.install()
        self.git('checkout', '-b', 'incoming')
        self.change('other', 'unrelated\n')
        self.git('checkout', 'main')
        self.git('merge', '--ff-only', 'incoming')
        self.assertFalse((self.root / '.git/screenshot-setup').exists())

    def test_gui_mod_merge_reminds(self):
        self.install()
        self.git('checkout', '-b', 'incoming')
        (self.root / 'herdr-app/mods').mkdir(parents=True)
        self.change('herdr-app/mods/new-mod.js', 'export default {}\n')
        self.git('checkout', 'main')
        result = self.git('merge', '--ff-only', 'incoming')
        self.assertIn('./scripts/update-herdr', result.stderr)

    def test_rebase_reminds_for_incoming_herdr_changes(self):
        self.install()
        self.git('checkout', '-b', 'local')
        self.change('other', 'local work\n')
        self.git('checkout', 'main')
        self.change('herdr/config', 'incoming\n')
        self.git('checkout', 'local')
        result = self.git('rebase', 'main')
        self.assertIn('./scripts/update-herdr', result.stderr)
        self.assertEqual((self.root / '.git/screenshot-setup').read_text(), '--apply')

    def test_setup_is_repeatable(self):
        self.install()
        self.install()
        self.assertEqual(self.git('config', '--local', '--get', 'core.hooksPath').stdout.strip(),
                         '.githooks')

    def test_custom_hooks_path_is_preserved(self):
        self.git('config', '--local', 'core.hooksPath', 'custom-hooks')
        result = self.install(check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn('refusing', result.stderr)
        self.assertEqual(self.git('config', '--local', '--get', 'core.hooksPath').stdout.strip(),
                         'custom-hooks')

    def test_existing_pull_hook_is_preserved(self):
        path = self.root / '.git/hooks/post-merge'
        path.write_text('#!/bin/sh\nexit 0\n')
        result = self.install(check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn('refusing', result.stderr)
        self.assertEqual(path.read_text(), '#!/bin/sh\nexit 0\n')


if __name__ == '__main__':
    unittest.main()
