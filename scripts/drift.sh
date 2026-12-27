#!/bin/sh
# Lists the files in this repository that are missing from, or differ from, the installed ones, and the installed rules and hooks that
# are missing here. Exits with 1 when there are any. Installed skills may come from elsewhere, so extra ones are not listed.
#
#   drift.sh <claude home>
set -eu
[ $# -eq 1 ] || { echo "usage: drift.sh <claude home>" >&2; exit 64; }
installed="$1"
cd "$(dirname "$0")/.."
drifted=$(git ls-files skills rules hooks | while read -r file; do
	cmp -s "$file" "$installed/$file" || echo "$file"
done)
unknown=$(for path in "$installed"/rules/*.md "$installed"/hooks/*.py; do
	file=${path#"$installed"/}
	[ ! -e "$path" ] || [ -e "$file" ] || echo "$file (only installed)"
done)
[ -z "$drifted$unknown" ] || { printf '%s\n' "$drifted" "$unknown" | sed '/^$/d'; exit 1; }
