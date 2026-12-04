#!/bin/bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Link email.sublime-syntax into bat's custom syntaxes directory and rebuild
# the syntect syntax cache.
#
# Note: email_qp.sublime-syntax is intentionally NOT linked for bat because it
# uses Sublime Text 4 syntax inheritance (`extends:` / `meta_prepend: true`),
# which syntect does not support yet.
#
# https://github.com/sharkdp/bat

# Locate bat binary (Debian/Ubuntu packages install bat as `batcat`)
if command -v bat >/dev/null 2>&1; then
  BAT_BIN="bat"
elif command -v batcat >/dev/null 2>&1; then
  BAT_BIN="batcat"
else
  echo "Error: 'bat' (or 'batcat') was not found in PATH." >&2
  echo "Install bat from https://github.com/sharkdp/bat#installation (e.g., 'brew install bat' on macOS or 'apt install bat' on Debian/Ubuntu)." >&2
  exit 1
fi

"$BAT_BIN" --version

BAT_PATH="$("$BAT_BIN" --config-dir)"
INSTALL_PATH="${BAT_PATH}/syntaxes"

mkdir -p "$INSTALL_PATH"
ln -sfnv "$REPO_ROOT/email.sublime-syntax" "$INSTALL_PATH/email.sublime-syntax"

"$BAT_BIN" cache --build
"$BAT_BIN" --list-languages | grep "Email"

echo "Done! Test it with: $BAT_BIN tests/fixtures/emails/basic/basic_mime.eml"
