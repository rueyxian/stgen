#!/usr/bin/env zsh
set -euo pipefail

if ! command -v pipx >/dev/null 2>&1; then
  print -u2 "Error: pipx is required. Install pipx, then rerun this script."
  exit 1
fi

project_dir=${0:A:h}
pipx install --force "$project_dir"