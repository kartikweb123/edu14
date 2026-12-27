#!/usr/bin/env bash
set -euo pipefail

EDU14_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LIBRELANE_ROOT="${LIBRELANE_ROOT:-$HOME/pdk/librelane}"

if ! command -v nix >/dev/null 2>&1; then
    echo "error: Nix is not installed or not on PATH" >&2
    echo "Install Nix, then rerun this script." >&2
    exit 1
fi

if [[ ! -f "$LIBRELANE_ROOT/flake.nix" ]]; then
    echo "error: LibreLane flake not found: $LIBRELANE_ROOT" >&2
    exit 1
fi

exec nix \
    --extra-experimental-features "nix-command flakes" \
    develop "$LIBRELANE_ROOT" \
    --command \
    python3 "$EDU14_ROOT/scripts/side_synthesis.py" "$@"
