#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )) || [[ -n ${1:-} && ${1:-} != --doctor ]]; then
    printf 'Usage: %s [--doctor]\n' "$0" >&2
    exit 2
fi

script_path=$(realpath -- "${BASH_SOURCE[0]}")
root=$(git -C "$(dirname -- "$script_path")" rev-parse --show-toplevel)
cd "$root"
launcher=server/run_all.sh
bash -n "$launcher"
printf 'root=%s\nbranch=%s\nhead=%s\nlauncher_syntax=ok\n' \
    "$root" "$(git branch --show-current)" "$(git rev-parse HEAD)"
git status --short | awk 'END {printf "git_status_entries=%d\n", NR}'

for path in AGENTS.md docs/reconstruction/EXECUTION_CHECKPOINT.md docs/reconstruction/IMPLEMENTATION_BACKLOG.md; do
    test -s "$path" || { printf 'Missing handoff file: %s\n' "$path" >&2; exit 1; }
done
printf 'checkpoint_files=present\n'
for cmd in codex graphify node python psql adb waydroid ss; do
    if command -v "$cmd" >/dev/null; then
        printf '%s=available\n' "$cmd"
    else
        printf '%s=missing\n' "$cmd"
    fi
done

if command -v ss >/dev/null; then
    ss -H -ltnp '( sport = :8080 or sport = :5568 )'
fi

if [[ ${1:-} == --doctor ]]; then
    exec "./$launcher" doctor
fi
