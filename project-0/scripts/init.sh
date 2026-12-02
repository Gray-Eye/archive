#!/usr/bin/env bash
# Project 0 — Init script (Bash)
# Creates a new project from the Project 0 blueprint templates.
# Usage: ./scripts/init.sh <project-name> [--interactive]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
TEMPLATE_DIR="$ROOT_DIR/templates"

if [ $# -lt 1 ]; then
    echo "Usage: $0 <project-name> [--interactive]"
    echo ""
    echo "Examples:"
    echo "  $0 my-project"
    echo "  $0 my-project --interactive"
    exit 1
fi

PROJECT_NAME="$1"
TARGET_DIR="$(pwd)/$PROJECT_NAME"

EXTRA_ARGS=()
if [ "${2:-}" = "--interactive" ]; then
    EXTRA_ARGS+=(--interactive)
fi

echo "==> Project 0 — Initializing '$PROJECT_NAME' in $TARGET_DIR"

PYTHON=$(command -v python3 || command -v python || true)
if [ -z "$PYTHON" ]; then
    echo "Error: Python is required but not found." >&2
    exit 1
fi

"$PYTHON" "$SCRIPT_DIR/render.py" \
    "$TEMPLATE_DIR" \
    "$TARGET_DIR" \
    --var "project_name=$PROJECT_NAME" \
    "${EXTRA_ARGS[@]}"

cd "$TARGET_DIR"
git init
git add -A

echo ""
echo "==> Project '$PROJECT_NAME' created at $TARGET_DIR"
echo "    Review the files, then: cd $PROJECT_NAME && git commit -m 'initial scaffold'"
