#!/usr/bin/env sh
# macOS Finder double-click launcher -> delegates to POSIX start.sh
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec sh "$SCRIPT_DIR/start.sh" "$@"
