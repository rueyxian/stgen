#!/usr/bin/env zsh
set -euo pipefail

if ! command -v pipx >/dev/null 2>&1; then
  print -u2 "Error: pipx is required to uninstall stgen."
  exit 1
fi

pipx uninstall stgen
