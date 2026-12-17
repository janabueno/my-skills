#!/bin/sh
# Runs Git-backed personal Copilot setup on macOS; rejects Bash/zsh sourcing.
case "${ZSH_EVAL_CONTEXT-}" in
    *:file)
        printf '%s\n' 'Run this script with sh, not source or ".": sh ./configure-copilot.sh --apply (omit --apply to preview).' >&2
        return 1
        ;;
esac
if [ -n "${BASH_VERSION-}" ] && [ "${BASH_SOURCE-}" != "$0" ]; then
    printf '%s\n' 'Run this script with sh, not source or ".": sh ./configure-copilot.sh --apply (omit --apply to preview).' >&2
    return 1
fi

set -eu
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -B "$script_dir/configure_copilot.py" "$@"
