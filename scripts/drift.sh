#!/bin/sh
# Lists the files in this repository that are missing from, or differ from, the installed ones. Exits with 1 when there are any.
#
#   drift.sh <claude home>
set -eu
[ $# -eq 1 ] || { echo "usage: drift.sh <claude home>" >&2; exit 64; }
installed="$1"
cd "$(dirname "$0")/.."
drifted=$(git ls-files skills rules hooks | while read -r file; do
	cmp -s "$file" "$installed/$file" || echo "$file"
done)
[ -z "$drifted" ] || { echo "$drifted"; exit 1; }
