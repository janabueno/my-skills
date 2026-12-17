#!/bin/sh
# Previews or explicitly exports portable local Copilot settings into this Git clone.
set -eu
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -B "$script_dir/publish_copilot_settings.py" "$@"
