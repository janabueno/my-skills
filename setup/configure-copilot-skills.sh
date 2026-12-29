#!/bin/sh
# Configures the personal Copilot skills link from the portable selection manifest.
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -B "$script_dir/configure_copilot_skills.py" "$@"
