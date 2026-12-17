#!/bin/sh
# Configures Copilot CLI skill directory registrations from the portable selection manifest.
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$script_dir/configure_copilot_skills.py" "$@"
