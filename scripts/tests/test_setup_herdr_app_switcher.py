import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

SETUP = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'setup-herdr-app-switcher'))


class SwitcherInstallTests(unittest.TestCase):
    def test_merge_preserves_other_shortcuts_and_native_palette(self):
        original = {'global': {'cmd-k': 'mod.open:picker', 'cmd-shift-p': 'app.palette',
                               'cmd-n': 'mod.open:project-picker'}, 'terminal': {'cmd-c': 'terminal.copy'}}
        before = json.dumps(original)
        result = SETUP['merged_keys'](original)
        self.assertEqual(result['global']['cmd-k'], SETUP['ACTION'])
        self.assertEqual(result['global']['ctrl-alt-shift-k'], SETUP['ACTION'])
        self.assertEqual(result['global']['cmd-shift-p'], 'app.palette')
        self.assertEqual(result['global']['cmd-n'], 'mod.open:project-picker')
        self.assertEqual(result['terminal'], original['terminal'])
        self.assertEqual(json.dumps(original), before)

    def test_conflicting_global_or_context_shortcut_is_not_overwritten(self):
        for keys in ({'global': {'cmd-k': 'custom.action'}},
                     {'global': {}, 'terminal': {'cmd-k': 'send:special'}}):
            with self.assertRaisesRegex(ValueError, 'another binding'):
                SETUP['merged_keys'](keys)

    def test_installer_previews_backs_up_and_checks_before_changing_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            keys = home / 'keys.json'
            original = json.dumps({'global': {'cmd-k': 'mod.open:picker'}})
            keys.write_text(original)
            SETUP['install'](home)
            self.assertFalse((home / 'mods').exists())
            self.assertEqual(keys.read_text(), original)
            def check(command, **kwargs):
                self.assertEqual(command[:2], ['herdr-app', 'check'])
                self.assertEqual(keys.read_text(), original)
            with patch('subprocess.run', side_effect=check):
                SETUP['install'](home, apply=True)
            self.assertEqual(json.loads(keys.read_text())['global']['cmd-k'], SETUP['ACTION'])
            backup = next(home.glob('switcher-backup-*'))
            self.assertEqual((backup / 'keys.json').read_text(), original)

    def test_failed_mod_check_keeps_the_previous_binding(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            keys = home / 'keys.json'
            original = json.dumps({'global': {'cmd-k': 'mod.open:picker'}})
            keys.write_text(original)
            with patch('subprocess.run', side_effect=RuntimeError('check failed')):
                with self.assertRaisesRegex(RuntimeError, 'check failed'):
                    SETUP['install'](home, apply=True)
            self.assertEqual(keys.read_text(), original)


if __name__ == '__main__':
    unittest.main()
