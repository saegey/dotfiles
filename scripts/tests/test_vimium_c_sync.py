import importlib.machinery
import importlib.util
import io
import json
from pathlib import Path
import select
import struct
import subprocess
import sys
import tempfile
import unittest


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
            self.assertTrue(select.select([process.stdout], [], [], 5)[0], 'No host response')
            return host.receive(process.stdout)
        snapshot = receive()
        self.assertEqual(snapshot['type'], 'settings')
        self.state.css.write_text('/* #omni */ body { color: green; }')
        updated = receive()
        self.assertIn('green', updated['values']['userDefinedCss'])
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
