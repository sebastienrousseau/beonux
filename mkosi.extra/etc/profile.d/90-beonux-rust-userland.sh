# Beonux Rust-first interactive shell environment
export EDITOR="hx"
export VISUAL="hx"
export TERMINAL="kitty"

case "$-" in
    *i*)
        command -v eza >/dev/null 2>&1 && alias ls='eza --icons=auto' ll='eza -la --icons=auto' lt='eza --tree --icons=auto'
        command -v bat >/dev/null 2>&1 && alias cat='bat --paging=never'
        command -v rg >/dev/null 2>&1 && alias grep='rg'
        command -v fd >/dev/null 2>&1 && alias find='fd'
        command -v dust >/dev/null 2>&1 && alias du='dust'
        command -v procs >/dev/null 2>&1 && alias ps='procs'
        command -v btm >/dev/null 2>&1 && alias top='btm' htop='btm'
        command -v hx >/dev/null 2>&1 && alias vim='hx' vi='hx'
        command -v yazi >/dev/null 2>&1 && alias fm='yazi'
        command -v tldr >/dev/null 2>&1 && alias help='tldr'

        if [ -n "${BASH_VERSION:-}" ]; then
            command -v mise >/dev/null 2>&1 && eval "$(mise activate bash)"
            command -v zoxide >/dev/null 2>&1 && eval "$(zoxide init bash)"
            command -v starship >/dev/null 2>&1 && eval "$(starship init bash)"
        elif [ -n "${ZSH_VERSION:-}" ]; then
            command -v mise >/dev/null 2>&1 && eval "$(mise activate zsh)"
            command -v zoxide >/dev/null 2>&1 && eval "$(zoxide init zsh)"
            command -v starship >/dev/null 2>&1 && eval "$(starship init zsh)"
        fi
        ;;
esac
