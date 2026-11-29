# SSH agents in local and remote Herdr panes

Agent routing follows the machine's provider, the command's explicit mode,
and, with the default 1Password provider, its own SSH session.
It does not infer where a Herdr window is displayed or inspect other logins.
The same selector supplies SSH configuration, Git signing, and new Zsh shells.

| Context | Selected agent |
| --- | --- |
| Local terminal or persistent Herdr pane with no explicit mode | Configured local provider (1Password by default) |
| Ordinary SSH shell with its own inherited forwarded socket | That session's agent with the default 1Password provider; this machine's agent with native macOS opt-in |
| `ssh-agent-run local -- COMMAND` | Configured local provider |
| `ssh-agent-run forwarded --socket PATH -- COMMAND` | The supplied socket, resolved once for that command and its children |

A missing or refused forwarded agent does not trigger a fallback to local
1Password. SSH approval can still wait for a person; agent selection itself
never waits for an agent. The doctor bounds its identity-list probes to two
seconds. Listing identities does not prove that signing has been approved.

## Opt in to machine-local macOS keys

This alternative uses the standard macOS agent managed by launchd, with a
separate passphrase-protected Ed25519 key on each development Mac. It uses
the executing machine regardless of where a persistent terminal is viewed.
Incoming agent forwarding is ignored unless you explicitly request
`ssh-agent-run forwarded --socket PATH -- COMMAND`.

Install the shared SSH and Git configs and helpers first:

```sh
./bootstrap.sh --packages ssh git
./bootstrap.sh --apply --packages ssh git
python3 scripts/setup-ssh-agent
python3 scripts/setup-ssh-agent --apply
```

Create a new key outside this checkout. Choose a unique filename if this one
already exists; do not overwrite an existing key. Enter a passphrase at the
interactive prompts:

```sh
/usr/bin/ssh-keygen -t ed25519 -a 64 -f "$HOME/.ssh/id_ed25519_github" -C "github-$(hostname -s)"
```

Register the `.pub` file with GitHub as both an **authentication key** and a
**signing key**. Keep the private key and passphrase on this machine. The
installer neither creates keys nor uploads them. See
[GitHub's key registration instructions](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/adding-a-new-ssh-key-to-your-github-account).

Preview the switch, then apply it. List each hostname or account alias that
should use this key; `--host` defaults to `github.com` on the first switch.
An explicit list replaces the previous list, so include all desired aliases:

```sh
python3 scripts/setup-ssh-agent --provider macos --key ~/.ssh/id_ed25519_github --host github.com
python3 scripts/setup-ssh-agent --provider macos --key ~/.ssh/id_ed25519_github --host github.com --apply
ssh-agent-run local -- /usr/bin/ssh-add --apple-use-keychain ~/.ssh/id_ed25519_github
ssh-agent-doctor
```

The final `ssh-add` command is interactive: enter the key passphrase and
authorize Keychain access if asked. Use Apple's `/usr/bin/ssh-add`, which
supports the Keychain options. See
[GitHub's macOS setup guide](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent?platform=mac).

The switch writes three machine-local files: `~/.config/ssh-agent/provider.json`,
`~/.ssh/provider.conf`, and `~/.config/git/agent-provider.gitconfig`.
The SSH overlay applies the new identity only to the listed hosts while
preserving aliases, users, hostnames, and existing identity declarations.
OpenSSH accumulates `IdentityFile` entries, so the new identity is first and
existing entries remain available. Deployment exceptions on other hosts
retain their priority. Review `ssh-agent-doctor --host ALIAS` for each alias.

The Git overlay enables signing with the new public key and selects a transport
wrapper that resolves this machine's agent for every Git connection. Git signing
uses the same selector. Existing persistent panes pick up the change on their
next Git operation. Repository settings and `GIT_SSH_COMMAND` can override
global transport settings; the doctor reports configuration origins and also
flags inherited `GIT_SSH_COMMAND`/`GIT_SSH`. Existing panes running direct SSH commands
can use `ssh-agent-run local -- ssh HOST`, or start a fresh shell to refresh
their `SSH_AUTH_SOCK`.

### Login, reboot, and the first commit

The supported baseline is **after the first graphical login on this Mac**,
with the login Keychain unlocked and initial key authorization completed.
There is no promise of unattended access before login after a reboot, including
FileVault unlock. Screen locking and Keychain locking are distinct; if your
Keychain locks automatically, a later load may require unlocking it locally.

The selector queries `gui/UID/com.openssh.ssh-agent` through launchctl on each
operation, so it can find the native socket even in an SSH bootstrap context
or an old pane with a stale or forwarded socket. It never starts a separate
agent per shell, scans other SSH logins, or maintains a shared forwarded socket.
Socket discovery has a two-second deadline and does not probe the agent during
SSH config parsing.

After login the agent can be empty. SSH authentication uses `UseKeychain` and
`AddKeysToAgent` for the selected hosts. Before signing, the wrapper checks
for the configured key's exact public fingerprint and, if absent, attempts
to load only that key from Keychain. The load has an eight-second deadline
and cannot ask for a terminal passphrase in the background. If it fails,
unlock the login Keychain and repeat the interactive `ssh-add` command above.
Verification does not load a signing key. Local signature verification still
requires an allowed-signers file; provider switching does not change trust.

### Switch back to 1Password

```sh
python3 scripts/setup-ssh-agent --provider 1password
python3 scripts/setup-ssh-agent --provider 1password --apply
ssh-agent-doctor
```

This clears the native SSH and Git overlays and selects the existing 1Password
routing. Your original `config.local`, `~/.gitconfig.local`, and
`machine.gitconfig` are left intact during provider switching, so their identity
and signing settings take effect again. Your original 1Password keys must still
be registered and its agent enabled. Git connections and signatures switch
together, including in existing panes. For direct SSH or a stale environment,
use `ssh-agent-run local -- COMMAND`.

Key paths and host selections are retained, so switching to native again only
requires `python3 scripts/setup-ssh-agent --provider macos --apply`.
Repeated applications of the same configuration make no additional backups;
changes preserve `.before-agent-routing-<timestamp>` files beside the originals.
Provider switching does not delete either provider's keys, GitHub registrations,
Keychain passphrases, or identities already loaded in an agent.

Processes running as your user can request signatures from loaded native keys
without per-application approval. A passphrase protects the private key at rest;
it does not impose an approval step on an agent that has already loaded it.

### Validation before retiring the previous setup

Automated routing tests cover provider switching, backups, preserved aliases
and deployment exceptions, bounded failures, and real agent-backed signatures:

```sh
python3 -m unittest discover -s scripts/tests -p test_ssh_agent_routing.py
```

On each Mac, record the following manual checks before considering its migration
complete. These checks have **not** been established by the automated suite:

- Fetch, pull, push a disposable branch, and create a signed commit locally.
- Repeat in an existing persistent pane viewed remotely, including Herdr, with
  client agent forwarding disabled; disconnect and reconnect the viewer.
- Confirm GitHub recognizes the new commit signature and review each SSH alias.
- After logout/login and reboot followed by graphical login, make a signed
  commit the first operation, before any SSH authentication warms the agent.
- Check screen-lock behavior and recovery from a locked login Keychain.
- Switch back to 1Password in the existing pane and repeat authentication and
  signing, then switch to native again.

## Install the default 1Password routing on each computer

Python 3, OpenSSH, and an enabled local 1Password SSH agent are required.
Review the preview before applying:

```sh
./bootstrap.sh --packages ssh
./bootstrap.sh --apply --packages ssh
python3 scripts/setup-ssh-agent
python3 scripts/setup-ssh-agent --apply
```

If Stow reports a conflict with an existing machine-local helper, run the
setup script directly after linking the shared SSH config. It backs up
existing helpers rather than adopting their contents into the repository.
The shared config must contain `Include ~/.ssh/agent-routing.conf`.

The installer links the helpers and routing file, removes the recognized
old GitHub `ssh-add` probe and shared-socket overrides from `config.local`,
and removes the recognized shared-symlink hook from `~/.ssh/rc`. It retains
public-key selection, deployment-key exceptions, and trusted `ForwardAgent`
hosts. Unknown agent probes/hooks require manual review. Modified local files
and replaced helpers get `.before-agent-routing-<timestamp>` backups.
Re-running installation preserves already-correct links and settings.

On macOS the selector supports both `~/.1password/agent.sock` and the native
`~/Library/Group Containers/2BUA8C4S2C.com.1password/t/agent.sock`; a standard
symlink is optional. Linux uses `~/.1password/agent.sock`.

Deployment exceptions such as `IdentityAgent none` load first from
`config.local` and keep priority. Put public-key selection there too:

```sshconfig
Host github.com
  User git
  IdentityFile ~/.ssh/id_rsa_personal_github.pub
  IdentitiesOnly yes

Host *
```

Remove old broad `IdentityAgent` overrides when adopting the common policy.
SSH keeps the first value obtained for an option. Do not add agent checks
that invoke `ssh-add` to `Match exec`; a reachable but stalled agent can
otherwise block even `ssh -G` indefinitely.

## Use a remote computer's agent

On the client computer, select its configured local agent and forward it to a
trusted host. Existing SSH aliases may provide the username:

```sh
ssh-agent-run local -- ssh -A saegey@macM4mini.local
```

In that SSH shell, the default 1Password routing retains the connection's
forwarded `SSH_AUTH_SOCK`. Native macOS routing instead selects that Mac's
local socket when a new Zsh shell starts, retaining the original connection
socket in `SSH_AGENT_SESSION_SOCK`. To intentionally use it, run
`ssh-agent-run forwarded --socket "$SSH_AGENT_SESSION_SOCK" -- COMMAND`.
This variable belongs to that shell's connection, not a different Herdr viewer.
For a persistent Herdr pane, copy that actual forwarded path and scope the
operation explicitly:

```sh
ssh-agent-run forwarded --socket /actual/session/socket -- git push
ssh-agent-run forwarded --socket /actual/session/socket -- ssh-add -l
```

When the session closes, that socket becomes unavailable. Reconnect and use
its new path. No other login updates the pane's selection. To run a shell
with that context instead, use the same command with `-- zsh`; exit that shell
to return to the original context. For an existing local pane with a stale
inherited environment, use `ssh-agent-run local -- git push` immediately.

`SSH_AGENT_MODE=local|forwarded|auto` can also be exported explicitly.
Forwarded mode uses `SSH_AUTH_SOCK`; it never scans `~/.ssh/agent.sock`.
`ssh-agent-run` resolves a supplied symlink before launching the command,
so later changes to that symlink do not redirect its children.

The desktop app uses `herdr-core` (`hc`), distinct from the older `herdr`
TUI. A background core's shell environment does not identify the active
local or remote viewer. This setup therefore requires explicit socket
selection in persistent remote panes; automatic viewer-based switching
would need support in Herdr. No restart of Herdr is required.

## Git signing

The Mini's tracked profile records the public-key fingerprint, enables
commit signing, and sets `gpg.ssh.program = ~/.local/bin/git-ssh-sign`:

```sh
python3 scripts/setup-ssh-agent --signing-profile macM4mini
python3 scripts/setup-ssh-agent --apply --signing-profile macM4mini
```

The installer checks the public-key fingerprint before linking the profile
at `~/.config/git/machine.gitconfig`. The tracked shared Git config includes
that path after `~/.gitconfig.local`, so replacing the local file cannot
silently remove signing. Existing local identity settings are retained. On another computer, opt in with its own public-key path:

```gitconfig
[user]
  signingkey = ~/.ssh/your-signing-key.pub
[commit]
  gpgsign = true
[gpg]
  format = ssh
[gpg "ssh"]
  program = ~/.local/bin/git-ssh-sign
```

The wrapper asks the selector for a socket and invokes `ssh-keygen` against
that same socket. Both local and forwarded 1Password agents can supply the
signature. Signing approval occurs on the computer holding the agent.
Register the public key as a signing key with the Git hosting service if
needed; local signature verification also requires an allowed-signers file.
The installer does not change either registration or verification trust.

## Diagnose without contacting GitHub

```sh
ssh-agent-doctor
ssh-agent-doctor --host your-host
ssh-agent-run forwarded --socket /actual/session/socket -- ssh-agent-doctor
```

The doctor shows policy and reason, the selected agent's bounded response,
the shell's actual socket, effective SSH identity settings, and Git signing
configuration origins. It reports an old shared symlink if present but does
not use it. No private keys or service-account tokens are printed.

A responsive agent can still require approval. If signing hangs or returns
`agent refused operation`, check 1Password on the selected computer. On this
Mini, `ssh authorization prompt timed out` in its 1Password log explained
previous minute-long waits. Unlocking 1Password alone may not authorize the
requesting application or terminal session.

Only forward an agent to trusted machines. Processes running as your user
on the remote host can request signatures while forwarding is available.
