# SSH agents in local and remote Herdr panes

Agent routing follows the command's explicit mode or its own SSH session.
It does not infer where a Herdr window is displayed or inspect other logins.
The same selector supplies SSH configuration, Git signing, and new Zsh shells.

| Context | Selected agent |
| --- | --- |
| Local terminal or persistent Herdr pane with no explicit mode | Local 1Password |
| Ordinary SSH shell with its own inherited forwarded socket | That session's agent |
| `ssh-agent-run local -- COMMAND` | Local 1Password |
| `ssh-agent-run forwarded --socket PATH -- COMMAND` | The supplied socket, resolved once for that command and its children |

A missing or refused forwarded agent does not trigger a fallback to local
1Password. SSH approval can still wait for a person; agent selection itself
never waits for an agent. The doctor bounds its identity-list probes to two
seconds. Listing identities does not prove that signing has been approved.

## Install on each computer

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

On the client computer, select its local 1Password agent and forward it to a
trusted host. Existing SSH aliases may provide the username:

```sh
ssh-agent-run local -- ssh -A saegey@macM4mini.local
```

In that SSH shell, `SSH_AUTH_SOCK` identifies this connection's forwarded
agent. Ordinary commands there use it automatically. For a persistent Herdr
pane, copy that actual path and scope the operation explicitly:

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
