import importlib.machinery
import importlib.util
from pathlib import Path
import unittest


source = Path(__file__).resolve().parents[2] / 'zsh/.local/bin/release-notes-slack'
loader = importlib.machinery.SourceFileLoader('release_notes_slack', str(source))
spec = importlib.util.spec_from_loader(loader.name, loader)
notes = importlib.util.module_from_spec(spec)
loader.exec_module(notes)

BODY = (
    '<!-- Release notes generated using configuration in .github/release.yml at v1.77.2 -->\r\n\r\n'
    "## What's Changed\r\n"
    'Summary paragraph.\r\n\r\n'
    '### Improvements / Features 🎉\r\n'
    '* SKY-6853: Add routes (SKY-6857, SKY-6862) by @someone in https://github.com/o/r/pull/3632\r\n'
    '### Dependency Updates 🔐\r\n'
    '* Bump the "docker" group with 2 updates across multiple ecosystems by @dependabot[bot] in https://github.com/o/r/pull/3700\r\n'
    '* SKY-7134: skysafe cloud package updates by @someone in https://github.com/o/r/pull/3696\r\n'
    '\r\n\r\n**Full Changelog**: https://github.com/o/r/compare/v1.77.1...v1.77.2'
)

EXPECTED = """:mega: *We released* `v1.77.2`!

Summary paragraph.

*Improvements / Features :tada:*
• [SKY-6853](https://linear.app/skysafe/issue/SKY-6853): Add routes ([SKY-6857](https://linear.app/skysafe/issue/SKY-6857), [SKY-6862](https://linear.app/skysafe/issue/SKY-6862)) ([#3632](https://github.com/o/r/pull/3632))

*Dependency Updates :closed_lock_with_key:*
• Bump the "docker" group with 2 updates ([#3700](https://github.com/o/r/pull/3700))
• [SKY-7134](https://linear.app/skysafe/issue/SKY-7134): SkySafe Cloud package updates ([#3696](https://github.com/o/r/pull/3696))

[Full changelog v1.77.1...v1.77.2](https://github.com/o/r/compare/v1.77.1...v1.77.2)
"""


class ReleaseNotesSlackTests(unittest.TestCase):
    def test_formats_release_body_for_slack(self):
        self.assertEqual(notes.format_notes('v1.77.2', BODY), EXPECTED)


if __name__ == '__main__':
    unittest.main()
