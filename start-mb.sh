#!/usr/bin/env bash
# MILA-MB 0.35 | Mila & Kolki | local spectator launcher
set -u
bot_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || exit 1
game_dir="${MB_GAME_DIR:-$HOME/.crawl-0.35-mb}"
if [[ "${1:-}" == --version ]]; then
    printf "MILA-MB %s (DCSS 0.35.0)\n" "$(cat "$bot_dir/VERSION")"
    exit 0
fi
if [[ "${1:-}" == --help ]]; then
    printf '%s\n' 'MILA-MB: experimental local DCSS 0.35 Minotaur Hunter only.' 'Set CRAWL_BIN to your 0.35 executable; MB_GAME_DIR to an optional dedicated data directory.' 'F6 starts/pauses; F7 shows status. Use --version for bot version.'
    exit 0
fi
crawl_bin="${CRAWL_BIN:-}"
if [[ -z "$crawl_bin" ]]; then
    crawl_bin="$(command -v crawl-0.35 || command -v crawl)" || { echo 'Set CRAWL_BIN to your DCSS 0.35 executable.' >&2; exit 1; }
fi
cd "$bot_dir" || exit 1
mkdir -p -- "$game_dir/saves" "$game_dir/morgue" || exit 1
game_dir="$(cd -- "$game_dir" && pwd)" || exit 1
version=$("$crawl_bin" -rcdir "$bot_dir" -version 2>&1) || { printf '%s\n' "$version" >&2; exit 1; }
[[ "$version" =~ ^Crawl\ version\ 0\.35(\.|[[:space:]]|$) ]] || { echo 'DCSS 0.35 required; refusing another version.' >&2; exit 1; }
# Both the persisted bot state and save directory must be exclusive.
exec 8>"$bot_dir/.launcher.lock"
flock -n 8 || { echo 'This bot launcher is already running.' >&2; exit 1; }
exec 9>"$game_dir/.mb-launcher.lock"
flock -n 9 || { echo 'This game directory is already in use by MB.' >&2; exit 1; }
# Conservative protection for manual Crawl sessions on the same user account.
if pgrep -u "$(id -u)" -f '(^|/)crawl(-ncurses)?(-0[.]35)?([[:space:]]|$)' >/dev/null; then
    echo 'Close other Crawl sessions first.' >&2; exit 1
fi
morgue_dir="$game_dir/morgue"
logfile="$game_dir/saves/logfile"
latest_morgue() {
    find "$morgue_dir" -maxdepth 1 -type f -name 'morgue-Mila-*.txt' -printf '%T@ %p\n' 2>/dev/null | sort -nr | head -1 | cut -d' ' -f2-
}
while true; do
    before=$(latest_morgue)
    "$crawl_bin" -dir "$game_dir" -morgue "$morgue_dir" -rcdir "$bot_dir" -rc mb.rc -lua-max-memory 128
    status=$?
    after=$(latest_morgue)
    [[ "$status" -eq 0 ]] || exit "$status"
    [[ -n "$after" && "$after" != "$before" ]] || exit 0
    last_score_line=$(tail -n 1 "$logfile" 2>/dev/null)
    [[ "$last_score_line" == *":ktyp=quitting:"* ]] && exit 0
    if command -v zenity >/dev/null 2>&1 && [[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]]; then
        zenity --text-info --title="MILA-MB 0.35: adventure ended" --filename="$after" --width=1050 --height=780 || exit 0
    else
        printf '\nMorgue: %s\n' "$after"
        read -r -p "Enter = next run, q = quit: " answer || exit 0
        [[ "$answer" == q ]] && exit 0
    fi
done
