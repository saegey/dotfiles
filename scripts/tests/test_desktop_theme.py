import json
import plistlib
from pathlib import Path
import runpy
import re
import shutil
import tempfile
import unittest
import tomllib
from unittest.mock import patch
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
THEME = runpy.run_path(str(ROOT / 'zsh/.local/bin/desktop-theme'))
TARGETS = json.loads((ROOT / 'themes/catalog.json').read_text())['targets']
PRESETS = tuple(path.stem for path in sorted((ROOT / 'themes/palettes').glob('*.json')))


def copy_configs(root):
    for rel in THEME['CONFIGS'].values():
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, dest)
    shutil.copytree(ROOT / 'themes', root / 'themes')


class DesktopThemeTests(unittest.TestCase):
    def test_local_switch_preserves_templates_and_materializes_stow_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root, home = Path(directory) / 'repo', Path(directory) / 'home'
            root.mkdir()
            home.mkdir()
            copy_configs(root)
            (home / '.config').mkdir()
            (home / '.config/ghostty').symlink_to(root / 'ghostty/.config/ghostty')
            original = {p: p.read_bytes() for p in root.rglob('*') if p.is_file()}
            pair = {'light': 'rose-pine-dawn', 'dark': 'rose-pine-moon'}
            result = THEME['local_render'](root, THEME['palette'](root, 'nord'),
                                           ['ghostty', 'github', 'chrome'], home, None, pair)
            self.assertEqual(original, {p: p.read_bytes() for p in root.rglob('*') if p.is_file()})
            links = THEME['detach_local_links'](result, root, home)
            THEME['write_files'](result)
            self.assertFalse((home / '.config/ghostty').is_symlink())
            self.assertEqual(original, {p: p.read_bytes() for p in original})
            self.assertIn('light:dotfiles-desktop-light', (home / '.config/ghostty/config').read_text())
            sidebar = root / 'browser/extensions/.local/appearance/themes/chrome-sidebar/manifest.json'
            manifest = json.loads(sidebar.read_text())
            self.assertNotEqual(manifest['theme']['colors']['frame'], manifest['theme']['colors']['toolbar'])
            THEME['restore_local_links'](links)
            self.assertTrue((home / '.config/ghostty').is_symlink())

    def test_website_pair_follows_os_instead_of_account_setting(self):
        colors = {mode: THEME['palette'](ROOT, key)['colors'] for mode, key in
                  {'light': 'rose-pine-dawn', 'dark': 'rose-pine-moon'}.items()}
        for site in ('github', 'linear', 'slack', 'gmail'):
            css = THEME['website_style'](site, colors['dark'], colors)
            for mode in ('light', 'dark'):
                self.assertIn(f'@media (prefers-color-scheme: {mode})', css)
                self.assertIn(colors[mode]['background'], css)
            self.assertEqual(css.count('@-moz-document'), 1)

    def test_personal_layout_uses_generated_pair_without_duplicate_backgrounds(self):
        layout = json.loads((ROOT / 'herdr-app/.config/herdr-app/layouts/main-music.json').read_text())
        self.assertTrue(layout['window_blur'])
        self.assertEqual(layout['terminal_opacity'], 0)
        self.assertEqual(layout['theme'], {'light': 'dotfiles-desktop-light', 'dark': 'dotfiles-desktop-dark'})
        def walk(node):
            yield node
            for child in node.get('children', []):
                yield from walk(child)
        frames = [node['content']['pane'] for node in walk(layout)
                  if isinstance(node.get('content', {}).get('pane'), dict)]
        self.assertTrue(frames)
        self.assertTrue(all(frame['background'] == 'terminal_surface' for frame in frames))

    def test_family_names_select_shared_palette_and_terminal_pair(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_configs(root)
            script = root / 'zsh/.local/bin/desktop-theme'
            script.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / 'zsh/.local/bin/desktop-theme', script)
            catalog = json.loads((root / 'themes/catalog.json').read_text())
            for family, pair in catalog['terminal_presets'].items():
                before = {p: p.read_bytes() for p in root.rglob('*') if p.is_file()}
                preview = subprocess.run([sys.executable, str(script), family, '--source-only', '--dry-run'],
                                         capture_output=True, text=True)
                self.assertEqual(preview.returncode, 0, preview.stderr)
                self.assertEqual(before, {p: p.read_bytes() for p in root.rglob('*') if p.is_file()})
                applied = subprocess.run([sys.executable, str(script), family, '--source-only'],
                                         capture_output=True, text=True)
                self.assertEqual(applied.returncode, 0, applied.stderr)
                saved = json.loads((root / 'themes/catalog.json').read_text())
                self.assertEqual(saved['selected'], pair['dark'])
                self.assertEqual(saved['terminal_themes'], pair)
                check = subprocess.run([sys.executable, str(script), '--source-only', '--check'],
                                       capture_output=True, text=True)
                self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_terminal_preset_cli_switches_all_pairs_without_changing_other_apps(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_configs(root)
            script = root / 'zsh/.local/bin/desktop-theme'
            script.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / 'zsh/.local/bin/desktop-theme', script)
            catalog = json.loads((root / 'themes/catalog.json').read_text())
            untouched = {root / rel: (root / rel).read_bytes()
                         for app, rel in THEME['CONFIGS'].items()
                         if app not in ('ghostty', 'herdr', 'herdr-app', 'dinky', 'hammerspoon')}
            def cli(*args):
                return subprocess.run([sys.executable, str(script), *args],
                                      capture_output=True, text=True)
            for name, pair in catalog['terminal_presets'].items():
                before = {p: p.read_bytes() for p in root.rglob('*') if p.is_file()}
                preview = cli('--terminal-preset', name, '--source-only', '--dry-run')
                self.assertEqual(preview.returncode, 0, preview.stderr)
                self.assertEqual(before, {p: p.read_bytes() for p in root.rglob('*') if p.is_file()})
                applied = cli('--terminal-preset', name, '--source-only')
                self.assertEqual(applied.returncode, 0, applied.stderr)
                saved = json.loads((root / 'themes/catalog.json').read_text())
                self.assertEqual(saved['terminal_themes'], pair)
                self.assertEqual(saved['selected'], catalog['selected'])
                for mode, key in pair.items():
                    colors = THEME['palette'](root, key)['colors']
                    self.assertEqual(THEME['appearance'](colors), mode)
                    asset = root / ('ghostty/.config/ghostty/themes/dotfiles-desktop-' + mode)
                    self.assertIn('background = ' + colors['background'], asset.read_text())
                    app_asset = root / ('herdr-app/.config/herdr-app/themes/dotfiles-desktop-' + mode + '.json')
                    self.assertEqual(json.loads(app_asset.read_text())['foreground'], colors['foreground'])
                    # Herdr ignores alpha when using this RGB for terminal contrast.
                    exported = json.loads(app_asset.read_text())['colors']['background']
                    self.assertEqual(exported[:7], colors['background'])
                    self.assertEqual(exported[7:], '00')
                    self.assertEqual(THEME['appearance']({'background': exported[:7], 'foreground': colors['foreground']}), mode)
                    custom = tomllib.loads((root / THEME['CONFIGS']['herdr']).read_text())['theme']['custom']
                    self.assertEqual(custom[mode]['text'], colors['foreground'])
                for mode, key in pair.items():
                    manifest = json.loads((root / ('browser/themes/chrome-' + mode + '/manifest.json')).read_text())
                    color = THEME['palette'](root, key)['colors']['background']
                    expected = [int(color[i:i+2], 16) for i in (1, 3, 5)]
                    self.assertEqual(manifest['theme']['colors']['toolbar'], expected)
                    self.assertNotIn('permissions', manifest)
                    for image in manifest['theme']['images'].values():
                        asset = root / ('browser/themes/chrome-' + mode) / image
                        self.assertTrue(asset.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))
                self.assertEqual((root / 'browser/themes/chrome/manifest.json').read_text(),
                                 (root / 'browser/themes/chrome-dark/manifest.json').read_text())
                dark = THEME['palette'](root, pair['dark'])['colors']
                borders = tomllib.loads((root / THEME['CONFIGS']['dinky']).read_text())['borders']
                self.assertEqual(borders['active-color'], dark['accent'])
                self.assertEqual(borders['inactive-color'], dark['border'])
                overlay = (root / THEME['CONFIGS']['hammerspoon']).read_text()
                channels = [int(dark['accent'][i:i+2], 16) for i in (1, 3, 5)]
                self.assertIn('strokeColor = { red = %d / 255, green = %d / 255, blue = %d / 255' % tuple(channels), overlay)
                self.assertEqual(untouched, {p: p.read_bytes() for p in untouched})
                self.assertEqual(json.loads((root / THEME['CONFIGS']['herdr-app']).read_text())['minimum_contrast'], 4.5)
                preview = cli('--terminal-preset', name, '--source-only', '--dry-run')
                self.assertNotIn('Would update:', preview.stdout)
            before = (root / 'themes/catalog.json').read_bytes()
            self.assertNotEqual(cli('--terminal-preset', 'missing', '--source-only').returncode, 0)
            self.assertEqual(before, (root / 'themes/catalog.json').read_bytes())

    def test_herdr_desktop_pair_follows_system_without_forcing_appearance(self):
        pair = {'light': 'rose-pine-dawn', 'dark': 'rose-pine-moon'}
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            local = home / '.config/herdr-app/settings.json'
            local.parent.mkdir(parents=True)
            local.write_text(json.dumps({'theme': 'old', 'appearance': 'dark', 'zoom': 1.2}))
            result = THEME['render'](ROOT, THEME['palette'](ROOT, 'nord'), ['herdr-app'], home,
                                     terminal_themes=pair)
            settings = json.loads(result[local])
            self.assertNotIn('appearance', settings)
            self.assertEqual(settings['zoom'], 1.2)
            self.assertEqual(settings['theme'], {'light': 'dotfiles-desktop-light', 'dark': 'dotfiles-desktop-dark'})
            for mode, key in pair.items():
                colors = THEME['palette'](ROOT, key)['colors']
                theme = json.loads(result[home / ('.config/herdr-app/themes/dotfiles-desktop-' + mode + '.json')])
                self.assertEqual(theme['background'], colors['background'])
                self.assertEqual(theme['colors']['chrome'], colors['panel'])
                self.assertEqual(theme['colors']['background'], colors['background'] + '00')
                self.assertEqual(theme['colors']['terminal_surface'], colors['background'] + '00')
                self.assertEqual(theme['colors']['canvas'], colors['background'] + 'e6')
            with patch('shutil.which', return_value='/bin/tool'), patch('subprocess.run') as run:
                THEME['reload_apps'](['herdr-app'], pair)
                run.assert_not_called()  # settings hot reload; manual theme selection overrides the pair

    def test_terminal_pair_tracks_appearance_and_preserves_local_overrides(self):
        pair = {'light': 'rose-pine-dawn', 'dark': 'rose-pine-moon'}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'repo'
            root.mkdir()
            copy_configs(root)
            home = Path(directory) / 'home'
            local = home / '.config/ghostty/config'
            local.parent.mkdir(parents=True)
            local.write_text('theme = old\nfont-size = 18\n')
            native = home / 'Library/Application Support/com.mitchellh.ghostty/config.ghostty'
            native.parent.mkdir(parents=True)
            native.write_text('font-family = Local Font\n')
            theme = THEME['palette'](root, 'nord')
            result = THEME['render'](root, theme, ['ghostty', 'herdr'], home,
                                     terminal_themes=pair)
            self.assertIn('light:dotfiles-desktop-light,dark:dotfiles-desktop-dark', result[local])
            self.assertIn('font-size = 18', result[local])
            self.assertIn('light:dotfiles-desktop-light,dark:dotfiles-desktop-dark', result[native])
            self.assertIn('font-family = Local Font', result[native])
            herdr = tomllib.loads(result[root / THEME['CONFIGS']['herdr']])
            self.assertTrue(herdr['theme']['auto_switch'])
            self.assertEqual(set(herdr['theme']['custom']), {'light', 'dark'})
            for mode, key in pair.items():
                colors = THEME['palette'](root, key)['colors']
                self.assertEqual(herdr['theme']['custom'][mode]['text'], colors['foreground'])
                asset = home / ('.config/ghostty/themes/dotfiles-desktop-' + mode)
                self.assertIn('background = ' + colors['background'], result[asset])
            THEME['write_files'](result)
            self.assertEqual(result, THEME['render'](root, theme, ['ghostty', 'herdr'], home,
                                                   terminal_themes=pair))
            with self.assertRaisesRegex(ValueError, 'must use a light palette'):
                THEME['render'](root, theme, ['ghostty'], terminal_themes={'light': 'nord', 'dark': 'nord'})

    def test_sketchybar_stays_monochrome_across_all_palettes(self):
        source = (ROOT / THEME['CONFIGS']['sketchybar']).read_text()
        # Start with a colored config to also cover migration on other machines.
        colored = source.replace('0xffffffff', '0xffea9a97').replace('0xcc000000', '0xcc2a273f')
        for key in PRESETS:
            result = THEME['transform']('sketchybar', colored, THEME['palette'](ROOT, key)['colors'])
            self.assertEqual(result, source)
            self.assertIn('PANEL=0xcc000000', result)
            self.assertIn('TEXT=0xffffffff', result)

    def test_matcha_installs_theme_without_reading_or_modifying_account_config(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            config = home / '.config/matcha/config.json'
            config.parent.mkdir(parents=True)
            original = b'opaque-encrypted-account-config'
            config.write_bytes(original)
            for key in PRESETS:
                colors = THEME['palette'](ROOT, key)['colors']
                result = THEME['render'](ROOT, THEME['palette'](ROOT, key), ['matcha'], home)
                theme = json.loads(result[home / '.config/matcha/themes/dotfiles-desktop.json'])
                self.assertEqual(theme['name'], 'Dotfiles Desktop')
                self.assertEqual(theme['accent'], colors['accent'])
                self.assertEqual(theme['danger'], colors['red'])
                self.assertEqual(theme['dim_text'], colors['foreground'])
                self.assertNotIn(config, result)
                self.assertEqual(config.read_bytes(), original)

    def test_groovenet_exports_readable_semantic_colors_for_every_palette(self):
        def contrast(a, b):
            low, high = sorted((THEME['luminance'](a), THEME['luminance'](b)))
            return (high + 0.05) / (low + 0.05)
        for key in PRESETS:
            with self.subTest(palette=key):
                theme = THEME['palette'](ROOT, key)
                colors = theme['colors']
                result = THEME['render'](ROOT, theme, ['groovenet'])
                style = result[ROOT / 'browser/groovenet-theme.user.css']
                self.assertIn('@-moz-document domain("groovenet.home.arpa")', style)
                self.assertIn('html:root[data-palette]', style)
                self.assertIn('color-scheme: ' + THEME['appearance'](colors), style)
                tokens = dict(re.findall(r'--gn-([\w-]+): (#[0-9a-f]{6}) !important;', style))
                self.assertEqual(tokens['ground'], colors['background'])
                self.assertEqual(tokens['surface'], colors['panel'])
                self.assertEqual(tokens['accent-solid'], colors['accent'])
                self.assertGreaterEqual(contrast(tokens['accent-contrast'], tokens['accent-solid']), 4.5)
                for bg in ('ground', 'surface'):
                    self.assertGreaterEqual(contrast(tokens['ink-muted'], tokens[bg]), 4.5)
                for prefix in ('accent', 'status-missing', 'status-analysis', 'status-genre', 'status-success'):
                    for bg in ('ground', 'surface', prefix + '-subtle'):
                        self.assertGreaterEqual(contrast(tokens[prefix + '-fg'], tokens[bg]), 4.5)

    def test_groovenet_pair_follows_app_mode_independently_of_shared_palette(self):
        pair = {'light': 'rose-pine-dawn', 'dark': 'rose-pine-moon'}
        result = THEME['render'](ROOT, THEME['palette'](ROOT, 'nord'), ['groovenet'],
                                 terminal_themes=pair)
        style = result[ROOT / 'browser/groovenet-theme.user.css']
        blocks = re.findall(r'html:root\[data-palette\]([^\s]*) \{([^}]+)\}', style)
        self.assertEqual(len(blocks), 2)
        for selector, body in blocks:
            mode = 'dark' if selector == '.dark' else 'light'
            self.assertEqual(selector, '.dark' if mode == 'dark' else ':not(.dark)')
            colors = THEME['palette'](ROOT, pair[mode])['colors']
            self.assertIn('color-scheme: ' + mode + ' !important;', body)
            self.assertIn('--gn-ground: ' + colors['background'] + ' !important;', body)
            self.assertIn('--gn-ink: ' + colors['foreground'] + ' !important;', body)

    def test_linear_palette_preserves_status_colors_and_readable_primary_buttons(self):
        for key in PRESETS:
            colors = THEME['palette'](ROOT, key)['colors']
            style = THEME['assets']('linear', colors)['browser/linear-theme.user.css']
            self.assertIn('@-moz-document domain("linear.app")', style)
            self.assertIn('[class*="theme-provider-"]', style)
            # Legacy scopes reset aliases locally, including the header's
            # background; they must be overridden rather than inherited.
            self.assertIn('html:root .sx-bh3tsk, html:root .sx-1dbcpdm {', style)
            variables = dict(re.findall(r'--([\w-]+): (#[0-9a-f]{6}) !important;', style))
            self.assertEqual(variables['sx-1ubxoo9'], colors['background'])
            self.assertEqual(variables['sx-3zwjav'], colors['foreground'])
            self.assertEqual(variables['sx-n8xqcl'], colors['accent'])
            self.assertEqual(variables['header-color'], colors['background'])
            def contrast(text):
                low, high = sorted((THEME['luminance'](text), THEME['luminance'](colors['accent'])))
                return (high + .05) / (low + .05)
            self.assertEqual(contrast(variables['sx-ickszr']),
                             max(contrast(colors['background']), contrast(colors['foreground'])))
            # Linear owns semantic status/tag colors and the transparent control surface.
            for name in ('sx-wsz0k3', 'sx-i20l48', 'sx-1h56kua', 'sx-1fphd1n'):
                self.assertNotIn(name, variables)
            for unwanted in ('font-family', 'filter:', '@import', 'url(', '* {'):
                self.assertNotIn(unwanted, style)

    def test_slack_colors_use_valid_kit_and_legacy_formats_for_every_palette(self):
        for key in PRESETS:
            colors = THEME['palette'](ROOT, key)['colors']
            style = THEME['assets']('slack', colors)['browser/slack-theme.user.css']
            self.assertIn('@-moz-document domain("app.slack.com")', style)
            variables = dict(re.findall(r'--([\w-]+): ([^;]+) !important;', style))
            self.assertEqual(variables['dt_color-base-pry'], colors['background'])
            self.assertEqual(variables['dt_color-theme-base-sec'], colors['panel'])
            self.assertEqual(variables['dt_color-content-pry'], colors['foreground'])
            self.assertEqual(variables['dt_color-content-hgl-1'], colors['accent'])
            self.assertEqual(variables['sk-primary-background'], colors['background'])
            rgb = tuple(map(int, variables['sk_primary_background'].split(',')))
            self.assertEqual(rgb, tuple(int(colors['background'][i:i+2], 16) for i in (1, 3, 5)))
            def contrast(text):
                low, high = sorted((THEME['luminance'](text), THEME['luminance'](colors['accent'])))
                return (high + .05) / (low + .05)
            self.assertEqual(contrast(variables['dt_color-content-inv-hgl-1']),
                             max(contrast(colors['foreground']), contrast(colors['background'])))
            # Success, warning, error, and presence colors remain Slack-owned.
            for name in ('dt_color-content-hgl-2', 'dt_color-content-hgl-3', 'dt_color-content-imp'):
                self.assertNotIn(name, variables)
            for unwanted in ('display: none', 'filter:', '@import', 'url(', '* {',
                             'domain("slack.com")'):
                self.assertNotIn(unwanted, style)

    def test_gmail_export_is_mail_only_and_preserves_received_message_formatting(self):
        for key in PRESETS:
            colors = THEME['palette'](ROOT, key)['colors']
            style = THEME['assets']('gmail', colors)['browser/gmail-theme.user.css']
            self.assertIn('@-moz-document domain("mail.google.com")', style)
            for unwanted in ('domain("google.com")', 'github.com', '@import', 'url(', 'filter:',
                             'font-family', '* {', '.a3s *', '.a3s a', '.a3s img', 'display: none'):
                self.assertNotIn(unwanted, style)
            self.assertIn('--dt-background: ' + colors['background'], style)
            self.assertIn('--dt-accent: ' + colors['accent'], style)
            root = re.search(r':root \{(.*?)\}', style, re.S)[1]
            self.assertIn('color-scheme: ' + THEME['appearance'](colors), root)
            paper = re.search(r'\.a3s \{(.*?)\}', style, re.S)[1]
            self.assertIn('background-color: #ffffff', paper)
            self.assertIn('color: #202124', paper)
            unread = re.search(r'\.zA\.zE \{(.*?)\}', style, re.S)[1]
            self.assertIn('var(--dt-surface)', unread)
            self.assertIn('font-weight: 700', unread)
            self.assertIn('.zA[aria-selected="true"]', style)
            self.assertIn('.AD .Am', style)
            self.assertIn('caret-color: var(--dt-foreground)', style)

    def test_github_style_is_scoped_and_preserves_diff_colors_for_every_palette(self):
        for key in PRESETS:
            theme = THEME['palette'](ROOT, key)
            colors = theme['colors']
            exported = THEME['assets']('github', colors)
            style = exported['browser/github-theme.user.css']
            self.assertIn('@-moz-document domain("github.com")', style)
            for unwanted in ('linear.app', '@import', 'url(', 'font-family', '* {'):
                self.assertNotIn(unwanted, style)
            variables = dict(re.findall(r'--([\w-]+): (#[0-9a-f]{6}) !important;', style))
            self.assertEqual(variables['bgColor-default'], colors['background'])
            self.assertEqual(variables['fgColor-default'], colors['foreground'])
            self.assertEqual(variables['fgColor-link'], colors['accent'])
            self.assertEqual(variables['diffBlob-addition-fgColor-text'], colors['foreground'])
            self.assertEqual(variables['diffBlob-deletion-fgColor-text'], colors['foreground'])
            self.assertNotEqual(variables['diffBlob-addition-bgColor-line'], variables['diffBlob-deletion-bgColor-line'])
            self.assertEqual(variables['color-diff-blob-addition-line-bg'], variables['diffBlob-addition-bgColor-line'])
            self.assertIn('color-scheme: ' + THEME['appearance'](colors), style)
            def contrast(a, b):
                low, high = sorted((THEME['luminance'](a), THEME['luminance'](b)))
                return (high + 0.05) / (low + 0.05)
            chosen = variables['button-primary-fgColor-rest']
            alternative = colors['background'] if chosen == colors['foreground'] else colors['foreground']
            self.assertGreaterEqual(contrast(chosen, colors['green']), contrast(alternative, colors['green']))
            custom = {**colors, 'accent': '#123456'}
            self.assertIn('--fgColor-link: #123456 !important;', THEME['github_style'](custom))

    def test_solarized_light_switches_app_appearance_and_preserves_preferences(self):
        light = THEME['palette'](ROOT, 'solarized-light')['colors']
        dark = THEME['palette'](ROOT, 'solarized-dark')['colors']
        self.assertEqual(light['background'], '#fdf6e3')
        self.assertEqual(light['foreground'], '#657b83')
        self.assertEqual(light['white'], '#586e75')
        for role in ('accent', 'red', 'green', 'yellow', 'blue', 'magenta', 'cyan', 'orange'):
            self.assertEqual(light[role], dark[role])
        settings = json.dumps({'font': 'My Font', 'zoom': 1.2, 'appearance': 'dark'})
        for colors, mode in ((light, 'light'), (dark, 'dark')):
            self.assertEqual(THEME['appearance'](colors), mode)
            settings = THEME['transform']('herdr-app', settings, colors)
            data = json.loads(settings)
            self.assertEqual(data['appearance'], mode)
            self.assertEqual(data['font'], 'My Font')
            self.assertEqual(data['zoom'], 1.2)
            export = THEME['assets']('zed', colors)
            zed = json.loads(export['zed/.config/zed/themes/dotfiles-desktop.json'])
            self.assertEqual(zed['themes'][0]['appearance'], mode)
            self.assertEqual(zed['themes'][0]['style']['editor.background'], colors['background'])

    def test_base16_mapping_overrides_inheritance_and_validation(self):
        for key in ('everforest', 'gruvbox-material', 'kanagawa'):
            raw = json.loads((ROOT / 'themes/palettes' / (key + '.json')).read_text())
            colors = THEME['palette'](ROOT, key)['colors']
            self.assertEqual(set(colors), THEME['COLORS'])
            self.assertEqual(colors['background'], raw['base16']['base00'])
            self.assertEqual(colors['foreground'], raw['base16']['base05'])
            self.assertEqual(colors['red'], raw['base16']['base08'])
            self.assertEqual(colors['selection'], raw['base16']['base02'])
            self.assertEqual(colors['accent'], raw['colors'].get('accent', raw['base16']['base0D']))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / 'themes', root / 'themes')
            path = root / 'themes/palettes/custom.json'
            path.write_text(json.dumps({'extends': 'everforest', 'colors': {'accent': '#123456'}}))
            colors = THEME['palette'](root, 'custom')['colors']
            self.assertEqual(colors['accent'], '#123456')
            self.assertEqual(colors['background'], '#272e33')
            data = json.loads((root / 'themes/palettes/everforest.json').read_text())
            del data['base16']['base0F']
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, 'exactly base00 through base0F'):
                THEME['palette'](root, 'custom')
            data['base16']['base0F'] = 'bad'
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, '#rrggbb'):
                THEME['palette'](root, 'custom')

    def test_codex_preserves_local_settings_and_uses_shared_colors(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            custom_home = home / 'custom-codex'
            custom_home.mkdir()
            config = custom_home / 'config.toml'
            original = ('model = "my-model"\n# local preferences\n[tui]\n'
                        'theme = "nord" # keep this comment\nstatus_line = ["model"]\n'
                        '[tui.other]\nenabled = true\n')
            config.write_text(original)
            for key in PRESETS:
                theme = THEME['palette'](ROOT, key)
                result = THEME['render'](ROOT, theme, ['codex'], home, custom_home)
                data = tomllib.loads(result[config])
                expected = tomllib.loads(original)
                expected['tui']['theme'] = 'dotfiles-desktop'
                self.assertEqual(data, expected)
                self.assertIn('# keep this comment', result[config])
                self.assertEqual(THEME['codex_config'](result[config]), result[config])
                asset = custom_home / 'themes/dotfiles-desktop.tmTheme'
                parsed = plistlib.loads(result[asset].encode())
                self.assertEqual(parsed['settings'][0]['settings']['background'], theme['colors']['background'])
                scopes = {v['scope']: v['settings'] for v in parsed['settings'][1:]}
                self.assertEqual(scopes['keyword']['foreground'], theme['colors']['blue'])
                self.assertEqual(scopes['string']['foreground'], theme['colors']['green'])
            self.assertEqual(config.read_text(), original)  # render/dry run never writes

    def test_codex_uses_terminal_colors_with_an_automatic_theme_pair(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            config = home / '.codex/config.toml'
            config.parent.mkdir()
            original = ('model = "test-model"\n[tui]\ntheme = "dotfiles-desktop" # syntax\n'
                        'status_line = ["model"]\n')
            config.write_text(original)
            theme = THEME['palette'](ROOT, 'rose-pine-moon')
            result = THEME['render'](ROOT, theme, ['codex'], home,
                                     terminal_themes={'light': 'rose-pine-dawn', 'dark': 'rose-pine-moon'})
            expected = tomllib.loads(original)
            expected['tui']['theme'] = 'ansi'
            self.assertEqual(tomllib.loads(result[config]), expected)
            self.assertIn('# syntax', result[config])
            self.assertEqual(THEME['codex_config'](result[config], 'ansi'), result[config])
            self.assertEqual(config.read_text(), original)

    def test_codex_adds_missing_tui_and_skips_uninstalled_cli(self):
        for original in ('model = "test"\n', '[tui]\nstatus_line = []\n'):
            result = THEME['codex_config'](original)
            self.assertEqual(tomllib.loads(result)['tui']['theme'], 'dotfiles-desktop')
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            result = THEME['render'](ROOT, THEME['palette'](ROOT, 'nord'), ['codex'], home)
            self.assertFalse(any(p.is_relative_to(home) for p in result))

    def test_chrome_export_tracks_palette_without_scripts_or_permissions(self):
        for key in PRESETS:
            theme = THEME['palette'](ROOT, key)
            content = THEME['assets']('chrome', theme['colors'])['browser/themes/chrome/manifest.json']
            manifest = json.loads(content)
            self.assertNotIn('permissions', manifest)
            self.assertNotIn('background', manifest)
            self.assertEqual(manifest['manifest_version'], 3)
            exported = THEME['assets']('chrome', theme['colors'])
            for image in manifest['theme']['images'].values():
                png = exported['browser/themes/chrome/' + image]
                self.assertTrue(png.startswith(b'\x89PNG\r\n\x1a\n'))
            self.assertIn('background_tab_inactive', manifest['theme']['colors'])
            self.assertEqual(manifest['theme']['tints']['frame'], [-1, -1, -1])
            rgb = manifest['theme']['colors']['toolbar']
            self.assertEqual('#' + ''.join(f'{v:02x}' for v in rgb), theme['colors']['background'])
            custom = {**theme['colors'], 'accent': '#123456'}
            data = json.loads(THEME['assets']('chrome', custom)['browser/themes/chrome/manifest.json'])
            self.assertEqual(data['theme']['colors']['ntp_link'], [18, 52, 86])

    def test_macos_ghostty_override_is_updated_without_changing_font(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            path = home / 'Library/Application Support/com.mitchellh.ghostty/config.ghostty'
            path.parent.mkdir(parents=True)
            path.write_text('theme = dark:Catppuccin Mocha,light:Catppuccin Mocha\nfont-family = JetBrains Mono\n')
            local = home / '.config/ghostty/config'
            local.parent.mkdir(parents=True)
            local.write_text((ROOT / THEME['CONFIGS']['ghostty']).read_text())
            result = THEME['render'](ROOT, THEME['palette'](ROOT, 'nord'), TARGETS, home)
            self.assertEqual(result[path], 'theme = dotfiles-desktop\nfont-family = JetBrains Mono\n')

    def test_live_apply_uses_herdr_theme_command_and_exact_ghostty_process(self):
        with patch('shutil.which', return_value='/bin/tool'), patch('subprocess.run') as run, patch('os.kill') as kill:
            run.side_effect = [subprocess.CompletedProcess([], 0, '{"ok":true}', ''),
                               subprocess.CompletedProcess([], 0, '123\n', '')]
            THEME['reload_apps'](['herdr-app', 'ghostty'])
            self.assertEqual(run.call_args_list[0].args[0], ['herdr-app', 'do', 'app.theme', '--name', 'dotfiles-desktop'])
            self.assertEqual(run.call_args_list[1].args[0], ['pgrep', '-x', 'ghostty'])
            kill.assert_called_once_with(123, THEME['signal'].SIGUSR2)

    def test_switches_are_idempotent_and_preserve_fonts_and_bindings(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_configs(root)
            reference = None
            for key in (*PRESETS, 'mocha'):
                theme = THEME['palette'](root, key)
                rendered = THEME['render'](root, theme, TARGETS)
                THEME['write_files'](rendered)
                self.assertEqual(rendered, THEME['render'](root, theme, TARGETS))
                if key == 'mocha':
                    if reference is None:
                        reference = rendered
                    else:
                        self.assertEqual(reference, rendered)
                for app in ('herdr', 'hunk', 'dinky', 'starship'):
                    tomllib.loads((root / THEME['CONFIGS'][app]).read_text())
                zed = (root / THEME['CONFIGS']['zed']).read_text()
                self.assertIn('"dark": "Catppuccin Mocha"', zed)  # icon theme
                font_line = re.search(r'^  "buffer_font_family":.*$', (ROOT / THEME['CONFIGS']['zed']).read_text(), re.MULTILINE)[0]
                self.assertIn(font_line, zed)
                ghostty = (root / THEME['CONFIGS']['ghostty']).read_text()
                font_line = re.search(r'^font-family =.*$', (ROOT / THEME['CONFIGS']['ghostty']).read_text(), re.MULTILINE)[0]
                self.assertIn(font_line, ghostty)
                self.assertIn('keybind = cmd+t=unbind', ghostty)
                herdr = (root / THEME['CONFIGS']['herdr']).read_text()
                self.assertIn('new_tab = "cmd+t"', herdr)
                self.assertEqual(herdr.count('[theme.custom]'), 1)
                self.assertNotIn('ghzinga', TARGETS)

    def test_local_settings_are_merged_and_generated_assets_are_installed(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            path = home / '.config/herdr-app/settings.json'
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({'theme': 'graphite', 'zoom': 1.2, 'font': 'My Font', 'sounds': {'enabled': False}}))
            theme = THEME['palette'](ROOT, 'nord')
            rendered = THEME['render'](ROOT, theme, ['herdr-app'], home)
            data = json.loads(rendered[path])
            self.assertEqual(data['theme'], 'dotfiles-desktop')
            self.assertEqual(data['zoom'], 1.2)
            self.assertEqual(data['font'], 'My Font')
            self.assertEqual(data['sounds'], {'enabled': False})
            generated = home / '.config/herdr-app/themes/dotfiles-desktop.json'
            self.assertEqual(json.loads(rendered[generated])['background'], '#2e3440')
            self.assertNotIn(home / '.config/ghostty/themes/dotfiles-desktop', rendered)

    def test_custom_palette_inherits_and_rejects_invalid_colors_and_cycles(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / 'themes', root / 'themes')
            path = root / 'themes/palettes/custom.json'
            data = {'extends': 'mocha', 'colors': {'accent': '#123456'}}
            path.write_text(json.dumps(data))
            self.assertEqual(THEME['palette'](root, 'custom')['colors']['accent'], '#123456')
            self.assertEqual(THEME['palette'](root, 'custom')['colors']['background'], '#1e1e2e')
            data['colors']['accent'] = 'oops'
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, '#rrggbb'):
                THEME['palette'](root, 'custom')
            path.write_text('{"extends": "custom"}')
            with self.assertRaisesRegex(ValueError, 'cycle'):
                THEME['palette'](root, 'custom')
            with self.assertRaisesRegex(ValueError, 'Theme IDs'):
                THEME['palette'](root, '../../file')

    def test_bad_target_aborts_without_writing_anything(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy_configs(root)
            path = root / THEME['CONFIGS']['dinky']
            path.write_text(path.read_text().replace('active-color =', 'removed-color ='))
            before = {p: p.read_text() for p in root.rglob('*') if p.is_file()}
            with self.assertRaisesRegex(ValueError, 'dinky: Expected'):
                THEME['render'](root, THEME['palette'](root, 'nord'), TARGETS)
            self.assertEqual(before, {p: p.read_text() for p in before})

    def test_external_symlink_is_not_followed(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            external = home / 'outside.json'
            external.write_text('{}')
            path = home / '.config/herdr-app/settings.json'
            path.parent.mkdir(parents=True)
            path.symlink_to(external)
            with self.assertRaisesRegex(ValueError, 'outside this checkout'):
                THEME['render'](ROOT, THEME['palette'](ROOT, 'mocha'), ['herdr-app'], home)


if __name__ == '__main__':
    unittest.main()
