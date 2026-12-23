#!/bin/sh
# Runs one Claude Code agent on a requirement, in its own worktree, and stops it when the time is up.
#
#   unattended.sh <minutes> <worktree name> <requirement file> [claude options...]
#
# The agent is told to be done after 80 % of the time; at 100 % systemd ends it and everything it started.
# Exits with claude's own code; 143 when the time ran out. The worktree and its files are kept either way.
set -eu
[ $# -ge 3 ] || { echo "usage: unattended.sh <minutes> <worktree name> <requirement file> [claude options...]" >&2; exit 64; }
minutes="$1"
name="$2"
requirement="$3"
shift 3
case "$minutes" in
*[!0-9]* | "" | 0* | ???*) echo "unattended.sh: minutes is a whole number from 1 to 60; split what needs more" >&2; exit 64 ;;
esac
[ "$minutes" -le 60 ] || { echo "unattended.sh: at most 60 minutes; split what needs more" >&2; exit 64; }
git cat-file -e "HEAD:./$requirement" 2>/dev/null || {
	echo "unattended.sh: $requirement is not committed here, so a worktree would not have it" >&2
	exit 66
}
requirement=$(git ls-files --full-name -- "$requirement")
rules="$(cd "$(dirname "$0")/.." && pwd)/unattended.md"
seconds=$((minutes * 60))
done_by=$(date -d "+$((seconds * 8 / 10)) seconds" '+%F %T')

# A systemd scope, because `timeout` leaves behind children that have a session of their own.
exec systemd-run --user --scope --quiet -p RuntimeMaxSec="$seconds" -p TimeoutStopSec=20 \
	claude --print --worktree "$name" --permission-mode auto --permission-prompts none "$@" -- \
	"Read $rules and follow it. Then do $requirement, for max $minutes min. Be done by $done_by; you are killed at $minutes minutes. Work alone: start no other agents."
