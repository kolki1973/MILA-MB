#!/usr/bin/env bash
set -u
save_dir="${1:-${MB_GAME_DIR:-$HOME/.crawl-0.35-mb}/saves}"
cd -- "$save_dir" || { echo "Save directory does not exist: $save_dir" >&2; exit 1; }
src=Mila.cs
dst=Mila.cs.bak1
exec 9>.mila-backup.lock
flock -n 9 || { echo "Backup already running."; exit 1; }
tmp=
trap '[[ -z "$tmp" ]] || rm -f -- "$tmp"' EXIT
trap 'exit 0' INT TERM
signature() { stat -c '%d:%i:%s:%y:%z' -- "$src" 2>/dev/null; }
previous=
saved=
while :; do
    current=$(signature) || current=
    if [[ -n "$current" && "$current" == "$previous" && "$current" != "$saved" && -s "$src" ]]; then
        if cmp -s -- "$src" "$dst"; then
            saved=$current
        else
            tmp=$(mktemp .Mila.cs.backup.XXXXXX) || exit 1
            if cp -p -- "$src" "$tmp" && [[ "$(signature)" == "$current" ]] && cmp -s -- "$src" "$tmp" && [[ "$(signature)" == "$current" ]]; then
                if mv -fT -- "$tmp" "$dst"; then
                    saved=$current
                    printf '%s: Backup updated\n' "$(date '+%F %T')"
                fi
            fi
            rm -f -- "$tmp"
            tmp=
        fi
    fi
    previous=$current
    sleep 5
done
