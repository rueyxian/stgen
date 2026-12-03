#!/usr/bin/env zsh
set -euo pipefail

project_dir=${0:A:h}
python="$project_dir/venv/bin/python"
entry_point="$project_dir/src/main.py"

if [[ ! -x "$python" ]]; then
  print -u2 "Error: project virtual environment not found at '$python'."
  exit 1
fi

exec "$python" "$entry_point" "$@"
