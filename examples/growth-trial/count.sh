#!/usr/bin/env bash
# Count what each growth step changed in one trial repository.
set -u
cd "$1"
first=$(git rev-list --max-parents=0 HEAD)
echo "day one: $(git ls-tree -r --name-only "$first" | wc -l) files, $(git show "$first" --numstat --format= | awk '{s+=$1} END {print s}') lines"
prev=$first
for c in $(git rev-list --reverse HEAD | tail -n +2); do
  st=$(git diff --name-status -M "$prev" "$c")
  printf '%s: added %s, edited %s, moved %s, lines +%s -%s\n' "$(git log --format=%s -1 "$c")" \
    "$(grep -c '^A' <<<"$st")" "$(grep -c '^M' <<<"$st")" "$(grep -c '^R' <<<"$st")" \
    "$(git diff --numstat "$prev" "$c" | awk '{s+=$1} END {print s+0}')" "$(git diff --numstat "$prev" "$c" | awk '{s+=$2} END {print s+0}')"
  grep '^M' <<<"$st" | sed 's/^/    edited: /'
  prev=$c
done
