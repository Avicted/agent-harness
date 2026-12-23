#!/bin/sh
# Runs a command while holding a named lock, so that only one runs at a time on this machine.
#
#   serial.sh <lock> <command> [args...]
#
# Exits with the command's own code; 75 when SERIAL_WAIT=<seconds> ran out before its turn.
# The kernel drops the lock when the holder ends, however it ends: there is no stale lock to clear.
set -u
[ $# -ge 2 ] || { echo "usage: serial.sh <lock> <command> [args...]" >&2; exit 64; }
name="$1"
shift
case "$name" in
*[!A-Za-z0-9_-]* | "") echo "serial.sh: the lock's name is letters, digits, - and _" >&2; exit 64 ;;
esac
command -v flock >/dev/null || { echo "serial.sh: needs flock (util-linux)" >&2; exit 69; }
dir="${XDG_RUNTIME_DIR:-/tmp}/serial-$(id -u)"
mkdir -p "$dir" && chmod 700 "$dir" || exit 73
lock="$dir/$name.lock"
# -o: a daemon the command leaves behind does not keep the lock.
flock -o -n -E 75 "$lock" true || echo "serial.sh: waiting for '$name'" >&2
if [ -n "${SERIAL_WAIT:-}" ]; then
	exec flock -o -E 75 -w "$SERIAL_WAIT" "$lock" "$@"
fi
exec flock -o "$lock" "$@"
