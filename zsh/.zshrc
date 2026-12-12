HISTFILE="${ZDOTDIR:-$HOME}/.zsh_history"
HISTSIZE=100000
SAVEHIST=100000

# SHARE_HISTORY is the single writer/reader mode for the native history file.
# Do not combine it with APPEND_HISTORY or INC_APPEND_HISTORY.
setopt SHARE_HISTORY
setopt HIST_EXPIRE_DUPS_FIRST
setopt HIST_IGNORE_ALL_DUPS
setopt HIST_SAVE_NO_DUPS
setopt HIST_REDUCE_BLANKS
setopt HIST_IGNORE_SPACE
setopt EXTENDED_HISTORY

setopt AUTO_CD
setopt INTERACTIVE_COMMENTS
setopt NO_BEEP

# completion (native)
autoload -Uz compinit
compinit -d "${XDG_CACHE_HOME:-$HOME/.cache}/zsh/.zcompdump"
zstyle ':completion:*:*:make:*' tag-order 'targets'
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-zA-Z}={A-Za-z}'

if (( $+commands[starship] )); then
  eval "$(starship init zsh)"
fi

setopt prompt_sp

export VISUAL=zed
export EDITOR=zed

[ -x "$(which lsd)" ] && alias ls='lsd'
alias l='ls -alh'
alias la='ls -alh'
alias lt='ls -alrth'
alias ll='ls -la'
alias l1='ls -1'

alias cp='cp -i'
alias mv='mv -i'
alias rm='rm -i'
alias grep='grep --color=auto'

alias c='codex'
alias m='mise'
alias g='git'
alias gc='git commit'
alias gp='git push'
alias gco='git checkout'
alias gf='git fetch'
alias gpl='git pull'
alias ghdash='gh dash --config "$HOME/.config/gh-dash/review-gui.yml"'
alias v='zed .'
# Show or remove the Mac mini in Herdr app; remote terminals keep running.
alias mini-on='hc machine add macmini --name macmini'
alias mini-off='hc machine rm macmini'
# The role AWS actually resolves for a profile (pass --profile NAME); the prompt
# only shows $AWS_PROFILE, which explicit profiles in Terraform ignore.
alias awho='aws sts get-caller-identity --query Arn --output text'
if [[ "$OSTYPE" == darwin* ]]; then
  alias chrome-tailscale='open -na "Google Chrome" --args --user-data-dir="$HOME/Library/Application Support/Chrome-Tailscale" --proxy-server="socks5://127.0.0.1:1055"'
fi

# A curated, discoverable reminder for shell aliases and helper functions.
shortcuts() {
  print -r -- 'Shell shortcuts:'
  print -r -- '  c             codex'
  print -r -- '  m             mise'
  print -r -- '  v             zed .'
  print -r -- '  g             git'
  print -r -- '  gc/gp         git commit / push'
  print -r -- '  gco           git checkout <branch>'
  print -r -- '  gf/gpl        git fetch / pull'
  print -r -- '  ghdash        GH Dash with PR review actions (Herdr app)'
  print -r -- '  mini-on/off   add/remove Mac mini in Herdr app (terminals keep running)'
  print -r -- '  mono-font     list fonts; mono-font <id> switches app configs'
  print -r -- '  desktop-theme list themes; desktop-theme <id> switches app colors'
  print -r -- '  awho          AWS role in use (--profile NAME to check one)'
  if [[ -d "$HOME/.dotfiles/scripts/.local" ]]; then
    print -r -- '  rwc [tag]     release notes -> "What'"'"'s changed" paragraph, copied'
    print -r -- '  (local scripts on PATH: ls ~/.dotfiles/scripts/.local)'
  fi
  if [[ "$OSTYPE" == darwin* ]]; then
    print -r -- '  chrome-tailscale  Chrome profile using SOCKS proxy at 127.0.0.1:1055'
  fi
  print -r -- ''
  print -r -- 'Helpers:'
  print -r -- '  tfplan [args] page a Terraform plan with color and retained output'
  print -r -- '  gmove <name>  move the last unpushed main commit to a new branch'
  print -r -- '  docker-use <context>  switch Docker runtime (kiri, colima)'
  print -r -- '  dcol/dkiri <args>  Docker command on one runtime without switching'
  print -r -- '  colima-start  start Colima and select it; colima-stop stops it'
  print -r -- ''
  print -r -- 'Also: git aliases lists Git-config aliases; alias lists shell aliases.'
}

# Page Terraform plans with color intact. -X keeps the output visible after
# quitting the pager; all Terraform plan flags can be passed to this function.
tfplan() {
  setopt localoptions pipefail
  command terraform plan "$@" | command less -R -X
}

# Move the last unpushed commit from main onto a new branch. This intentionally
# refuses dirty worktrees and commits already present on main's upstream.
gmove() {
  local new_branch="$1"
  local current_branch

  if (( $# != 1 )) || [[ -z "$new_branch" ]]; then
    echo "usage: gmove <new-branch>" >&2
    return 2
  fi

  current_branch="$(command git branch --show-current)" || return
  if [[ "$current_branch" != "main" ]]; then
    echo "gmove must be run from main (currently on ${current_branch:-detached HEAD})" >&2
    return 1
  fi

  if [[ -n "$(command git status --porcelain)" ]]; then
    echo "gmove requires a clean worktree" >&2
    return 1
  fi

  command git check-ref-format --branch "$new_branch" >/dev/null || {
    echo "invalid branch name: $new_branch" >&2
    return 2
  }
  if command git show-ref --verify --quiet "refs/heads/$new_branch"; then
    echo "branch already exists: $new_branch" >&2
    return 1
  fi

  command git rev-parse --verify --quiet HEAD^ >/dev/null || {
    echo "main has no commit to move" >&2
    return 1
  }
  if command git rev-parse --verify --quiet '@{upstream}' >/dev/null &&
    command git merge-base --is-ancestor HEAD '@{upstream}'; then
    echo "HEAD is already pushed to main's upstream; revert it on main instead" >&2
    return 1
  fi

  command git branch -- "$new_branch" HEAD || return
  if ! command git reset --keep HEAD^; then
    echo "created $new_branch but left main unchanged" >&2
    return 1
  fi
  command git switch "$new_branch"
}

docker-use() {
  local context="$1"

  if [[ -z "$context" ]]; then
    echo "usage: docker-use <kiri|colima|default>" >&2
    return 1
  fi

  if [[ -n "${DOCKER_HOST:-}" || -n "${DOCKER_CONTEXT:-}" ]]; then
    echo 'DOCKER_HOST or DOCKER_CONTEXT overrides the saved context. Unset it before switching.' >&2
    return 1
  fi

  command docker context use "$context"
}

colima-start() {
  local has_cpu=0
  local has_memory=0
  local has_disk=0
  local arg

  for arg in "$@"; do
    case "$arg" in
      --cpu|--cpu=*) has_cpu=1 ;;
      --memory|--memory=*) has_memory=1 ;;
      --disk|--disk=*) has_disk=1 ;;
    esac
  done

  local -a args
  args=("$@")

  (( has_cpu )) || args+=(--cpu "${COLIMA_CPU:-4}")
  (( has_memory )) || args+=(--memory "${COLIMA_MEMORY:-8}")
  (( has_disk )) || args+=(--disk "${COLIMA_DISK:-100}")

  command colima start "${args[@]}" || return $?
  docker-use colima
}

colima-stop() {
  command colima stop "$@" || return $?
  if [[ "$(command docker context show)" == colima ]]; then
    command docker context inspect kiri >/dev/null 2>&1 && docker-use kiri
  fi
  command docker context show
}

alias docker-colima='docker-use colima'
alias docker-kiri='docker-use kiri'

# Explicit contexts apply to this command only, including Compose subcommands.
alias dcol='docker --context colima'
alias dkiri='docker --context kiri'

[ -x "$(which bat)" ] && alias cat='bat'
[ -x "$(which lsd)" ] && alias tree='lsd --tree'

if (( $+commands[zoxide] )); then
  eval "$(zoxide init zsh)"
fi

export UNAME_S=$(uname | tr '[[:upper:]]' '[[:lower:]]')
[[ -s "${HOME}/.zshrc.${UNAME_S}" ]] && source "${HOME}/.zshrc.${UNAME_S}"
[[ -s "${HOME}/.zshrc.local" ]] && source "${HOME}/.zshrc.local"

export FZF_DEFAULT_OPTS=" \
--color=bg+:#414559,bg:#303446,spinner:#f4b8e4,hl:#8caaee \
--color=fg:#c6d0f5,header:#8caaee,info:#ca9ee6,pointer:#f4b8e4 \
--color=marker:#a6d189,fg+:#c6d0f5,prompt:#ca9ee6,hl+:#8caaee \
--color=border:#414559 \
--preview 'bat --style=numbers --color=always --line-range=:200 {}'"

[[ -f "${HOME}/.fzf.zsh" ]] && source ~/.fzf.zsh

function set_title() {
  local title="$1"
  echo -ne "\033]0;$title\007"
}

precmd() {
  if [ -n "$SSH_CLIENT" ] || [ -n "$SSH_TTY" ]; then
    local title="${USER}@${HOST} ${PWD/#$HOME/~}"
  else
    local title="${PWD/#$HOME/~}"
  fi
  set_title "$title"
}

preexec() {
  if [ -n "$SSH_CLIENT" ] || [ -n "$SSH_TTY" ]; then
    set_title "$(basename "$1")"
  else
    set_title "${PWD/#$HOME/~}"
  fi
}

# Both create a Herdr worktree workspace and start Claude in it through
# herdr-agent, which runs the repo's own worktree setup first when it has one.
workon() {
  local ticket="${1:?usage: workon <TICKET-ID> [herdr-agent options]}"
  shift
  local prefix="${BRANCH_PREFIX:-adam}"
  herdr-agent "${prefix}/${ticket}" --preset plan --ticket "$ticket" "$@"
}

review() {
  local ticket="${1:?usage: review <TICKET-ID> [herdr-agent options]}"
  shift

  local pr_info
  pr_info=$(gh pr list --search "$ticket" --json number,headRefName --jq '.[0]') || {
    echo "error: could not find PR for $ticket" >&2
    return 1
  }

  local pr_number=$(echo "$pr_info" | jq -r '.number')
  local branch=$(echo "$pr_info" | jq -r '.headRefName')

  if [[ -z "$pr_number" || "$pr_number" == "null" ]]; then
    echo "error: no PR found for $ticket" >&2
    return 1
  fi

  git fetch origin "$branch" || {
    echo "error: could not fetch branch $branch" >&2
    return 1
  }

  herdr-agent "$branch" --base "origin/${branch}" --preset review --pr "$pr_number" "$@"
}

if (( $+commands[mise] )); then
  eval "$(mise activate zsh)"
fi

if (( $+commands[atuin] )); then
  eval "$(atuin init zsh)"
fi
export PATH="$HOME/development/flutter/bin:$PATH"

# Added by Kiri: its docker and kiri commands (kiri setup --uninstall removes this)
case ":$PATH:" in *":$HOME/.kiri/bin:"*) ;; *) export PATH="$PATH:$HOME/.kiri/bin" ;; esac

# Machine-local scripts (gitignored): every executable in scripts/.local is a
# command. Appended, so a local script never shadows a real one.
if [[ -d "$HOME/.dotfiles/scripts/.local" ]]; then
  case ":$PATH:" in *":$HOME/.dotfiles/scripts/.local:"*) ;; *) export PATH="$PATH:$HOME/.dotfiles/scripts/.local" ;; esac
  alias rwc='release-whats-changed'
fi
