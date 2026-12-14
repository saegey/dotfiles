import importlib.machinery
import importlib.util
from pathlib import Path
import plistlib
import tempfile
import unittest
from unittest.mock import patch

source = Path(__file__).resolve().parents[1] / 'setup-iphone'
loader = importlib.machinery.SourceFileLoader('setup_iphone', str(source))
spec = importlib.util.spec_from_loader(loader.name, loader)
setup = importlib.util.module_from_spec(spec)
loader.exec_module(setup)

CERT = Path(__file__).resolve().parents[2] / 'iphone/profiles/certs/caddy-local-authority-2026.pem'


class LayoutTests(unittest.TestCase):
    plan = [['com.apple.mobilephone'], ['com.a.one', 'com.a.gone'], ['com.b.two']]

    def test_unplaced_apps_go_into_sorted_folders_on_a_last_page(self):
        available = ['com.apple.mobilephone', 'com.a.one', 'com.b.two', 'com.z.zebra', 'com.y.apple', '/']
        names = {'com.z.zebra': 'Zebra', 'com.y.apple': 'Apple'}
        layout, missing = setup.build_layout(self.plan, available, names)
        self.assertEqual(missing, ['com.a.gone'])
        self.assertEqual(layout[:3], [['com.apple.mobilephone'], ['com.a.one'], ['com.b.two']])
        self.assertEqual(layout[3], [['Apps A–Z', ['com.y.apple', 'com.z.zebra']]])

    def test_an_icon_cfgutil_rejects_comes_out_of_pages_and_folders(self):
        layout = [['a', 'x'], [['Apps', ['b', 'x'], ['c']]], ['x']]
        self.assertEqual(setup.without_icon(layout, 'x'), [['a'], [['Apps', ['b'], ['c']]], []])

    def test_web_apps_use_their_web_clip_id(self):
        names = setup.app_names([
            {'bundleIdentifier': 'com.apple.WebKit.PushBundle.5EE00A6D', 'displayName': 'herdr'},
            {'bundleIdentifier': 'com.google.Maps', 'itunesName': 'Google Maps'}])
        self.assertEqual(names, {'5EE00A6D': 'herdr', 'com.google.Maps': 'Google Maps'})

    def test_removed_apps_are_left_out(self):
        layout, missing = setup.build_layout(self.plan, ['com.apple.mobilephone', 'com.a.one', 'com.x.bad'],
                                             {}, remove=['com.a.one', 'com.x.bad'])
        self.assertEqual(layout, [['com.apple.mobilephone'], [], []])
        self.assertIn('com.a.one', missing)

    def test_folders_split_evenly_and_page_by_nine(self):
        icons = [f'com.app.n{i:03d}' for i in range(100)]
        folders = setup.folders_for(icons, {icon: icon[-4:] for icon in icons})
        self.assertEqual([len(setup.folder_icons(f)) for f in folders], [34, 34, 32])
        self.assertTrue(all(len(page) <= 9 for f in folders for page in f[1:]))

    def test_compare_ignores_blanks_and_folder_arrangement(self):
        expected = [['a'], ['b'], [['Apps', ['c', 'd']]]]
        actual = [['a'], ['b', '/'], [['Other', ['d']], 'c']]
        self.assertEqual(setup.compare_layout(expected, actual), [])
        self.assertEqual(len(setup.compare_layout(expected, [['a'], ['x'], ['c', 'd']])), 2)
        self.assertIn('Missing', setup.compare_layout(expected, [['a'], ['b'], ['c']])[0])


class ProfileTests(unittest.TestCase):
    def test_root_certificate_profile_is_stable(self):
        first = setup.root_certificate_profile(CERT)
        self.assertEqual(first, setup.root_certificate_profile(CERT))
        self.assertEqual(first['PayloadDisplayName'], 'Caddy Local Authority - 2026 ECC Root')
        self.assertEqual(first['PayloadIdentifier'], 'dotfiles.iphone.cert.caddy-local-authority-2026')
        self.assertEqual(first['PayloadContent'][0]['PayloadType'], 'com.apple.security.root')
        self.assertNotEqual(first['PayloadUUID'], first['PayloadContent'][0]['PayloadUUID'])

    def test_profile_uuids_follow_content(self):
        def build(url):
            payload = {'PayloadType': 'com.apple.webClip.managed', 'PayloadIdentifier': 'x.clip', 'URL': url}
            return setup.finish_profile('x', 'X', 'test', [payload])
        self.assertEqual(build('a://'), build('a://'))
        self.assertNotEqual(build('a://')['PayloadUUID'], build('b://')['PayloadUUID'])
        self.assertNotEqual(build('a://')['PayloadContent'][0]['PayloadUUID'], build('b://')['PayloadContent'][0]['PayloadUUID'])

    def test_launchers_profile_has_a_web_clip_with_an_icon_per_launcher(self):
        config = {'launchers': [{'id': 'mail', 'text': 'mail', 'label': 'Mail', 'url': 'googlegmail://', 'webclip': True},
                                {'id': 'chat', 'text': 'chat', 'label': 'Slack', 'url': 'slack://'}]}
        with tempfile.TemporaryDirectory() as directory, patch.object(setup, 'render') as render:
            render.side_effect = lambda *args: Path(args[1]).write_bytes(b'png') if args[0] == 'icon' else ''
            profile = setup.launchers_profile(config, 'Mono', directory)
        self.assertEqual(len(profile['PayloadContent']), 1)  # only launchers marked webclip
        clip = profile['PayloadContent'][0]
        self.assertEqual(profile['PayloadIdentifier'], 'dotfiles.iphone.launchers')
        self.assertEqual((clip['PayloadType'], clip['Label'], clip['URL'], clip['Icon']),
                         ('com.apple.webClip.managed', 'Mail', 'googlegmail://', b'png'))
        self.assertEqual(render.call_args.args[6], 4)  # shared columns: at least four

    def test_desired_profiles_writes_mobileconfig_files(self):
        with tempfile.TemporaryDirectory() as directory:
            profiles = setup.desired_profiles(directory)
            self.assertTrue(profiles)
            for path, profile in profiles:
                self.assertEqual(plistlib.loads(path.read_bytes())['PayloadIdentifier'], profile['PayloadIdentifier'])

    def test_profiles_preview_skips_installed_and_reports_others(self):
        installed = {'configurationProfiles': [
            {'identifier': 'dotfiles.iphone.cert.caddy-local-authority-2026', 'displayName': 'x'},
            {'identifier': 'abc', 'displayName': 'Someone else'}]}
        args = type('Args', (), {'apply': False, 'output': None, 'only': ['caddy-local-authority-2026']})()
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(setup, 'STATE', Path(directory) / 'state.json'), \
                patch.object(setup, 'device_properties', return_value=installed), \
                patch.object(setup, 'cfgutil') as cfgutil, patch('builtins.print') as output:
            setup.cmd_profiles(args)
        cfgutil.assert_not_called()
        printed = '\n'.join(str(c.args[0]) for c in output.call_args_list)
        self.assertIn('Installed: Caddy', printed)
        self.assertIn('Not in dotfiles: Someone else', printed)


if __name__ == '__main__':
    unittest.main()
