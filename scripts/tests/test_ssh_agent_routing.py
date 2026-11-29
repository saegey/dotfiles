import os
from pathlib import Path
import runpy
import socket
import subprocess
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
PICK = runpy.run_path(str(ROOT / 'ssh/.local/bin/ssh-agent-pick'))
SETUP = runpy.run_path(str(ROOT / 'scripts/setup-ssh-agent'))


class AgentRoutingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir='/tmp')
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ('SSH_AGENT_MODE', 'SSH_CONNECTION', 'SSH_AUTH_SOCK')}
        self.env.update(HOME=str(self.home), GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL='/dev/null')
        self.env_patch = patch.dict(os.environ, self.env, clear=True)
        self.env_patch.start()
        self.addCleanup(self.env_patch.stop)
        bindir = self.home / '.local/bin'
        bindir.mkdir(parents=True)
        for source in (ROOT / 'ssh/.local/bin').iterdir():
            (bindir / source.name).symlink_to(source)

    def pick(self, *args, **extra):
        return subprocess.run([str(ROOT / 'ssh/.local/bin/ssh-agent-pick'), *args],
                              env={**self.env, **extra}, capture_output=True, text=True, timeout=4)

    def test_local_default_ignores_inherited_launchd_and_shared_socket(self):
        p = self.pick(SSH_AUTH_SOCK='/var/run/launchd/Listeners')
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stdout.strip(), str(self.home / '.1password/agent.sock'))
        self.assertEqual(self.pick('--is-forwarded', SSH_AUTH_SOCK='/tmp/someone-elses-agent').returncode, 1)

    def test_direct_ssh_keeps_its_own_agent_and_explicit_local_wins(self):
        p = self.pick(SSH_CONNECTION='client 1 server 22', SSH_AUTH_SOCK='/tmp/own-session')
        self.assertEqual(p.stdout.strip(), str(Path('/tmp/own-session').resolve()))
        p = self.pick(SSH_AGENT_MODE='local', SSH_CONNECTION='client 1 server 22', SSH_AUTH_SOCK='/tmp/own-session')
        self.assertEqual(p.stdout.strip(), str(self.home / '.1password/agent.sock'))

    def test_forwarded_mode_requires_its_socket_and_does_not_fallback(self):
        p = self.pick(SSH_AGENT_MODE='forwarded')
        self.assertEqual(p.returncode, 2)
        self.assertIn('requires SSH_AUTH_SOCK', p.stderr)
        p = self.pick(SSH_AGENT_MODE='forwarded', SSH_AUTH_SOCK='/tmp/dead-forwarded-socket')
        self.assertEqual(p.stdout.strip(), str(Path('/tmp/dead-forwarded-socket').resolve()))
        p = self.pick(SSH_AGENT_MODE='forwarded', SSH_AUTH_SOCK=str(self.home / '.1password/agent.sock'))
        self.assertEqual(p.returncode, 2)

    def test_native_macos_socket_without_standard_symlink(self):
        native = self.home / 'Library/Group Containers/2BUA8C4S2C.com.1password/t/agent.sock'
        native.parent.mkdir(parents=True)
        native.touch()
        self.assertEqual(self.pick().stdout.strip(), str(native))
        self.assertEqual(self.pick('--is-native-local').returncode, 0)

    def test_runner_pins_the_forwarded_target_for_command_children(self):
        legacy = self.home / '.ssh/agent.sock'
        legacy.parent.mkdir()
        legacy.symlink_to('/tmp/one-session')
        command = [str(ROOT / 'ssh/.local/bin/ssh-agent-run'), 'forwarded', '--socket', str(legacy), '--',
                   '/bin/sh', '-c', 'printf "%s\\n%s\\n" "$SSH_AUTH_SOCK" "$SSH_AGENT_MODE"']
        p = subprocess.run(command, env=self.env, capture_output=True, text=True, timeout=4)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stdout.splitlines(), [str(Path('/tmp/one-session').resolve()), 'forwarded'])

    def test_probe_bounds_an_agent_that_accepts_but_never_replies(self):
        path = self.home / 'stalled.sock'
        server = socket.socket(socket.AF_UNIX)
        self.addCleanup(server.close)
        server.bind(str(path))
        server.listen(4)
        stop = threading.Event()
        self.addCleanup(stop.set)
        def stall():
            conn, _ = server.accept()
            with conn:
                stop.wait(4)
        thread = threading.Thread(target=stall, daemon=True)
        thread.start()
        start = time.monotonic()
        result = PICK['probe'](path)
        self.assertIn('timed out', result)
        self.assertLess(time.monotonic() - start, 3)

    def test_ssh_config_never_probes_the_forwarded_socket(self):
        conf = self.home / 'config'
        conf.write_text((ROOT / 'ssh/.ssh/agent-routing.conf').read_text().replace('~/', str(self.home) + '/'))
        for mode in ('local', 'forwarded'):
            with self.subTest(mode=mode):
                p = subprocess.run(['ssh', '-G', '-F', str(conf), 'github.com'],
                                   env={**self.env, 'SSH_AGENT_MODE': mode, 'SSH_AUTH_SOCK': '/tmp/dead-session'},
                                   capture_output=True, text=True, timeout=2)
                self.assertEqual(p.returncode, 0, p.stderr)
                expected = 'SSH_AUTH_SOCK' if mode == 'forwarded' else str(self.home / '.1password/agent.sock')
                self.assertIn('identityagent ' + expected + '\n', p.stdout)

    def test_deployment_identityagent_none_keeps_priority(self):
        conf = self.home / 'config'
        conf.write_text('Host deployment\n  IdentityAgent none\nHost *\n' +
                        (ROOT / 'ssh/.ssh/agent-routing.conf').read_text().replace('~/', str(self.home) + '/'))
        p = subprocess.run(['ssh', '-G', '-F', str(conf), 'deployment'], env=self.env,
                           capture_output=True, text=True, timeout=2)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn('identityagent none\n', p.stdout)

    def test_legacy_migration_preserves_keys_and_forwarding(self):
        original = ('Include ~/.ssh/config.deployments\n'
                    'Match originalhost github.com exec "SSH_AUTH_SOCK=$HOME/.ssh/agent.sock /usr/bin/ssh-add -l >/dev/null 2>&1"\n'
                    '  IdentityAgent ~/.ssh/agent.sock\nHost github.com\n  IdentityAgent ~/.1password/agent.sock\n'
                    'Host *\n  IdentityAgent ~/.ssh/agent.sock\n'
                    'Host github.com\n  IdentityFile ~/.ssh/personal.pub\n  IdentitiesOnly yes\n'
                    'Host trusted\n  ForwardAgent yes\nHost *\n')
        migrated = SETUP['migrate_ssh'](original)
        self.assertNotIn('ssh-add', migrated)
        self.assertNotIn('IdentityAgent', migrated)
        self.assertIn('IdentityFile ~/.ssh/personal.pub', migrated)
        self.assertIn('ForwardAgent yes', migrated)
        self.assertIn('Include ~/.ssh/config.deployments', migrated)
        self.assertEqual(SETUP['migrate_ssh'](migrated), migrated)
        with self.assertRaises(ValueError):
            SETUP['migrate_ssh']('Match exec "ssh-add -l -E sha256 ~/.ssh/agent.sock"\n')

    def test_shell_defaults_and_explicit_forwarded_context(self):
        for extra, expected in (({}, str(self.home / '.1password/agent.sock')),
                                ({'SSH_CONNECTION': 'a 1 b 22', 'SSH_AUTH_SOCK': '/tmp/session'}, str(Path('/tmp/session').resolve()))):
            p = subprocess.run(['zsh', '-dfc', 'source "$1"; print -r -- "$SSH_AUTH_SOCK"', '--',
                                str(ROOT / 'zsh/.zshenv')], env={**self.env, **extra},
                               capture_output=True, text=True, timeout=4)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(p.stdout.strip(), expected)

    def test_installer_backs_up_local_files_and_is_idempotent(self):
        sshdir = self.home / '.ssh'
        sshdir.mkdir()
        (sshdir / 'config').write_text('Include ~/.ssh/agent-routing.conf\n')
        legacy = 'Host *\n  IdentityAgent ~/.ssh/agent.sock\n'
        (sshdir / 'config.local').write_text(legacy)
        (sshdir / 'config.local').chmod(0o600)
        (sshdir / 'rc').write_text('#!/bin/sh\n'
            'if [ -S "$SSH_AUTH_SOCK" ] && [ "$SSH_AUTH_SOCK" != "$HOME/.ssh/agent.sock" ]; then\n'
            '  ln -sf "$SSH_AUTH_SOCK" "$HOME/.ssh/agent.sock"\nfi\n'
            'echo keep-other-login-work >&2\n')
        helper = self.home / '.local/bin/git-ssh-sign'
        helper.unlink()
        helper.write_text('#!/bin/sh\n# old machine-local signer\n')
        command = [str(ROOT / 'scripts/setup-ssh-agent')]
        preview = subprocess.run(command, env=self.env, capture_output=True, text=True)
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertEqual((sshdir / 'config.local').read_text(), legacy)
        for _ in range(2):
            p = subprocess.run(command + ['--apply'], env=self.env, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(len(list(sshdir.glob('config.local.before-agent-routing-*'))), 1)
        self.assertEqual((sshdir / 'config.local').stat().st_mode & 0o777, 0o600)
        self.assertNotIn('ln -sf', (sshdir / 'rc').read_text())
        self.assertIn('keep-other-login-work', (sshdir / 'rc').read_text())
        self.assertTrue(helper.is_symlink())
        self.assertEqual(len(list(helper.parent.glob('git-ssh-sign.before-agent-routing-*'))), 1)

    def test_tracked_signing_profile_survives_replaced_local_gitconfig(self):
        directory = self.home / '.config/git'
        directory.mkdir(parents=True)
        (directory / 'machine.gitconfig').symlink_to(ROOT / 'git/.config/git/machines/macM4mini.gitconfig')
        local = self.home / '.gitconfig.local'
        for text in ('[commit]\n  gpgsign = false\n', '# replaced machine-local file\n'):
            local.write_text(text)
            p = subprocess.run(['git', 'config', '--file', str(ROOT / 'git/.gitconfig'), '--includes',
                                '--get', 'commit.gpgsign'], env=self.env, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(p.stdout.strip(), 'true')

    def test_real_git_commit_signing_through_selected_agent(self):
        agent_socket = self.home / '.1password/agent.sock'
        agent_socket.parent.mkdir()
        agent = subprocess.Popen(['/usr/bin/ssh-agent', '-D', '-a', str(agent_socket)],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        def cleanup():
            agent.terminate()
            agent.wait(timeout=3)
        self.addCleanup(cleanup)
        for _ in range(100):
            if agent_socket.exists():
                break
            time.sleep(.01)
        key = self.home / 'signing-key'
        def run(*args, **kwargs):
            p = subprocess.run(args, env={**self.env, 'SSH_AUTH_SOCK': str(agent_socket)},
                               capture_output=True, text=True, timeout=5, **kwargs)
            self.assertEqual(p.returncode, 0, p.stderr)
            return p
        run('ssh-keygen', '-q', '-t', 'ed25519', '-N', '', '-f', str(key))
        run('ssh-add', str(key))
        repo = self.home / 'repo'
        run('git', 'init', '--template=', str(repo))
        for name, value in {'user.name': 'Routing Test', 'user.email': 'routing@example.test',
                            'user.signingkey': str(key) + '.pub', 'commit.gpgsign': 'true',
                            'gpg.format': 'ssh', 'gpg.ssh.program': str(ROOT / 'ssh/.local/bin/git-ssh-sign')}.items():
            run('git', '-C', str(repo), 'config', name, value)
        allowed = self.home / 'allowed-signers'
        allowed.write_text('routing@example.test ' + key.with_suffix('.pub').read_text())
        run('git', '-C', str(repo), 'config', 'gpg.ssh.allowedSignersFile', str(allowed))
        run('git', '-C', str(repo), 'commit', '--allow-empty', '-m', 'Signed through local agent')
        run('git', '-C', str(repo), 'verify-commit', 'HEAD')


if __name__ == '__main__':
    unittest.main()
