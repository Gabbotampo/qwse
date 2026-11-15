#!/usr/bin/env bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
source "$here/../lib/fs.sh"
dir=${1:-.}
echo "logs: $(count_files "$dir" '*.log')"
echo "txt: $(count_files "$dir" '*.txt')"
