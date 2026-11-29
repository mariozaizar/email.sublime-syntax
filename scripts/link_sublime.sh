#!/bin/bash
set -e

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Detect OS and locate Sublime Text Packages directories for ST4 and ST3
TARGET_DIRS=()

case "$(uname -s)" in
  Darwin*)
    # macOS
    ST4_DIR="$HOME/Library/Application Support/Sublime Text/Packages"
    ST3_DIR="$HOME/Library/Application Support/Sublime Text 3/Packages"
    ;;
  Linux*)
    # Linux
    ST4_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/sublime-text/Packages"
    ST3_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/sublime-text-3/Packages"
    ;;
  MINGW*|MSYS*|CYGWIN*)
    # Windows (Git Bash / MSYS)
    ST4_DIR="$APPDATA/Sublime Text/Packages"
    ST3_DIR="$APPDATA/Sublime Text 3/Packages"
    ;;
  *)
    echo "Unknown operating system: $(uname -s)"
    exit 1
    ;;
esac

# Check for existing directories
if [ -d "$ST4_DIR" ]; then
  TARGET_DIRS+=("$ST4_DIR")
fi

if [ -d "$ST3_DIR" ]; then
  TARGET_DIRS+=("$ST3_DIR")
fi

# If neither directory exists yet, default to Sublime Text 4
if [ ${#TARGET_DIRS[@]} -eq 0 ]; then
  echo "No existing Sublime Text Packages directory found. Defaulting to: $ST4_DIR"
  mkdir -p "$ST4_DIR"
  TARGET_DIRS+=("$ST4_DIR")
fi

PACKAGE_NAME="Email"

for DIR in "${TARGET_DIRS[@]}"; do
  echo "Linking package into: $DIR/$PACKAGE_NAME"
  mkdir -p "$DIR"
  ln -sfnv "$REPO_ROOT" "$DIR/$PACKAGE_NAME"
done

echo "Done! Restart or open Sublime Text to use email.sublime-syntax."
