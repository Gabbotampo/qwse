#!/usr/bin/env bash
# Source this file before running any Python tool of the project:
#   source scripts/env.sh
# The Claude desktop session exports an LD_LIBRARY_PATH pointing at Nix store
# libraries (expat 2.8.1) that break Arch's Python 3.14 pyexpat and therefore pip.
# Unsetting it only affects the current shell, nothing system-wide is changed.
unset LD_LIBRARY_PATH
QWSE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export QWSE_ROOT
export PATH="$QWSE_ROOT/.venv/bin:$PATH"
export PYTHONPATH="$QWSE_ROOT${PYTHONPATH:+:$PYTHONPATH}"
