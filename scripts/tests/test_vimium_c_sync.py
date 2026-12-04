import importlib.machinery
import importlib.util
import io
import json
from pathlib import Path
import select
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / 'vimium-c-native-host'
loader = importlib.machinery.SourceFileLoader('vimium_host', str(SCRIPT))
spec = importlib.util.spec_from_loader(loader.name, loader)
host = importlib.util.module_from_spec(spec)
loader.exec_module(host)


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = host.State(self.root)
        self.original = {'name': 'Vimium C', 'vimSync': False, 'autoDarkMode': 2,
                         'keyMappings': ['unmapAll', 'map <m-p> Vomnibar.activateTabSelection']}
        self.state.config.write_text(json.dumps(self.original))
        self.state.css.write_text('/* #omni */\nbody { color: red; }\n')

    def enable_palette_fixture(self):
        root = SCRIPT.parents[1]
        shutil.copytree(root / 'themes/palettes', self.root / 'themes/palettes')
        shutil.copyfile(root / 'themes/catalog.json', self.root / 'themes/catalog.json')
        renderer = self.root / 'zsh/.local/bin/desktop-theme'
        renderer.parent.mkdir(parents=True)
        shutil.copyfile(root / 'zsh/.local/bin/desktop-theme', renderer)
        self.state.css.write_text('/* #omni */\n' + host.PALETTE_SLOT + '\nbody { border-radius: 12px; }\n')

    def test_live_palette_changes_revision_without_writing_css(self):
        self.enable_palette_fixture()
        before = self.state.css.read_text()
        with patch.object(host, 'system_appearance', return_value='light'):
            dawn = self.state.snapshot()
            self.assertIn('--skin-bg: #faf4ed;', dawn['values']['userDefinedCss'])
            local = self.root / 'themes/.local/selection.json'
            local.parent.mkdir()
            local.write_text(json.dumps({'terminal_themes': {'light': 'latte', 'dark': 'mocha'}}))
            latte = self.state.snapshot()
            self.assertIn('--skin-bg: #eff1f5;', latte['values']['userDefinedCss'])
            self.assertNotEqual(dawn['revision'], latte['revision'])
            with self.assertRaisesRegex(ValueError, 'changed meanwhile'):
                self.state.export({'revision': dawn['revision'], 'changes': {'autoDarkMode': 1}})
        self.assertEqual(self.state.css.read_text(), before)
        with patch.object(host, 'system_appearance', return_value='dark'):
            dark = self.state.snapshot()
            self.assertIn('--skin-bg: #1e1e2e;', dark['values']['userDefinedCss'])
            self.assertNotEqual(latte['revision'], dark['revision'])

    def test_options_css_export_keeps_layout_but_does_not_commit_generated_colors(self):
        self.enable_palette_fixture()
        with patch.object(host, 'system_appearance', return_value='light'):
            current = self.state.snapshot()
            edited = current['values']['userDefinedCss'].replace('12px', '16px')
            self.state.export({'revision': current['revision'], 'changes': {'userDefinedCss': edited}})
        saved = self.state.css.read_text()
        self.assertIn('16px', saved)
        self.assertIn(host.PALETTE_SLOT, saved)
        self.assertNotIn('--skin-bg', saved)
        self.assertNotIn(host.PALETTE_BEGIN, saved)

    def test_manual_vimium_mode_retains_both_palette_variants(self):
        self.enable_palette_fixture()
        css = host.vimium_css(self.root, self.state.css.read_text())
        self.assertIn('body {\n  color-scheme: light;', css)
        self.assertIn('body.has-dark {\n  color-scheme: dark;', css)

    def test_real_website_delivery_with_chrome_host_interpreter(self):
        # Match the interpreter in the installed launcher, not the test runner's Python.
        interpreter = Path('/Library/Developer/CommandLineTools/usr/bin/python3')
        if not interpreter.exists():
            self.skipTest('Apple native-host Python is unavailable')
        process = subprocess.Popen([str(interpreter), str(SCRIPT)], stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
        def cleanup():
            if process.poll() is None:
                process.terminate()
            process.communicate(timeout=5)
        self.addCleanup(cleanup)
        messages = []
        for _ in range(2):
            self.assertTrue(select.select([process.stdout], [], [], 5)[0], 'No host response')
            message = host.receive(process.stdout)
            self.assertIsNotNone(message, 'Native host crashed before delivering website colors')
            messages.append(message)
        self.assertEqual([message['type'] for message in messages], ['settings', 'themes'])
        self.assertIn(host.PALETTE_BEGIN, messages[0]['values']['userDefinedCss'])
        self.assertIn('--skin-bg:', messages[0]['values']['userDefinedCss'])
        github = messages[1]['styles']['github']
        self.assertIn('color-scheme:', github)
        self.assertIn('--bgColor-default:', github)
        self.assertNotIn('@-moz-document', github)

    def test_explicit_os_mode_ignores_browser_theme_media_preference(self):
        root = SCRIPT.parents[1]
        for mode in ('light', 'dark'):
            styles = host.website_snapshot(root, mode)['styles']
            for site in ('github', 'linear', 'slack'):
                self.assertIn('color-scheme: ' + mode, styles[site])
                self.assertNotIn('@media', styles[site])
                self.assertNotIn('@-moz-document', styles[site])
            self.assertNotIn('gmail', styles)

    def test_slack_status_contains_only_validated_badge_and_heartbeat(self):
        status_file = self.state.local / 'slack-status.json'
        for status in ({'tabs': 2, 'badge': '3'}, {'tabs': 1, 'badge': '•'}, {'tabs': 0, 'badge': ''}):
            with patch.object(host.time, 'time', return_value=123):
                host.save_slack_status(self.state, status)
            self.assertEqual(json.loads(status_file.read_text()), {**status, 'updated_at': 123})
        before = status_file.read_text()
        for invalid in (None, {}, {'tabs': True, 'badge': ''}, {'tabs': 0, 'badge': '1'},
                        {'tabs': 1, 'badge': 'message text'}, {'tabs': 1, 'badge': '0'},
                        {'tabs': 1, 'badge': '2', 'url': 'https://app.slack.com/'}):
            with self.assertRaises(ValueError):
                host.save_slack_status(self.state, invalid)
            self.assertEqual(status_file.read_text(), before)

    def test_export_only_changes_managed_fields_and_separate_css(self):
        snapshot = self.state.snapshot()
        new = self.state.export({'revision': snapshot['revision'], 'changes': {
            'autoDarkMode': 1, 'keyMappings': 'unmapAll\nmap t nextTab',
            'userDefinedCss': '/* #omni */\nbody { color: blue; }'}})
        data = json.loads(self.state.config.read_text())
        self.assertEqual(data['name'], 'Vimium C')
        self.assertEqual(data['keyMappings'], ['unmapAll', 'map t nextTab'])
        self.assertNotIn('userDefinedCss', data)
        self.assertIn('blue', self.state.css.read_text())
        self.assertNotEqual(new['revision'], snapshot['revision'])

    def test_stale_browser_does_not_overwrite_new_disk_settings(self):
        snapshot = self.state.snapshot()
        self.state.css.write_text('new theme from git pull')
        with self.assertRaisesRegex(ValueError, 'changed meanwhile'):
            self.state.export({'revision': snapshot['revision'], 'changes': {'autoDarkMode': 1}})
        self.assertEqual(json.loads(self.state.config.read_text())['autoDarkMode'], 2)
        self.assertEqual(self.state.css.read_text(), 'new theme from git pull')

    def test_reject_unmanaged_keys_and_google_sync_without_writing(self):
        before = self.state.config.read_text()
        for change in ({'extAllowList': '*'}, {'vimSync': True}, {'autoDarkMode': 9}):
            with self.assertRaises(ValueError):
                self.state.export({'revision': self.state.snapshot()['revision'], 'changes': change})
        self.assertEqual(self.state.config.read_text(), before)

    def test_invalid_json_is_not_accepted(self):
        self.state.config.write_text('{')
        with self.assertRaises(ValueError):
            self.state.snapshot()

    def test_fragmented_native_framing(self):
        payload = json.dumps({'theme': 'Rosé Pine'}).encode()
        class Fragmented(io.BytesIO):
            def read(self, size=-1):
                return super().read(min(size, 2))
        stream = Fragmented(struct.pack('=I', len(payload)) + payload)
        self.assertEqual(host.receive(stream), {'theme': 'Rosé Pine'})
        self.assertIsNone(host.receive(stream))
        with self.assertRaises(ValueError):
            host.receive(io.BytesIO(struct.pack('=I', 2 ** 21)))

    def test_native_process_live_updates_exports_and_reload(self):
        self.state.marker.parent.mkdir(parents=True)
        self.state.marker.write_text('{"build":"first"}')
        code = ('import importlib.machinery,importlib.util,sys; '
                'loader=importlib.machinery.SourceFileLoader("host",sys.argv[1]); '
                'spec=importlib.util.spec_from_loader(loader.name,loader); '
                'm=importlib.util.module_from_spec(spec); loader.exec_module(m); m.serve(sys.argv[2])')
        process = subprocess.Popen([sys.executable, '-c', code, str(SCRIPT), str(self.root)],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   bufsize=0)
        def cleanup():
            if process.poll() is None:
                process.terminate()
            process.communicate(timeout=5)
        self.addCleanup(cleanup)
        def receive():
            while True:
                self.assertTrue(select.select([process.stdout], [], [], 5)[0], 'No host response')
                message = host.receive(process.stdout)
                if message['type'] != 'slack-status-request':
                    return message
                payload = json.dumps({'type': 'slack-status', 'status': {'tabs': 1, 'badge': '•'}}).encode()
                process.stdin.write(struct.pack('=I', len(payload)) + payload)
        snapshot = receive()
        self.assertEqual(snapshot['type'], 'settings')
        self.state.css.write_text('/* #omni */ body { color: green; }')
        updated = receive()
        self.assertIn('green', updated['values']['userDefinedCss'])
        self.assertEqual(json.loads((self.state.local / 'slack-status.json').read_text())['badge'], '•')
        payload = json.dumps({'type': 'export', 'revision': updated['revision'],
                              'changes': {'autoDarkMode': 1}}).encode()
        process.stdin.write(struct.pack('=I', len(payload)) + payload)
        exported = receive()
        self.assertEqual(exported['values']['autoDarkMode'], 1)
        self.assertEqual(json.loads(self.state.config.read_text())['autoDarkMode'], 1)
        self.state.config.write_text('{')
        self.assertEqual(receive()['type'], 'error')
        self.state.config.write_text(json.dumps(self.original))
        self.assertEqual(receive()['type'], 'settings')
        self.state.marker.write_text('{"build":"second"}')
        self.assertEqual(receive()['type'], 'reload')


if __name__ == '__main__':
    unittest.main()
