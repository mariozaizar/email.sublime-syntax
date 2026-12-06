#!/bin/bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Detect OS and locate the Sublime Text 4 Packages directory
case "$(uname -s)" in
  Darwin*)
    PACKAGES_DIR="$HOME/Library/Application Support/Sublime Text/Packages"
    ;;
  Linux*)
    PACKAGES_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/sublime-text/Packages"
    ;;
  MINGW*|MSYS*|CYGWIN*)
    PACKAGES_DIR="$APPDATA/Sublime Text/Packages"
    ;;
  *)
    echo "Unknown operating system: $(uname -s)" >&2
    exit 1
    ;;
esac

PACKAGE_NAME="Email"

echo "Linking package into: $PACKAGES_DIR/$PACKAGE_NAME"
mkdir -p "$PACKAGES_DIR"
ln -sfnv "$REPO_ROOT" "$PACKAGES_DIR/$PACKAGE_NAME"

echo "Done! Restart or open Sublime Text 4 to use email.sublime-syntax."
