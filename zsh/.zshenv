# Remote deployments need the same 1Password identity in interactive terminals
# and noninteractive zsh commands. Keep the token machine-local and preserve
# an explicitly supplied identity. Ordinary local shells use desktop sign-in.
#
# Only a real service-account token counts as supplied: one starting `ops_`,
# hundreds of characters long. Anything else inherited from a parent process
# (a stale or placeholder value from tmux, herdr or launchctl) makes `op` fail
# with "failed to parseToken, format is invalid", so it is replaced.
_op_sa_file="$HOME/.config/op/homelab-service-account-token"
if [[ ( -n "${SSH_CONNECTION:-}" || -n "${HERDR_ENV:-}" ) && -r "$_op_sa_file" ]]; then
  if [[ "${OP_SERVICE_ACCOUNT_TOKEN:-}" != ops_* || ${#OP_SERVICE_ACCOUNT_TOKEN} -lt 100 ]]; then
    export OP_SERVICE_ACCOUNT_TOKEN="$(< "$_op_sa_file")"
  fi
fi
unset _op_sa_file

# Give new shells the same default as SSH/signing. This performs no agent probe.
# Persistent panes can bind each operation with ssh-agent-run local|forwarded.
if [[ -x "$HOME/.local/bin/ssh-agent-pick" ]]; then
  if _ssh_agent_socket="$("$HOME/.local/bin/ssh-agent-pick")"; then
    # Native routing can replace this connection's forwarded socket. Retain
    # the original for an intentional ssh-agent-run forwarded --socket call.
    if [[ -n "${SSH_CONNECTION:-}" && -n "${SSH_AUTH_SOCK:-}" &&
          "$SSH_AUTH_SOCK" != "$_ssh_agent_socket" && -z "${SSH_AGENT_SESSION_SOCK:-}" ]]; then
      export SSH_AGENT_SESSION_SOCK="$SSH_AUTH_SOCK"
    fi
    export SSH_AUTH_SOCK="$_ssh_agent_socket"
  else
    unset SSH_AUTH_SOCK
  fi
  unset _ssh_agent_socket
fi
